"""Exercise real partial-warm and partial-future recovery without full restarts."""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];base=ROOT/'soilsens/results/corrective_research/stage2/drying_reference';pilot=base/'pilot_v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def copy(p,q):q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
def seed_phase(destination,phase,target):
    source=pilot/phase;copy(source/'identity.json',destination/phase/'identity.json')
    candidates=[]
    for path in source.rglob('*.npz'):
        with np.load(path) as z:t=float(z['t_h'])
        if target(t):candidates.append((t,path))
    t,path=max(candidates,key=lambda x:x[0]);folder=destination/phase/path.parent.name
    for p in [path,path.with_suffix('.json')]:copy(p,folder/p.name)
    pointer=dict(t_h=t,complete=bool(t==0. if phase=='warm_journal' else t==24.),state=path.name,state_sha256=sha(path),rows=path.with_suffix('.json').name,rows_sha256=sha(path.with_suffix('.json')))
    (folder/'latest.json').write_text(json.dumps(pointer));return t
results=[]
for name in ['resume_warm_v1','resume_future_v1']:
    destination=base/name;destination.mkdir(exist_ok=False);copy(pilot/'REQUEST.json',destination/'REQUEST.json')
    if name=='resume_warm_v1':start=seed_phase(destination,'warm_journal',lambda t:t<0.)
    else:seed_phase(destination,'warm_journal',lambda t:t<=0.);start=seed_phase(destination,'future_journal',lambda t:0.<t<24.)
    command=[sys.executable,'-X','utf8','-B',str(ROOT/'soilsens/scripts/darmstadt_reference_worker.py'),'--out',str(destination),
        '--fidelity','screening','--heat-storage','fixed_reference','--nodes','600','--horizon-h','24']
    with (destination/'controller_stdout.txt').open('w') as stream:subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,check=True)
    done=json.loads((destination/'COMPLETED.json').read_text());assert done['status']=='ok'
    deltas={};all_exact=True
    with np.load(pilot/'final_state.npz') as a,np.load(destination/'final_state.npz') as b:
        for key in ['T','theta','u','t_h','water_in','balance','balanced']:
            exact=a[key].dtype==b[key].dtype and a[key].shape==b[key].shape and a[key].tobytes()==b[key].tobytes();all_exact&=exact
            deltas[key]=dict(exact_bytes=exact,max_abs_difference=float(abs(a[key].astype(float)-b[key].astype(float)).max()))
    old=pd.read_csv(pilot/'trajectory.csv');new=pd.read_csv(destination/'trajectory.csv')
    for key in ['t_h','T_sheath_C','T_conductor_max_C','theta_probe']:np.testing.assert_array_equal(old[key],new[key])
    result=dict(case=name,resumed_h=start,final_arrays=deltas,all_final_arrays_bitwise_equal=bool(all_exact),canonical_trajectory_values_exact=True,
        warm_reused=done['warm_reused'],future_reused=done['future_reused'],scope='Restartverification only;not an independent material experiment.')
    (destination/'RESUME_VERIFIED.json').write_text(json.dumps(result,indent=2)+'\n');assert all_exact
    results.append(result);print('VERIFIED',name,'from',start,'final state/primary trajectory exact',flush=True)
(base/'PHASE_RESUME_VERIFIED.json').write_text(json.dumps(dict(results=results,worker_source_sha256=sha(ROOT/'soilsens/scripts/darmstadt_reference_worker.py')),indent=2)+'\n')
