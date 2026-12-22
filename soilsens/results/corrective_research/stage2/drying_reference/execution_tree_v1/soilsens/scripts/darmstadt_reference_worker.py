"""Single source-bound MFIII replay;separate resumable warm/future journals."""
from pathlib import Path
import os
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(name,'1')
import argparse,hashlib,json,msvcrt,sys,time
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'proposal/code/07_local_ground_model')]
from soilsens.src.physics import coupled as C,hydro as H,surface as SF
from soilsens.src.assessment import search_checkpoint as CP
from soilsens.experiments.darmstadt.checkpoint_io import save_checkpoint
import reconstruct_darmstadt as D
FORMULATION_VERSION=C.FORMULATION_VERSION
TRANSACTION_CONTRACT_VERSION=C.TRANSACTION_CONTRACT_VERSION
DT=.25
FIDELITY=dict(screening=dict(h_fine_m=.004,h_max_y_m=.02,angular_sectors=8),reference=dict(h_fine_m=.002,h_max_y_m=.01,angular_sectors=32))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class RecordedModel(C.CoupledModel):
    def record(self):
        row=super().record();mask=self.probe
        row.update(T_sheath_C=float(np.mean(list(self.th.surface_temperatures().values()))),theta_probe=float(self.hy.mean_theta_mask(mask)),
            theta_probe_min=float(self.hy.theta[mask].min()),T_probe_C=float(self.th.T_field()[mask].mean()),theta_min=float(self.hy.theta[self.hy.active].min()))
        return row
def interval_rms(lo,hi,tI,current):
    x=np.r_[lo,tI[(tI>lo)&(tI<hi)],hi];y=np.interp(x,tI,current)
    return float(np.sqrt(np.sum(np.diff(x)*(y[:-1]**2+y[:-1]*y[1:]+y[1:]**2)/3.)/(hi-lo)))
def budgets(rows):
    frame=pd.DataFrame(rows)
    return dict(records=len(frame),max_mass_relative=float(frame.mass_residual.max()),
        max_energy_relative=float(frame.energy_residual_rel.max()),max_abs_energy_J_m=float(frame.energy_residual_J_per_m.abs().max()),
        max_local_energy_J_m=float(frame.local_energy_residual_max_J_per_m.abs().max()))
def main(a):
    if a.horizon_h<=0. or a.pre_h<=0. or not float(a.horizon_h/DT).is_integer() or not float(a.pre_h/DT).is_integer():raise ValueError('Positive windows aligned to declared.25h control required')
    if a.fidelity=='reference' and a.horizon_h==840. and not a.accept_cost:raise ValueError('Declare acceptance of documented2-6CPUh reference cost with --accept-cost')
    # The caller has autonomy to accept compute cost;this is a reproducible
    # scheduler flag,not an interactive approval or a changed numerical guard.
    origin={name:Path(module.__file__).resolve().relative_to(ROOT).as_posix() for name,module in [('coupled',C),('hydro',H),('surface',SF),('checkpoint_store',CP),('Darmstadt',D),('thermal2d',C.X2D),('radial',C.R)]}
    source_paths=set((ROOT/'soilsens/src').rglob('*.py'))|{Path(__file__),Path(D.__file__),Path(C.R.__file__),Path(C.X2D.__file__),Path(H.LMT.__file__),ROOT/'proposal/code/07_local_ground_model/make_examples.py',ROOT/'soilsens/experiments/darmstadt/checkpoint_io.py'}
    source_hashes={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(source_paths)}
    inputs=['SoilSens_Ampacity_Dataset/03_Installation_and_Materials/Material_Curves.csv','SoilSens_Ampacity_Dataset/03_Installation_and_Materials/Material_Properties.csv',
        'SoilSens_Ampacity_Dataset/02_Electricity_and_Cables/Experimental_Temperatures.csv','SoilSens_Ampacity_Dataset/02_Electricity_and_Cables/Experimental_Loading.csv',
        'SoilSens_Ampacity_Dataset/01_Soil_and_Climate/Darmstadt_Experiment_Weather.csv','SoilSens_Ampacity_Dataset/01_Soil_and_Climate/Darmstadt_Soil_Moisture.csv',
        'soilsens/results/darmstadt/resumed_20261217/full_mfiii/sand_reconciled_liquid_vapour_config.json','proposal/code/07_local_ground_model/installation_schema.json']
    request=dict(fidelity=a.fidelity,**FIDELITY[a.fidelity],heat_storage=a.heat_storage,hydraulic_table_nodes=a.nodes,pre_h=a.pre_h,horizon_h=a.horizon_h,dt_h=DT,
        source_sha256=source_hashes,input_sha256={p:sha(ROOT/p) for p in inputs},module_origins=origin,
        prior_loading='First measured current held over declared thermal-only prehistory',future_loading='Exact intervalRMS of piecewise-linear measured loading',
        conditions='Original sand/20C reference/Ra25 weather scenarios;no future cable temperature or moisture supplied;surface attached only after thermal prehistory',
        checkpoint='Source-bound warm and future stores;24h accepted callbacks plus first accepted step and phase endpoints;no artificial time boundaries',
        cost=dict(reference_full_CPU_h=[2.,6.],screening24h_CPU_min=[1.,5.],max_workers=1,storage_GB_upper=2.))
    if a.inspect:
        print(json.dumps(dict(module_origins=origin,input_files_verified=len(inputs),source_files=len(source_hashes)),indent=2));return
    a.out.mkdir(parents=True,exist_ok=True);lock=(a.out/'worker.lock').open('a+b');lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    try:
        req=a.out/'REQUEST.json'
        if req.exists():assert json.loads(req.read_text())==request,'Source/input/settings changed;use another output namespace'
        else:CP.atomic_json(req,request)
        if (a.out/'COMPLETED.json').exists():print('SKIP_COMPLETE',flush=True);return
        if (a.out/'FAILED.json').exists():raise RuntimeError('Preserved failed/refused execution;inspect it before starting a new experiment')
        started=time.time();cpu=time.process_time();phase='building';model=None
        try:
            _,L,W,_=D.load();tI,current=D.ser_of(L,'MF_III_CL_LOAD_II','electrical_load_A');cfg=json.loads((ROOT/inputs[6]).read_text())
            cfg['domain']['cross_section'].update(h_fine_m=request['h_fine_m'],h_max_y_m=request['h_max_y_m']);cfg['loading']['previous']['current_A']['t_h'][0]=-a.pre_h-2.
            cfg['materials']['sand']['conductivity']['dry_extension']='constant_to_zero'
            material=H.CassSaitoMaterial('sand','DARM_SAND',.391,n_tab=a.nodes,clay_fraction=.01,dry_endpoint_head_m=-1e5)
            model=RecordedModel(cfg,{'sand':'sand'},{'sand':material},transport=False,vapour=True,vapour_storage=True,thermal_liquid=False,thermal_liquid_gain=7.,
                liquid_face='integral',angular_sectors=request['angular_sectors'],balanced=False,gravity=True,backfill_init='scenario',footprint_correction=True,
                conductivity_convention='conductive_reference',property_reference_C=20.,heat_storage=a.heat_storage)
            model.probe=(np.hypot(model.g.X,model.g.Y-.723)<=.03)&model.ground
            CP.atomic_json(a.out/'APPLIED_CONFIG.json',dict(config=model.cfg,physical_options=model.physical_options,hydraulic_table_nodes={n:m.table_nodes for n,m in model.hmat.items()}))
            phase='thermal_warmup';CP.atomic_json(a.out/'LIVE_STATUS.json',dict(phase=phase,pid=os.getpid(),status='running'))
            warm_store=CP.SearchCheckpointStore(a.out/'warm_journal',dict(request_sha256=sha(req),phase=phase),interval_h=24.);warm_store.bind(model,request)
            _,warm=warm_store.warm_up(model,float(current[0]),-a.pre_h,DT);pd.DataFrame(warm).to_csv(a.out/'warmup.csv',index=False)
            # This reproduces the original attach-after-warm construction.
            model.transport=True;model.hy.temperature=model.th.T_field().copy();model._set_boundaries()
            tr,rain=D.weather(W,'MF_III_CL','precipitation_mm_per_h');ta,air=D.weather(W,'MF_III_CL','air_temperature_C');days=np.floor(ta/24.).astype(int);lookup={}
            for day in range(int(np.ceil(a.horizon_h/24.))):
                values=air[days==day]
                if len(values)<24:raise ValueError('Incomplete daily weather for the declared demand scenario')
                lookup[day]=float(SF.hargreaves_reference_mm_day(values.mean(),values.min(),values.max(),25.))/24.
            demand=np.array([lookup[min(max(int(np.floor((t-1e-9)/24.)),0),max(lookup))] for t in tr])
            sf=SF.attach_surface(model,tr,rain,e_pot_mm_h=demand,water_temperature_fn=lambda t:float(np.interp(t,ta,air)));model.surface=sf;model.top_flux=sf.flux;model._set_boundaries()
            snap=model.snapshot();save_checkpoint(model,a.out/'issue_state.npz',context=dict(request_sha256=sha(req),phase='issue'))
            phase='electrical_assessment';CP.atomic_json(a.out/'LIVE_STATUS.json',dict(phase=phase,pid=os.getpid(),status='running'))
            future_store=CP.SearchCheckpointStore(a.out/'future_journal',dict(request_sha256=sha(req),phase=phase),interval_h=24.);future_store.bind(model,request)
            actual=lambda midpoint:interval_rms(midpoint-DT/2.,midpoint+DT/2.,tI,current)
            _,rows=future_store.peak_for(model,snap,actual,a.horizon_h,DT,record=True)
            frame=pd.DataFrame(rows);assert abs(frame.t_h.iloc[-1]-a.horizon_h)<1e-9
            frame.to_csv(a.out/'trajectory.csv',index=False);save_checkpoint(model,a.out/'final_state.npz',context=dict(request_sha256=sha(req),phase='complete'))
            assert all(sha(ROOT/p)==v for p,v in source_hashes.items()) and all(sha(ROOT/p)==v for p,v in request['input_sha256'].items())
            result=dict(status='ok',completed_h=float(model.t_h),warmup_budget=budgets(warm),assessment_budget=budgets(rows),
                surface_counters=sf.snapshot(),warm_reused=warm_store.reused,future_reused=future_store.reused,
                CPU_s_this_invocation=time.process_time()-cpu,wall_s_this_invocation=time.time()-started,
                observable='Mean modeled physical cable sheath;separate physical conductor hotspot also retained',scope='Retrospective electrical reconstruction with declared original initialization;no independent validation claim')
            CP.atomic_json(a.out/'COMPLETED.json',result);CP.atomic_json(a.out/'LIVE_STATUS.json',dict(status='ok',phase='complete',completed_h=model.t_h));print('COMPLETE',json.dumps(result),flush=True)
        except Exception as exc:
            CP.atomic_json(a.out/'FAILED.json',dict(status='failed_or_refused',phase=phase,error=repr(exc),t_h=getattr(model,'t_h',None),full_horizon_metrics=None));raise
    finally:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1);lock.close()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--fidelity',choices=FIDELITY,default='reference')
    p.add_argument('--heat-storage',choices=['fixed_reference','integrated_capacity'],default='integrated_capacity');p.add_argument('--nodes',type=int,default=2400)
    p.add_argument('--pre-h',type=float,default=96.);p.add_argument('--horizon-h',type=float,default=840.);p.add_argument('--accept-cost',action='store_true');p.add_argument('--inspect',action='store_true');main(p.parse_args())
