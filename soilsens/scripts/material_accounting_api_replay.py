"""Verify active-silt source accounting through the assessment entry point."""
from pathlib import Path
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(k,'1')
import hashlib,json,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.assessment import coupled_service as S
from soilsens.src.assessment.physics_profiles import final_profile_options
from soilsens.src.assessment.search_checkpoint import atomic_json
from soilsens.src.physics import environment as E
out=ROOT/'soilsens/results/corrective_research/stage2/material_support_consistency/api_v1';out.mkdir(parents=True,exist_ok=True)
source=ROOT/'soilsens/results/framework_20261217/engineering_population/18_AL_Fairhope_3_NE_20201126/observed_future.npz'
with np.load(source) as z:env=E.Environment(z['t_h'],z['T'],z['theta'],z['rain'],'observed_future')
options=final_profile_options()['sand_closed_screening_v2'];options.update(heat_storage='integrated_capacity',hydraulic_table_nodes=2400,backfill_material='silt_bed',vapour_model='constant',clay_fraction=None,thermal_liquid_gain=None)
result=S.assess_coupled('AL_Fairhope_3_NE','2020-11-26','observed_future',env_override=env,arrangement='single_direct',
    prior_A=250.,proposed_A=750.,pre_h=6.,horizon_h=6.,dt_h=.25,search=False,save=False,search_checkpoint_dir=out/'journal',**options)
atomic_json(out/'ASSESSMENT.json',result);assert result['status']=='ok',result
assert all(info['requested_nodes']==2400 for info in result['hydraulic_tables'].values())
pilot=pd.read_csv(ROOT/'soilsens/results/corrective_research/stage2/constitutive_resolution/pilot_v1/silt_N2400/trajectory.csv')
assert abs(result['peak_C_at_proposed']-pilot.T_conductor_max_C.max())<1e-11
assert result['hydraulic_characterization']['silt']['raw_retention_above_porosity']==94
assert result['hydraulic_characterization']['silt']['excluded_by_porosity_filter']==95
atomic_json(out/'VERIFIED.json',dict(peak_C=result['peak_C_at_proposed'],requested_nodes=2400,all_effective_tables_match=True,
    runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),scope='6h+6h numerical/service control, not independent validation.'))
print('SOURCE_ACCOUNTING_API_VERIFIED',result['peak_C_at_proposed'])
