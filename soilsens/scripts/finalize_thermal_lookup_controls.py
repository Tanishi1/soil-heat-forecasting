"""Freeze complete material controls and both active840h numerical-version checkpoints."""
from pathlib import Path
import csv,hashlib,json,shutil
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];stage=ROOT/'soilsens/results/corrective_research/stage2';base=stage/'thermal_curve_processing'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
oldrequest=json.loads((base/'full_v2/REQUESTED_CAMPAIGN.json').read_text());newrequest=json.loads((base/'full_v3_exact/REQUESTED_CAMPAIGN.json').read_text())
assert oldrequest['jobs']==newrequest['jobs'] and oldrequest['input_sha256']==newrequest['input_sha256']
for request,folder in [(oldrequest,base/'full_v2'),(newrequest,base/'full_v3_exact')]:
    for rel,digest in request['source_sha256'].items():assert sha(folder/'executed_sources'/rel)==digest
    for rel,digest in request['input_sha256'].items():assert sha(ROOT/rel)==digest
out=base/'completed_source_exact';out.mkdir(exist_ok=False);rows=[];bindings={}
for job in newrequest['jobs']:
    old=base/'full_v2'/job['id'];new=base/'full_v3_exact'/job['id']
    for folder in [old,new]:
        result=json.loads((folder/'COMPLETED.json').read_text());assert result['status']=='ok' and result['completed_h']==72.
        for name in ['COMPLETED.json','request.json','trajectory.csv','warmup.csv']:
            bindings[(folder/name).relative_to(ROOT).as_posix()]=sha(folder/name)
    oldcfg=json.loads((old/'request.json').read_text())['config'];newcfg=json.loads((new/'request.json').read_text())['config'];assert oldcfg==newcfg
    a=pd.read_csv(old/'trajectory.csv');b=pd.read_csv(new/'trajectory.csv');np.testing.assert_array_equal(a.t_h,b.t_h)
    assert a.t_h.iloc[0]==0. and a.t_h.iloc[-1]==72.
    dT=(b.T_conductor_max_C-a.T_conductor_max_C).to_numpy();dt=np.diff(a.t_h)
    history_old=pd.read_csv(old/'warmup.csv');history_new=pd.read_csv(new/'warmup.csv');np.testing.assert_array_equal(history_old.t_h,history_new.t_h)
    rows.append(dict(material=job['material'],processing=job['processing'],peak_legacy_C=float(a.T_conductor_max_C.max()),peak_exact_C=float(b.T_conductor_max_C.max()),
        peak_difference_C=float(b.T_conductor_max_C.max()-a.T_conductor_max_C.max()),max_abs_temperature_difference_C=float(abs(dT).max()),
        time_weighted_RMS_temperature_difference_C=float(np.sqrt(np.sum(dt*(dT[:-1]**2+dT[:-1]*dT[1:]+dT[1:]**2)/3.)/72.)),
        max_abs_near_theta_difference=float(abs(b.theta_near_cable_mean-a.theta_near_cable_mean).max()),
        max_abs_warm_temperature_difference_C=float(abs(history_new.T_conductor_max_C-history_old.T_conductor_max_C).max()),
        matched_complete_assessment_h=72.,warmup_h=96.,physical_configurations_identical=True))
table=pd.DataFrame(rows);table.to_csv(out/'EXACT_VS_LEGACY_LOOKUP_DIFFERENCES.csv',index=False)
paired=pd.read_csv(base/'comparison_v3_exact/MATCHED_PROCESSING_DIFFERENCES.csv');paired.to_csv(out/'SOURCE_EXACT_PROCESSING_DIFFERENCES.csv',index=False)
proof=json.loads((base/'comparison_v3_exact/VERIFIED.json').read_text());assert proof['successes']==6 and proof['numerical_correction_mode']
reference=stage/'drying_reference';oldcp=reference/'checkpoint_004';newcp=reference/'exact_lookup_v2/checkpoint_002'
for folder in [oldcp,newcp]:
    for item in json.loads((folder/'ARTIFACT_MANIFEST.json').read_text())['files']:assert sha(folder/item['path'])==item['sha256']
oldaccepted=json.loads((oldcp/'CHECKPOINT.json').read_text())['accepted'];newaccepted=json.loads((newcp/'CHECKPOINT.json').read_text())['accepted']
max_change=float(table.max_abs_temperature_difference_C.max());theta_change=float(table.max_abs_near_theta_difference.max())
newwarm=next(row['t_h'] for row in newaccepted if row['phase']=='warm_journal');oldfuture=next(row['t_h'] for row in oldaccepted if row['phase']=='future_journal')
status=f'''All12 matched96h+72h electrical controls are COMPLETE:two thermal source-processing methods across sand,silt,loam under both old and source-exact lookup. The accepted source-exact numerical correction changes a complete72h conductor trajectory by at most{max_change:.9g}C and near-cable moisture by at most{theta_change:.9g}m3/m3 within these controls. This is a small numerical correction,not an explanation or experimental validation of Darmstadt discrepancies.

368 full-suite tests,24 zero-discrepancy source-relation probes and8 real runner smokes remain verified. The final source-exact raw-minus-binned peak changes are+0.031726C(sand),+0.001679C(silt),+0.008694C(loam). No processing option is selected from these cable outputs;historical0.005 binning remains an exposed assumption. Material-specific hydraulic closures and all acceptance guards are preserved. All97 frozen numerical inputs remain unchanged;GRU weights/scalers/predictions are not retrained or replaced.

Two separately source-frozen840h runs are ACTIVE. Original fine numerical control:complete96h warm-up and accepted assessment{oldfuture:g}h in checkpoint_004. Source-exact fine replay:accepted thermal prehistory t={newwarm:g}h({newwarm+96.:g}/96h) in exact_lookup_v2/checkpoint_002. These are captured durable times,not live in-memory times;do not score them as complete840h runs or mix their states. The new replay freezes85 source/input files at1fa8acca;its RUN_AND_RESUME.md gives the exact command. Both preserve accepted24h journal generations automatically;resume only if the corresponding worker has exited. Stage2 remains OPEN;loam/silt material consistency,Pierre,measurement convention,prehistory and rainfall/front discrepancies are unresolved. No main merge or UI changes.'''
report='''# Complete matched thermal-curve and lookup controls

'''+status+'\n\n'+'```text\n'+table.to_string(index=False)+'\n```'+'''

The pre-correction binned trajectories exactly reproduce all columns of their earlier archived controls. The corrected-version comparison deliberately reports changed numerical values,with identical configurations,forcing,initialization windows and timestamps. The constitutive-law relation is now represented exactly;nonlinear Johansen/capacity paths remain separately documented. These are one hypothetical installation/environment case per material with controlled variations,not12 independent experimental observations or additional matched ampacity-rating groups. No observed cable-temperature error is scored here.

`comparison_v3_exact` contains final source-exact processing curves/tables;`comparison_v2` retains the prior numerical version. The producer and consolidator hashes,source copies,all12 trajectories,negative launches and failing-before-correction tests remain archived. Read EXACT_LOOKUP_RESULTS.md for numerical justification and the root progress/traceability files for outstanding Stage2 work. Source/processing choices remain separate from measurement-temperature and material-identification uncertainties.
'''
(base/'COMPLETE_THERMAL_CONTROLS.md').write_text(report,encoding='utf8')
(out/'VERIFIED.json').write_text(json.dumps(dict(full_controls=12,source_exact_controls=6,tests=368,maximum_lookup_change_C=max_change,maximum_lookup_theta_change=theta_change,
    unchanged_physical_configs=True,source_binding_verified=True,source_results=bindings,consolidator_sha256=sha(Path(__file__)),old_fine_captured=oldaccepted,new_fine_captured=newaccepted,
    interpretation='Complete matched numerical/processing controls;two840h physical revalidations active;no independent field-validation or final freeze.'),indent=2)+'\n')
p=ROOT/'RESEARCH_PROGRESS.md';s=p.read_text();title='# Corrective research progress';p.write_text(title+'\n\n## Complete source-exact controls;two active840h revalidations\n\n'+status+'\n\n'+s[len(title):].lstrip(),encoding='utf8')
for rel,title in [('CORRECTIVE_RESEARCH_PLAN.md','## Full material controls complete;840h paired revalidation active'),('SCIENTIFIC_DECISIONS.md','## CR-D022 — Retain source-exact lookup and bound its matched engineering effect'),('soilsens/PROGRESS.md','## Stage2 source-exact complete material controls'),('soilsens/V4_TRACEABILITY.md','## Stage2 source-exact complete material controls')]:
    p=ROOT/rel;p.write_text(p.read_text()+'\n\n'+title+'\n\n'+status+'\n',encoding='utf8')
for rel in ['EXACT_LOOKUP_RESULTS.md','THERMAL_PROCESSING_RESULTS.md']:
    p=base/rel;p.write_text('## Latest terminal-control checkpoint\n\nAll12 material controls are now complete;read COMPLETE_THERMAL_CONTROLS.md. Both840h replays remain active with separate numerical-version provenance. The records below describe their earlier capture times.\n\n'+p.read_text(),encoding='utf8')
p=ROOT/'EVIDENCE_MANIFEST.json';obj=json.loads(p.read_text());item=obj['stages']['2'];item['status']='368_tests_12_material_controls_complete_two_source_frozen840h_revalidations_active_stage2_open'
item['thermal_processing'].update(status='12_full_controls_complete_840h_pair_active',final_control_report=(base/'COMPLETE_THERMAL_CONTROLS.md').relative_to(ROOT).as_posix(),completed_controls=12,corrected_controls=6,maximum_lookup_trajectory_change_C=max_change,corrected_controls_at_capture=json.loads((base/'full_v3_exact/LIVE_STATUS.json').read_text()))
item['fine_reference'].update(checkpoint=(oldcp/'CHECKPOINT.json').relative_to(ROOT).as_posix(),accepted=oldaccepted)
item['source_exact_fine_reference']=dict(status='active',source_manifest=(reference/'exact_lookup_v2/FROZEN_PROJECT_MANIFEST.json').relative_to(ROOT).as_posix(),source_manifest_sha256=sha(reference/'exact_lookup_v2/FROZEN_PROJECT_MANIFEST.json'),checkpoint=(newcp/'CHECKPOINT.json').relative_to(ROOT).as_posix(),accepted=newaccepted,resume=(reference/'exact_lookup_v2/RUN_AND_RESUME.md').relative_to(ROOT).as_posix())
p.write_text(json.dumps(obj,indent=2)+'\n')
p=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv'
with p.open(newline='',encoding='utf8') as f:reader=csv.DictReader(f);records=list(reader);fields=reader.fieldnames
assert len(records)==86 and len({r['id'] for r in records})==86
for row in records:
    if row['id'] in ['C055','C057']:row['revalidation_status']=f'368 tests;12 complete96+72h material controls;24 exact relation probes;8 runner smokes;lookup trajectory change<={max_change:.9g}C;separate full840h replay active'
    if row['id']=='C055':row['disposition']='Retain exposed historical binning;raw alternative verified,not promoted from cable scores'
with p.open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(records)
p=stage/'CURRENT_IMPLEMENTED_CONFIGURATION.json';obj=json.loads(p.read_text());obj['verification']='368 tests;12 complete material controls;24 exact relation probes;8 runner smokes;97 immutable inputs;two840h revalidations active';obj['property_lookup']['matched_maximum_temperature_effect_C']=max_change;obj['thermal_curve_processing']['full_controls']='12 complete across two numerical versions;see COMPLETE_THERMAL_CONTROLS.md';p.write_text(json.dumps(obj,indent=2)+'\n')
print(table.to_string(index=False));print('COMPLETE12_CONTROLS;max_lookup_temperature_change_C',max_change,'old_fine',oldfuture,'new_warm',newwarm)
