"""Matched electrical construction controls; no parameter fitting."""
from pathlib import Path
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(key,'1')
import argparse,hashlib,json,sys,time
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.scripts.capacity_campaign import sources as base_sources
from soilsens.src.assessment import coupled_service as S
from soilsens.src.assessment.physics_profiles import final_profile_options
from soilsens.src.assessment.search_checkpoint import SearchCheckpointStore,atomic_json
from soilsens.src.physics import environment as E
from soilsens.src.physics.loading import load_shape
VARIANTS=dict(base=('envelope','legacy_polymer'),nominal=('nominal_metal','legacy_polymer'),
    tape=('envelope','catalogue_copper_tape'),both=('nominal_metal','catalogue_copper_tape'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sources():return dict(base_sources(),**{Path(__file__).relative_to(ROOT).as_posix():sha(__file__)})
def summarize(out,jobs):
    rows=[]
    for job in jobs:
        file=out/job['id']/'COMPLETED.json'
        if file.exists():rows.append(dict(**job,**json.loads(file.read_text())))
    atomic_json(out/'LIVE_STATUS.json',dict(requested=len(jobs),terminal=len(rows),successful=sum(r['status']=='ok' for r in rows)))
    if rows:pd.DataFrame(rows).to_csv(out/'COMPLETE_CASE_REGISTER.csv',index=False)

def main(a):
    a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=True)
    envfile=ROOT/f'soilsens/results/framework_20261217/engineering_population/{a.environment}/observed_future.npz'
    with np.load(envfile) as z:env=E.Environment(z['t_h'],z['T'],z['theta'],z['rain'],'observed_future')
    input_paths=[ROOT/'SoilSens_Ampacity_Dataset/03_Installation_and_Materials/Material_Curves.csv',ROOT/'SoilSens_Ampacity_Dataset/03_Installation_and_Materials/Material_Properties.csv',ROOT/'SoilSens_Ampacity_Dataset/02_Electricity_and_Cables/Cable_Catalogue.csv',Path(S.C.R.__file__).with_name('installation_schema.json'),ROOT/'soilsens/results/corrective_research/stage2/cable_inventory/source_review/FROZEN_SOURCE.json']
    inputs={p.relative_to(ROOT).as_posix():sha(p) for p in input_paths}
    jobs=[dict(id=f'{load}_{variant}',load=load,variant=variant) for load in a.loads.split(',') for variant in a.variants.split(',')]
    assert all(j['variant'] in VARIANTS and j['load'] in ['constant','cyclic'] for j in jobs)
    cyclic=dict(t_h=[0.,12.,24.,36.,48.,60.,72.],values_A=[750.,250.,750.,250.,750.,250.,250.],interpolation='hold')
    manifest=dict(jobs=jobs,input_sha256=inputs,environment=envfile.relative_to(ROOT).as_posix(),environment_sha256=sha(envfile),source_sha256=sources(),
        pre_h=a.pre_h,horizon_h=a.horizon_h,warm_dt_h=.25,future_dt_h=a.dt_h,prior_A=250.,constant_A=750.,cyclic=cyclic,fidelity=a.fidelity,h_fine_override_m=a.h_fine_m,angular_override=a.angular_sectors,
        protocol='C033/C034 fixed inputs/windows within each loading: baseline, nominal-metal capacity, explicit tape, both. Unchanged electrical sources and physical/numerical guards.',
        scope='Hypothetical Southwire sand installation under retrospective environmental boundaries. No observed cable score, parameter calibration or measured ampacity claim.',
        assumptions='Nominal capacity neglects void heat and lay length. Tape is a continuous annulus t/(1-overlap); semiconducting regions retain representative polymer properties. Frozen catalogue retained despite differing online copies.',
        cost=dict(screening_full_cpu_s=[70,300],reference_full_cpu_s=[140,600],storage_GB_upper=1.,value='Separate core inertia from outer copper heat spreading and resistance; verify joint transfer and loading dependence.'))
    path=a.out/'REQUESTED_CAMPAIGN.json'
    if path.exists():assert json.loads(path.read_text())==manifest,'Changed sources/protocol; use new output directory'
    else:
        atomic_json(path,manifest)
        for rel in manifest['source_sha256']:
            dest=a.out/'executed_sources'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((ROOT/rel).read_bytes())
    summarize(a.out,jobs)
    for job in jobs:
        folder=a.out/job['id'];folder.mkdir(exist_ok=True)
        if (folder/'COMPLETED.json').exists():print('SKIP_COMPLETED',job['id'],flush=True);continue
        assert sources()==manifest['source_sha256'],'Code changed during campaign'
        assert all(sha(ROOT/p)==digest for p,digest in inputs.items()),'Inputs changed during campaign'
        options=final_profile_options()[f'sand_closed_{a.fidelity}_v2']
        options.update(heat_storage='integrated_capacity',hydraulic_table_nodes=2400,
            conductor_capacity_basis=VARIANTS[job['variant']][0],cable_layer_model=VARIANTS[job['variant']][1])
        if a.h_fine_m is not None:
            if not 0.<a.h_fine_m<=options['h_fine_m']:raise ValueError('Explicit mesh override must refine the selected fidelity')
            options['h_fine_m']=a.h_fine_m
        if a.angular_sectors is not None:
            if a.angular_sectors<options['angular_sectors']:raise ValueError('Explicit sector override must refine the selected fidelity')
            options['angular_sectors']=a.angular_sectors
        keys={'backfill_material','native_proxy','h_fine_m','conductor_capacity_basis','cable_layer_model','thermal_curve_processing','h_max_y_m'}
        case={k:options[k] for k in keys if k in options};physics={k:v for k,v in options.items() if k not in keys};physics['native_proxy']=options['native_proxy']
        cfg,hmap=S.build_case(env,arrangement='single_direct',prior_A=250.,future_A=750.,initial_time_h=-a.pre_h,horizon_h=a.horizon_h,**case)
        current=load_shape(cyclic) if job['load']=='cyclic' else (lambda t:750.)
        if job['load']=='cyclic':
            knots=sorted(set([0.,a.horizon_h]+[t for t in cyclic['t_h'] if 0.<t<a.horizon_h]))
            cfg['loading']['future']['current_A']=S.INS.MX.ser(knots,[current(t) for t in knots],'A','scenario','Declared12h high/12h low waveform; identical to the applied current function')
            S.C.R.validate_config(cfg)
        jobrequest=dict(job=job,options=options,config=cfg,manifest_sha256=sha(path),pre_h=a.pre_h,horizon_h=a.horizon_h,warm_dt_h=.25,dt_h=a.dt_h)
        req=folder/'request.json'
        if req.exists():assert json.loads(req.read_text())==jobrequest,'Changed job identity'
        else:atomic_json(req,jobrequest)
        started=time.time();cpu=time.process_time();model=None
        try:
            model,flags,surface=S.make_model(env,cfg,hmap,initial_time_h=-a.pre_h,**physics)
            atomic_json(folder/'EFFECTIVE_INVENTORY.json',S.INS.CC.inventory(model.cfg))
            store=SearchCheckpointStore(folder/'journal',dict(request_sha256=sha(req)));store.bind(model,jobrequest)
            snap,warm=store.warm_up(model,250.,-a.pre_h,.25)
            peak,rows=store.peak_for(model,snap,current,a.horizon_h,a.dt_h,record=True)
            trace=pd.DataFrame(rows);assert abs(trace.t_h.iloc[-1]-a.horizon_h)<1e-9
            pd.DataFrame(warm).to_csv(folder/'warmup.csv',index=False);trace['I_interval_A']=[np.nan]+[current((a+b)/2.) for a,b in zip(trace.t_h.iloc[:-1],trace.t_h.iloc[1:])]
            trace.to_csv(folder/'trajectory.csv',index=False)
            both=pd.concat([pd.DataFrame(warm),trace.iloc[1:]],ignore_index=True)
            result=dict(status='ok',completed_h=model.t_h,peak_C=peak,final_C=float(trace.T_conductor_max_C.iloc[-1]),
                final_near_theta=float(trace.theta_near_cable_mean.iloc[-1]),
                near_drying_drop=float(trace.theta_near_cable_mean.iloc[0]-trace.theta_near_cable_mean.iloc[-1]),
                max_water_relative=float(both.mass_residual.max()),max_energy_relative=float(both.energy_residual_rel.max()),
                max_local_energy_J_m=float(both.local_energy_residual_max_J_per_m.abs().max()),
                max_abs_energy_J_m=float(both.energy_residual_J_per_m.abs().max()),accepted_records=len(both),
                minimum_future_accepted_dt_h=float(trace.t_h.diff().dropna().min()),
                cpu_s=time.process_time()-cpu,wall_s=time.time()-started,restored_segments=len(store.reused))
        except BaseException as error:
            result=dict(status=getattr(error,'status','failed_or_refused'),error=repr(error),completed_h=getattr(model,'t_h',None),
                cpu_s=time.process_time()-cpu,wall_s=time.time()-started,full_horizon_metrics=None)
            atomic_json(folder/'INTERRUPTION.json',result)
            if isinstance(error,(KeyboardInterrupt,SystemExit)):raise
        atomic_json(folder/'COMPLETED.json',result);summarize(a.out,jobs)
        print('COMPLETED',job['id'],json.dumps(result),flush=True)
    print('CAMPAIGN_TERMINAL',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--variants',default='base,nominal,tape,both');p.add_argument('--loads',default='constant,cyclic')
    p.add_argument('--environment',default='18_AL_Fairhope_3_NE_20201126')
    p.add_argument('--fidelity',default='screening',choices=['screening','reference'])
    p.add_argument('--h-fine-m',type=float);p.add_argument('--angular-sectors',type=int)
    p.add_argument('--pre-h',type=float,default=96.);p.add_argument('--horizon-h',type=float,default=72.)
    p.add_argument('--dt-h',type=float,default=.25);main(p.parse_args())
