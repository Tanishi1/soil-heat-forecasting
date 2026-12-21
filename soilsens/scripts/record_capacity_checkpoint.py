"""Record the verified C029 checkpoint; retain historical material evidence."""
from pathlib import Path
import csv,hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
base=ROOT/'soilsens/results/corrective_research/stage2/enthalpy_capacity'
assert json.loads((base/'comparison_v1/SUMMARY.json').read_text())['full_successes']==6
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def append(path,marker,text):
    p=ROOT/path;s=p.read_text(encoding='utf8')
    if marker in s:raise ValueError('Already recorded '+marker)
    p.write_text(s+'\n\n'+text+'\n',encoding='utf8')

for rel in ['soilsens/tests/test_integrated_capacity.py','soilsens/scripts/consolidate_capacity.py','soilsens/scripts/capacity_api_replay.py']:
    dest=base/'verification_sources'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/rel,dest)
path=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv';rows=list(csv.DictReader(path.open(encoding='utf8',newline='')));fields=list(rows[0])
row=next(r for r in rows if r['id']=='C029')
row.update(implementation_status='Integrated enthalpy explicitly implemented and service-enabled; historical defaults pinned',
    revalidation_status='276-test full suite;14 final targeted;6/6 full matched runs;API control;exact default replay',
    disposition='Numerically verified alternative; broader profile adoption pending',
    demonstrated_consequence='Full matched conductor trajectory change <=0.079933C; fine-grid Fairhope peak +0.024242C; default traces exactly reproduced.',
    scientific_interpretation='Integrates existing cs20/cs70 with actual water storage. Small effect in tested cases; does not resolve Darmstadt discrepancies.',
    remaining_uncertainty='Interpolation/endpoint holding, native characterization, experimental and integrated transfer remain open.',
    artifacts='soilsens/results/corrective_research/stage2/enthalpy_capacity/CAPACITY_RESULTS.md',commit='C029 enthalpy checkpoint in Git history; parent ea1816c0')
with path.open('w',encoding='utf8',newline='') as f:
    writer=csv.DictWriter(f,fields);writer.writeheader();writer.writerows(rows)
append('SCIENTIFIC_DECISIONS.md','CR-D010','''## CR-D010 — Integrate measured capacity as enthalpy

Implement C029 explicitly with the integral of existing cs20/cs70, preserving phase references, conservative transport and all guards.276 suite tests,14 final targeted checks, six complete electrical runs and a service replay pass. Effects below0.080C do not explain the large Darmstadt discrepancy. Keep historical v2 profiles/default evidence fixed; enable integrated studies and defer new reference-profile promotion to material/integrated revalidation. No fitting or forecasting retraining.''')
append('RESEARCH_PROGRESS.md','C029 continuation checkpoint','''## C029 continuation checkpoint

Temperature-dependent porous enthalpy is explicitly available through the coupled solver and assessment service. Historical v2 profiles/defaults remain fixed-reference.276 full-suite tests and14 final targeted checks pass. Six complete96h+72h matched runs and an API control completed. Fine-grid Fairhope peak89.069017→89.093259C; largest tested trajectory effect0.079933C. Three fixed-reference controls exactly reproduce archived C005T20 traces. Conservation guards are unchanged. See `stage2/enthalpy_capacity/CAPACITY_RESULTS.md` for tables, figures, sources and commands.

This supersedes the earlier unimplemented-storage status. Stage2 remains open: native characterization, dry-range constitutive properties and cable properties are not resolved here. The next bounded task is C016 missing-K fallback refusal. The capacity campaign is terminal, with all journals preserved. No model weights, main or UI changed.''')
p=ROOT/'CORRECTIVE_RESEARCH_PLAN.md';s=p.read_text().replace('C020/C021 reference comparisons recorded|','C020/C021 reference comparisons recorded; C029 implemented/verified with six full runs|');p.write_text(s)
for name in ['soilsens/PROGRESS.md','soilsens/V4_TRACEABILITY.md']:
    append(name,'Corrective Stage2 C029 checkpoint','''## Corrective Stage2 C029 checkpoint

Optional integrated porous enthalpy is verified and propagated through the assessment service; historical v2 profiles explicitly retain fixed-reference storage. [Six full matched runs and C029 results](results/corrective_research/stage2/enthalpy_capacity/CAPACITY_RESULTS.md) show complete-trajectory effects below0.080C.276 full-suite tests and14 final targeted checks pass. Stage2, material transfer and final research-release revalidation remain open.''')
p=ROOT/'soilsens/results/corrective_research/stage2/CURRENT_IMPLEMENTED_CONFIGURATION.json';obj=json.loads(p.read_text())
for value in obj['profiles'].values():value['heat_storage']='fixed_reference'
obj['available_verified_alternatives']=dict(integrated_capacity=dict(version='porous_integrated_cs20_70_v1',selector='heat_storage=integrated_capacity',
    promotion='Explicit study mode; historical v2 defaults preserved; broader material/integrated revalidation pending.',evidence='enthalpy_capacity/CAPACITY_RESULTS.md'))
obj['verification']='276 full-suite tests;14 final targeted;6 full matched runs;API control;3 exact default replays'
p.write_text(json.dumps(obj,indent=2)+'\n')
p=ROOT/'EVIDENCE_MANIFEST.json';obj=json.loads(p.read_text());obj['stages']['2']['status']='C029_verified_six_runs_material_stage_open'
obj['stages']['2']['capacity']=dict(report='soilsens/results/corrective_research/stage2/enthalpy_capacity/CAPACITY_RESULTS.md',report_sha256=sha(base/'CAPACITY_RESULTS.md'),
    campaign='soilsens/results/corrective_research/stage2/enthalpy_capacity/full_v1/REQUESTED_CAMPAIGN.json',full_successes=6)
p.write_text(json.dumps(obj,indent=2)+'\n')
p=ROOT/'.gitattributes';s=p.read_text()
for rel in ['soilsens/scripts/consolidate_capacity.py','soilsens/scripts/capacity_api_replay.py','soilsens/scripts/record_capacity_checkpoint.py']:
    s+=rel+' -text whitespace=cr-at-eol\n'
p.write_text(s)
files=[]
for p in sorted(base.rglob('*')):
    if p.is_file() and p.name!='CAPACITY_ARTIFACT_MANIFEST.json':files.append(dict(path=p.relative_to(base).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
(base/'CAPACITY_ARTIFACT_MANIFEST.json').write_text(json.dumps(dict(files=files,file_count=len(files),scope='C029 evidence only; old material-stage archive unchanged.'),indent=2)+'\n')
print('RECORDED',len(files),'artifacts')
