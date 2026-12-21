"""Verify construction choices and inventories through the assessment service."""
from pathlib import Path
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(key,'1')
import hashlib,json,sys
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.assessment import coupled_service as S
from soilsens.src.assessment.search_checkpoint import atomic_json
from soilsens.src.physics import environment as E
base=ROOT/'soilsens/results/corrective_research/stage2/cable_inventory';out=base/'api_material_scope';out.mkdir(parents=True,exist_ok=True)
pilot=base/'pilot_v1/constant_both';options=json.loads((pilot/'request.json').read_text())['options']
source=ROOT/'soilsens/results/framework_20261217/engineering_population/18_AL_Fairhope_3_NE_20201126/observed_future.npz'
with np.load(source) as z:env=E.Environment(z['t_h'],z['T'],z['theta'],z['rain'],'observed_future')
result=S.assess_coupled('AL_Fairhope_3_NE','2020-11-26','observed_future',env_override=env,arrangement='single_direct',
    prior_A=250.,proposed_A=750.,pre_h=6.,horizon_h=6.,dt_h=.25,search=False,save=False,search_checkpoint_dir=out/'journal',**options)
atomic_json(out/'ASSESSMENT.json',result);assert result['status']=='ok',result
assert abs(result['peak_C_at_proposed']-json.loads((pilot/'COMPLETED.json').read_text())['peak_C'])<1e-11
inv=result['cable_construction_inventory']['SW350']
assert abs(inv['conductor_capacity_J_per_mK']-611.685)<1e-10
assert 'screen_copper_tape' in [x['name'] for x in inv['layers']]
assert result['case']['conductor_capacity_basis']=='nominal_metal' and result['case']['cable_layer_model']=='catalogue_copper_tape'
atomic_json(out/'VERIFIED.json',dict(peak_C=result['peak_C_at_proposed'],inventory=inv,
    runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),scope='6h+6h source-bound API propagation control,not independent validation.'))
print('API_CONSTRUCTION_VERIFIED',result['peak_C_at_proposed'])


