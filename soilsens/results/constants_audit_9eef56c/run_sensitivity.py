"""Full-window, fixed-current screening sensitivities. No parameter optimization."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ.setdefault(key,'1')
import argparse, hashlib, json, sys, time
from pathlib import Path
import numpy as np
import pandas as pd
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
p.add_argument('--cases',default='base,reference10,reference30,clay001,capacity70,copper_alpha25');a=p.parse_args();sys.path.insert(0,str(a.repo));a.out.mkdir(parents=True,exist_ok=True)
from soilsens.src.assessment import coupled_service as S
from soilsens.src.assessment.physics_profiles import final_profile_options
from soilsens.src.physics import environment as E,coupled as C
from soilsens.experiments.darmstadt.checkpoint_io import save_checkpoint
path=a.repo/'soilsens/results/framework_20261217/engineering_population/18_AL_Fairhope_3_NE_20201126/observed_future.npz'
z=np.load(path);env=E.Environment(z['t_h'],z['T'],z['theta'],z['rain'],'observed_future')
source_sha={str(Path(m.__file__).relative_to(a.repo)):hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest() for m in (S,C,C.H,C.X2D,C.R)}
source_sha['environment']=hashlib.sha256(path.read_bytes()).hexdigest()
def atomic(path,obj):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(obj,indent=2,default=str),encoding='utf8');os.replace(tmp,path)
for name in a.cases.split(','):
    out=a.out/name;out.mkdir(exist_ok=True)
    if (out/'COMPLETED.json').exists():print('SKIP',name,flush=True);continue
    start=time.time();opts=dict(final_profile_options()['sand_closed_screening_v2']);C.T_CAP_REF=30.
    if name=='reference10':opts['property_reference_C']=10.
    elif name=='reference30':opts['property_reference_C']=30.
    elif name=='clay001':opts['clay_fraction']=.001
    elif name=='capacity70':C.T_CAP_REF=70.
    elif name not in ('base','copper_alpha25'):raise ValueError(name)
    casekeys={'backfill_material','native_proxy','h_fine_m'};caseopts={k:opts[k] for k in casekeys}
    modelopts={k:v for k,v in opts.items() if k not in casekeys};modelopts['native_proxy']=opts['native_proxy']
    cfg,hmap=S.build_case(env,arrangement='single_direct',prior_A=250.,future_A=750.,initial_time_h=-96.,horizon_h=72.,**caseopts)
    if name=='copper_alpha25':cfg['cable_types']['SW350']['conductor']['alpha_per_K']['value']=.00393/(1+.00393*5)
    mdl,flags,surface=S.make_model(env,cfg,hmap,initial_time_h=-96.,**modelopts);mdl.initialise(-96.)
    request=dict(case=name,options=opts,capacity_reference_C=C.T_CAP_REF,copper_alpha_at_25C=cfg['cable_types']['SW350']['conductor']['alpha_per_K']['value'],source_sha256=source_sha,dt_h=.25,pre_h=96.,horizon_h=72.,prior_A=250.,future_A=750.,scope='Full-duration screening sensitivity of a retrospective environment, same source and matched window; not independent validation or a final reference-grid rating. No fitting to observations.')
    atomic(out/'request.json',request);rows=[];maxmass=maxenergy=0.;steps=0
    # Checkpoints are durable, but source-bound automatic restoration is not
    # claimed here. Completed variants are never repeated.
    try:
        while mdl.t_h<72.-1e-10:
            dt=min(.25,72.-mdl.t_h);mdl.step(250. if mdl.t_h<0 else 750.,dt);steps+=1
            rows.extend(mdl.accepted_records)
            d=mdl.last_diagnostics;maxmass=max(maxmass,d['mass_residual']);maxenergy=max(maxenergy,abs(d['energy_residual_J_per_m']))
            if abs(mdl.t_h/12-round(mdl.t_h/12))<1e-9:
                pd.DataFrame(rows).to_csv(out/'trajectory.csv',index=False)
                save_checkpoint(mdl,out/'accepted_state.npz',context=request,accumulators=dict(maxmass=maxmass,maxenergy=maxenergy,steps=steps))
                print(name,mdl.t_h,rows[-1]['T_conductor_max_C'],round(time.time()-start,1),flush=True)
        f=pd.DataFrame(rows);future=f[f.t_h>=0.];result=dict(request,status='ok',completed_end_h=float(mdl.t_h),peak_C=float(future.T_conductor_max_C.max()),final_C=float(future.T_conductor_max_C.iloc[-1]),max_mass_relative=maxmass,max_energy_J_m=maxenergy,runtime_s=time.time()-start,steps=steps)
        atomic(out/'COMPLETED.json',result);print('COMPLETED',name,result['peak_C'],flush=True)
    except Exception as e:
        atomic(out/'FAILURE.json',dict(request,error=repr(e),completed_h=mdl.t_h,runtime_s=time.time()-start));print('FAILED',name,repr(e),flush=True)
