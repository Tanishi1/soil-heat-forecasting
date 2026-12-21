"""Source-bound840h MFIII controls with immutable accepted24h recovery receipts."""
from pathlib import Path
import argparse,hashlib,json,msvcrt,os,shutil,subprocess,sys,time
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(name,'1')
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.assessment.search_checkpoint import atomic_json
CASE='cass_cond_gain7_integral_rain'
VARIANTS=dict(fixed600=('fixed_reference',600),integrated600=('integrated_capacity',600),integrated2400=('integrated_capacity',2400))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def atomic_bytes(path,raw):
    tmp=path.with_suffix(path.suffix+'.tmp')
    with tmp.open('wb') as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
    os.replace(tmp,path)
def sources():
    paths=set((ROOT/'soilsens/src/physics').glob('*.py'))
    paths.update(ROOT/p for p in ['soilsens/experiments/darmstadt/electrical_correction_screen.py',
        'soilsens/experiments/darmstadt/checkpoint_io.py','soilsens/experiments/darmstadt/resume_support.py',
        'soilsens/experiments/darmstadt/radial_hydraulic_diagnostic.py','soilsens/src/assessment/search_checkpoint.py',
        'proposal/code/07_local_ground_model/reconstruct_darmstadt.py','proposal/code/07_local_ground_model/radial_thermal_solver.py',
        'proposal/code/07_local_ground_model/cross_section_thermal_solver.py','proposal/code/07_local_ground_model/local_moisture_transport.py',
        'proposal/code/07_local_ground_model/make_examples.py'])
    paths.add(Path(__file__))
    return {p.relative_to(ROOT).as_posix():sha(p) for p in sorted(paths)}
def verify_pilot(base):
    old=base/'pilot_original_v1';new=base/'pilot_exposed_v1'
    for folder in [old,new]:
        result=json.loads((folder/(CASE+'.json')).read_text());assert result['status']=='ok' and result['completed_end_h']==24.
    a=pd.read_csv(old/(CASE+'.csv'));b=pd.read_csv(new/(CASE+'.csv'));pd.testing.assert_frame_equal(a,b,check_exact=True)
    keys=['T','theta','u','t_h','water_in','balance','balanced']
    with np.load(old/(CASE+'_final_state.npz')) as a,np.load(new/(CASE+'_final_state.npz')) as b:
        for key in keys:np.testing.assert_array_equal(a[key],b[key])
    applied=json.loads((new/(CASE+'_applied_configuration.json')).read_text());assert applied['heat_storage']=='fixed_reference' and set(applied['hydraulic_table_nodes'].values())=={600}
    return dict(complete_window_h=24.,trace_exact=True,final_physical_arrays_exact=keys,
        scope='Default wiring identity only;24h pilot is not full840h validation or an initial-state calibration.')
def checked_copy(source,target):
    raw=source.read_bytes();digest=hashlib.sha256(raw).hexdigest()
    if target.exists():assert target.read_bytes()==raw
    else:
        atomic_bytes(target,raw)
    return digest
def receipt_from_attempt(attempt,journal):
    state=attempt/(CASE+'_accepted_state.npz');rows=attempt/(CASE+'_progress.csv');issue=attempt/(CASE+'_issue_state.npz')
    if not (state.exists() and rows.exists() and issue.exists()):return
    try:
        raw_state=state.read_bytes();raw_rows=rows.read_bytes();raw_issue=issue.read_bytes()
        import io
        with np.load(io.BytesIO(raw_state)) as z:t=float(z['t_h']);assert np.isfinite(z['T']).all() and np.isfinite(z['theta']).all()
        frame=pd.read_csv(io.BytesIO(raw_rows));assert abs(frame.t_h.iloc[-1]-t)<1e-9
        state_digest=hashlib.sha256(raw_state).hexdigest();row_digest=hashlib.sha256(raw_rows).hexdigest();issue_digest=hashlib.sha256(raw_issue).hexdigest()
        generation=f't_{t:g}h_{state_digest[:12]}';directory=journal/generation;directory.mkdir(exist_ok=True)
        for name,raw in [('state.npz',raw_state),('prefix.csv',raw_rows),('issue.npz',raw_issue)]:
            path=directory/name
            if path.exists():assert path.read_bytes()==raw
            else:
                atomic_bytes(path,raw)
        receipt=dict(t_h=t,state=f'{generation}/state.npz',state_sha256=state_digest,records=f'{generation}/prefix.csv',records_sha256=row_digest,
            issue=f'{generation}/issue.npz',issue_sha256=issue_digest,attempt=attempt.name)
        atomic_json(journal/'latest.json',receipt)
    except (AssertionError,ValueError,OSError,EOFError):
        # The writer publishes CSV then atomically publishes state;retry on the
        # next poll rather than accepting a mismatched in-flight pair.
        return
def main(a):
    base=ROOT/'soilsens/results/corrective_research/stage2/drying_exposure';out=(a.out or base/'full_v1'/a.variant).resolve();out.mkdir(parents=True,exist_ok=True)
    lock=(out/'worker.lock').open('a+b');lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
    try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    except OSError:raise RuntimeError('This case already has an active numerical worker')
    storage,nodes=VARIANTS[a.variant]
    try:
        pilot=verify_pilot(base)
        files=['03_Installation_and_Materials/Material_Curves.csv','03_Installation_and_Materials/Material_Properties.csv',
            '02_Electricity_and_Cables/Experimental_Temperatures.csv','02_Electricity_and_Cables/Experimental_Loading.csv',
            '01_Soil_and_Climate/Darmstadt_Experiment_Weather.csv','01_Soil_and_Climate/Darmstadt_Soil_Moisture.csv']
        inputs={f'SoilSens_Ampacity_Dataset/{name}':sha(ROOT/'SoilSens_Ampacity_Dataset'/name) for name in files}
        config='soilsens/results/darmstadt/resumed_20261217/full_mfiii/sand_reconciled_liquid_vapour_config.json';inputs[config]=sha(ROOT/config)
        binding=dict(variant=a.variant,storage=storage,hydraulic_table_nodes=nodes,source_sha256=sources(),input_sha256=inputs,
            pilot_default_identity=pilot,end_h=840.,warm_h=96.,warm_mode='thermal',dt_h=.25,h_fine_m=.004,h_max_y_m=.02,angular_sectors=8,
            case=CASE,evaporation_Ra_MJ_m2_day=25.,initial_water_assimilation=False,
            interpretation='Matched numerical/material-state exposure controls,not release promotion. Fixed measured current/rainfall and retrospective environmental background. Original thermal-only initialization and reference-demand scenario retained. No parameter selected by observed error.',
            cost=dict(estimated_CPU_h_per_case=[.25,2.5],maximum_parallel_workers=3,storage_GB_upper_per_case=.5,
                purpose='Establish whether C029 integrated enthalpy and C014 table resolution remain small across complete drying and rainfall;72h engineering controls do not establish that.'))
        request=out/'REQUEST.json'
        if request.exists():assert json.loads(request.read_text())==binding,'Source/input/protocol changed;use a new output directory'
        else:
            atomic_json(request,binding)
            for rel in binding['source_sha256']:
                target=out/'executed_sources'/rel;target.parent.mkdir(parents=True,exist_ok=True);checked_copy(ROOT/rel,target)
        completed=out/'COMPLETED.json'
        if completed.exists():
            receipt=json.loads(completed.read_text())
            assert sha(out/receipt['result'])==receipt['result_sha256']
            print('SKIP_TERMINAL',a.variant,receipt['status'],flush=True);return
        attempts=sorted(out.glob('attempt[0-9][0-9][0-9]'))
        if attempts and not a.resume:raise ValueError('Previous attempt exists;use --resume with unchanged source to restore receipts')
        journal=out/'journal';journal.mkdir(exist_ok=True)
        for attempt in attempts:
            result=attempt/(CASE+'.json')
            if result.exists():
                data=json.loads(result.read_text());status='ok' if data['status']=='ok' and data['completed_end_h']==840. else 'failed_or_refused'
                atomic_json(completed,dict(status=status,result=result.relative_to(out).as_posix(),result_sha256=sha(result),complete_h=data.get('completed_end_h')))
                print('RECOVERED_TERMINAL',a.variant,status,flush=True);return
        attempt=out/f'attempt{len(attempts)+1:03d}'
        command=[sys.executable,'-X','utf8','-B',str(ROOT/'soilsens/experiments/darmstadt/electrical_correction_screen.py'),
            '--root',str(ROOT),'--out',str(attempt),'--cases',CASE,'--angular','8','--h-fine','.004','--h-max-y','.02','--dt','.25',
            '--warm-mode','thermal','--warm','96','--end','840','--evap-ra','25','--heat-storage',storage,'--hydraulic-table-nodes',str(nodes)]
        if attempts:
            assert (journal/'latest.json').exists(),'No accepted complete receipt;preserve partial attempt and inspect before restarting warm-up'
            latest=json.loads((journal/'latest.json').read_text())
            for pathkey,digestkey in [('state','state_sha256'),('records','records_sha256'),('issue','issue_sha256')]:assert sha(journal/latest[pathkey])==latest[digestkey]
            command+=['--resume-state',str(journal/latest['state']),'--resume-sha',latest['state_sha256'],'--resume-records',str(journal/latest['records']),'--resume-issue',str(journal/latest['issue'])]
        atomic_json(out/f'{attempt.name}_COMMAND.json',dict(command=command,source_manifest_sha256=sha(request)))
        atomic_json(out/'LIVE_STATUS.json',dict(status='running',pid=os.getpid(),variant=a.variant,attempt=attempt.name))
        with (out/f'{attempt.name}_stdout.txt').open('ab') as log:
            process=subprocess.Popen(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
            while process.poll() is None:receipt_from_attempt(attempt,journal);time.sleep(2.)
            receipt_from_attempt(attempt,journal)
        assert sources()==binding['source_sha256'],'Source changed during run'
        assert all(sha(ROOT/name)==digest for name,digest in inputs.items()),'Input changed during run'
        result=attempt/(CASE+'.json')
        if not result.exists():
            atomic_json(out/'LIVE_STATUS.json',dict(status='interrupted',returncode=process.returncode,attempt=attempt.name));raise RuntimeError('Worker interrupted;accepted receipts preserved for --resume')
        data=json.loads(result.read_text());status='ok' if data['status']=='ok' and data['completed_end_h']==840. else 'failed_or_refused'
        applied=json.loads((attempt/(CASE+'_applied_configuration.json')).read_text())
        assert applied['heat_storage']==storage and set(applied['hydraulic_table_nodes'].values())=={nodes}
        atomic_json(completed,dict(status=status,result=result.relative_to(out).as_posix(),result_sha256=sha(result),complete_h=data.get('completed_end_h'),full_horizon_metrics_valid=status=='ok'))
        atomic_json(out/'LIVE_STATUS.json',dict(status=status,variant=a.variant,attempt=attempt.name,completed_h=data.get('completed_end_h')))
        print('TERMINAL',a.variant,status,data.get('completed_end_h'),flush=True)
    finally:
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1);lock.close()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--variant',required=True,choices=VARIANTS);p.add_argument('--resume',action='store_true');p.add_argument('--out',type=Path)
    main(p.parse_args())
