"""Matched source-processing controls across three bedding materials; no fitting."""
from pathlib import Path
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(key,'1')
import argparse,hashlib,json,msvcrt,sys,time
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.scripts.capacity_campaign import sources as base_sources
from soilsens.src.assessment import coupled_service as S
from soilsens.src.assessment.physics_profiles import final_profile_options
from soilsens.src.assessment.search_checkpoint import SearchCheckpointStore,atomic_json
from soilsens.src.physics import environment as E

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sources():return dict(base_sources(),**{Path(__file__).relative_to(ROOT).as_posix():sha(__file__)})
def status(out,jobs):
    results=[]
    for job in jobs:
        file=out/job['id']/'COMPLETED.json'
        if file.exists():results.append(dict(**job,**json.loads(file.read_text())))
    atomic_json(out/'LIVE_STATUS.json',dict(requested=len(jobs),terminal=len(results),successful=sum(r['status']=='ok' for r in results)))
    if results:pd.DataFrame(results).to_csv(out/'COMPLETE_CASE_REGISTER.csv',index=False)

def main(a):
    a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=True)
    source=ROOT/'soilsens/results/framework_20261217/engineering_population/18_AL_Fairhope_3_NE_20201126/observed_future.npz'
    jobs=[dict(id=f'{material}_{processing}',material=material,processing=processing,nodes=2400) for material in ['sand','silt','loam'] for processing in ['binned_0p005','raw_unique']]
    inputs=[source,Path(S.C.R.__file__).with_name('installation_schema.json')]+[ROOT/'SoilSens_Ampacity_Dataset'/p for p in ['03_Installation_and_Materials/Material_Curves.csv','03_Installation_and_Materials/Material_Properties.csv','02_Electricity_and_Cables/Cable_Catalogue.csv']]
    input_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in inputs}
    request=dict(jobs=jobs,source_sha256=sources(),input_sha256=input_sha256,environment_path=source.relative_to(ROOT).as_posix(),environment_sha256=sha(source),
        pre_h=a.pre_h,horizon_h=a.horizon_h,dt_h=.25,prior_A=250.,future_A=750.,
        protocol='C055/C057: change only thermal source processing within each material. Historical 0.005-theta median bins versus exact-theta median duplicates; identical source endpoints and support guards. No parameters selected from cable error.',
        materials='Sand retains prior Cass descriptor0.01. Silt/loam use the declared constant-enhancement baseline, not a sand-specific clay/gain assignment. Native remains the same generic sand proxy. This is numerical sensitivity of hypothetical installations, not independent material/field validation.',
        cost=dict(screening_cpu_s_per_full_case=[70,600],full_cases=len(jobs),storage_upper_GB=2.,
            value='Quantify coupled temperature/moisture response to source processing, keeping numerical resolution and physical laws fixed. This is a sensitivity experiment, not observed ampacity validation.'))
    manifest=a.out/'REQUESTED_CAMPAIGN.json'
    if manifest.exists() and json.loads(manifest.read_text())!=request:raise ValueError('Changed sources/protocol; use new output directory')
    if not manifest.exists():
        atomic_json(manifest,request)
        for rel in request['source_sha256']:
            dest=a.out/'executed_sources'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((ROOT/rel).read_bytes())
    with np.load(source) as z:env=E.Environment(z['t_h'],z['T'],z['theta'],z['rain'],'observed_future')
    status(a.out,jobs)
    for job in jobs:
        folder=a.out/job['id'];folder.mkdir(exist_ok=True)
        if (folder/'COMPLETED.json').exists():print('SKIP_COMPLETED',job['id'],flush=True);continue
        if sources()!=request['source_sha256']:raise ValueError('Sources changed; preserve this campaign')
        assert all(sha(ROOT/p)==digest for p,digest in input_sha256.items()),'Inputs changed; use a new campaign'
        options=final_profile_options()['sand_closed_screening_v2']
        options.update(backfill_material=job['material']+'_bed',heat_storage='integrated_capacity',hydraulic_table_nodes=job['nodes'],thermal_curve_processing=job['processing'])
        if job['material']!='sand':options.update(vapour_model='constant',clay_fraction=None,thermal_liquid_gain=None)
        keys={'backfill_material','native_proxy','h_fine_m','thermal_curve_processing','conductor_capacity_basis','cable_layer_model'};case={k:options[k] for k in keys};physics={k:v for k,v in options.items() if k not in keys};physics['native_proxy']=options['native_proxy']
        cfg,hmap=S.build_case(env,arrangement='single_direct',prior_A=250.,future_A=750.,initial_time_h=-a.pre_h,horizon_h=a.horizon_h,**case)
        jobrequest=dict(job=job,options=options,config=cfg,manifest_sha256=sha(manifest),pre_h=a.pre_h,horizon_h=a.horizon_h,dt_h=.25)
        path=folder/'request.json'
        if path.exists() and json.loads(path.read_text())!=jobrequest:raise ValueError('Changed job identity')
        if not path.exists():atomic_json(path,jobrequest)
        started=time.time();cpu=time.process_time();model=None
        try:
            model,flags,surface=S.make_model(env,cfg,hmap,initial_time_h=-a.pre_h,**physics)
            assert all(m.table_nodes==job['nodes'] for m in model.hmat.values())
            assert model.cfg['materials'][job['material']+'_bed']['conductivity'].get('processing','binned_0p005')==job['processing']
            atomic_json(folder/'EFFECTIVE_MATERIALS.json',dict(tables={n:dict(requested_nodes=m.table_nodes,total_nodes=len(m.th_tab)) for n,m in model.hmat.items()},
                active=sorted(set(model.hy.mat_names[model.hy.active])),assumptions={n:m.assumptions for n,m in model.hmat.items()},physical_options=model.physical_options,conductivity={n:model.cfg['materials'][n]['conductivity'] for n in model.ground_materials}))
            store=SearchCheckpointStore(folder/'journal',dict(request_sha256=sha(path)));store.bind(model,jobrequest)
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
                accepted_records=len(both),
                cpu_s=time.process_time()-cpu,wall_s=time.time()-started,restored_segments=len(store.reused))
        except BaseException as error:
            result=dict(status=getattr(error,'status','failed_or_refused'),error=repr(error),completed_h=getattr(model,'t_h',None),
                cpu_s=time.process_time()-cpu,wall_s=time.time()-started,full_horizon_metrics=None)
            atomic_json(folder/'INTERRUPTION.json',result)
            if isinstance(error,(KeyboardInterrupt,SystemExit)):raise
        assert sources()==request['source_sha256'],'Sources changed during computation'
        assert all(sha(ROOT/p)==digest for p,digest in input_sha256.items()),'Inputs changed during computation'
        atomic_json(folder/'COMPLETED.json',result);status(a.out,jobs)
        print('COMPLETED',job['id'],json.dumps(result),flush=True)
    print('CAMPAIGN_TERMINAL',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--pre-h',type=float,default=96.);p.add_argument('--horizon-h',type=float,default=72.)
    args=p.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    # OS lock releases on process exit; duplicate workers cannot share journals.
    with (args.out/'worker.lock').open('a+b') as lock:
        lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        main(args)
