"""Joint fine-grid/integrated-capacity/refined-table verification control."""
from pathlib import Path
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(key,'1')
import hashlib,json,sys,time
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.scripts.capacity_campaign import sources as base_sources
from soilsens.src.assessment import coupled_service as S
from soilsens.src.assessment.physics_profiles import final_profile_options
from soilsens.src.assessment.search_checkpoint import SearchCheckpointStore,atomic_json
from soilsens.src.physics import environment as E
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
out=ROOT/'soilsens/results/corrective_research/stage2/integrated_reference_v1';out.mkdir(parents=True,exist_ok=True)
source=ROOT/'soilsens/results/framework_20261217/engineering_population/18_AL_Fairhope_3_NE_20201126/observed_future.npz'
with np.load(source) as z:env=E.Environment(z['t_h'],z['T'],z['theta'],z['rain'],'observed_future')
options=final_profile_options()['sand_closed_reference_v2'];options.update(heat_storage='integrated_capacity',hydraulic_table_nodes=2400)
keys={'backfill_material','native_proxy','h_fine_m','conductor_capacity_basis','cable_layer_model','thermal_curve_processing','h_max_y_m'};case={k:options[k] for k in keys if k in options};physics={k:v for k,v in options.items() if k not in keys};physics['native_proxy']=options['native_proxy']
cfg,hmap=S.build_case(env,arrangement='single_direct',prior_A=250.,future_A=750.,initial_time_h=-96.,horizon_h=72.,**case)
sources=dict(base_sources(),**{Path(__file__).relative_to(ROOT).as_posix():sha(__file__)})
request=dict(options=options,config=cfg,environment_path=source.relative_to(ROOT).as_posix(),environment_sha256=sha(source),
    source_sha256=sources,pre_h=96.,horizon_h=72.,dt_h=.25,prior_A=250.,future_A=750.,
    purpose='Verify combined2mm/32sector/integrated-capacity/2400-node configuration against archived single-axis controls; no parameter fit or field validation.',
    estimated_cpu_s=[120,300],estimated_storage_GB_upper=.2)
path=out/'REQUEST.json'
if path.exists():assert json.loads(path.read_text())==request,'Changed source/configuration; use a new directory'
else:
    atomic_json(path,request)
    for rel in sources:
        dest=out/'executed_sources'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((ROOT/rel).read_bytes())
if (out/'COMPLETED.json').exists():print('SKIP_COMPLETED');sys.exit(0)
model,_,_=S.make_model(env,cfg,hmap,initial_time_h=-96.,**physics)
store=SearchCheckpointStore(out/'journal',dict(request_sha256=sha(path)));store.bind(model,request)
cpu=time.process_time();started=time.time()
try:
    snap,warm=store.warm_up(model,250.,-96.,.25);peak,rows=store.peak_for(model,snap,lambda t:750.,72.,.25,record=True)
    pd.DataFrame(warm).to_csv(out/'warmup.csv',index=False);frame=pd.DataFrame(rows);frame.to_csv(out/'trajectory.csv',index=False)
    assert frame.t_h.iloc[-1]==72.;both=pd.concat([pd.DataFrame(warm),frame.iloc[1:]],ignore_index=True)
    atomic_json(out/'COMPLETED.json',dict(status='ok',peak_C=peak,completed_h=model.t_h,cpu_s=time.process_time()-cpu,wall_s=time.time()-started,
        max_water_relative=float(both.mass_residual.max()),max_energy_relative=float(both.energy_residual_rel.max()),
        max_local_energy_J_m=float(both.local_energy_residual_max_J_per_m.abs().max()),restored_segments=len(store.reused)))
    print('COMPLETED',peak,flush=True)
except BaseException as error:
    atomic_json(out/'INTERRUPTION.json',dict(error=repr(error),accepted_h=model.t_h));raise
