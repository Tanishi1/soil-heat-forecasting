"""Matched, source-bound C029 storage comparison; no fitted parameters."""
from pathlib import Path
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(key,'1')
import argparse,hashlib,json,sys,time
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.assessment import coupled_service as S
from soilsens.src.assessment.physics_profiles import final_profile_options
from soilsens.src.assessment.search_checkpoint import SearchCheckpointStore,atomic_json
from soilsens.src.physics import environment as E

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def sources():
    paths=set((ROOT/'soilsens/src/physics').glob('*.py'))
    paths.update((ROOT/'soilsens/src/assessment').glob('*.py'))
    paths.update([Path(__file__),Path(S.C.R.__file__),Path(S.C.X2D.__file__),Path(S.C.H.LMT.__file__),
        Path(S.INS.MX.__file__),ROOT/'soilsens/experiments/darmstadt/checkpoint_io.py'])
    return {p.relative_to(ROOT).as_posix():sha(p) for p in sorted(paths)}

def prepare(a):
    previous=json.loads((ROOT/'soilsens/results/corrective_research/stage2/C005_v3/REQUESTED_CAMPAIGN.json').read_text())
    jobs=[]
    for fidelity in a.fidelities.split(','):
        for case in previous['selected_cases'] if fidelity=='screening' else previous['selected_cases'][:1]:
            for mode in ['fixed_reference','integrated_capacity']:
                jobs.append(dict(id=f"C{case['case'].split('_')[0]}_{fidelity}_{mode}",case=case,storage=mode,fidelity=fidelity))
    return dict(protocol='CAP001-004',jobs=jobs,source_sha256=sources(),pre_h=a.pre_h,horizon_h=a.horizon_h,dt_h=.25,
        prior_A=250.,future_A=750.,base_temperature_reference_C=20.,
        controlled_change='Integrate the existing measured cs20/cs70 relation in porous sensible enthalpy; all other physical options held fixed.',
        applicability='Retrospective environments; hypothetical sand bedding with generic native thermal properties and a sand hydraulic proxy, not measured installation ampacity.',
        sampling='Reuse C005 predeclared baseline and wettest other admissible case; no selection by cable-temperature score.',
        estimates=dict(full_screening_seconds=[100,600],reference_seconds=[600,3000],storage_upper_GB=2.))

def main(a):
    a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=True)
    manifest=prepare(a);path=a.out/'REQUESTED_CAMPAIGN.json'
    if path.exists() and json.loads(path.read_text())!=manifest:raise ValueError('Changed source/protocol; use new output directory')
    if not path.exists():
        atomic_json(path,manifest)
        for rel in manifest['source_sha256']:
            dest=a.out/'executed_sources'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((ROOT/rel).read_bytes())
    if a.prepare_only:print(json.dumps(manifest,indent=2));return
    for job in manifest['jobs']:
        folder=a.out/job['id'];folder.mkdir(exist_ok=True)
        if (folder/'COMPLETED.json').exists():print('SKIP_COMPLETED',job['id'],flush=True);continue
        if sources()!=manifest['source_sha256']:raise ValueError('Sources changed during campaign')
        options=final_profile_options()[f"sand_closed_{job['fidelity']}_v2"]
        options['heat_storage']=job['storage']
        source=ROOT/job['case']['path']
        assert sha(source)==job['case']['sha256']
        with np.load(source) as z:env=E.Environment(z['t_h'],z['T'],z['theta'],z['rain'],'observed_future')
        keys={'backfill_material','native_proxy','h_fine_m','conductor_capacity_basis','cable_layer_model','thermal_curve_processing','h_max_y_m'}
        case={k:options[k] for k in keys if k in options};physics={k:v for k,v in options.items() if k not in keys};physics['native_proxy']=options['native_proxy']
        cfg,hmap=S.build_case(env,arrangement='single_direct',prior_A=250.,future_A=750.,initial_time_h=-a.pre_h,horizon_h=a.horizon_h,**case)
        request=dict(job=job,options=options,config=cfg,manifest_sha256=sha(path),dt_h=.25,pre_h=a.pre_h,horizon_h=a.horizon_h)
        req=folder/'request.json'
        if req.exists() and json.loads(req.read_text())!=request:raise ValueError('Request identity changed')
        if not req.exists():atomic_json(req,request)
        started=time.time();cpu=time.process_time();model=None
        try:
            model,flags,surface=S.make_model(env,cfg,hmap,initial_time_h=-a.pre_h,**physics)
            store=SearchCheckpointStore(folder/'journal',dict(request_sha256=sha(req)));store.bind(model,request)
            snap,warm=store.warm_up(model,250.,-a.pre_h,.25)
            peak,rows=store.peak_for(model,snap,lambda t:750.,a.horizon_h,.25,record=True)
            trace=pd.DataFrame(rows);assert abs(trace.t_h.iloc[-1]-a.horizon_h)<1e-9
            pd.DataFrame(warm).to_csv(folder/'warmup.csv',index=False);trace.to_csv(folder/'trajectory.csv',index=False)
            both=pd.concat([pd.DataFrame(warm),trace.iloc[1:]],ignore_index=True)
            result=dict(status='ok',completed_h=model.t_h,peak_C=peak,final_near_theta=float(trace.theta_near_cable_mean.iloc[-1]),
                near_drying_drop=float(trace.theta_near_cable_mean.iloc[0]-trace.theta_near_cable_mean.iloc[-1]),
                max_water_relative=float(both.mass_residual.max()),max_energy_relative=float(both.energy_residual_rel.max()),
                max_local_energy_J_m=float(both.local_energy_residual_max_J_per_m.abs().max()),
                max_abs_energy_J_m=float(both.energy_residual_J_per_m.abs().max()),
                cpu_s=time.process_time()-cpu,wall_s=time.time()-started,restored_segments=len(store.reused))
        except BaseException as error:
            result=dict(status=getattr(error,'status','failed_or_refused'),error=repr(error),completed_h=getattr(model,'t_h',None),
                cpu_s=time.process_time()-cpu,wall_s=time.time()-started,full_horizon_metrics=None)
            atomic_json(folder/'INTERRUPTION.json',result)
            if isinstance(error,(KeyboardInterrupt,SystemExit)):raise
        atomic_json(folder/'COMPLETED.json',result);print('COMPLETED',job['id'],json.dumps(result),flush=True)
    print('CAMPAIGN_TERMINAL',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--fidelities',choices=['screening','screening,reference'],default='screening,reference')
    p.add_argument('--pre-h',type=float,default=96.);p.add_argument('--horizon-h',type=float,default=72.)
    p.add_argument('--prepare-only',action='store_true');main(p.parse_args())
