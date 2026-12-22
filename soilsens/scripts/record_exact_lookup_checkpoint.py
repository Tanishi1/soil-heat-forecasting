"""Record source-exact numerical correction without relabelling historical controls."""
from pathlib import Path
import csv,hashlib,json,shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];stage=ROOT/'soilsens/results/corrective_research/stage2';base=stage/'thermal_curve_processing'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert '368 passed' in (base/'verification_v1/exact_lookup_full_suite.txt').read_text()
earlier=json.loads((base/'comparison_v2/VERIFIED.json').read_text());assert earlier['successes']==6
assert all(r['all_recorded_columns_exactly_equal_with_matching_missing_values'] for r in earlier['historical_default_identities'])
old=pd.read_csv(base/'lookup_probe_v1/THERMAL_LOOKUP_DISCREPANCIES.csv');new=pd.read_csv(base/'lookup_probe_v2/THERMAL_LOOKUP_DISCREPANCIES.csv')
assert len(old)==len(new)==24 and (new.max_abs_lambda_difference_W_mK==0.).all()
smokes=list((base/'runner_smokes_v1').glob('*/*/COMPLETED.json'));assert len(smokes)==8
assert all(json.loads(p.read_text())['status']=='ok' for p in smokes)
frozen=stage/'endpoint_correction/SOURCE_BINDINGS.json';inputs=json.loads(frozen.read_text())['immutable_inputs_verified']
for row in inputs:assert sha(ROOT/row['path'])==row['sha256']
request=base/'full_v3_exact/REQUESTED_CAMPAIGN.json';bound=json.loads(request.read_text())
for rel,digest in bound['source_sha256'].items():assert sha(ROOT/rel)==digest
for rel,digest in bound['input_sha256'].items():assert sha(ROOT/rel)==digest
out=base/'exact_lookup_checkpoint';out.mkdir(exist_ok=False)
summary=old.merge(new,on=['material','processing','nodes'],suffixes=('_old','_exact'))
summary.to_csv(out/'MATCHED_LOOKUP_DISCREPANCIES.csv',index=False)
plot=summary[summary.nodes==1500];fig,ax=plt.subplots(figsize=(9,4.5),layout='constrained');labels=['sand','silt','loam','fbf'];x=np.arange(4)
for offset,method,title in [(-.19,'binned_0p005','Historical0.005 bins'),(.19,'raw_unique','Raw unique moisture')]:
    values=[float(plot[(plot.material==name)&(plot.processing==method)].max_abs_relative_difference_old.iloc[0])*100. for name in labels]
    ax.bar(x+offset,values,width=.38,label=title)
ax.set_xticks(x,labels);ax.set_ylabel('Maximum conductivity discrepancy (%)');ax.set_title('Additional1500-node interpolation error;source-exact correction removes it')
ax.grid(axis='y',alpha=.2);ax.legend();ax.text(.01,.98,'Source-exact evaluation:0 for all24 tested material/processing/resolution combinations',transform=ax.transAxes,ha='left',va='top',fontsize=8)
for ext in ['png','svg']:fig.savefig(out/f'Exact_Lookup_Correction.{ext}',dpi=180)
plt.close(fig)
fine=json.loads((stage/'drying_reference/checkpoint_003/CHECKPOINT.json').read_text());fine_h=max(r['t_h'] for r in fine['accepted'])
live=json.loads((base/'full_v3_exact/LIVE_STATUS.json').read_text())
status=f'''The measured thermal-conductivity relation is now evaluated directly at its configured piecewise-linear source knots(PROPERTY_LOOKUP_VERSION=measured_source_relation_exact_v4). This removes the additional uniform-grid interpolation,which changed values at interior source knots. Source endpoints,gap refusals,dry-extension declarations,moisture observations,electrical losses,hydraulic capillary exponent0.5 and conservation guards are unchanged. Auxiliary capacity/Johansen lookup remains separately identifiable.

Verification:368 full-suite tests pass;16 source-knot/midpoint regressions fail before and pass after;all24 material/processing/table-resolution probes now have exactly zero measured-conductivity discrepancy. Eight real short solver runs verify repaired capacity,table-resolution and cable-construction entry points;four interface tests cover their profiles and the integrated reference runner. Native characterization and nonlinear Johansen approximation are not resolved by this correction. All97 frozen numerical inputs remain unchanged.

The earlier six complete96h+72h thermal-processing controls are terminal and preserved in full_v2/comparison_v2. Raw-minus-binned conductor peaks:sand+0.031771C,silt+0.001546C,loam+0.009303C. Every binned recorded column and missing-value position exactly matches its older archived2400-node control. These are hypothetical engineering sensitivities,not Darmstadt material validation. Numerical-correction revalidation is kept separately in full_v3_exact({live['successful']}/6 complete at capture);never relabel the older results as the new lookup version.

The original source-isolated fine840h run remains active;immutable checkpoint_003 preserves complete96h warm-up and assessment{fine_h:g}h. Its original numerical version is retained for convergence/control evidence. A separate source-frozen840h replay of the corrected lookup is the next targeted revalidation;no state can migrate between the numerical versions. Live accepted pointers may be newer than this captured time. Stage2 remains OPEN;no incomplete-prefix scoring,GRU retraining,UI work,main merge or validation claim.'''
report='''# Source-exact measured conductivity and material-transfer controls

The conductivity acceleration table introduced a second interpolation of the already configured source curve. At1500 nodes,the maximum sand discrepancy was0.186% for the historical binned relation and1.068% for raw unique theta;silt raw reached1.097%,FBF raw1.211%. Raw sand's3000-node maximum was larger than at1500 because irregular source-knot alignment need not give monotone error reduction. Direct vectorized interpolation of the measured relation removes this avoidable approximation without estimating a physical parameter or selecting a cable score.

'''+status+'''

## Evidence and scope

`comparison_v2/MATCHED_PROCESSING_DIFFERENCES.csv` and its PNG/SVG figures contain all three complete pre-correction pairs. `lookup_probe_v1` and `lookup_probe_v2` bind the before/after numerical proofs. The source-curve domain is restricted to measured support within published bulk porosity;it is a constitutive-relation discrepancy,not a volume/time-weighted prediction error. Existing strict endpoint/gap/nonfinite guards and same-method restart tests pass. The fullsuite log and deliberately failing pre-correction tests are in verification_v1.

Four old research runners had stale case-key partitions. Cable capacity/layer/source-processing options and optional surface vertical caps now go to build_case;hydraulic/transport options go to make_model. The available-profile interface tests exposed both the original errors and the optional-cap routing error,all preserved. Eight short numerical executions are execution verification only. They do not replace full-duration engineering or rating comparisons.

The full_v2 consolidated verifier initially needed absolute-path normalization and an exact pandas column comparator for object columns containing matching NaNs. Neither correction adds a numerical tolerance;the simulation data and observation masks were not altered. An overbroad input check also included intentionally corrected Stage1 registry epoch metadata;the established97-input numerical baseline remains unchanged. Original wall-time logs have large gaps relative to CPU time and must not be interpreted as solver runtime benchmarks.

## Reproduce

From a matching source checkout with Python3.12 and one OpenMP/OpenBLAS/MKL thread:

```powershell
python -X utf8 -B -m pytest soilsens/tests proposal/code/07_local_ground_model -q
python -X utf8 -B soilsens/scripts/thermal_property_lookup_probe.py --out NEW_OUTPUT
python -X utf8 -B soilsens/scripts/thermal_processing_campaign.py --out soilsens/results/corrective_research/stage2/thermal_curve_processing/full_v3_exact
```

Check active workers before resuming;OS locks refuse duplicates. Sources/input identities must match;completed runs skip and accepted journals resume. Earlier full_v2 requires its recorded26496409 source checkout or its exact archived sources,not migration into current physics. After all six corrected controls complete:

```powershell
python -X utf8 -B soilsens/scripts/consolidate_thermal_processing.py --campaign soilsens/results/corrective_research/stage2/thermal_curve_processing/full_v3_exact --out NEW_COMPARISON --numerical-correction
```

That explicit mode keeps identical configurations/timestamps and reports changes against the older numerical version rather than falsely demanding old-value identity. It cannot admit a changed physical configuration. Historical forecasts and physical results retain their original provenance;new-version engineering evidence requires targeted reruns. The three earlier coarse840h results and the original fine reference remain numerical controls,not final new-version evidence. Broad material/boundary/initialization/field-validation limitations persist.
'''
(base/'EXACT_LOOKUP_RESULTS.md').write_text(report,encoding='utf8')
p=base/'THERMAL_PROCESSING_RESULTS.md';p.write_text('# Current continuation status\n\nThe six controls described below are now complete at full_v2/comparison_v2. Their numerical lookup is historical;read EXACT_LOOKUP_RESULTS.md for the adopted source-exact correction and separate targeted revalidation.\n\n## Historical implementation checkpoint26496409\n\n'+p.read_text(),encoding='utf8')
p=ROOT/'RESEARCH_PROGRESS.md';s=p.read_text();title='# Corrective research progress';p.write_text(title+'\n\n## Source-exact lookup;368-test checkpoint\n\n'+status+'\n\n'+s[len(title):].lstrip(),encoding='utf8')
for rel,title in [('CORRECTIVE_RESEARCH_PLAN.md','## Adopted source-exact lookup and targeted revalidation'),('SCIENTIFIC_DECISIONS.md','## CR-D021 — Preserve the configured measured relation;repair campaign interfaces'),('soilsens/PROGRESS.md','## Stage2 source-exact numerical correction'),('soilsens/V4_TRACEABILITY.md','## Stage2 source-exact numerical correction')]:
    p=ROOT/rel;p.write_text(p.read_text()+'\n\n'+title+'\n\n'+status+'\n',encoding='utf8')
p=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv'
with p.open(newline='',encoding='utf8') as f:reader=csv.DictReader(f);rows=list(reader);fields=reader.fieldnames
assert len(rows)==86 and len({r['id'] for r in rows})==86
for row in rows:
    if row['id']=='C055':
        row['revalidation_status']='368 fullsuite tests;6 complete pre-correction material controls;exact identity of historical binned traces;new source-exact coupled controls active'
        row['scientific_interpretation']='Historical0.005 bin width lacks measurement-error justification;explicit raw alternative has small effects in tested72h cases;not a cure for Darmstadt material discrepancies.'
    if row['id']=='C057':
        row['implementation_status']='Source-exact measured conductivity integrated/enabled;support and dry/gap guards retained'
        row['revalidation_status']='16 red-to-green knot/midpoint cases;24 zero-discrepancy relation controls;368 fullsuite tests;8 runner smokes;full corrected controls active'
        row['disposition']='Adopt measured_source_relation_exact_v4;retain prior numerical outputs with provenance;targeted new-version revalidation required'
        row['scientific_interpretation']='Uniform lookup needlessly altered interior measured values;direct source interpolation removes numerical aliasing without physical fitting. Auxiliary nonlinear Johansen lookup remains approximate.'
        row['artifacts']+=';soilsens/results/corrective_research/stage2/thermal_curve_processing/EXACT_LOOKUP_RESULTS.md'
with p.open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
p=ROOT/'EVIDENCE_MANIFEST.json';obj=json.loads(p.read_text());item=obj['stages']['2'];item['status']='368_tests_source_exact_lookup_verified_complete_processing_controls_targeted_revalidation_active_stage2_open'
item['thermal_processing'].update(status='6_old_lookup_controls_complete_source_exact_correction_verified_revalidation_active',report='soilsens/results/corrective_research/stage2/thermal_curve_processing/EXACT_LOOKUP_RESULTS.md',historical_request=item['thermal_processing']['request'],request=request.relative_to(ROOT).as_posix(),request_sha256=sha(request),tests=368,historical_full_controls=6,runner_smokes_ok=8,corrected_controls_at_capture=live)
item['fine_reference']['checkpoint']='soilsens/results/corrective_research/stage2/drying_reference/checkpoint_003/CHECKPOINT.json';item['fine_reference']['accepted']=fine['accepted'];item['fine_reference']['numerical_version']='raw_endpoints_exact_support_v3;historical fine control,not source-exact-v4'
p.write_text(json.dumps(obj,indent=2)+'\n')
p=stage/'CURRENT_IMPLEMENTED_CONFIGURATION.json';obj=json.loads(p.read_text());obj['verification']='368 live tests;24 exact measured-conductivity proofs;8 executable runner smokes;6 full historical-processing controls;new-version controls active;97 frozen inputs unchanged';obj['property_lookup']=dict(version='measured_source_relation_exact_v4',measured_conductivity='direct configured piecewise-linear source interpolation',capacity_and_Johansen='Existing auxiliary lookup and exact support fallbacks retained',historical='raw_endpoints_exact_support_v3 results remain separate',revalidation='thermal_curve_processing/full_v3_exact plus separate source-frozen full840h pair');p.write_text(json.dumps(obj,indent=2)+'\n')
p=stage/'MECHANISM_HYPOTHESIS_REGISTER.csv'
with p.open(newline='',encoding='utf8') as f:reader=csv.DictReader(f);rows=list(reader);fields=reader.fieldnames
for row in rows:
    if row['id']=='H-C055-COUPLED':row.update(status='6 complete matched electrical controls;small effects;source-exact revalidation active',evidence='72h peaks change+0.031771,+0.001546,+0.009303C for sand/silt/loam;no observed-material validation')
assert not any(r['id']=='H-C057-ALIAS' for r in rows)
rows.append(dict(id='H-C057-ALIAS',hypothesis='Uniform property lookup alters configured interior measured conductivity',status='Confirmed and corrected;adopted source-exact evaluation',evidence='16 failing knots/midpoint controls;24 before/after exact-discrepancy probes;368 fullsuite tests',path='thermal_curve_processing/EXACT_LOOKUP_RESULTS.md'))
with p.open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
(out/'VERIFIED.json').write_text(json.dumps(dict(tests=368,exact_relation_probes=24,runner_smokes=8,immutable_inputs=len(inputs),complete_old_controls=6,new_controls_at_capture=live,fine_accepted_h=fine_h,full_source_exact840h_complete=False,interpretation='Numerical correction adopted;physical formulation/parameters unchanged;targeted revalidation remains active.'),indent=2)+'\n')
print('RECORDED368-test source-exact correction;8 runner smokes;historical6 complete;current',live)
