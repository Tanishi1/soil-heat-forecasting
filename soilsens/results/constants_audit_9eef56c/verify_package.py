"""Verify the immutable audit package before committing, including source scope."""
import argparse,csv,hashlib,json,subprocess
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--index',action='store_true');a=p.parse_args();d=a.repo/'soilsens/results/constants_audit_9eef56c'
manifest=json.loads((d/'ARTIFACT_MANIFEST.json').read_text());bad=[]
for f in manifest['files']:
    path=d/f['path']
    if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest()!=f['sha256']:bad.append(f['path'])
    if a.index:
        blob=subprocess.check_output(['git','show',':'+path.relative_to(a.repo).as_posix()],cwd=a.repo)
        if hashlib.sha256(blob).hexdigest()!=f['sha256']:bad.append('index:'+f['path'])
assert not bad,bad
rows=list(csv.DictReader((d/'evidence/FULL_WINDOW_SENSITIVITY.csv').open()))
assert len(rows)==6 and all(float(r['completed_h'])==72 and int(r['n_steps'])==672 for r in rows)
assert all(float(r['max_mass_relative'])<1e-8 and float(r['max_energy_J_m'])<2.5e-6 for r in rows)
source_diff=subprocess.run(['git','diff','--exit-code','9eef56c','--','soilsens/src','soilsens/scripts','soilsens/experiments','proposal/code','src','soilsens/models'],cwd=a.repo,capture_output=True,text=True)
assert source_diff.returncode==0,source_diff.stdout
print(json.dumps(dict(verified_artifacts=len(manifest['files']),mismatches=bad,index_blobs_verified=a.index,complete_matched_simulations=len(rows),original_scientific_sources_and_models_unchanged=True),indent=2))
