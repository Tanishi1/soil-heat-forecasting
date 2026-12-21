"""Freeze exact executed source bytes; verify/restore independently of CRLF checkout policy."""
from pathlib import Path
import argparse,hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'soilsens/results/corrective_research/stage1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--verify',action='store_true');p.add_argument('--restore',action='store_true');a=p.parse_args()
manifest=OUT/'SOURCE_BINDINGS.json'
if a.verify or a.restore:
    data=json.loads(manifest.read_text(encoding='utf8'));different=[]
    for row in data['sources']:
        archived=OUT/'executed_sources'/row['path'];destination=ROOT/row['path']
        if sha(archived)!=row['sha256']:raise ValueError('Corrupt source archive '+row['path'])
        if not destination.exists() or sha(destination)!=row['sha256']:
            different.append(row['path'])
            if a.restore:destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(archived,destination)
    print(json.dumps(dict(source_files=len(data['sources']),different=different,restored=a.restore),indent=2))
    if different and not a.restore:sys.exit(1)
else:
    if manifest.exists():raise SystemExit('Archive already exists; --verify it. New source version requires a separate archive.')
    sources=set(ROOT.glob('soilsens/src/**/*.py'))|set(ROOT.glob('soilsens/tests/*.py'))|set(ROOT.glob('proposal/code/07_local_ground_model/*.py'))
    sources.update(ROOT/'soilsens/scripts'/name for name in ['verified_training.py','train_multiseed.py','train_purged.py','evaluate_framework.py','evaluate_vs_baselines.py','audit_multiseed_artifacts.py','correct_selection_metadata.py','stage1_revalidate.py','stage1_extra_checks.py','consolidate_stage1.py','archive_corrective_sources.py'])
    sources.add(ROOT/'soilsens/experiments/darmstadt/checkpoint_io.py')
    rows=[]
    for source in sorted(sources):
        # Compile without creating bytecode, including controllers not imported by pytest.
        compile(source.read_text(encoding='utf-8-sig'),str(source),'exec')
        rel=source.relative_to(ROOT);target=OUT/'executed_sources'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
        rows.append(dict(path=rel.as_posix(),sha256=sha(source),bytes=source.stat().st_size))
    manifest.write_text(json.dumps(dict(sources=rows,scope='Exact current source/test bytes; stage1 full258 gate plus focused26 restart gate, numerical requests and report artifacts retain their own execution identity. Does not turn old journals into new-source evidence.'),indent=2)+'\n',encoding='utf8')
    print('Archived',len(rows),'source and test files')
