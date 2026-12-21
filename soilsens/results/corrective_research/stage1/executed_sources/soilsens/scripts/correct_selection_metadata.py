"""Versioned metadata corrections, preserving every historical tensor and receipt."""
from pathlib import Path
import argparse,hashlib,json,sys
import pandas as pd
import torch
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();root=a.root.resolve();a.out=a.out.resolve();sys.path.insert(0,str(root))
from soilsens.src.forecasting.selection import accepted_checkpoint
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def relative(p):return p.relative_to(root).as_posix()
a.out.mkdir(parents=True,exist_ok=True)
registry_path=root/'soilsens/models/verified/registry.json'
previous=json.loads(registry_path.read_text(encoding='utf8'));registry=json.loads(json.dumps(previous));rows=[]
for folder in sorted((root/'soilsens/results/framework_20261217/training').glob('V*_s*')):
    if not (folder/'model.pt').exists():continue
    model_path=folder/'model.pt';latest_path=folder/'latest.pt'
    ck=torch.load(model_path,map_location='cpu',weights_only=False);latest=torch.load(latest_path,map_location='cpu',weights_only=False)
    selected=accepted_checkpoint(latest['history'])
    assert abs(selected['best_val_loss']-latest['best'])<1e-12
    assert ck['state_dict'].keys()==latest['best_state'].keys()
    assert all(torch.equal(v,latest['best_state'][k]) for k,v in ck['state_dict'].items())
    old=json.loads((folder/'COMPLETED.json').read_text(encoding='utf8'))
    hashes={relative(f):sha(f) for f in [model_path,latest_path,folder/'COMPLETED.json',*folder.glob('pred_*.npz')]}
    row=dict(family='purged_replicated_v2',run=folder.name,checkpoint_path=relative(model_path),**selected,
        original_checkpoint_epoch=ck['best_epoch'],original_receipt_epoch=old['best_epoch'],original_receipt_score=old['best_val_loss'],
        tensors_equal_saved_best=True,immutable_artifact_sha256=hashes)
    rows.append(row)
    for key,entry in registry['models'].items():
        if Path(entry.get('model_path',''))==Path(relative(model_path)):
            entry.update(validation_loss=selected['best_val_loss'],best_state_epoch=selected['best_state_epoch'],
                selection_min_delta=selected['selection_min_delta'],selection_metadata_source=relative(a.out/'CHECKPOINT_METADATA_CORRECTIONS.json'),
                historical_metadata_epoch=ck['best_epoch'],historical_metadata_loss=old['best_val_loss'])
for variant in ['V1','V2','V3','V4']:
    winner=min((r for r in rows if r['run'].startswith(variant+'_')),key=lambda r:r['best_val_loss'])
    assert Path(registry['models']['GRUr_'+variant]['model_path'])==Path(winner['checkpoint_path']), 'Selection changed: investigate before adopting'
# Metadata corrections for all historical learning-curve families; tensor-best
# snapshots do not exist for them, so explicitly retain the weaker proof scope.
for curve in sorted((root/'soilsens/results/forecast').rglob('learning_curve_gru_*.csv')):
    hist=pd.read_csv(curve).to_dict('records');selected=accepted_checkpoint(hist)
    rows.append(dict(family='historical_learning_curve_replay',run=curve.stem,history_path=relative(curve),history_sha256=sha(curve),
        **selected,tensors_equal_saved_best=None,
        verification_scope='Threshold rule replay; no independent best_state tensor snapshot. Original main audit independently rescored mismatched V3 seed2 saved validation predictions.'))
output=a.out/'CHECKPOINT_METADATA_CORRECTIONS.json'
payload=dict(policy='Versioned overlay: original checkpoint bytes, receipts, histories and predictions remain immutable. Registered metadata now describes accepted states.',records=rows)
if output.exists():
    old_payload=json.loads(output.read_text(encoding='utf8'))
    assert old_payload==payload, 'Metadata correction replay changed unexpectedly'
else:output.write_text(json.dumps(payload,indent=2)+'\n',encoding='utf8')
newtext=json.dumps(registry,indent=2)+'\n'
# Idempotent reruns retain the original recorded provenance fields.
if previous==registry and b'\r\n' in registry_path.read_bytes():pass
else:registry_path.write_text(newtext,encoding='utf8',newline='\r\n')
(a.out/'REGISTRY_METADATA_CORRECTION.json').write_text(json.dumps(dict(
 current_registry_sha256=sha(registry_path),selected=registry.get('selected'),
 corrected_models={k:{field:e.get(field) for field in ['model_sha256','best_state_epoch','validation_loss','seed']} for k,e in registry['models'].items() if k.startswith('GRUr_')},
 selected_checkpoint_identity_unchanged=True,weights_or_predictions_modified=False,new_training_performed=False),indent=2)+'\n',encoding='utf8')
print('Verified',sum(r['family']=='purged_replicated_v2' for r in rows),'saved best tensor states; replayed',len(rows),'metadata records; original artifacts unchanged.')
