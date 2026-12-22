"""Back up immutable accepted generations of the isolated fine reference."""
from pathlib import Path
import hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2];base=ROOT/'soilsens/results/corrective_research/stage2/drying_reference';run=base/'full_v1';out=base/'checkpoint_001'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def copy(p,q):q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
assert not out.exists();assert '340 passed' in (base/'full_suite_v1.txt').read_text()
resume=json.loads((base/'PHASE_RESUME_VERIFIED.json').read_text());assert len(resume['results'])==2 and all(x['all_final_arrays_bitwise_equal'] for x in resume['results'])
manifest=json.loads((base/'FROZEN_PROJECT_MANIFEST.json').read_text())
for row in manifest['files']:assert sha(base/'execution_tree_v1'/row['path'])==row['sha256'],row['path']
request=json.loads((run/'REQUEST.json').read_text())
for rel,value in request['source_sha256'].items():assert sha(base/'execution_tree_v1'/rel)==value
for rel,value in request['input_sha256'].items():assert sha(base/'execution_tree_v1'/rel)==value
pointers=[]
for phase in ['warm_journal','future_journal']:
    folder=run/phase
    if not folder.exists():continue
    copy(folder/'identity.json',out/phase/'identity.json')
    for pointer in folder.rglob('latest.json'):
        saved=json.loads(pointer.read_text());target=out/phase/pointer.parent.name
        for key,digest in [('state','state_sha256'),('rows','rows_sha256')]:
            source=pointer.parent/saved[key];assert sha(source)==saved[digest];copy(source,target/saved[key])
        (target/'latest.json').write_text(json.dumps(saved,indent=2)+'\n')
        pointers.append(dict(phase=phase,t_h=saved['t_h'],complete=saved['complete'],state_sha256=saved['state_sha256']))
assert pointers
for name in ['REQUEST.json','APPLIED_CONFIG.json','LIVE_STATUS.json']:
    copy(run/name,out/name)
readme='''# Isolated same-source fine reference:active

The three coarse840h controls are complete and pushed atdc212ce1. This is the remaining joint spatial/angular/surface reference for the integrated-capacity/2400-node model:2mm cable spacing,10mm maximum vertical spacing,32sectors,.25h requested steps,96h thermal-only prehistory and840h assessment. Original weather,RMS electrical loading,20C conductivity-reference andRa25 demand scenarios are unchanged. No physical parameter is selected from cable error. This is not independent field or prospective-forecast validation.

Estimated cost2–6CPUh,one numerical worker,up to2GB state/history storage. The complete85-file execution_tree_v1 contains copied source and requireddata,with exact hashes in FROZEN_PROJECT_MANIFEST.json. It does not link to the live checkout. Module-origin checks verify that numerical code is loaded from that tree;source/input identity is checked before and after execution. Subsequent master-tree edits cannot silently migrate into the running calculation. No model weights or training/scaler files were needed or changed.

Separate SearchCheckpointStore journals persist thermal warm-up and electrical assessment,including first accepted steps,24h callback intervals and phase endpoints. Callbacks observe accepted states without inserting time boundaries. Warm-up and assessment conservation extrema are separately retained. The recorder keeps all seven primary observables and complete angular-node state arrays;the older per-sector trace columns are not claimed in this recorder. The physical state remains available for sector postprocessing.

A complete96h+24h pilot reproduces all seven common original observables and every final physical array exactly. Two real restart checks resume from-23.75h warm-up and.25h assessment,respectively;both reproduce the uninterrupted final state bit for bit and its primary trajectories exactly. Independent analyticRMS tests cover linear-current intervals and a loading knot. The final live test suite passes340 tests. These pilots/restarts are numerical verification,not additional experimental specimens.

The initial freeze verifier asked for per-sector trace columns that this recorder intentionally does not emit;that was a verifier-schema mismatch,not a physical-run failure. The corrected gate explicitly verifies the seven common primary observables plus the complete state. No solver,conservation or physical-validity criterion changed.

LIVE_STATUS.json identifies the current phase;the latest.json pointers under full_v1/warm_journal and future_journal identify durable model times. They may advance beyond checkpoint_001. This immutable checkpoint backs up the latest accepted warm/future generations captured here. A saved pointer time is not a live estimate of the in-memory solver time. No full840h comparison may use the current prefix.

Resume with the same command only after the existing worker has exited(the OS lock prevents a duplicate):

```powershell
python -X utf8 -B soilsens/results/corrective_research/stage2/drying_reference/execution_tree_v1/soilsens/scripts/darmstadt_reference_worker.py --out soilsens/results/corrective_research/stage2/drying_reference/full_v1 --accept-cost
```

Run from the repository root with one OpenMP/OpenBLAS/MKL thread. The flag records the declared long-run compute budget;it requires no interactive approval. The same command verifies identity and restores accepted phases automatically. Completed runs skip. A preserved FAILED.json requires diagnosis rather than an automatic changed-physics retry.

For a fresh matching checkout,restore checkpoint_001's REQUEST,APPLIED_CONFIG and phase-journal subtrees into an empty full_v1,never over a newer valid local journal. Verify all saved hashes first. The frozen execution tree and original requests are authoritative;do not substitute the current source tree. Cross-platform scheduler execution is not independently verified.

After full completion,compare only complete matched840h windows and identical observation masks against the integrated2400 coarse control. This is a joint refinement,not separate estimates of spatial,angular or surface order. Source convention,material characterization,loam/silt,prehistory and boundary limitations remain. Stage2 remains OPEN;no UI changes,GRU retraining,main merge or final research freeze.
'''
(base/'REFERENCE_RUN_AND_RESUME.md').write_text(readme,encoding='utf8')
(out/'CHECKPOINT.json').write_text(json.dumps(dict(tests=340,phase_recovery_verified=True,source_manifest_sha256=sha(base/'FROZEN_PROJECT_MANIFEST.json'),
    accepted=pointers,status='active_fine_reference_not_complete'),indent=2)+'\n')
for rel in ['soilsens/scripts/darmstadt_reference_worker.py','soilsens/scripts/freeze_darmstadt_reference.py','soilsens/scripts/verify_reference_phase_resume.py','soilsens/scripts/record_reference_checkpoint.py','soilsens/tests/test_darmstadt_reference_rms.py']:
    copy(ROOT/rel,out/'verified_sources'/rel)
status='''340 live tests pass. All three coarse840h controls remain complete atdc212ce1. A source-isolated fine reference is ACTIVE:2mm cable/10mm maximum vertical spacing/32sectors,integrated sensible enthalpy,2400 hydraulic nodes,96h thermal-only warm-up plus840h electrical reconstruction. Its pilot and real partial-warm/partial-future restarts reproduce the final physical state exactly. Copied source/data and immutable recovery generations are in stage2/drying_reference;read REFERENCE_RUN_AND_RESUME.md. Estimated2–6CPUh;one numerical worker. Do not restart it or use an incomplete prefix for full-window metrics.

Stage2 remains OPEN. This refines numerical evidence,not the missing material measurements or original initial/boundary assumptions. No production capillary-exponent change(0.5),GRU retraining,UI work or main merge. After full completion,evaluate the joint refinement and then coupled thermal-source processing;retain unresolved loam/silt/Pierre and source-convention limitations.'''
p=ROOT/'RESEARCH_PROGRESS.md';s=p.read_text();title='# Corrective research progress';p.write_text(title+'\n\n## Active source-isolated fine reference;340-test checkpoint\n\n'+status+'\n\n'+s[len(title):].lstrip(),encoding='utf8')
for rel,title in [('SCIENTIFIC_DECISIONS.md','## CR-D019 — Freeze long-run source/data and recover both phases'),('CORRECTIVE_RESEARCH_PLAN.md','## Active same-source fine reference'),('soilsens/PROGRESS.md','## Stage2 fine-reference checkpoint'),('soilsens/V4_TRACEABILITY.md','## Stage2 fine-reference checkpoint')]:
    p=ROOT/rel;p.write_text(p.read_text()+'\n\n'+title+'\n\n'+status+'\n',encoding='utf8')
p=ROOT/'.gitattributes';s=p.read_text();lines=['soilsens/results/corrective_research/stage2/drying_reference/** -text whitespace=cr-at-eol','soilsens/results/corrective_research/stage2/drying_exposure/reference_pilot_stdout.txt -text whitespace=cr-at-eol']
lines += [rel+' -text whitespace=cr-at-eol' for rel in ['soilsens/scripts/darmstadt_reference_worker.py','soilsens/scripts/freeze_darmstadt_reference.py','soilsens/scripts/verify_reference_phase_resume.py','soilsens/scripts/record_reference_checkpoint.py','soilsens/tests/test_darmstadt_reference_rms.py']]
for line in lines:
    if line not in s.splitlines():s+=line+'\n'
p.write_text(s)
p=ROOT/'.gitignore';s=p.read_text();line='soilsens/results/corrective_research/stage2/drying_reference/**/worker.lock'
if line not in s.splitlines():s+='\n'+line+'\n'
p.write_text(s)
files=[dict(path=p.relative_to(out).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(out.rglob('*')) if p.is_file()]
(out/'ARTIFACT_MANIFEST.json').write_text(json.dumps(dict(files=files,file_count=len(files)),indent=2)+'\n')
p=ROOT/'EVIDENCE_MANIFEST.json';obj=json.loads(p.read_text());item=obj['stages']['2'];item['status']='340_tests_coarse840h_complete_frozen_fine_reference_active_stage2_open'
item['fine_reference']=dict(status='active',protocol='soilsens/results/corrective_research/stage2/drying_reference/REFERENCE_RUN_AND_RESUME.md',
    snapshot='soilsens/results/corrective_research/stage2/drying_reference/FROZEN_PROJECT_MANIFEST.json',snapshot_sha256=sha(base/'FROZEN_PROJECT_MANIFEST.json'),
    checkpoint='soilsens/results/corrective_research/stage2/drying_reference/checkpoint_001/CHECKPOINT.json',accepted=pointers)
p.write_text(json.dumps(obj,indent=2)+'\n')
print('RECORDED340-test fine-reference checkpoint:',[(p['phase'],p['t_h']) for p in pointers])
