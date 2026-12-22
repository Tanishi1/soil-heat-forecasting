"""Wet-range exposure in complete840h controls,using their original frozen physics."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
frozen=ROOT/'soilsens/results/corrective_research/stage2/drying_reference/execution_tree_v1'
sys.path.insert(0,str(frozen))
from soilsens.src.physics import coupled as C,hydro as H
from soilsens.experiments.darmstadt.checkpoint_io import signatures
assert Path(C.__file__).is_relative_to(frozen) and Path(H.__file__).is_relative_to(frozen)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
base=ROOT/'soilsens/results/corrective_research/stage2/drying_exposure/full_v1';rows=[];bindings=[];limits=[]
for variant in ['fixed600','integrated600','integrated2400']:
    folder=base/variant;request=json.loads((folder/'REQUEST.json').read_text());receipt=json.loads((folder/'COMPLETED.json').read_text());assert receipt['status']=='ok'
    result=folder/receipt['result'];assert sha(result)==receipt['result_sha256'];assert json.loads(result.read_text())['completed_end_h']==840.
    for rel,digest in request['input_sha256'].items():assert sha(ROOT/rel)==digest
    for module in [C,H,C.R,C.X2D,H.LMT]:
        rel=Path(module.__file__).relative_to(frozen).as_posix();assert sha(Path(module.__file__))==request['source_sha256'][rel],rel
    settings=json.loads((result.parent/'cass_cond_gain7_integral_rain_applied_configuration.json').read_text())
    mat=H.CassSaitoMaterial('sand','DARM_SAND',.391,n_tab=request['hydraulic_table_nodes'],clay_fraction=.01,dry_endpoint_head_m=-1e5)
    model=C.CoupledModel(settings['config'],{'sand':'sand'},{'sand':mat},transport=True,vapour=True,vapour_storage=True,
        thermal_liquid=False,thermal_liquid_gain=7.,liquid_face='integral',angular_sectors=8,balanced=False,gravity=True,
        backfill_init='scenario',footprint_correction=True,conductivity_convention='conductive_reference',property_reference_C=20.,heat_storage=request['storage'])
    expected=signatures(model);raw=H.LMT._load_curves('DARM_SAND');use=(raw['retention_psi_m']<0.)&(raw['retention_theta']<mat.phi-1e-4)
    source_max=float(raw['retention_theta'][use].max());last_negative=float(mat.psi_tab[mat.psi_tab<0.][-1])
    limits.append(dict(variant=variant,retained_source_theta_max=source_max,negative_endpoint_head_m=last_negative,pressure_cap_m=mat.psi_max,specific_storage_per_m=mat.Ss))
    paths=sorted((folder/'journal').glob('t_*h_*/state.npz'));paths=[paths[0].with_name('issue.npz')]+paths
    times=[]
    for path in paths:
        with np.load(path) as z:theta=z['theta'];head=z['u'];t=float(z['t_h']);meta=json.loads(str(z['metadata_json'].item()))
        for key in ['config','grid','materials','water_options']:assert meta['signatures'][key]==expected[key]
        actual=dict(meta['signatures'].get('physical_options',{}));assert actual.pop('surface_water_exchange')=='cellwise_lagged_surface_stress_v1';assert actual==expected.get('physical_options',{})
        mask=model.hy.active;u=head[mask];th=theta[mask];weight=model.hy.V[mask]
        np.testing.assert_allclose(mat.theta_of(u),th,rtol=0.,atol=2e-10)
        row=dict(variant=variant,t_h=t,max_head_m=float(u.max()),cap_distance_m=float(mat.psi_max-u.max()),max_theta=float(th.max()))
        for name,condition in dict(above_retained_source=th>source_max,beyond_negative_knot=u>last_negative,positive_pressure=u>0.,above_bulk_porosity=th>mat.phi,at_pressure_cap=u>=mat.psi_max).items():
            row[name+'_volume_fraction']=float(weight[condition].sum()/weight.sum())
        rows.append(row);times.append(t);bindings.append(dict(path=path.relative_to(ROOT).as_posix(),sha256=sha(path),t_h=t))
    assert sorted(times)==list(np.arange(0.,841.,24.)),variant
a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=False);frame=pd.DataFrame(rows);frame.to_csv(a.out/'SAVED_WET_RANGE_EXPOSURE.csv',index=False)
summary=frame.groupby('variant').agg({key:('min' if key=='cap_distance_m' else 'max') for key in frame.columns if key!='variant'}).rename(columns={'cap_distance_m':'minimum_cap_distance_m','max_head_m':'maximum_head_m','t_h':'last_saved_h','max_theta':'maximum_theta'});summary.to_csv(a.out/'MAXIMUM_SAVED_EXPOSURE.csv')
proof=dict(states=len(bindings),source_states=bindings,limits=limits,source_sha256={str(Path(module.__file__).relative_to(frozen)):sha(Path(module.__file__)) for module in [C,H,C.R,C.X2D,H.LMT]},runner_sha256=sha(Path(__file__)),
    no_simulation_rerun=True,scope='Three complete840h historical numerical controls;36 saved states each including issue. All sampled states are used,not an incomplete-run score. Maxima do not bound unsaved rainfall transients. Physics imports are original frozen v3,not current source-exact v4.')
(a.out/'VERIFIED.json').write_text(json.dumps(proof,indent=2)+'\n');print(summary.to_string())
