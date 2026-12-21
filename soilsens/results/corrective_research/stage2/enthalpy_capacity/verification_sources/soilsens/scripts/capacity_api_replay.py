"""Short assessment-service propagation check; not a new validation case."""
from pathlib import Path
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(key,'1')
import hashlib,json,sys
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.assessment import coupled_service as S
from soilsens.src.assessment.physics_profiles import final_profile_options
from soilsens.src.physics import environment as E,enthalpy_storage as ES
from soilsens.src.assessment.search_checkpoint import atomic_json

out=ROOT/'soilsens/results/corrective_research/stage2/enthalpy_capacity/api_v1';out.mkdir(parents=True,exist_ok=True)
source=ROOT/'soilsens/results/framework_20261217/engineering_population/18_AL_Fairhope_3_NE_20201126/observed_future.npz'
with np.load(source) as z:env=E.Environment(z['t_h'],z['T'],z['theta'],z['rain'],'observed_future')
options=final_profile_options()['sand_closed_screening_v2'];options['heat_storage']='integrated_capacity'
result=S.assess_coupled('AL_Fairhope_3_NE','2020-11-26','observed_future',env_override=env,arrangement='single_direct',
    prior_A=250.,proposed_A=750.,pre_h=6.,horizon_h=6.,dt_h=.25,search=False,save=False,
    search_checkpoint_dir=out/'journal',tag='C029 API propagation check; retrospective hypothetical material study',**options)
atomic_json(out/'ASSESSMENT.json',result)
assert result['status']=='ok',result
assert result['active_physical_options']['heat_storage']==ES.VERSION
pilot=json.loads((out.parent/'pilot_v1/C18_screening_integrated_capacity/COMPLETED.json').read_text())
assert abs(result['peak_C_at_proposed']-pilot['peak_C'])<1e-11
atomic_json(out/'VERIFIED.json',dict(peak_C=result['peak_C_at_proposed'],pilot_peak_C=pilot['peak_C'],
    service_propagates_mode_and_provenance=True,full_requested_short_window=True,runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    scope='6h prehistory +6h service-level control; full-duration results are the separate campaign, not this propagation check.'))
print('API_VERIFIED',result['peak_C_at_proposed'])
