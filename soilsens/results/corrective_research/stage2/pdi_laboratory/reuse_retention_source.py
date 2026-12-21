"""Correct only liquid connectivity;retain expensive fitted retention solutions."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
ROOT=Path.cwd();sys.path.insert(0,str(ROOT))
from soilsens.experiments.soil.pdi_constitutive_probe import LabModel
base=ROOT/'soilsens/results/corrective_research/stage2/pdi_laboratory';new=base/'fits_v3';new.mkdir(exist_ok=False);records=[]
for src in sorted((base/'fits_v2').glob('*.json')):
    if not any(src.name.endswith('_'+suffix+'.json') for suffix in ['all','wet_only']):continue
    previous=json.loads(src.read_text());before=LabModel(**previous['parameters']);current=json.loads(src.read_text());current['parameters']['connectivity']=.5
    after=LabModel(**current['parameters']);h=np.r_[0.,np.geomspace(1e-8,before.h0,500)]
    np.testing.assert_array_equal(before.water(h),after.water(h))
    target=new/src.name;target.write_text(json.dumps(current,indent=2)+'\n')
    records.append(dict(source=src.relative_to(base).as_posix(),source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),target=target.name,
        target_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),retention_water_function_bitwise_identical=True,only_connectivity_changed=[.66,.5]))
assert len(records)==16
(new/'REUSED_RETENTION_FITS.json').write_text(json.dumps(dict(records=records,reason='Capillary connectivity affects K only,not retention objective/optimizer. Reuse16 completed fits;do not refit unchanged data.'),indent=2)+'\n')
(base/'CONNECTIVITY_CORRECTION.json').write_text(json.dumps(dict(production_capillary_exponent=.5,production_gas_tortuosity=.66,
    prior_diagnostic_connectivity=.66,prior_directories=['fits_v1','fits_v2','bound_sensitivity_v1'],current_directory='fits_v3',
    invalidation='Prior mathematical probes remain explicit0.66 alternatives but were incorrectly described as matching current liquid connectivity. Superseded for that comparison;do not overwrite or relabel. No production numerical source,parameter or runningDarmstadt case changed.',
    source='soilsens/src/physics/hydro.py:K_vg uses Se**0.5;HydraulicMaterial tortuosity=.66 is the distinct gas-transport assumption.'),indent=2)+'\n')
print('REUSED16 exact retention functions;capillary comparison corrected to0.5')
