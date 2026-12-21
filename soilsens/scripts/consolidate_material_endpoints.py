"""Versioned C055 correction evidence; all historical artifacts stay in place."""
from pathlib import Path
import csv,hashlib,json,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.assessment.final_design import design_manifest
from soilsens.src.physics import installation as I
OUT=ROOT/'soilsens/results/corrective_research/stage2';E=OUT/'endpoint_correction'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base=ROOT/'soilsens/results/corrective_research/stage1/copper/corrected_alpha25_fixed'
new=OUT/'endpoint_replay/corrected_alpha25_fixed'
r=json.loads((new/'COMPLETED.json').read_text(encoding='utf8'));assert r['status']=='ok' and r['completed_h']==72.
a=pd.read_csv(base/'trajectory.csv');b=pd.read_csv(new/'trajectory.csv');assert np.array_equal(a.t_h,b.t_h) and len(b)==289
metrics=dict(full_horizon_h=72.,pre_h=96.,current_A=750.,n=len(b),old_peak_C=float(a.T_conductor_max_C.max()),new_peak_C=float(b.T_conductor_max_C.max()),
    max_abs_temperature_difference_C=float(np.max(abs(a.T_conductor_max_C-b.T_conductor_max_C))),
    max_abs_near_moisture_difference=float(np.max(abs(a.theta_near_cable_mean-b.theta_near_cable_mean))),
    max_water_relative=float(b.mass_residual.max()),max_abs_energy_J_m=float(b.energy_residual_J_per_m.abs().max()),
    scope='Complete matched screening replay; no measured cable-temperature target or field-validation claim')
(E/'MATCHED_REPLAY_COMPARISON.json').write_text(json.dumps(metrics,indent=2)+'\n',encoding='utf8')
support=pd.read_csv(OUT/'source_reconciliation/RAW_VS_CONFIGURED_THERMAL_SUPPORT.csv')
support['corrected_curve_max']=[float(I.R.measured_curve(ds)[0][-1]) for ds in support.dataset_id]
assert np.max(abs(support.corrected_curve_max-support.raw_theta_max))<1e-15
support.to_csv(E/'SOURCE_ENDPOINT_CORRECTION.csv',index=False)
change=json.loads((E/'CONSTITUTIVE_CHANGE_QUANTIFICATION.json').read_text(encoding='utf8'))
maximum=max(row['max_conductivity_delta_W_mK'] for row in change['cases'])
assert '264 passed' in (E/'full_verification_264.txt').read_text(encoding='utf8')
assert '11 passed' in (E/'backend_manifest_tests.txt').read_text(encoding='utf8')
manifest=design_manifest();manifest.update(current_research_scope='Adopted code corrections; C005 reference temperature, clay descriptor, site characterization and other material uncertainties remain unresolved.',
    copper_alpha25=I.R.val(I.MX.pge_example()['cable_types']['SW350']['conductor']['alpha_per_K']),
    adopted_corrections=['C030 resistance reference','C057 exact configured property support','C067 accepted-state metadata','historical ensemble attribution','C055 source wet endpoint preservation'],
    primary_evidence_not_retrained='Frozen GRUr checkpoints/scalers/predictions unchanged',
    verification='264-test numerical suite plus11 existing backend/integration checks after additive provenance fields')
(OUT/'CURRENT_IMPLEMENTED_CONFIGURATION.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
text=f'''# Adopted source-endpoint correction and targeted revalidation

Stage2 has begun; this is a completed C055 support substage, not completion of all material research.

The source-level defect was reproduced before changing the solver: five tests failed for the four workbook endpoints and a duplicate endpoint. Binning moved wet support in both directions. The correction now retains the actual wet endpoint, using the existing median policy for duplicate wet points, and removes binned centres beyond the true range. Interior binning, heat generation, material parameters, gap policy and all numerical guards are unchanged. Lookup/restart version is `raw_endpoints_exact_support_v3`; old source-bound states are not silently migrated.

'''+support[['material','raw_theta_max','configured_curve_max','corrected_curve_max']].to_markdown(index=False)+f'''

The targeted gate passes40 tests; the complete numerical suite passes264;11 existing backend/forecast integration tests pass after additive API provenance fields. The public design manifest now exposes actual checkpoint epoch/score, numerical support version and electrical reference convention. No UI changes were made.

The complete matched96h+72h750A replay has peak **{metrics['new_peak_C']:.12f}°C**, maximum temperature trajectory difference **{metrics['max_abs_temperature_difference_C']:.12g}°C**, and near-cable moisture difference **{metrics['max_abs_near_moisture_difference']:.12g}m³/m³** from the corrected-copper Stage1 replay. It does not add a field-validation sample.

## Negative diagnostic result and numerical scope

The initial hypothesis that *all* lookup values would remain bitwise identical was false. Its script and failure log are retained. Original constitutive relations agree on the tested previously accepted states within each published hydraulic porosity, but newly available endpoint stencils change lookup conductivity by up to **{maximum:.12g}W/(m·K)** in the tested queries. This is measured numerical change, not a fitted physical coefficient. The diagnostic was revised to quantify the change; no solver convergence, conservation or physical-validity threshold was relaxed. The one full electrical replay above is unchanged; do not generalize that to all wet fronts or materials.

## Evidence disposition

Frozen raw workbook/data, historical reconstructions, Stage1 source archives and pre-correction endpoint tests remain intact. Previously reported current and temperature results retain their exact source versions. C055's endpoint-support defect is corrected; the scientific adequacy of0.005 binning and C056's0.02 gap rule remains unresolved. Values0.3680 and0.3832 remain outside the original sand support0.3525, so previous wet-case failure classifications remain substantive.

Pierre was independently reproduced:377/845 readings exceed the assigned sand porosity and387 would be changed by the historical clip. Actual observations were not modified. Wilson's clay-dominated descriptors do not establish missing all-depth porosity, retention, K or sensor calibration; retain unsupported site-specific status.

C005 remains unresolved for the field workbook. The distinct tank primary source explicitly supports apparent conductivity at20C in that study; it does not establish the field measurement temperature or calibrate the SoilSens vapour law. Keep10/20/30C alternatives as declared scenarios and do not select a default from cable error. No research forecasting model was retrained.

## Reproduction

Read `CURRENT_IMPLEMENTED_CONFIGURATION.json`, original Stage0 freeze and Stage1 verified tag. Use NEW output/journal directories for new source-bound numerical runs. Do not overwrite the initial source reconciliation by rerunning it under corrected source. Endpoint replay command:

```powershell
python -X utf8 -B soilsens/scripts/stage1_revalidate.py --out soilsens/results/corrective_research/stage2/endpoint_replay --tasks fixed --conventions corrected_alpha25
python -X utf8 -B -m pytest soilsens/tests proposal/code/07_local_ground_model -q -p no:cacheprovider
```

Existing complete endpoint replay requests are idempotent under their exact source and parameters. Source changes require a separate directory. The remaining Stage2 work is conductivity measurement convention, constitutive applicability/dry-range identification, temperature-dependent enthalpy adoption and material uncertainty. Stages3–9 remain pending; neither264 passing tests nor this correction establishes journal readiness.
'''
(OUT/'ENDPOINT_CORRECTION_RESULTS.md').write_text(text,encoding='utf8')
register=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv';rows=list(csv.DictReader(register.open(encoding='utf8',newline='')))
for row in rows:
    if row['id']=='C055':row.update(implementation_status='Source wet endpoint correction implemented/integrated',revalidation_status='Five failing cases corrected;264 full tests;40 targeted;11 backend;complete matched replay',
        disposition='Endpoint support corrected; interior binning adequacy unresolved',scientific_interpretation='True endpoints retained without fitted parameters; matched750A replay unchanged; small lookup-stencil change quantified.',
        remaining_uncertainty='Interior denoising/bin width, duplicates/branches and C056 gap threshold require characterization; no universal endpoint-stencil equivalence.',artifacts='soilsens/results/corrective_research/stage2/ENDPOINT_CORRECTION_RESULTS.md',commit='1bed54a7 pre-endpoint checkpoint; correction commit in Git history')
with register.open('w',encoding='utf8',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
evidence=ROOT/'EVIDENCE_MANIFEST.json';m=json.loads(evidence.read_text(encoding='utf8'));m['stages']['2'].update(status='source_reconciled_endpoint_substage_verified_other_material_questions_open',endpoint_report_sha256=sha(OUT/'ENDPOINT_CORRECTION_RESULTS.md'))
evidence.write_text(json.dumps(m,indent=2)+'\n',encoding='utf8')
(ROOT/'RESEARCH_PROGRESS.md').write_text('''# Corrective research progress

- Branch `codex/corrective-research`; main, UI and previous correction branch preserved.
- Stage0 complete: pre-correction tag, all-file inventory, critical hashes, all86 findings, original233 tests.
- Stage1 complete at `corrective-stage1-verified` (`1bed54a7`): C030/C057/C067 and ensemble attribution;259 tests; full matched copper750A peak89.472019→89.007601C; current751.462698→752.850652A. Weights/predictions unchanged; V4 epoch28; no research-model retraining.
- Stage2 source reconciliation and C055 endpoint correction verified:264 full tests,40 targeted,11 backend checks. Complete matched endpoint replay unchanged. True sand wet endpoint .3525; wet failures .3680/.3832 remain unsupported. Small table-stencil effect retained in evidence, not hidden.
- Pierre reproduced377/845 above sand phi;387 historical altered readings; no observations changed. Site-specific material support remains inadequate.
- Primary field measurement temperature unresolved. Related tank20C evidence is separately scoped. Clay descriptor, dry-range laws, variable enthalpy, loam/silt discrepancies and other Stage2 issues remain open.

## Resume safely

Read `soilsens/results/corrective_research/stage2/ENDPOINT_CORRECTION_RESULTS.md` and `CURRENT_IMPLEMENTED_CONFIGURATION.json`, then the86-row resolution register. Use new output directories when source or requests change. Do not enter Stage1 journals with Stage2 source or restore the old source archive over new work. All current jobs are complete unless a subsequent campaign status states otherwise. Check running processes before launching a duplicate numerical worker.

Next: controlled conductivity-reference alternatives across matched environments/load conditions and reference-grid checks; continue Stage2 independently supported material/constitutive work before Stages3–9. No UI work or branch merge is authorized. Journal/manuscript completion is not claimed.
''',encoding='utf8')
print(json.dumps(metrics,indent=2))
