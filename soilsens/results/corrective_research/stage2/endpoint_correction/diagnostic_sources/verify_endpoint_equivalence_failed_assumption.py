"""Compare Stage1/Stage2 constitutive values without reusing incompatible states."""
from pathlib import Path
import copy,hashlib,json,subprocess,sys,types
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.physics import coupled as C,installation as I
from soilsens.src.assessment import coupled_service as S
OUT=ROOT/'soilsens/results/corrective_research/stage2/endpoint_correction';OUT.mkdir(parents=True,exist_ok=True)
reference='6594051322335be2ad6036a0cfff54108fd65560'
path='proposal/code/07_local_ground_model/radial_thermal_solver.py'
oldsrc=subprocess.check_output(['git','show',reference+':'+path],cwd=ROOT).decode('utf8')
oldR=types.ModuleType('endpoint_legacy_radial');oldR.__file__=str(ROOT/path);sys.modules[oldR.__name__]=oldR
exec(compile(oldsrc,str(ROOT/path),'exec'),oldR.__dict__)
oldC=subprocess.check_output(['git','show',reference+':soilsens/src/physics/coupled.py'],cwd=ROOT).decode('utf8')
scope=dict(np=np,R=oldR,copy=copy,T_CAP_REF=30.)
exec(oldC[oldC.index('class DryRangeUnsupported'):oldC.index('\n\n@dataclass')],scope)
cfg=I.MX.pge_example()
for name in ['sand_bed','silt_bed','loam_bed']:S.add_bedding(cfg,name)
selected={key:cfg['materials'][key] for key in ['sand_bed','silt_bed','loam_bed','backfill_FBF','native_sand']}
limits=dict(sand_bed=.391,silt_bed=.356,loam_bed=.364,backfill_FBF=.404,native_sand=.391)
records=[]
for policy in ['error','interpolate_labelled']:
    materials=copy.deepcopy(selected)
    for mat in materials.values():
        if mat['conductivity']['type']=='measured_curve':mat['conductivity'].update(gap_policy=policy,dry_extension='constant_to_zero')
    old=scope['PropertyTables'](materials);new=C.PropertyTables(materials)
    for name,mat in materials.items():
        theta=np.unique(np.r_[np.linspace(0.,limits[name],20001),old.th,new.th,limits[name]])
        theta=theta[theta<=limits[name]]
        k0,c0,b0=old.evaluate(name,theta);k1,c1,b1=new.evaluate(name,theta)
        accepted=~b0
        assert not b1[accepted].any(),(name,policy)
        dk=float(np.max(abs(k0[accepted]-k1[accepted])));dc=float(np.max(abs(c0[accepted]-c1[accepted])))
        assert dk<1e-12 and dc<1e-8,(name,policy,dk,dc)
        records.append(dict(material=name,gap_policy=policy,published_hydraulic_limit=limits[name],n_old_supported_queries=int(accepted.sum()),
            new_supported_queries=int((b0&~b1).sum()),max_conductivity_delta_W_mK=dk,max_capacity_delta_J_m3K=dc,
            scope='Previously accepted states within the stated hydraulic material limit; no extrapolation into previously refused states. Measured-source endpoint support is separately tested.'))
out=dict(reference_commit=reference,source_sha256={str(Path(m.__file__).relative_to(ROOT)):hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest() for m in [C,I.R]},
    cases=records,scope='Controlled numerical equivalence on tested constitutive queries, not field validation or proof for arbitrary new materials/configurations.')
(OUT/'CONSTITUTIVE_EQUIVALENCE.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
print(json.dumps(records,indent=2))
