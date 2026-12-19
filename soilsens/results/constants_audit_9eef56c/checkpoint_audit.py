"""Preserve audit-only evidence on the correction branch; no Git mutation."""
import argparse,hashlib,json,shutil,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);a=p.parse_args();repo=a.repo.resolve();source=Path(__file__).resolve().parent
branch=subprocess.check_output(['git','branch','--show-current'],cwd=repo,text=True).strip()
if branch!='codex/physics-audit-corrections':raise ValueError('Wrong branch: '+branch)
if subprocess.check_output(['git','status','--porcelain'],cwd=repo,text=True).strip():raise ValueError('Expected clean pre-audit scientific tree')
dest=repo/'soilsens/results/constants_audit_9eef56c';dest.resolve().relative_to(repo);dest.mkdir(parents=True,exist_ok=False)
for f in source.iterdir():
    if f.is_file() and f.suffix in ('.py','.md'):shutil.copy2(f,dest/f.name)
for f in (source/'evidence').rglob('*'):
    if f.is_file() and f.name!='numeric_literals.csv':
        relative=f.relative_to(source);target=dest/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,target)
manifest=[dict(path=str(f.relative_to(dest)).replace('\\','/'),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in sorted(dest.rglob('*')) if f.is_file()]
(dest/'ARTIFACT_MANIFEST.json').write_text(json.dumps(dict(audited_commit='9eef56c615db7a83834db368c9407d9e84ae9590',files=manifest,large_inventory='The77MBall-snapshot literalCSV remains in the working audit folder; primary literals are preserved compressed and all parsed-source paths/hashes/counts are committed.'),indent=2),encoding='utf8')
block='''# Post-freeze constants audit: corrections and uncertainty remain open

The fresh audit of checkpoint `9eef56c` is recorded in [the constants audit](results/constants_audit_9eef56c/FRESH_CONSTANTS_AUDIT.md), [86-group source register](results/constants_audit_9eef56c/evidence/CONSTANTS_REGISTER.csv), and [six complete controlled electrical sensitivities](results/constants_audit_9eef56c/evidence/FULL_WINDOW_SENSITIVITY.csv). This is a new audit checkpoint; the historical final-design freeze below remains preserved.

Confirmed: Pierre uses an incompatible sand proxy (historical clipping would alter387/845values in the reproduced window); a Cu coefficient reference-temperature inconsistency changes a full72h screening peak by0.4644C; selected V4 weights are epoch28 while metadata reports36; thermal-table validity erodes real measured support. The assumed10/20/30Cconductivity reference produces87.639/89.472/92.489Cpeaks in the same750Acase. These are controlled sensitivities, not calibration or independent validation. Existing loam/silt and native-material limitations remain unresolved.

No production physics, model weights, registry, observation or frozen result was modified; no UI change or merge. The233-test result remains the existing source-bound verification, not a newly rerun test claim. Next implementation work must repair the confirmed defects and target affected evidence, while reconciling physical parameter/measurement assumptions. Metadata-only repair need not retrain; a Cu source-law correction requires affected matched engineering revalidation. Conservation guards remain mandatory.

---

'''
for name in ['PROGRESS.md','V4_TRACEABILITY.md']:
    path=repo/'soilsens'/name;old=path.read_bytes();new=block.replace('\n','\r\n').encode('utf8') if b'\r\n' in old else block.encode('utf8');path.write_bytes(new+old)
print(json.dumps(dict(destination=str(dest),files=len(manifest)+1,bytes=sum(x['bytes'] for x in manifest)),indent=2))
