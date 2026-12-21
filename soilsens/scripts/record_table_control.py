"""Checkpoint the verified numerical control while full cases advance."""
from pathlib import Path
import csv,hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[2];base=ROOT/'soilsens/results/corrective_research/stage2/constitutive_resolution'
assert '300 passed' in (base/'full_suite_v1.txt').read_text()
live=json.loads((base/'full_v1/LIVE_STATUS.json').read_text())
text=f'''# C014 table-resolution control: verified implementation checkpoint

`hydraulic_table_nodes` now propagates through the assessment service into every hydraulic material and is reported with effective table sizes. It uses the existing n_tab algorithm; no physical coefficient, data curve, conservation tolerance or solver guard changes. The600-node default is preserved. Named study profiles permit explicit refinement; coarser diagnostics require explicit options. Invalid/noninteger counts refuse before cached-material construction, and checkpoint signatures bind actual table arrays.

The full suite passes300 tests, including nine new propagation/default-identity/refusal/restart checks. Four-material300/600/1200/2400 probes and their negative/positive findings remain in probe_v2. All six short material pilots completed; a summary-counter error was independently recovered from checksummed complete journals and matching raw trajectories. Original failed labels and executed sources remain. The runner now records accepted-row count instead of converting an unavailable aggregate column to integer.

The nine full96h+72h comparisons are RUNNING at this checkpoint: {live['terminal']} terminal/{live['requested']} requested. Each material compares600/1200/2400 nodes at fixed physical inputs and4mm/8sectors. Sand retains its prior declared Cass descriptor; silt/loam use the constant-enhancement baseline, not transferred sand-specific clay/gain values. All use integrated capacity and the same generic native-sand proxy/environment. These are hypothetical numerical controls, not a new Darmstadt reconstruction or material validation. No numerical reference is selected before complete results.

Resume without repeating accepted work, using the archived exact source checkpoint:

```
python -X utf8 -B soilsens/scripts/table_resolution_campaign.py --out soilsens/results/corrective_research/stage2/constitutive_resolution/full_v1
```

The runner skips completed cases, restores atomic12h accepted journals and refuses changed source/configuration identities. Do not run that directory against later changed sources. Global completion registers are live; per-case COMPLETED.json is terminal. Stage2 remains open, including native characterization, source convention, dry-tail identifiability, cable properties and experimental transfer.
'''
(base/'TABLE_CONTROL_CHECKPOINT.md').write_text(text)
for rel in ['soilsens/tests/test_constitutive_resolution.py']:
    dest=base/'verification_sources'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/rel,dest)
path=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv';rows=list(csv.DictReader(path.open(encoding='utf8',newline='')));fields=list(rows[0])
for row in rows:
    if row['id']=='C014':row.update(implementation_status='Assessment exposes validated integer hydraulic_table_nodes;default600 unchanged;profile refinement and source-bound checkpoints',
        revalidation_status='300-test suite;four-material constitutive probe;six recovered complete short pilots;nine full cases running',
        artifacts='soilsens/results/corrective_research/stage2/constitutive_resolution/TABLE_CONTROL_CHECKPOINT.md',commit='Verified table-control checkpoint after46668aa1;see Git history')
with path.open('w',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows)
for rel,entry in {
 'SCIENTIFIC_DECISIONS.md':'## CR-D012 — Expose numerical resolution before selecting a reference\n\nKeep the600-node algorithm/default and expose hydraulic_table_nodes end-to-end.300 tests pass. Preserve pointwise constitutive discrepancies and recovered bookkeeping failures. Compare full trajectories across sand/silt/loam before interpreting effects or changing a reference; do not choose physical parameters by cable error.',
 'RESEARCH_PROGRESS.md':'## C014 active continuation checkpoint\n\nNumerical table resolution is explicit through the assessment service;300 tests pass and default identity is verified. Nine full material/resolution comparisons are running with12h journals. See stage2/constitutive_resolution/TABLE_CONTROL_CHECKPOINT.md and full_v1/LIVE_STATUS.json. Preserve all completed cases and resume identical-source partial journals; do not restart the campaign. C029 and C016 are pushed; Stage2 remains open.',
 'CORRECTIVE_RESEARCH_PLAN.md':'## Active C014 full-trajectory campaign\n\nExpose600/1200/2400-node numerical controls and compare complete96h+72h hypothetical sand/silt/loam cases.300 tests pass. Numerical reference selection and interpretation await terminal matched results; no physical calibration or final-stage completion is implied.'}.items():
    p=ROOT/rel;p.write_text(p.read_text()+'\n\n'+entry+'\n')
p=ROOT/'EVIDENCE_MANIFEST.json';obj=json.loads(p.read_text());obj['stages']['2']['status']='C014_controls_verified_300_tests_nine_full_cases_active_material_stage_open';obj['stages']['2']['constitutive_campaign']='soilsens/results/corrective_research/stage2/constitutive_resolution/full_v1/REQUESTED_CAMPAIGN.json';p.write_text(json.dumps(obj,indent=2)+'\n')
p=ROOT/'soilsens/results/corrective_research/stage2/CURRENT_IMPLEMENTED_CONFIGURATION.json';obj=json.loads(p.read_text())
for profile in obj['profiles'].values():profile['hydraulic_table_nodes']=600
obj['verification']='300-test complete suite; explicit table refinement available;full material-resolution comparisons active';p.write_text(json.dumps(obj,indent=2)+'\n')
p=ROOT/'.gitattributes';s=p.read_text()
for rel in ['soilsens/scripts/table_resolution_campaign.py','soilsens/tests/test_constitutive_resolution.py','soilsens/scripts/record_table_control.py']:s+=rel+' -text whitespace=cr-at-eol\n'
p.write_text(s)
print('RECORDED verified controls and active campaign')
