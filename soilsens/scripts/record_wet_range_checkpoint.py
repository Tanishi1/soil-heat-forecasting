"""Record bounded wet-range exposure findings and advancing source-isolated replays."""
from pathlib import Path
import csv,hashlib,json,shutil
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];stage=ROOT/'soilsens/results/corrective_research/stage2';base=stage/'wet_range_exposure'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
engineering=pd.read_csv(base/'engineering_v1/SAVED_WET_RANGE_EXPOSURE.csv');drying=pd.read_csv(base/'drying_v2/SAVED_WET_RANGE_EXPOSURE.csv')
proof=json.loads((base/'engineering_v1/VERIFIED.json').read_text());proof2=json.loads((base/'drying_v2/VERIFIED.json').read_text())
assert len(proof['source_bindings'])==96 and len(proof2['source_states'])==108
assert (engineering.at_pressure_cap_volume_fraction==0.).all() and (drying.at_pressure_cap_volume_fraction==0.).all()
assert (engineering.positive_pressure_volume_fraction==0.).all() and (drying.positive_pressure_volume_fraction==0.).all()
assert (engineering.beyond_final_negative_knot_volume_fraction==0.).all() and (drying.beyond_negative_knot_volume_fraction==0.).all()
silt=engineering[(engineering.hydraulic_material=='silt')&(engineering.phase=='warmup')]
wet=float(silt.above_retained_source_volume_fraction.max());assert wet>0.
summary=pd.read_csv(base/'drying_v2/MAXIMUM_SAVED_EXPOSURE.csv')
np.testing.assert_allclose(summary.minimum_cap_distance_m,20.-summary.maximum_head_m,rtol=0.,atol=1e-12)
source=stage/'endpoint_correction/SOURCE_BINDINGS.json';frozen=json.loads(source.read_text())['immutable_inputs_verified']
for row in frozen:assert sha(ROOT/row['path'])==row['sha256']
oldcp=stage/'drying_reference/checkpoint_005';newcp=stage/'drying_reference/exact_lookup_v2/checkpoint_004'
for folder in [oldcp,newcp]:
    for row in json.loads((folder/'ARTIFACT_MANIFEST.json').read_text())['files']:assert sha(folder/row['path'])==row['sha256']
oldaccepted=json.loads((oldcp/'CHECKPOINT.json').read_text())['accepted'];newaccepted=json.loads((newcp/'CHECKPOINT.json').read_text())['accepted']
old_h=max(row['t_h'] for row in oldaccepted);new_h=max(row['t_h'] for row in newaccepted)
status=f'''Wet-range exposure is now quantified from204 accepted saved states:96 across six complete source-exact engineering controls and108 across three complete840h coarse sand controls. All saved active-cell heads remain negative;no saved state enters the positive-pressure/compressible-storage branch or touches the20m support cap. Closest saved coarse-sand cap distance is{drying.cap_distance_m.min():.6f}m. This bounds sampled exposure only,not unsaved transients or all parameter consequences.

Silt engineering warm-up does use the assumed unsampled wet retention continuation:maximum{100.*wet:.4f}% of active silt volume at a saved state exceeds the retained-source maximum0.3555m3/m3. Its final negative-head knot is0.3558 at about-0.01m,with bulk porosity0.356. The saved assessment states no longer occupy that continuation. Material sample/porosity consistency and initialization sensitivity therefore remain relevant;no porosity,moisture observation,constitutive law,pressure cap or guard was changed. The pressure-cap/saturated-storage assumptions have no demonstrated sampled activation here;they are retained as numerical safeguards rather than validated material properties.

Both fine840h replays are ACTIVE,with complete96h thermal warm-ups. New immutable backups:original numerical control{old_h:g}h(checkpoint_005),source-exact replay{new_h:g}h(exact_lookup_v2/checkpoint_004). These are durable captured assessment times,not complete-run scores.368-test solver verification and12 complete material controls remain unchanged. All97 frozen numerical inputs match. Stage2 remains OPEN;physical source convention,site characterization,dry-range laws,material transfer and full-period numerical evaluation remain limited or pending.'''
report='''# Wet-range numerical assumptions:accepted-state exposure

'''+status+'''

## Verification and interpretation

Engineering states are matched to their committed Git blobs and reconstructed exact config,grid,material,water and physical-option signatures. The original840h models are reconstructed using their original copied v3 physics,not the current source-exact v4 implementation;loaded numerical module hashes match their original requests. All classified state arrays satisfy their actual theta(head) relation within2e-10. Modeled-volume weights use the actual active finite-volume cells. No simulation was rerun and no physical or numerical parameter was selected from experimental error.

These findings do not justify claiming that specific storage or the cap is physically measured,or that they can never matter. Engineering states were saved roughly every12h,coarse840h states every24h. Unsaved rain events and their internal substeps may differ. Six engineering controls are the same hypothetical installation/environment with material and processing alternatives,not six independent site validations. The silt continuation exposure occurs during the assumed initialization/history and warrants carrying C011 into the initialization and material-characterization decisions.

The positive-pressure table is implemented as theta_i=theta_minus+Ss*(psi_i+abs(psi_sat)) at its added positive-pressure knots,then evaluated by the common interpolant. Theta_minus is the last unsaturated numerical node,typically phi-0.0002;the nearby code comment theta=phi+Ss*psi is therefore schematic rather than an exact equation. No formulation change follows from this documentation finding without a separate justified and tested correction. At the sampled heads,this positive-pressure branch is inactive.

`engineering_v1` contains all96 state bindings,thresholds and material/phase summaries. `drying_v2` contains108 state bindings and uses the minimum pressure-cap distance in its summary. `drying_v1` is preserved:its generic maximum aggregation gave a maximum cap distance,which is not the closest approach. Its individual-state values and exposure fractions are unchanged. The initial analysis-only signature refusal is preserved;the rerun explicitly verifies the recorded surface_water_exchange version while comparing all remaining physical options exactly. No numerical acceptance criterion was relaxed.

## Reproduce

From the repository root,Python3.12,one OpenMP/OpenBLAS/MKL thread:

```powershell
python -X utf8 -B soilsens/scripts/wet_range_state_exposure.py --out NEW_ENGINEERING_OUTPUT
python -X utf8 -B soilsens/scripts/wet_range_drying_exposure.py --out NEW_DRYING_OUTPUT
```

The second script intentionally imports the original frozen execution_tree_v1. Do not substitute current physics into historical state reconstruction. The producer hashes and immutable result/state bindings identify the actual numerical versions. No new full-suite run is claimed:the368-test solver and numerical sources are unchanged;this checkpoint adds read-only analysis with configuration,source,state and inverse-consistency verification.
'''
(base/'WET_RANGE_RESULTS.md').write_text(report,encoding='utf8')
p=ROOT/'RESEARCH_PROGRESS.md';s=p.read_text();title='# Corrective research progress';p.write_text(title+'\n\n## Wet-range exposure and advancing840h recovery\n\n'+status+'\n\n'+s[len(title):].lstrip(),encoding='utf8')
for rel,title in [('CORRECTIVE_RESEARCH_PLAN.md','## Wet-range assumptions bounded by saved-state exposure'),('SCIENTIFIC_DECISIONS.md','## CR-D023 — Retain wet-end numerical safeguards;expose initialization use'),('soilsens/PROGRESS.md','## Stage2 wet-range exposure checkpoint'),('soilsens/V4_TRACEABILITY.md','## Stage2 wet-range exposure checkpoint')]:
    p=ROOT/rel;p.write_text(p.read_text()+'\n\n'+title+'\n\n'+status+'\n',encoding='utf8')
p=ROOT/'CORRECTIVE_RESEARCH_PLAN.md';s=p.read_text();old='Open:337 tests;3 complete840h controls;source exposure andVG/thermal-processing sensitivities quantified;fine reference,independent characterization and material-law transfer remain';new='Open:368 tests;3 complete coarse840h and12 matched material controls;204-state wet-range exposure;two fine840h replays active;characterization,source convention and material-law applicability remain';assert old in s;p.write_text(s.replace(old,new),encoding='utf8')
p=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv'
with p.open(newline='',encoding='utf8') as f:reader=csv.DictReader(f);rows=list(reader);fields=reader.fieldnames
for row in rows:
    if row['id'] in ['C011','C012']:
        row['revalidation_status']='204 saved states source/config/inverse verified;positive pressure and20m cap inactive at all samples;36.3547% silt wet-extension warm-up exposure;no continuous-time bound'
        row['artifacts']+=';soilsens/results/corrective_research/stage2/wet_range_exposure/WET_RANGE_RESULTS.md'
    if row['id']=='C011':row['disposition']='Wet continuation active in sampled silt initialization;material pairing and initialization applicability unresolved'
    if row['id']=='C012':row['disposition']='Sampled cap/storage exposure bounded;retain declared numerical safeguard;not a validated material property'
with p.open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
p=ROOT/'EVIDENCE_MANIFEST.json';obj=json.loads(p.read_text());item=obj['stages']['2'];item['wet_range_exposure']=dict(report=(base/'WET_RANGE_RESULTS.md').relative_to(ROOT).as_posix(),saved_states=204,positive_pressure_saved_exposure=False,silt_warmup_extension_maximum_volume_fraction=wet,no_new_simulations=True)
item['fine_reference'].update(checkpoint=(oldcp/'CHECKPOINT.json').relative_to(ROOT).as_posix(),accepted=oldaccepted)
item['source_exact_fine_reference'].update(checkpoint=(newcp/'CHECKPOINT.json').relative_to(ROOT).as_posix(),accepted=newaccepted)
p.write_text(json.dumps(obj,indent=2)+'\n')
p=stage/'MECHANISM_HYPOTHESIS_REGISTER.csv'
with p.open(newline='',encoding='utf8') as f:reader=csv.DictReader(f);rows=list(reader);fields=reader.fieldnames
assert not any(row['id']=='H-C012-WET' for row in rows)
rows.append(dict(id='H-C012-WET',hypothesis='Artificial saturated storage or positive head cap materially participates in evaluated states',status='No sampled activation across204 accepted states;unsaved transients unbounded',evidence='All sampled head<0;minimum cap distance20.526495m in coarse840h controls;silt wet continuation active only during saved engineering warm-up',path='wet_range_exposure/WET_RANGE_RESULTS.md'))
with p.open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
for name in ['wet_range_state_exposure.py','wet_range_drying_exposure.py','record_wet_range_checkpoint.py']:
    target=base/'verified_sources'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/'soilsens/scripts'/name,target)
files=[dict(path=p.relative_to(base).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(base.rglob('*')) if p.is_file()]
(base/'ARTIFACT_MANIFEST.json').write_text(json.dumps(dict(files=files,file_count=len(files)),indent=2)+'\n')
print('VERIFIED204 saved states;source-exact assessment',new_h,'original fine',old_h,'silt wet extension fraction',wet)
