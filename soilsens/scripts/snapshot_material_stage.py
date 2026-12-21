"""Bind the exact current source and preserved inputs for the adopted material substage."""
from pathlib import Path
import hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'soilsens/results/corrective_research/stage2/endpoint_correction'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=OUT/'SOURCE_BINDINGS.json'
if manifest.exists():
    rows=json.loads(manifest.read_text(encoding='utf8'))['sources']
    mismatch=[r['path'] for r in rows if sha(ROOT/r['path'])!=r['sha256']]
    if mismatch:raise SystemExit('Source changed since snapshot; retain this archive and create a new generation: '+str(mismatch))
    print('Verified',len(rows),'source files');raise SystemExit(0)
paths=set(ROOT.glob('soilsens/src/**/*.py'))|set(ROOT.glob('soilsens/tests/*.py'))|set(ROOT.glob('proposal/code/07_local_ground_model/*.py'))|set(ROOT.glob('soilsens/scripts/*.py'))
paths.add(ROOT/'soilsens/experiments/darmstadt/checkpoint_io.py')
rows=[]
for p in sorted(paths):
    compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
    relative=p.relative_to(ROOT);dest=OUT/'executed_sources'/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
    rows.append(dict(path=relative.as_posix(),sha256=sha(p),bytes=p.stat().st_size))
baseline=json.loads((ROOT/'soilsens/results/corrective_research/stage0/FROZEN_REFERENCE.json').read_text(encoding='utf8'));inputs=[]
for row in baseline['critical_files']:
    name=row['path']
    if '/training/' in name or name.endswith('scaler.pkl') or name.startswith('SoilSens_Ampacity_Dataset/'):
        assert sha(ROOT/name)==row['sha256'],name
        inputs.append(row)
manifest.write_text(json.dumps(dict(sources=rows,immutable_inputs_verified=inputs,
    verification=dict(numerical='full_verification_264.txt',backend_after_additive_metadata='backend_manifest_tests.txt',numerical_test_count=264,backend_existing_checks=11),
    old_source_archive='Stage1 exact source retained in its original path; no old journal migration',
    scope='Current code plus exact-byte archival copies. Current profile parameters remain material-scoped hypotheses where stated.'),indent=2)+'\n',encoding='utf8')
print('Archived',len(rows),'sources; verified',len(inputs),'immutable model/scaler/material inputs')
