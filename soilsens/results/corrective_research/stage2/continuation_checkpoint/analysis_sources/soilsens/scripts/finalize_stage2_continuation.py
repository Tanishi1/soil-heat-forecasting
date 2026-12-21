"""Consolidate terminal verified Stage2 substages; do not declare Stage2 complete."""
from pathlib import Path
import csv,hashlib,json,shutil
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];stage=ROOT/'soilsens/results/corrective_research/stage2';out=stage/'continuation_checkpoint'
assert '306 passed' in (stage/'material_support_consistency/full_suite_v1.txt').read_text()
assert json.loads((stage/'constitutive_resolution/full_v1/LIVE_STATUS.json').read_text())==dict(requested=9,successful=9,terminal=9)
reference=json.loads((stage/'integrated_reference_v1/COMPLETED.json').read_text());assert reference['status']=='ok' and reference['completed_h']==72.
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def add(rel,text):
    p=ROOT/rel;p.write_text(p.read_text()+'\n\n'+text+'\n')
new=pd.read_csv(stage/'integrated_reference_v1/trajectory.csv');pairs=[]
for name,rel in [('fixed_reference600','enthalpy_capacity/full_v1/C18_reference_fixed_reference/trajectory.csv'),
    ('integrated_reference600','enthalpy_capacity/full_v1/C18_reference_integrated_capacity/trajectory.csv'),
    ('integrated_screening2400','constitutive_resolution/full_v1/sand_N2400/trajectory.csv')]:
    old=pd.read_csv(stage/rel);np.testing.assert_array_equal(new.t_h,old.t_h)
    pairs.append(dict(control=name,reference_peak_C=float(old.T_conductor_max_C.max()),combined_peak_C=reference['peak_C'],
        peak_difference_C=float(new.T_conductor_max_C.max()-old.T_conductor_max_C.max()),
        max_abs_trajectory_difference_C=float(abs(new.T_conductor_max_C-old.T_conductor_max_C).max()),
        max_abs_near_theta_difference=float(abs(new.theta_near_cable_mean-old.theta_near_cable_mean).max())))
pd.DataFrame(pairs).to_csv(out/'COMBINED_REFERENCE_COMPARISONS.csv',index=False)
request=json.loads((stage/'integrated_reference_v1/REQUEST.json').read_text())
(out/'REFERENCE_STUDY_CONFIGURATION.json').write_text(json.dumps(dict(name='stage2_sand_closed_reference_control_v1',
    explicit_options=request['options'],case=dict(arrangement='single_direct',prior_A=250.,future_A=750.,pre_h=96.,horizon_h=72.,dt_h=.25),
    verification=reference,source_request='../integrated_reference_v1/REQUEST.json',
    applicability='Verified joint numerical configuration for the stated hypothetical sand study. No sand-specific descriptor transfer to silt/loam or station characterization.',
    api='Pass explicit_options with physics_profile=None; this is not a newly promoted production profile.',
    release_policy='Historical v2 profiles/defaults remain fixed_reference and600 nodes. New reference-release promotion and ratings require subsequent material/integrated gates.'),indent=2)+'\n')
readme=f'''# Stage2 continuation: verified implementation and controlled results

Stage2 remains OPEN. All workers and requests from this continuation are terminal; no partial run needs restarting. Branch: codex/corrective-research only. Main/UI and historical outputs/models are preserved.

Implemented: explicit integrated porous enthalpy(C029), explicit source/provenance or refusal for missing hydraulic K(C016), end-to-end hydraulic table resolution(C014), and machine-readable raw-curve/assigned-porosity accounting. The final full suite passes306 tests.40 earlier and80 subsequent array identities confirm inactive/additive corrections preserve measured-material numerics.97 frozen material/model/scaler inputs remain byte-identical.

Six full C029 controls, nine full material/table controls and one combined reference replay completed:16 runs, NOT16 independent experimental cases or a larger forecast-rating sample. Integrated capacity changes tested temperature trajectories by at most0.079933C; table600→2400 effects are at most0.003067C(sand),0.000065C(silt),0.000281C(loam). This does not resolve the major Darmstadt discrepancies.

The combined2mm/32sector/2400-node/integrated-capacity reference gives peak{reference['peak_C']:.9f}C after96h at250A and72h at750A. Its local energy defect is{reference['max_local_energy_J_m']:.4g}J/m and relative water defect{reference['max_water_relative']:.4g}. `COMBINED_REFERENCE_COMPARISONS.csv` separates capacity, table and joint spatial/angular controls. These are hypothetical sand installations driven by observed environments, not measured ampacity or prospective forecasts.

`REFERENCE_STUDY_CONFIGURATION.json` gives exact usable explicit options. Historical v2 profiles retain their defaults and result provenance; no final research-release promotion is asserted. API checks demonstrate that both controls and source-accounting fields propagate. No forecasting weights, targets or features changed, so no retraining was indicated.

Material reconciliation finds94/205 silt and44/204 loam retention points above separately tabulated porosity; the unchanged constructor filter omits95/205 and45/204 respectively. Backend output now exposes this. No porosity inflation, data clipping or curve rescaling was introduced. Lab packing/volume/calibration provenance must be reconciled before changing that pairing.

## Evidence and preservation

- `../enthalpy_capacity/CAPACITY_RESULTS.md`: enthalpy derivation,6 full comparisons, tests and plots.
- `../hydraulic_characterization/CHARACTERIZATION_RESULTS.md`: inactive missing-K fallback correction and40-array identity.
- `../constitutive_resolution/TABLE_RESOLUTION_RESULTS.md`:9 full numerical comparisons, probes, failures/recovery and plots.
- `../material_support_consistency/MATERIAL_SUPPORT_RESULTS.md`: original-workbook reconciliation, API accounting,80-array identity and306 tests.
- `../integrated_reference_v1`: full joint replay with atomic12h journals and exact executed sources.
- `CONTINUATION_PROVENANCE.json`: unchanged97-input verification, dependency versions and source archive. This transparently supplements the original requests' incomplete material-input hash inventory; it does not rewrite those requests.

No previous default result is numerically invalidated by opt-in/inactive/additive changes demonstrated here. Alternatives remain separately versioned; do not relabel old curves. Pointwise constitutive differences remain larger at unvisited states. Full840h severe drying, rainfall wet fronts and independent spatial/timestep interactions are not established by these controls.

## Next Stage2 work

1. Reconcile material-specific bulk density/porosity versus laboratory curves, original method/sample conventions and native/backfill assignments(C001-C005/C011).
2. Complete source-supported dry-range/transport applicability and controlled severe-drying/rainfall exposure work(C006-C022); retain unsupported/negative findings.
3. Reconcile cable-layer properties and nominal metal heat inventory(C033-C034). C029 does not correct these.
4. Promote a new research reference only with applicable material and integrated revalidation. Then proceed through the governing later stages; no universal soil or journal-readiness claim.

Completed numerical campaigns do not need rerunning. Original source-bound journals cannot be silently restored against later changed sources. The table campaign's executed source is archived and available at checkpoint aa089fa2; the capacity implementation checkpoint is26f84b0a. New experiments require new output directories and explicit options. The combined replay supports idempotent SKIP_COMPLETED on its matching source.
'''
(out/'README.md').write_text(readme)
path=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv';rows=list(csv.DictReader(path.open(encoding='utf8',newline='')));fields=list(rows[0]);assert len(rows)==86
for row in rows:
    if row['id']=='C001':row.update(implementation_status='Published porosities retained;generic assignment provenance corrected;raw support accounting exposed',
        revalidation_status='Original workbook/table2/density closure reconciled;306 tests;80-array invariance;active-silt API',
        disposition='Measured values retained;bulk-versus-curve support applicability unresolved',
        demonstrated_consequence='Silt94/205 andloam44/204 raw retention points exceed assigned bulk phi;current filter omits95/205 and45/204;no values inflated.',
        scientific_interpretation='Porosities themselves are sourced;sample-specific pairing and site mapping remain uncertain.',
        artifacts='soilsens/results/corrective_research/stage2/material_support_consistency/MATERIAL_SUPPORT_RESULTS.md')
    if row['id']=='C011':row.update(revalidation_status='Wet-filter source accounting verified;physical wet-front sensitivity remains pending',
        demonstrated_consequence='Existing phi-1e-4 retention selection omits95 silt/45 loam source points,including one additional margin point each;filter unchanged.',
        artifacts='soilsens/results/corrective_research/stage2/material_support_consistency/MATERIAL_SUPPORT_RESULTS.md')
    if row['id']=='C014':row.update(revalidation_status='306 complete-suite tests;9/9 full matched cases;API refinement;joint fine-grid control',
        disposition='Default600 retained with scoped trajectory sensitivity;severe-drying/rainfall adequacy unresolved',
        demonstrated_consequence='600→2400 full trajectory maxima:C sand0.003067,silt0.000065,loam0.000281;pointwise constitutive effects remain larger.',
        scientific_interpretation='Numerical resolution control is explicit;small effects in tested cases do not establish uniform constitutive or fullDarmstadt convergence.',
        remaining_uncertainty='Long severe drying,rainfall,independent space/time interactions and unmeasured material laws remain open.',
        artifacts='soilsens/results/corrective_research/stage2/constitutive_resolution/TABLE_RESOLUTION_RESULTS.md')
    if row['id']=='C029':row.update(revalidation_status='306-test final suite;6/6 capacity comparisons;API;exact default replay;joint fine-grid2400-node control',
        implementation_status='Explicit integrated enthalpy implemented and service-enabled;joint reference control verified;historical defaults pinned',
        artifacts='soilsens/results/corrective_research/stage2/enthalpy_capacity/CAPACITY_RESULTS.md;soilsens/results/corrective_research/stage2/continuation_checkpoint/README.md')
    if row['id'] in ['C001','C011','C014','C029']:row['commit']='Verified continuation after aa089fa2;see Git path history and source archives'
with path.open('w',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows)
latest='''## Latest verified continuation checkpoint

Stage2 is OPEN; this continuation is terminal with no active workers.306 final tests pass. C029 integrated enthalpy,C016 missing-K refusal,C014 explicit table refinement and raw material-source accounting are implemented.16 full controls completed,with exact source/journal preservation; these are not16 independent validation cases or an expanded rating sample. Read `soilsens/results/corrective_research/stage2/continuation_checkpoint/README.md` and its exact reference-study configuration first.

The largest tested capacity effect is0.079933C;600→2400 table effects are0.003067C sand,0.000065C silt and0.000281C loam. Joint2mm/32sector/2400-node/integrated storage gives89.090166C at the declared750A control. No major Darmstadt discrepancy is resolved by these small changes. Silt/loam raw retention exceeds separately tabulated porosity(94/205 and44/204 points);filtering/provenance is now exposed without changing data or phi.97 frozen inputs remain unchanged. No GRU retraining,UI changes,main merge or final research freeze.

Next: reconcile lab/field/native characterization and measurement conventions,complete source-supported dry/wet constitutive work,and cable-layer/nominal-metal heat inventory(C033-C034). Severe840h drying,rainfall and later integrated rating validation remain. Preserve completed runs;do not rerun them merely because code gained additive reporting fields.
'''
p=ROOT/'RESEARCH_PROGRESS.md';s=p.read_text();title='# Corrective research progress';assert s.startswith(title);p.write_text(title+'\n\n'+latest+'\n'+s[len(title):].lstrip())
add('SCIENTIFIC_DECISIONS.md','''## CR-D013 — Source mismatch is visible; numerical controls do not establish material validation

Nine full table refinements and the combined fine-grid reference pass unchanged guards. Retain600 with scoped evidence and expose refinement;do not infer long-drying/rainfall convergence from these cases. Published bulk porosities remain unchanged despite source curves extending above them. Expose actual omitted points and correct generic-versus-published provenance.80 arrays remain exact and306 tests pass;no curve repair or arbitrary porosity increase. The new joint study configuration is explicit,not a silently promoted production profile.97 original material/model/scaler inputs remain unchanged.''')
p=ROOT/'CORRECTIVE_RESEARCH_PLAN.md';lines=p.read_text().splitlines()
lines=[('|2|Material characterization,Pierre,conductivity convention,hydraulic/thermal support|In progress:C029/C016 implemented;9 full C014 controls and joint reference;306 tests;source pairing/dry laws/cable properties remain open|' if line.startswith('|2|') else line) for line in lines];p.write_text('\n'.join(lines)+'\n')
for rel in ['soilsens/PROGRESS.md','soilsens/V4_TRACEABILITY.md']:
    add(rel,'''## Corrective Stage2 continuation:306 tests,terminal controls

[Latest implementation,matched results,exact configurations and next work](results/corrective_research/stage2/continuation_checkpoint/README.md) consolidate C029 enthalpy,C016 missing-K refusal,C014 table refinement and raw source/porosity accounting.16 full numerical controls completed;historical defaults and97 frozen inputs remain unchanged. This does not expand the n=4 matched rating sample or resolve silt/loam experimental validation. Stage2 and the overall corrective program remain open.''')
p=stage/'CURRENT_IMPLEMENTED_CONFIGURATION.json';obj=json.loads(p.read_text());obj['verification']='306 final complete-suite tests;16 terminal full controls;API propagation;80 exact arrays;97 unchanged frozen inputs'
obj['available_verified_alternatives']['joint_reference_control']='continuation_checkpoint/REFERENCE_STUDY_CONFIGURATION.json'
obj['source_accounting']='Raw retention-versus-porosity counts and generic/published assignment provenance are exposed;no physical data or filter change'
obj['current_research_scope']='Stage2 remains open;exact joint reference is a verified hypothetical sand control,not a promoted final release or site-characterized validation.'
p.write_text(json.dumps(obj,indent=2)+'\n')
p=ROOT/'.gitattributes';s=p.read_text()
for name in ['consolidate_table_resolution','table_api_replay','material_support_consistency','source_accounting_revalidation','material_accounting_api_replay','integrated_reference_replay','bind_stage2_continuation','finalize_stage2_continuation']:
    s+=f'soilsens/scripts/{name}.py -text whitespace=cr-at-eol\n'
s+='soilsens/tests/test_material_source_accounting.py -text whitespace=cr-at-eol\n';p.write_text(s)
for rel in ['soilsens/tests/test_material_source_accounting.py','soilsens/scripts/finalize_stage2_continuation.py','soilsens/scripts/consolidate_table_resolution.py']:
    dest=out/'analysis_sources'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/rel,dest)
files=[]
for dirname in ['enthalpy_capacity','hydraulic_characterization','constitutive_resolution','material_support_consistency','integrated_reference_v1','continuation_checkpoint']:
    for p in sorted((stage/dirname).rglob('*')):
        if p.is_file() and p!=out/'ARTIFACT_MANIFEST.json':files.append(dict(path=p.relative_to(stage).as_posix(),sha256=sha(p),bytes=p.stat().st_size))
manifest=out/'ARTIFACT_MANIFEST.json';manifest.write_text(json.dumps(dict(file_count=len(files),files=files,scope='This continuation only;earlier stage source/artifact manifests remain immutable.'),indent=2)+'\n')
p=ROOT/'EVIDENCE_MANIFEST.json';obj=json.loads(p.read_text());item=obj['stages']['2'];item['status']='Continuation_verified_306_tests_16_full_controls_stage2_still_open'
item['constitutive_results']='soilsens/results/corrective_research/stage2/constitutive_resolution/TABLE_RESOLUTION_RESULTS.md'
item['material_support_results']='soilsens/results/corrective_research/stage2/material_support_consistency/MATERIAL_SUPPORT_RESULTS.md'
item['continuation_report']='soilsens/results/corrective_research/stage2/continuation_checkpoint/README.md'
item['continuation_provenance']='soilsens/results/corrective_research/stage2/continuation_checkpoint/CONTINUATION_PROVENANCE.json'
item['continuation_artifact_manifest']=dict(path=manifest.relative_to(ROOT).as_posix(),sha256=sha(manifest),files=len(files))
item['prior_artifact_manifest_scope']='Earlier frozen endpoint/C005/reference substage;not overwritten by continuation'
p.write_text(json.dumps(obj,indent=2)+'\n')
print('FINALIZED',len(files),'evidence files;Stage2 remains OPEN;combined peak',reference['peak_C'])
