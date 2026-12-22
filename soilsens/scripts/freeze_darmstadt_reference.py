"""Freeze source/data so long reference execution cannot follow checkout edits."""
from pathlib import Path
import hashlib,importlib.metadata,json,platform,shutil,subprocess,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];base=ROOT/'soilsens/results/corrective_research/stage2/drying_reference';pilot=base/'pilot_v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert json.loads((pilot/'COMPLETED.json').read_text())['status']=='ok'
old=ROOT/'soilsens/results/corrective_research/stage2/drying_exposure/pilot_original_v1'
case='cass_cond_gain7_integral_rain';a=pd.read_csv(old/(case+'.csv'));b=pd.read_csv(pilot/'trajectory.csv')
common=['t_h','T_sheath_C','T_conductor_max_C','theta_probe','theta_probe_min','T_probe_C','theta_min']
for key in common:np.testing.assert_array_equal(a[key],b[key])
keys=['T','theta','u','t_h','water_in','balance','balanced']
with np.load(old/(case+'_final_state.npz')) as x,np.load(pilot/'final_state.npz') as y:
    for key in keys:np.testing.assert_array_equal(x[key],y[key])
(base/'PILOT_EQUIVALENCE.json').write_text(json.dumps(dict(horizon_h=24.,warm_h=96.,all_primary_observables_bitwise_equal=common,
    final_physical_arrays_bitwise_equal=keys,new_journals_preserve_warm_and_future_separately=True,
    scope='Matched pilot verifies all seven common primary observables and complete final physical state. Earlier per-sector trace columns are not claimed to be emitted by this recorder;angular node states remain saved. Not an independent experiment.'),indent=2)+'\n')
project=base/'execution_tree_v1';project.mkdir(exist_ok=False)
files=set()
for top in ['soilsens/src','soilsens/experiments/darmstadt']:
    files.update(p for p in (ROOT/top).rglob('*') if p.is_file() and p.suffix in ['.py','.json'])
files.update(p for p in (ROOT/'proposal/code/07_local_ground_model').iterdir() if p.is_file() and p.suffix in ['.py','.json'] and not p.name.startswith('test_'))
for rel in ['soilsens/__init__.py','soilsens/scripts/darmstadt_reference_worker.py','soilsens/models/verified/registry.json',
    'SoilSens_Ampacity_Dataset/03_Installation_and_Materials/Material_Curves.csv','SoilSens_Ampacity_Dataset/03_Installation_and_Materials/Material_Properties.csv',
    'SoilSens_Ampacity_Dataset/02_Electricity_and_Cables/Experimental_Temperatures.csv','SoilSens_Ampacity_Dataset/02_Electricity_and_Cables/Experimental_Loading.csv',
    'SoilSens_Ampacity_Dataset/02_Electricity_and_Cables/Cable_Catalogue.csv','SoilSens_Ampacity_Dataset/01_Soil_and_Climate/Darmstadt_Experiment_Weather.csv',
    'SoilSens_Ampacity_Dataset/01_Soil_and_Climate/Darmstadt_Soil_Moisture.csv','soilsens/results/darmstadt/resumed_20261217/full_mfiii/sand_reconciled_liquid_vapour_config.json']:
    p=ROOT/rel
    if p.exists():files.add(p)
records=[]
for source in sorted(files):
    rel=source.relative_to(ROOT);target=project/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
    assert sha(source)==sha(target);records.append(dict(path=rel.as_posix(),sha256=sha(target),bytes=target.stat().st_size))
manifest=dict(files=records,file_count=len(records),scope='Isolated execution source and requireddata;not a new physical formulation. No forecast tensors/scalers/training artifacts needed or copied.',
    parent_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
    python=platform.python_version(),versions={n:importlib.metadata.version(n) for n in ['numpy','scipy','pandas']},
    cost=dict(estimated_CPU_h=[2.,6.],numerical_workers=1,storage_GB_upper=2.),
    intended_configuration=dict(h_fine_m=.002,h_max_y_m=.01,angular_sectors=32,heat_storage='integrated_capacity',hydraulic_table_nodes=2400,pre_h=96.,horizon_h=840.,dt_h=.25),
    safety='Source and all requireddata are copied,not linked. The worker verifies loaded module origins below this tree and exact request/source/input identities. Master-tree edits cannot migrate into a resumed journal.')
(base/'FROZEN_PROJECT_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
command=[sys.executable,'-X','utf8','-B',str(project/'soilsens/scripts/darmstadt_reference_worker.py'),'--out',str(base/'full_v1'),'--inspect','--accept-cost']
check=subprocess.run(command,cwd=project,text=True,capture_output=True)
(base/'FROZEN_IMPORT_INSPECTION.txt').write_text(check.stdout+check.stderr)
assert check.returncode==0,check.stdout+check.stderr
print('FROZEN',len(files),'source/data files;pilot observable/state equality exact;frozen imports verified')
