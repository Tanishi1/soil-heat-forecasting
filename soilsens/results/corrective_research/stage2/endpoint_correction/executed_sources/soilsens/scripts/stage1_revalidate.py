"""Resumable matched copper revalidation; one controlled case, no fitting."""
from pathlib import Path
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(k,'1')
import argparse,hashlib,json,sys,time
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.assessment import coupled_service as S
from soilsens.src.assessment.physics_profiles import final_profile_options
from soilsens.src.assessment.search_checkpoint import SearchCheckpointStore,atomic_json
from soilsens.src.physics import environment as E,coupled as C

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run(a):
    source=ROOT/'soilsens/results/framework_20261217/engineering_population/18_AL_Fairhope_3_NE_20201126/observed_future.npz'
    with np.load(source) as z:env=E.Environment(z['t_h'],z['T'],z['theta'],z['rain'],'observed_future')
    for convention in a.conventions.split(','):
        assert convention in ['legacy_alpha25','corrected_alpha25']
        for task in a.tasks.split(','):
            assert task in ['fixed','search']
            folder=a.out/f'{convention}_{task}';folder.mkdir(parents=True,exist_ok=True)
            options=dict(final_profile_options()[a.profile]);keys={'backfill_material','native_proxy','h_fine_m'}
            case={k:options[k] for k in keys};physics={k:v for k,v in options.items() if k not in keys};physics['native_proxy']=options['native_proxy']
            cfg,hmap=S.build_case(env,arrangement='single_direct',prior_A=250.,future_A=750.,initial_time_h=-96.,horizon_h=72.,**case)
            if convention=='legacy_alpha25':
                cfg['cable_types']['SW350']['conductor']['alpha_per_K']['value']=.00393
                cfg['cable_types']['SW350']['conductor']['alpha_per_K']['source']='Preserved inconsistent historical convention, diagnostic control only'
            model,flags,surface=S.make_model(env,cfg,hmap,initial_time_h=-96.,**physics)
            request=dict(task=task,convention=convention,profile=a.profile,options=options,config=cfg,environment_sha256=sha(source),
                physical_sources=S._LOADED_PHYSICS_SOURCE_SHA256,assessment_source=S._LOADED_ASSESSMENT_SOURCE_SHA256,
                runner_sha256=sha(__file__),property_lookup=C.PROPERTY_LOOKUP_VERSION,pre_h=96.,prior_A=250.,horizon_h=72.,
                dt_h=.25 if task=='fixed' else 1.,verify_dt_h=.25,proposed_A=750. if task=='fixed' else None,
                T_limit_C=90.,tolerance_A=.5,scope='Same full window, actual source-bound environment, declared hypothetical sand installation; legacy convention is a diagnostic control. Not measured ampacity or a parameter fit.')
            path=folder/'request.json'
            if path.exists() and json.loads(path.read_text(encoding='utf8'))!=json.loads(json.dumps(request,default=str)):
                raise ValueError('Request changed; preserve old directory and use a new one')
            if (folder/'COMPLETED.json').exists():print('SKIP_COMPLETED',folder.name,flush=True);continue
            atomic_json(path,request);started=time.time()
            store=SearchCheckpointStore(folder/'journal',dict(request_sha256=sha(path)))
            try:
                if task=='search':
                    result=C.find_current_limit(model,90.,250.,I_guess=750.,pre_h=96.,horizon_h=72.,dt_h=1.,verify_dt_h=.25,tol_A=.5,checkpoint_store=store)
                    rows=result.pop('trajectory',[]);warm=result.pop('warm_up_rows',[])
                    if rows:pd.DataFrame(rows).to_csv(folder/'trajectory.csv',index=False)
                    if warm:pd.DataFrame(warm).to_csv(folder/'warmup.csv',index=False)
                else:
                    store.bind(model,dict(kind='fixed',prior_A=250.,proposed_A=750.,pre_h=96.,horizon_h=72.,dt_h=.25))
                    snap,warm=store.warm_up(model,250.,-96.,.25)
                    peak,rows=store.peak_for(model,snap,lambda t:750.,72.,.25,record=True)
                    pd.DataFrame(warm).to_csv(folder/'warmup.csv',index=False);pd.DataFrame(rows).to_csv(folder/'trajectory.csv',index=False)
                    result=dict(status='ok',peak_C=peak,final_C=rows[-1]['T_conductor_max_C'])
                result.update(convention=convention,task=task,profile=a.profile,request_sha256=sha(path),runtime_s=time.time()-started,
                    completed_h=float(model.t_h),restored_segments=store.reused,diagnostics=model.last_diagnostics,
                    guards='Unchanged local/global mass/energy/physical/convergence acceptance criteria')
                atomic_json(folder/'COMPLETED.json',result)
                print('COMPLETED',folder.name,result['status'],result.get('I_star_A'),result.get('peak_C'),flush=True)
            except BaseException as e:
                atomic_json(folder/'INTERRUPTION.json',dict(error=repr(e),accepted_h=model.t_h,request_sha256=sha(path)))
                raise

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--tasks',default='fixed,search');p.add_argument('--conventions',default='legacy_alpha25,corrected_alpha25')
    p.add_argument('--profile',default='sand_closed_screening_v2',choices=['sand_closed_screening_v2','sand_closed_reference_v2'])
    run(p.parse_args())
