"""Consolidate completed840h controls without declaring material validation."""
from pathlib import Path
import csv,hashlib,json,shutil,sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
stage=ROOT/'soilsens/results/corrective_research/stage2';base=stage/'drying_exposure';out=base/'completed_checkpoint'
out.mkdir(exist_ok=False)
from soilsens.scripts.drying_exposure_campaign import VARIANTS,CASE,sources
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
cases={};requests={};input_checks={}
for variant in VARIANTS:
    folder=base/'full_v1'/variant;request=json.loads((folder/'REQUEST.json').read_text());assert request['source_sha256']==sources()
    for rel,value in request['input_sha256'].items():assert sha(ROOT/rel)==value;input_checks[rel]=value
    receipt=json.loads((folder/'COMPLETED.json').read_text());assert receipt['status']=='ok' and receipt['complete_h']==840.
    result=folder/receipt['result'];assert sha(result)==receipt['result_sha256'];cases[variant]=json.loads(result.read_text());requests[variant]=request
    exposure=json.loads((base/'support_exposure_v1'/variant/'VERIFIED.json').read_text());assert exposure['end_h']==840. and exposure['state_count']==36
    for state in exposure['source_states']:assert sha(ROOT/state['path'])==state['sha256']
    assert exposure['analysis_source_sha256']==sha(ROOT/'soilsens/scripts/drying_constitutive_exposure.py')
frozen=stage/'endpoint_correction/SOURCE_BINDINGS.json';inputs=json.loads(frozen.read_text())['immutable_inputs_verified']
for row in inputs:assert sha(ROOT/row['path'])==row['sha256']
comparison=base/'comparison_complete_v1';assert json.loads((comparison/'STATUS.json').read_text())['comparison_ready']
metrics=pd.read_csv(comparison/'MATCHED_OBSERVATION_METRICS.csv');full=metrics[metrics.window=='full'];delta=pd.read_csv(comparison/'MATCHED_MODEL_DIFFERENCES.csv')
assert full.temperature_n.nunique()==full.moisture_n.nunique()==1
exposure=pd.concat([pd.read_csv(base/'support_exposure_v1'/v/'EXPOSURE_SUMMARY.csv') for v in VARIANTS]);exposure.to_csv(out/'ALL_MATERIAL_SUPPORT_EXPOSURE.csv',index=False)
frames={v:pd.read_csv(base/'full_v1'/v/'attempt002'/(CASE+'.csv')) for v in VARIANTS};times=np.linspace(0.,840.,3361)
fig,axes=plt.subplots(2,1,figsize=(11,6),sharex=True,layout='constrained')
for old,new,label in [('fixed600','integrated600','Integrated storage minus fixed'),('integrated600','integrated2400','2400 minus600 hydraulic nodes')]:
    for ax,key in zip(axes,['T_sheath_C','theta_probe']):
        change=np.interp(times,frames[new].t_h,frames[new][key])-np.interp(times,frames[old].t_h,frames[old][key]);ax.plot(times,change,label=label)
axes[0].set_ylabel('Sheath difference(C)');axes[1].set_ylabel('Moisture difference(m3/m3)');axes[1].set_xlabel('Hours after issue')
for ax in axes:ax.axvline(648.,color='gray',ls=':');ax.grid(alpha=.2);ax.legend(fontsize=8)
fig.suptitle('Matched complete840h controls;same masks and declared initial-state construction')
for ext in ['png','svg']:fig.savefig(out/f'Storage_Table_Differences.{ext}',dpi=180)
plt.close(fig)
table='\n'.join(f"|{r.variant}|{r.temperature_MAE:.6f}|{r.temperature_RMSE:.6f}|{r.temperature_bias:.6f}|{r.temperature_peak_error:.6f}|{r.moisture_MAE:.6f}|{r.drying_recovery_pct:.4f}|" for r in full.itertuples())
report=f'''# Complete840h storage/table verification and remaining material exposure

All three matched MFIII sand controls completed840h successfully. The original interrupted attempts,resume commands,source archives,immutable accepted states,prefixes,issue states and final states are preserved. These are numerical/constitutive controls for one historical experiment,not three independent validation cases or an expanded n=4 forecast-rating population. Stage2 is OPEN.

Same measured electrical loading,retrospective weather/rainfall,Ra25 demand scenario,20C conductivity-reference scenario,96h thermal-only assumed prehistory,4mm cable mesh,20mm maximum vertical spacing,8sectors and.25h requested timestep. No future measured cable temperature/moisture is imposed. Existing guards and source material values are unchanged. The numerical meshes and initialization are declared study controls,not a final field-validated release.

## Complete matched observation metrics

Full evaluation24–840h uses4865 sheath-temperature observations and1474 moisture-probe observations,with identical timestamp hashes across all controls. Primary24–648h and rewetting648–840h masks are separately retained in MATCHED_OBSERVATION_METRICS.csv. MFIII's observable is sheath,not conductor temperature.

|Control|Sheath MAE(C)|RMSE(C)|Bias(C)|Peak error(C)|Moisture MAE|Drying recovery(%)|
|---|---:|---:|---:|---:|---:|---:|
{table}

Integrated storage changes the complete temperature trajectory by at most0.175502C and moisture by0.000716517m3/m3 relative to fixed storage. Refining its hydraulic table600→2400 changes temperature by at most0.010289C and moisture by0.000025427m3/m3. The combined maximum temperature change is0.173400C. These small effects do not explain the remaining systematic temperature underprediction,slow modeled drying or delayed rewetting. The minor score improvements are not a basis for choosing physical parameters.

Drying recovery uses the initial-to-minimum moisture drop through648h;observed drop is0.11193845m3/m3. It is not the nearly zero net change between0 and840h after rainfall. Rewetting amplitudes,predicted and observed,are separately recorded. Whole-trajectory moisture errors remain material even when an endpoint drying percentage is favorable. All failed/incomplete-prefix metrics remain excluded from complete-window comparisons.

## Numerical and source verification

Final production/source verification remains337 passing live tests;no physical source changed during these three runs. Sources and seven material/experiment inputs match each original request exactly;all97 previously frozen material/model/scaler/prediction inputs remain unchanged. Analytical score/mask and incomplete/refused-case gates were separately verified by synthetic fixtures in scoring_verification,which are not research cases.

The reported maximum assessment-step relative water defects across the controls are{max(d['max_mass_relative'] for d in cases.values()):.6g};maximum absolute global energy defect is{max(d['max_step_energy_defect_J_m'] for d in cases.values()):.6g}J/m. These extrema cover t>=0,including saved prefix accumulators. Warm-up guards were also enforced,but the original runner did not retain warm-up extrema;the historical 'Complete run' budget label must not be read as a saved936h maximum. No guard or convergence threshold was weakened. Conservation is numerical verification,not validation of physical closures or observables.

## Exposure to unmeasured constitutive regions

The accepted24h states were read without rerunning the solver. Geometry,grid,material-table and water-option signatures match the reconstructed model;theta/head consistency uses the original2e-10 tolerance. Model finite-volume weights,not cell counts,define exposure. Thirty-six states per control cover0–840h. These are sampled volumes/liquid storage,not heat-flux attribution or a bound on intermediate unsaved states.

At648h the entire modeled moisture-probe volume is below the measured sandK range(0.0584–0.1325m3/m3). In the fixed control,the maximum sampled whole-domain volume below that range is about0.996%,while up to46.485% lies above it. Whole-domain averages therefore conceal strong local dry-range dependence. Some modeled cells also enter the assumed dry retention tail andK floor;their actual volumes are tabulated. No sampled thermal wet-support violation occurs. The modeled probe can spend substantial volume within interpolated thermal-curve gaps;this is exposed separately for raw and processed gaps. Do not infer that a small support-exposure volume contributes little to cable thermal resistance.

Saved-state figures show the full modeled temperature/moisture fields at648h and840h for integrated2400. The field plots are model reconstructions with the original assumed initialization,not measured fields or prospective forecasts. Matched comparisons do not establish independent spatial/angular/timestep convergence. Existing fine historical runs retain their own versions;they are not silently relabelled as these new controls.

## Additional bounded material checks

The actual productionVG continuation,which is different from the exploratoryPDI fit,was checked over original and expanded parameter boxes with four starts each for all four materials. All original K tables were reconstructed bitwise exactly. The largest resulting table change is0.000154853log10K(about0.036%),with fit-RMS improvements under8e-11. The tested original bounds are inactive;their limits are not demonstrated as the cause of major current errors. Missing dry-range data and the source fit's limited adequacy remain unresolved. See constitutive_resolution/production_bounds_v1.

Thermal-source processing was also screened independently:raw unique-theta interpolation and bin widths.0025/.005/.01 retain identical original endpoints. The current.005 curves reproduce bitwise. Across the full raw thermal ranges,raw-versus-current maximum relative conductivity changes are2.334%(sand),6.479%(silt),0.819%(loam),4.730%(FBF). Those full-source ranges may extend above assigned hydraulic porosity. On actual accepted sand states,the raw-versus-current maximum is2.318%;inside the modeled probe it is2.125%. These are direct material-relation differences,not recomputed coupled temperatures or confidence intervals. Binning remains an exposed material-processing assumption;no width is selected from cable error. See thermal_curve_processing/probe_v1.

## Adoption and remaining work

Keep integrated sensible enthalpy and2400-node controls available as explicit verified study options. Historical defaults/profiles stay versioned;no universal material assignment or release promotion is asserted here. Source support,missing-K refusal,material scope and corrected0.5 capillary diagnostics remain adopted in their previously stated scopes. The exploratoryPDI alternative remains unintegrated;its loam saturated scale is not physically identified. No physical parameter was fitted to these cable scores.

Next bounded work:complete a same-source fine spatial/angular/surface reference with recoverable warm-up;then test consequential thermal-curve processing through the coupled assessment interface. Reconcile conductivity measurement convention,bulk-versus-laboratory sample pairing,dry-rangeK,material-specific liquid/vapour closures and native-site properties. Pierre remains unsupported for site-specific assessment. Silt/loam and boundary/prehistory limitations are preserved. No GRU retraining,UI work,main merge or journal-readiness claim.

## Reproduction

Use the archived exact sources,Python3.12 and one BLAS/OpenMP thread. All completed controls skip on matching-source resume;do not restart them. Regenerate analysis with consolidate_drying_exposure.py --out <NEW_ANALYSIS_DIRECTORY>. drying_constitutive_exposure.py reads accepted state generations only. NumPy's trapz deprecation warning is preserved;its sampled trapezoidal integral is not an exact all-step exposure history. REQUEST.json,completed receipts,source/input hashes,analysis source copies and ARTIFACT_MANIFEST.json provide the reproducibility chain.
'''
(base/'DRYING_EXPOSURE_RESULTS.md').write_text(report,encoding='utf8')
# Preserve the exact postprocessing source and supplement original requests
# with an explicit analysis-time input identity check,without rewriting them.
for name in ['drying_constitutive_exposure','consolidate_drying_exposure','production_vg_bounds_probe','thermal_curve_processing_probe','finalize_drying_exposure']:
    p=ROOT/f'soilsens/scripts/{name}.py';target=out/'analysis_sources'/p.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
(out/'SOURCE_INPUT_VERIFIED.json').write_text(json.dumps(dict(inputs=input_checks,prior_frozen_inputs=len(inputs),
    all_source_bound_requests_match=True,assessment_only_budget_scope=True,all_controls_completed=True),indent=2)+'\n')
proof=dict(complete_controls=3,all_requested_end_h=840.,tests=337,frozen_inputs_unchanged=len(inputs),
    complete_comparison='comparison_complete_v1',support_exposure='support_exposure_v1',report_sha256=sha(base/'DRYING_EXPOSURE_RESULTS.md'))
(out/'VERIFIED.json').write_text(json.dumps(proof,indent=2)+'\n')
status='''All three840h C029/C014 controls are COMPLETE and source-verified. Sheath MAE:fixed6007.387920C,integrated6007.294076C,integrated24007.297570C;drying recovery77.9419→78.2498%. Maximum table-refinement trajectory effect0.010289C;integrated-storage effect0.175502C. Remaining systematic bias and rewetting error are not resolved. Read stage2/drying_exposure/DRYING_EXPOSURE_RESULTS.md;do not restart completed runs.337 live tests remain verified and97 frozen inputs unchanged.

Constitutive exposure is now quantified from36 accepted states per control:at648h the full modeled probe volume is below measuredK support. ProductionVG bounds/start effects are tiny in the tested boxes;thermal-source binning changes the direct sand relation by up to2.318%on accepted states. These are separately scoped diagnostics,not independent validation or uncertainty intervals. Next:source-isolated fine reference with warm-up recovery and coupled material-processing controls. Stage2 remains OPEN;no final freeze or main/UI changes.'''
p=ROOT/'RESEARCH_PROGRESS.md';s=p.read_text();title='# Corrective research progress';p.write_text(title+'\n\n## Complete840h controls and material exposure\n\n'+status+'\n\n'+s[len(title):].lstrip(),encoding='utf8')
def append(rel,title,text):p=ROOT/rel;p.write_text(p.read_text()+'\n\n'+title+'\n\n'+text+'\n',encoding='utf8')
append('SCIENTIFIC_DECISIONS.md','## CR-D018 — Complete exposure bounds numerical effects;retained physical limitations',status)
append('CORRECTIVE_RESEARCH_PLAN.md','## Complete severe-drying exposure',status)
p=ROOT/'CORRECTIVE_RESEARCH_PLAN.md';s=p.read_text();s='\n'.join('|2|Material characterization,Pierre,conductivity convention,hydraulic/thermal support|Open:337 tests;3 complete840h controls;source exposure andVG/thermal-processing sensitivities quantified;fine reference,independent characterization and material-law transfer remain|' if line.startswith('|2|') else line for line in s.splitlines());p.write_text(s+'\n')
for rel in ['soilsens/PROGRESS.md','soilsens/V4_TRACEABILITY.md']:append(rel,'## Corrective Stage2:completed840h matched controls',status)
p=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv';rows=list(csv.DictReader(p.open(encoding='utf8',newline='')));fields=list(rows[0]);assert len(rows)==86
for row in rows:
    if row['id']=='C014':row.update(revalidation_status='337 tests;9 earlier full material controls;3 complete840h controls;productionVG bounds/starts and support exposure verified',
        demonstrated_consequence='840h600→2400 changes temperature at most0.010289C;production-fit box/start changes K tables at most0.000154853log10K.',
        disposition='Explicit controls verified;tested fit bounds inactive;full reference spatial/angular and broader material applicability unresolved',
        artifacts='soilsens/results/corrective_research/stage2/drying_exposure/DRYING_EXPOSURE_RESULTS.md')
    if row['id']=='C029':row.update(revalidation_status='337 tests;earlier6 capacity controls;3 complete840h comparisons;all guards retained',
        demonstrated_consequence='Full840h integrated-storage maximum sheath effect0.175502C;full MAE7.387920→7.294076C;major systematic bias remains.',
        artifacts='soilsens/results/corrective_research/stage2/drying_exposure/DRYING_EXPOSURE_RESULTS.md')
    if row['id'] in ['C009','C010','C017']:row['revalidation_status']+=';actual840h saved-state support/floor/tail exposure quantified'
    if row['id'] in ['C055','C056']:row.update(revalidation_status=row['revalidation_status']+';raw/.0025/.005/.01 direct processing probe;exact default identity and accepted-sand-state exposure',
        remaining_uncertainty='Processing/endpoints are explicit;coupled temperature consequences of interior binning,sparse interpolation and source measurement convention remain open.')
with p.open('w',encoding='utf8',newline='') as f:w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows)
p=stage/'MECHANISM_HYPOTHESIS_REGISTER.csv';rows=list(csv.DictReader(p.open(encoding='utf8',newline='')));fields=list(rows[0])
for row in rows:
    if row['id']=='H-C029':row.update(status='Complete840h exposure;effect bounded in tested sand configuration',evidence='Maximum trajectory effect0.175502C;MAE improvement0.093844C;major underprediction unresolved')
    if row['id']=='H-C014':row.update(status='Complete840h table comparison;fine spatial/angular reference remains',evidence='Maximum600→2400 trajectory effect0.010289C;not a cure for systematic underprediction')
with p.open('w',encoding='utf8',newline='') as f:w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows)
p=stage/'CURRENT_IMPLEMENTED_CONFIGURATION.json';obj=json.loads(p.read_text());obj['verification']='337 live tests;3 completed840h controls;source support exposure;97 frozen inputs unchanged'
obj['full_drying_controls']='drying_exposure/DRYING_EXPOSURE_RESULTS.md';obj['current_research_scope']='Stage2 open;840h storage/table controls complete at4mm/8sectors/20mm maximum vertical spacing. Same-source fine-reference verification remains.';p.write_text(json.dumps(obj,indent=2)+'\n')
p=ROOT/'.gitattributes';s=p.read_text()
for name in ['production_vg_bounds_probe','drying_constitutive_exposure','thermal_curve_processing_probe','finalize_drying_exposure']:
    line=f'soilsens/scripts/{name}.py -text whitespace=cr-at-eol'
    if line not in s.splitlines():s+=line+'\n'
line='soilsens/results/corrective_research/stage2/thermal_curve_processing/** -text whitespace=cr-at-eol'
if line not in s.splitlines():s+=line+'\n'
p.write_text(s)
p=ROOT/'.gitignore';s=p.read_text();line='soilsens/results/corrective_research/stage2/drying_exposure/full_v1/*/worker.lock'
if line not in s.splitlines():s+='\n# Runtime OS locks contain no scientific result/state.\n'+line+'\n'
p.write_text(s)
files=[dict(path=p.relative_to(base).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(base.rglob('*')) if p.is_file() and p.name not in ['ARTIFACT_MANIFEST.json','worker.lock']]
manifest=base/'ARTIFACT_MANIFEST.json';manifest.write_text(json.dumps(dict(files=files,file_count=len(files),scope='Terminal coarse840h substage;runtime lockfiles excluded;earlier numbered checkpoint manifests remain untouched.'),indent=2)+'\n')
p=ROOT/'EVIDENCE_MANIFEST.json';obj=json.loads(p.read_text());item=obj['stages']['2'];item['status']='337_tests_three840h_controls_complete_material_stage_open';item['drying_exposure'].update(status='three_of_three_complete',report='soilsens/results/corrective_research/stage2/drying_exposure/DRYING_EXPOSURE_RESULTS.md',
    final_artifact_manifest_sha256=sha(manifest),final_artifact_files=len(files));item['production_bounds']='soilsens/results/corrective_research/stage2/constitutive_resolution/production_bounds_v1/VERIFICATION.json';item['thermal_processing']='soilsens/results/corrective_research/stage2/thermal_curve_processing/probe_v1/VERIFIED.json';p.write_text(json.dumps(obj,indent=2)+'\n')
print('FINALIZED3 complete840h controls;',len(files),'artifacts;337 tests;Stage2OPEN')
