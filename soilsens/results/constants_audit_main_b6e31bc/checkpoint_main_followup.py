"""Save main audit evidence without changing main or any scientific operator."""
import argparse,hashlib,json,shutil,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);a=p.parse_args();repo=a.repo.resolve();src=Path(__file__).resolve().parent
assert subprocess.check_output(['git','branch','--show-current'],cwd=repo,text=True).strip()=='codex/physics-audit-corrections'
assert not subprocess.check_output(['git','status','--porcelain'],cwd=repo,text=True).strip()
dest=repo/'soilsens/results/constants_audit_main_b6e31bc';dest.mkdir(parents=True,exist_ok=False)
(dest/'.gitattributes').write_bytes(b'** -text\n')
for name in ['check_main_branch.py','check_main_forecast_results.py','replay_main_original716.py','checkpoint_main_followup.py','MAIN_BRANCH_FOLLOWUP.md']:shutil.copy2(src/name,dest/name)
for f in (src/'main_branch').rglob('*'):
    if not f.is_file() or 'numba_cache' in f.parts or '__pycache__' in f.parts:continue
    target=dest/'evidence'/f.relative_to(src/'main_branch');target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,target)
rows=[dict(path=f.relative_to(dest).as_posix(),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in sorted(dest.rglob('*')) if f.is_file()]
(dest/'ARTIFACT_MANIFEST.json').write_text(json.dumps(dict(main_commit='b6e31bc7dfba6a46e7b47704497cd4ce39f650f2',correction_parent='8ba0d66e4a4d2f43f1661c621125fe25e5c95061',files=rows),indent=2),encoding='utf8')
block='''# Main-branch and original forecast benchmark audit follow-up

Fetched main remains `b6e31bc` and is unchanged. [Branch-specific audit](results/constants_audit_main_b6e31bc/MAIN_BRANCH_FOLLOWUP.md) verifies original libraries/runners and historical models are identical where stated, reproduces all716B1/B2/C1/C2/C3/RECON event scores(maxMAEdifference4.44e-16C), and completes2148identification-gate policy replays. Current corrected-GRU comparison tables re-score identically across144rows. Historical ensemble-versus-mean-seed scoring and one further historical epoch-label mismatch are documented.

Main contains historical single-seed, historical three-seed and purged single-seed weights; the new corrected12-model registered family is on the correction branch only. Its engineering default is one development-selected seed, not a three-network ensemble. Metadata/aggregation fixes require reporting/re-scoring, not blanket retraining. Local cable-physics changes require affected engineering reruns; changed forecasting data/features/targets/loss/protocol require a new versioned fit. Main's older local physics is not cleared by passing original environmental-forecast checks. No production source, model weight, main branch or UI was modified.

---

'''
for name in ['PROGRESS.md','V4_TRACEABILITY.md']:
    path=repo/'soilsens'/name;old=path.read_bytes();prefix=block.replace('\n','\r\n').encode() if b'\r\n' in old else block.encode();path.write_bytes(prefix+old)
print(json.dumps(dict(destination=str(dest),artifacts=len(rows)+1,total_bytes=sum(x['bytes'] for x in rows)),indent=2))
