"""Create the immutable Stage-0 reference and resumable correction records."""
from pathlib import Path
import csv, datetime, gzip, hashlib, json, shutil, subprocess, sys

ROOT=Path(sys.argv[1]).resolve()
OUT=ROOT/'soilsens/results/corrective_research/stage0'
OUT.mkdir(parents=True,exist_ok=True)
def git(*args): return subprocess.check_output(['git',*args],cwd=ROOT).decode('utf8').strip()
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
    return h.hexdigest()
def dump(p,obj):p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
assert git('branch','--show-current')=='codex/corrective-research'
assert not git('status','--porcelain'), 'Freeze requires a clean source tree'
head=git('rev-parse','HEAD')
tracked=subprocess.check_output(['git','ls-files','--stage','-z'],cwd=ROOT)
with gzip.open(OUT/'PRE_CORRECTION_GIT_INDEX.txt.gz','wb') as f:f.write(tracked)
frozen=[]
patterns=['soilsens/src/**/*.py','soilsens/tests/**/*.py','proposal/code/07_local_ground_model/*.py',
 'soilsens/scripts/*.py','soilsens/models/verified/registry.json','soilsens/models/cache*/scaler.pkl',
 'soilsens/results/framework_20261217/training/*/model.pt',
 'soilsens/results/framework_20261217/training/*/latest.pt',
 'soilsens/results/framework_20261217/training/*/pred_*.npz',
 'soilsens/results/final_design_20261218/*.json','soilsens/results/final_design_20261218/*.csv',
 'SoilSens_Ampacity_Dataset/**/*.csv']
for p in sorted({p for pat in patterns for p in ROOT.glob(pat) if p.is_file()}):
    frozen.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
request=Path(r'C:\Users\jtani\.codex\attachments\762ee585-756e-4b6c-9720-42bde1037f6f\Pasted text.txt')
shutil.copyfile(request,OUT/'USER_REQUEST.txt')
v4=Path(r'C:\Users\jtani\Downloads\SoilSens_Project_Synthesis_V4_Updated.pdf')
shutil.copyfile(v4,OUT/'SoilSens_Project_Synthesis_V4_Updated.pdf')
manifest=dict(schema='soilsens.corrective.reference.v1',frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
 reference_commit=head,reference_tree=git('rev-parse','HEAD^{tree}'),new_branch=git('branch','--show-current'),
 preserved_refs={b:git('rev-parse',b) for b in ['main','origin/main','codex/physics-audit-corrections','UI']},
 git_index=dict(path='PRE_CORRECTION_GIT_INDEX.txt.gz',sha256=sha(OUT/'PRE_CORRECTION_GIT_INDEX.txt.gz'),
 scope='All tracked files bound by original Git object IDs; critical working bytes additionally SHA256-bound below.'),
 v4=dict(path='SoilSens_Project_Synthesis_V4_Updated.pdf',sha256=sha(v4)),
 request=dict(path='USER_REQUEST.txt',sha256=sha(request)),critical_files=frozen,
 forecasts=dict(reference='GRUr; selected GRUr_V4 seed20260003',actual_weight_epoch=28,historical_reported_epoch=36,
  retraining='Not required for electrical, property support, metadata or aggregation corrections.'),
 journal_policy='Exact source/request/state identity retained. Old journals are historical and not resumed under corrected source; new output/journal directories required.',
 physical_reference='soilsens/results/final_design_20261218/RECOMMENDED_CONFIGURATIONS.json',
 experimental_population='Final_Engineering_Register.csv plus complete failure/refusal inventories retained; n=4 complete matched rating groups is not field validation.',
 main_reconciliation='soilsens/results/constants_audit_main_b6e31bc/MAIN_BRANCH_FOLLOWUP.md',
 compatibility='Original main environmental code reproduced; main local cable solver and historical model families are separate and not interchangeable.')
dump(OUT/'FROZEN_REFERENCE.json',manifest)
source=ROOT/'soilsens/results/constants_audit_9eef56c/evidence/CONSTANTS_REGISTER.csv'
rows=list(csv.DictReader(source.open(encoding='utf-8-sig',newline='')))
assert [r['id'] for r in rows]==[f'C{i:03}' for i in range(1,87)]
def classify(n):
    if n in (30,57):return 'Confirmed implementation defect'
    if n==67:return 'Confirmed reporting or provenance defect'
    if n in (3,54,83,84,85,86):return 'Historical-only or inactive issue; Unresolved evidence gap'
    if n in (1,20,31,36,48):return 'Measured or well-established physical property; Weakly identified material or environmental assumption'
    if n in (7,8,18,19,21,22,32,33,35):return 'Literature-supported empirical formulation; Unresolved evidence gap'
    if n in (9,10,11,12,15,16):return 'Unsupported extrapolation; Unresolved evidence gap'
    if n in (13,14,17,38,39,40,41,42,43,45,46,47,49,50,51,52,53,55,56,75):return 'Numerical approximation requiring convergence assessment'
    if 58<=n<=80:return 'Statistical or experimental design choice; Unresolved evidence gap'
    return 'Weakly identified material or environmental assumption; Unresolved evidence gap'
def stage(n):
    if n in (30,57,67):return 1
    if n<=22 or n in (29,33,34,55,56,84):return 2
    if 23<=n<=38 or n in (44,81,82):return 3
    if 39<=n<=54 or n==75:return 4
    if n in (83,78,79):return 7
    if n in (85,86):return 9
    return 6
fields=['id','source_location','original_choice','classification','classification_evidence','demonstrated_consequence',
 'proposed_action','experiments_required','acceptance_criteria','stage','implementation_status','revalidation_status',
 'disposition','scientific_interpretation','remaining_uncertainty','commit','artifacts']
with (ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv').open('w',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
    for r in rows:
        n=int(r['id'][1:]);w.writerow(dict(id=r['id'],source_location=f"{r['path']}:{r['line']}",original_choice=r['values'],
         classification=classify(n),classification_evidence=r['judgment'],demonstrated_consequence=r['result_impact'],
         proposed_action=r['next_action'],experiments_required=r['next_action'],
         acceptance_criteria='Item-specific evidence for proposed action; preserved historical artifacts; no observation clipping, evaluation-set tuning or relaxed guards.',
         stage=stage(n),implementation_status='Not changed in corrective research',revalidation_status='Existing audit evidence retained; corrective revalidation pending',
         disposition='Unresolved',scientific_interpretation=r['judgment'],remaining_uncertainty=r['next_action'],commit=head,
         artifacts='soilsens/results/constants_audit_9eef56c/evidence/CONSTANTS_REGISTER.csv'))
(ROOT/'CORRECTIVE_RESEARCH_PLAN.md').write_text('''# Corrective research program

The governing request is preserved in `soilsens/results/corrective_research/stage0/USER_REQUEST.txt`. Work proceeds on `codex/corrective-research`; main, UI and the prior correction branch remain preserved. The scientific reference is the exact pre-correction tree, not an assertion that all of its assumptions are established.

|Stage|Deliverable|Current status|
|---|---|---|
|0|Freeze reference, reconcile branches, inventory all 86 findings|Reference frozen; baseline verification pending|
|1|Copper reference, exact thermal support, accepted-state metadata, genuine ensemble scoring|Next; no retraining required|
|2|Material characterization, Pierre, conductivity convention, hydraulic/thermal support|Pending source reconciliation and controlled research|
|3|Boundary, initialization and installation physics|Pending; historical sensitivities retained|
|4|Constitutive, numerical and guarded-search verification|Existing scope preserved; targeted extensions pending|
|5|Darmstadt and independent experimental evidence|Historical reconstruction preserved; loam/silt unresolved|
|6|Environmental/forecasting rigor, population and statistics|Frozen GRUr reference; new training only for a justified changed hypothesis|
|7|Matched engineering and uncertainty propagation|Pending adoption of corrected reference|
|8|Primary literature, differentiation and journal suitability|Pending structured review|
|9|Manuscript evidence and backend handover|Pending; UI excluded|

## Execution gates

Every correction needs a failing/analytical case, controlled implementation, numerical verification, affected-result classification and immutable old evidence. Expensive campaigns require a recorded cost/value estimate and restart checkpoints. Old source-bound journals cannot migrate silently. New outputs use new directories. Completed stages receive commits; scientific promotion requires justification and applicability, not lower MAE. All C001–C086 remain in the resolution register, including blocked or inactive findings.

## Immediate bounded campaign

Stage-0 SHA256/reference capture and baseline tests are read-only, estimated minutes and <20 MB new artifacts. Stage-1 unit tests and stored-prediction rescoring require minutes and no retraining; checkpoint identity scans require sequential I/O, not optimization. Matched 72 h screening copper replays cost about 1–4 minutes each from prior audit timings. Current-search cost must be measured/estimated from candidate cost before launch; use independent directories and source-bound accepted-state journals.
''',encoding='utf8')
(ROOT/'RESEARCH_PROGRESS.md').write_text(f'''# Corrective research progress

## Resume checkpoint

- Branch: `codex/corrective-research` from `{head}`.
- Stage 0 reference: `soilsens/results/corrective_research/stage0/FROZEN_REFERENCE.json`.
- All 86 original findings imported with original judgments and consequences; no uncertain item is marked resolved merely because it was catalogued.
- Existing main, correction and UI refs preserved. No scientific code changed during freeze.
- Selected GRUr V4 tensors are epoch 28; historical metadata says 36. Preserve tensors and repair metadata by versioned correction.
- Next: verify original 233-test gate, implement and revalidate C030/C057/C067 and historical ensemble reporting in new artifact directories.
- Do not run old final-design controllers against new sources or overwrite frozen results.

## Scope and blockers

The 840 h sand reconstruction and previous convergence results remain historical, configuration-specific evidence. Large loam errors, smaller silt discrepancies, conductivity measurement convention, site characterization (including Pierre), surface wetting-front convergence and small matched rating sample remain unresolved. No journal-readiness claim is made.
''',encoding='utf8')
(ROOT/'SCIENTIFIC_DECISIONS.md').write_text('''# Scientific decisions

## CR-D001 — Preserve and freeze before correcting

Adopted: the previous exact correction tree, registered GRUr weights/scalers/predictions and historical main results are the pre-correction reference. This is a provenance decision, not validation of uncertain physical assumptions. See Stage-0 manifest and all-file Git inventory.

## CR-D002 — Fix confirmed defects before introducing new formulations

Accepted for implementation: C030 reference-consistent copper resistance, C057 exact physical support without interpolation across unsupported intervals, C067 actual threshold-accepted model-selection metadata and historical ensemble aggregation. Copper correction does not imply an aluminium correction. Metadata repair does not change weights or require training. Corrected results will be versioned separately.

## CR-D003 — No silent journal migration

Old simulations remain bound to their executed source and requests. Reuse completed evidence only when unaffected and explicitly justified; unfinished experiments require matching signatures. New scientific code uses new simulation/journal directories. No guard or acceptance tolerance is relaxed.
''',encoding='utf8')
dump(ROOT/'EVIDENCE_MANIFEST.json',dict(schema='soilsens.corrective.evidence.v1',reference_commit=head,
 reference_manifest='soilsens/results/corrective_research/stage0/FROZEN_REFERENCE.json',reference_manifest_sha256=sha(OUT/'FROZEN_REFERENCE.json'),
 stages={'0':dict(status='reference_frozen_baseline_verification_pending',path=OUT.relative_to(ROOT).as_posix()),'1':dict(status='pending')},
 historical_evidence='Preserved in original paths and reference Git index; not overwritten or silently relabelled as corrected results.'))
(ROOT/'soilsens/results/corrective_research/.gitattributes').write_text('** -text\n',encoding='utf8')
print(json.dumps(dict(frozen_critical_files=len(frozen),tracked_records=len(tracked.split(b'\0'))-1,findings=len(rows),commit=head),indent=2))
