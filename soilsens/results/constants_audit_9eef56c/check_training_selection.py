"""Verify min_delta stopping against the actual saved model, without training."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
import torch
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.repo))
from soilsens.src.forecasting import train as T
import pickle
sc=pickle.load(open(T.CACHE/'scaler.pkl','rb'));b=np.load(T.CACHE/'val.npz',allow_pickle=True)
keep=pd.to_datetime(b['time'])+pd.Timedelta(hours=72)<pd.Timestamp('2018-01-01')
yt=b['yT'][keep]/sc.dT_sd[None,None,:];ym=(b['yM'][keep]-sc.sm_mu[None,None,:])/sc.sm_sd[None,None,:];mt=b['mT'][keep];mm=b['mM'][keep]
rows=[]
for folder in sorted((a.repo/'soilsens/results/framework_20261217/training').glob('V*_s*')):
    latest=torch.load(folder/'latest.pt',map_location='cpu',weights_only=False);model=torch.load(folder/'model.pt',map_location='cpu',weights_only=False)
    history=latest['history'];best=float('inf');accepted=None;bad=0
    for h in history:
        if h['val_loss']<best-1e-4:best=h['val_loss'];accepted=h['epoch'];bad=0
        else:bad+=1
    argmin=min(history,key=lambda h:h['val_loss']);selected=next(h for h in history if h['epoch']==accepted)
    state_matches=all(torch.equal(v,latest['best_state'][k]) for k,v in model['state_dict'].items())
    pred=np.load(folder/'pred_val.npz');pt=pred['dT']/sc.dT_sd[None,None,:];pm=(pred['M']-sc.sm_mu[None,None,:])/sc.sm_sd[None,None,:]
    actual_t=float((np.abs(pt-yt)*mt).sum()/mt.sum());actual_m=float((np.abs(pm-ym)*mm).sum()/mm.sum())
    rows.append(dict(model=folder.name,epochs=len(history),stored_best=float(latest['best']),replayed_state_epoch=accepted,metadata_best_epoch=model['best_epoch'],raw_argmin_epoch=argmin['epoch'],raw_argmin_value=argmin['val_loss'],state_validation_loss=selected['val_loss'],state_val_T=selected['val_T'],state_val_M=selected['val_M'],recomputed_saved_prediction_loss=actual_t+actual_m,state_matches_saved_best=state_matches,last_bad=latest['bad'],request_patience=model['config']['patience'],request_epochs=model['config']['epochs'],metadata_mismatch=model['best_epoch']!=accepted))
out=a.out/'training_selection_actual_states.json';out.write_text(json.dumps(rows,indent=2),encoding='utf8');print(json.dumps(rows,indent=2))
# Selection sensitivity uses validation evidence only. Reweighting the two
# heads selects among existing saved checkpoints; this does not simulate
# retraining with a different loss.
policies=[]
for w in [0.,.25,1.,4.]:
    selected=min(rows,key=lambda r:r['state_val_T']+w*r['state_val_M'])
    policies.append(dict(moisture_head_weight=w,selected_saved_checkpoint=selected['model'],validation_objective=selected['state_val_T']+w*selected['state_val_M']))
(a.out/'saved_checkpoint_selection_weight_sensitivity.json').write_text(json.dumps(policies,indent=2),encoding='utf8')
print('SAVED',out,flush=True)
