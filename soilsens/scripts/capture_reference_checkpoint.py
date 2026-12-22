"""Capture one immutable, hash-verified recovery generation per reference phase."""
from pathlib import Path
import argparse,hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main(a):
    base=ROOT/'soilsens/results/corrective_research/stage2/drying_reference'
    if a.variant:base=base/a.variant
    run=base/'full_v1';project=base/('execution_tree' if a.variant else 'execution_tree_v1')
    if not a.name.startswith('checkpoint_') or not a.name[len('checkpoint_'):].isdigit():raise ValueError('Use checkpoint_NNN')
    out=base/a.name;out.mkdir(exist_ok=False)
    frozen=json.loads((base/'FROZEN_PROJECT_MANIFEST.json').read_text())
    for item in frozen['files']:
        assert sha(project/item['path'])==item['sha256'],item['path']
    def copy(p,q):q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
    pointers=[]
    for phase in ['warm_journal','future_journal']:
        folder=run/phase
        if not folder.exists():continue
        copy(folder/'identity.json',out/phase/'identity.json')
        for pointer in folder.rglob('latest.json'):
            # Read each atomic pointer once; files it references are immutable.
            saved=json.loads(pointer.read_text());target=out/phase/pointer.parent.name
            for key,digest in [('state','state_sha256'),('rows','rows_sha256')]:
                source=pointer.parent/saved[key];assert sha(source)==saved[digest]
                copy(source,target/saved[key]);assert sha(target/saved[key])==saved[digest]
            (target/'latest.json').write_text(json.dumps(saved,indent=2)+'\n')
            pointers.append(dict(phase=phase,t_h=saved['t_h'],complete=saved['complete'],state_sha256=saved['state_sha256']))
    assert pointers and len({p['phase'] for p in pointers})==len(pointers)
    assert all(p['phase'] in ['warm_journal','future_journal'] for p in pointers)
    for name in ['REQUEST.json','APPLIED_CONFIG.json','LIVE_STATUS.json']:
        if (run/name).exists():copy(run/name,out/name)
    assert (out/'REQUEST.json').exists() and (out/'APPLIED_CONFIG.json').exists()
    record=dict(accepted=pointers,source_manifest_sha256=sha(base/'FROZEN_PROJECT_MANIFEST.json'),
        status='immutable_recovery_snapshot_not_full_horizon_evaluation',
        restore='Verify ARTIFACT_MANIFEST hashes, then copy journal subtrees, REQUEST and APPLIED_CONFIG into an empty full_v1; never overwrite newer accepted journals. Run the frozen worker command from this variant-specific RUN_AND_RESUME.md or the original REFERENCE_RUN_AND_RESUME.md.')
    (out/'CHECKPOINT.json').write_text(json.dumps(record,indent=2)+'\n')
    files=[dict(path=p.relative_to(out).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(out.rglob('*')) if p.is_file()]
    (out/'ARTIFACT_MANIFEST.json').write_text(json.dumps(dict(files=files,file_count=len(files)),indent=2)+'\n')
    print(json.dumps(record,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--variant',choices=['exact_lookup_v2']);main(p.parse_args())
