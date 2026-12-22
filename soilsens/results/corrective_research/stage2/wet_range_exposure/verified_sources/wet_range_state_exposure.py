"""Classify wet-end numerical assumptions on committed accepted states;no new simulation."""
from pathlib import Path
import os
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(name,'1')
import argparse,hashlib,inspect,json,subprocess,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.assessment import coupled_service as S
from soilsens.src.physics import environment as E
from soilsens.experiments.darmstadt.checkpoint_io import signatures

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main(a):
    a.out=a.out.resolve();assert not a.out.exists()
    campaign=ROOT/'soilsens/results/corrective_research/stage2/thermal_curve_processing/full_v3_exact'
    request=json.loads((campaign/'REQUESTED_CAMPAIGN.json').read_text())
    for rel,digest in request['input_sha256'].items():assert sha(ROOT/rel)==digest
    for rel,digest in request['source_sha256'].items():assert sha(campaign/'executed_sources'/rel)==digest
    source=ROOT/request['environment_path']
    with np.load(source) as z:env=E.Environment(z['t_h'],z['T'],z['theta'],z['rain'],'observed_future')
    index={}
    for entry in subprocess.check_output(['git','ls-files','--stage','-z'],cwd=ROOT).split(b'\0'):
        if entry:
            meta,path=entry.split(b'\t',1);index[path.decode()]=meta.split()[1].decode()
    records=[];bindings=[];limits=[]
    for job in request['jobs']:
        folder=campaign/job['id'];done=json.loads((folder/'COMPLETED.json').read_text());assert done['status']=='ok' and done['completed_h']==72.
        settings=json.loads((folder/'request.json').read_text());options=settings['options']
        case={k:v for k,v in options.items() if k in inspect.signature(S.build_case).parameters}
        physics={k:v for k,v in options.items() if k in inspect.signature(S.make_model).parameters}
        cfg,hmap=S.build_case(env,arrangement='single_direct',prior_A=250.,future_A=750.,initial_time_h=-96.,horizon_h=72.,**case)
        assert cfg==settings['config']
        model,_,_=S.make_model(env,cfg,hmap,initial_time_h=-96.,**physics);expected=signatures(model)
        thresholds={}
        for name,material in model.hmat.items():
            data=S.C.H.LMT._load_curves(material.dataset_id)
            use=(data['retention_psi_m']<0.)&(data['retention_theta']<material.phi-1e-4)
            last_negative=np.flatnonzero(material.psi_tab<0.)[-1]
            thresholds[name]=dict(phi=float(material.phi),retained_source_theta_max=float(data['retention_theta'][use].max()),
                final_negative_theta=float(material.th_tab[last_negative]),final_negative_head_m=float(material.psi_tab[last_negative]),
                pressure_cap_m=float(material.psi_max),specific_storage_per_m=float(material.Ss))
            limits.append(dict(job=job['id'],hydraulic_material=name,**thresholds[name]))
        states=sorted((folder/'journal').glob('*/t_*.npz'));assert states
        times=[]
        for path in states:
            raw=path.read_bytes();relative=path.relative_to(ROOT).as_posix()
            assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==index[relative],relative
            with np.load(path) as z:
                theta=z['theta'];u=z['u'];t=float(z['t_h']);meta=json.loads(str(z['metadata_json'].item()))
            assert meta['signatures']==expected,relative
            assert np.isfinite(theta).all() and np.isfinite(u).all()
            times.append(t);bindings.append(dict(job=job['id'],path=relative,sha256=hashlib.sha256(raw).hexdigest(),t_h=t))
            for name,material in model.hmat.items():
                mask=model.hy.active&(model.hy.mat_names==name)
                if not mask.any():continue
                np.testing.assert_allclose(material.theta_of(u[mask]),theta[mask],rtol=0.,atol=2e-10)
                weights=model.hy.V[mask];values=theta[mask];head=u[mask];limit=thresholds[name]
                conditions=dict(above_retained_source=values>limit['retained_source_theta_max'],
                    beyond_final_negative_knot=head>limit['final_negative_head_m'],positive_pressure=head>0.,
                    above_bulk_porosity=values>material.phi,at_pressure_cap=head>=material.psi_max)
                row=dict(job=job['id'],material=job['material'],processing=job['processing'],hydraulic_material=name,t_h=t,
                    phase='warmup' if t<=0. else 'assessment',modeled_volume_m3_m=float(weights.sum()),
                    min_head_m=float(head.min()),max_head_m=float(head.max()),min_cap_distance_m=float(material.psi_max-head.max()),
                    max_theta=float(values.max()),max_theta_above_porosity=float(max(0.,values.max()-material.phi)))
                for key,condition in conditions.items():row[key+'_volume_fraction']=float(weights[condition].sum()/weights.sum())
                records.append(row)
        assert len(times)==len(set(times)),job['id']
        assert min(times)==-95.75 and max(times)==72.
    frame=pd.DataFrame(records);summary=[]
    for (job,material,phase),part in frame.groupby(['job','hydraulic_material','phase']):
        row=dict(job=job,hydraulic_material=material,phase=phase,saved_states=len(part),first_saved_h=float(part.t_h.min()),last_saved_h=float(part.t_h.max()),
            maximum_saved_head_m=float(part.max_head_m.max()),minimum_saved_cap_distance_m=float(part.min_cap_distance_m.min()))
        for key in [key for key in frame if key.endswith('_volume_fraction')]:row['maximum_saved_'+key]=float(part[key].max())
        summary.append(row)
    a.out.mkdir(parents=True);frame.to_csv(a.out/'SAVED_WET_RANGE_EXPOSURE.csv',index=False)
    pd.DataFrame(summary).to_csv(a.out/'EXPOSURE_SUMMARY.csv',index=False);pd.DataFrame(limits).to_csv(a.out/'CONFIGURED_WET_LIMITS.csv',index=False)
    report=dict(jobs=6,source_states=len(bindings),source_bindings=bindings,configured_limits=limits,no_simulation_rerun=True,
        verification='Each accepted state matches committed Git blob,physical configuration,grid,material tables,water/physical options and theta(head) within2e-10.',
        source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in [Path(__file__),Path(S.__file__),Path(S.C.__file__),Path(S.C.H.__file__)]},
        campaign_sha256=sha(campaign/'REQUESTED_CAMPAIGN.json'),
        interpretation='Saved-state modeled-volume exposure only;zero exposure does not bound unsaved steps or establish parameter independence. Wet-end/source mismatch is not repaired;no material values,data or guards changed.')
    (a.out/'VERIFIED.json').write_text(json.dumps(report,indent=2)+'\n')
    print(pd.DataFrame(summary).to_string(index=False))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);main(p.parse_args())
