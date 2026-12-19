"""Re-score existing arrays and reconcile exclusions without new model fitting."""
import argparse,csv,hashlib,json,re,sys
from pathlib import Path
import numpy as np
import pandas as pd
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.repo));a.out.mkdir(exist_ok=True,parents=True)
from soilsens.src.physics import coupled as C
from soilsens.src.assessment import coupled_service as S
def save(name,value):
    (a.out/name).write_text(json.dumps(value,indent=2,default=str),encoding='utf8');print('SAVED',name,flush=True)

# Separate true unsupported raw ranges/gaps from lookup-induced extra refusals.
cfg=S.INS.MX.pge_example()
for bed in S.BED:S.add_bedding(cfg,bed)
for x in cfg['materials'].values():
    if x.get('conductivity',{}).get('type')=='measured_curve':x['conductivity']['gap_policy']='interpolate_labelled'
out=[]
for n in [750,1500,3000,6000]:
    tab=C.PropertyTables(cfg['materials'],n=n)
    for name,mat in cfg['materials'].items():
        if mat.get('conductivity',{}).get('type')!='measured_curve':continue
        x,y=C.R.measured_curve(mat['conductivity']['dataset_material_id']);theta=np.linspace(max(.0005,float(x[0])),float(x[-1]),30001)
        k,cv,bad=tab.evaluate(name,theta);good=theta[~bad]
        raw=np.interp(theta,x,y)
        out.append(dict(n_tab=n,material=name,raw_min=float(x.min()),raw_max=float(x.max()),first_table_accepted=float(good.min()),last_table_accepted=float(good.max()),extra_rejected_fraction=float(bad.mean()),max_k_interpolation_error_on_accepted=float(abs(k[~bad]-raw[~bad]).max())))
save('thermal_table_false_refusal_and_resolution.json',out)

# Saved solver refusals: preserve classifications, expose exact unsupported values.
base=a.repo/'soilsens/results/framework_20261217/engineering_population';refusals=[];status={}
for path in sorted((base/'runs').glob('*/COMPLETED.json')):
    d=json.loads(path.read_text(encoding='utf8'));s=d.get('status');status[s]=status.get(s,0)+1
    if s=='ok':continue
    # Error may be in the current search, outside it, or both.
    search=d.get('search',{});err=d.get('error') or search.get('error')
    refusals.append(dict(id=path.parent.name,status=s,error=err,search_status=search.get('status'),unresolved=search.get('unresolved_candidates')))
save('recorded_population_refusals.json',dict(counts=status,refusals=refusals))
fill=json.loads((a.out/'engineering_history_fill_sensitivity.json').read_text())
save('history_fill_summary.json',{str(cap):dict(n_cases=len(fill),n_complete=sum(x['history_fill_caps'][str(cap)]['finite'] for x in fill),n_filled_values=sum(x['history_fill_caps'][str(cap)]['filled_values'] for x in fill)) for cap in [0,6,12,24,48]})

# Raw-data sentinel decoding is not a complete physical QC rule.
counts={k:0 for k in ['station_year_files','hour_rows','finite_SM','zero_SM','negative_SM','SM_above_one','finite_ST','ST_below_zero','ST_above_70','negative_precipitation','RH_outside_0_100']}
extrema=dict(SM_min=float('inf'),SM_max=-float('inf'),ST_min=float('inf'),ST_max=-float('inf'))
for path in sorted((a.repo/'data/phase3_processed_hourly').glob('*.npy')):
    arr=np.load(path,mmap_mode='r');sm=arr[:,10:15];st=arr[:,15:20];rh=arr[:,9]
    counts['station_year_files']+=1;counts['hour_rows']+=len(arr);counts['finite_SM']+=int(np.isfinite(sm).sum());counts['zero_SM']+=int((sm==0).sum());counts['negative_SM']+=int((sm<0).sum());counts['SM_above_one']+=int((sm>1).sum())
    counts['finite_ST']+=int(np.isfinite(st).sum());counts['ST_below_zero']+=int((st<0).sum());counts['ST_above_70']+=int((st>70).sum());counts['negative_precipitation']+=int((arr[:,6]<0).sum());counts['RH_outside_0_100']+=int(((rh<0)|(rh>100)).sum())
    if np.isfinite(sm).any():extrema['SM_min']=min(extrema['SM_min'],float(np.nanmin(sm)));extrema['SM_max']=max(extrema['SM_max'],float(np.nanmax(sm)))
    if np.isfinite(st).any():extrema['ST_min']=min(extrema['ST_min'],float(np.nanmin(st)));extrema['ST_max']=max(extrema['ST_max'],float(np.nanmax(st)))
save('raw_archive_physical_qc_counts.json',dict(counts=counts,extrema=extrema,note='Below-freezing temperatures are valid environmental observations, but outside the unfrozen local hydrothermal model. Zero moisture requires sensor/protocol reconciliation; not automatically invalid.'))

# Equal standardized losses imply unequal dimensional weighting; report scales.
import pickle
from soilsens.src.forecasting import train as T
sc=pickle.load(open(T.CACHE/'scaler.pkl','rb'))
save('loss_dimensional_weights.json',dict(temperature_scale=sc.dT_sd.tolist(),moisture_scale=sc.sm_sd.tolist(),coefficient_per_C=(1/sc.dT_sd).tolist(),coefficient_per_m3m3=(1/sc.sm_sd).tolist(),note='Equal normalized head weights are a modeling objective choice, not an ampacity-risk objective. Temperature scale is the training24h difference SD although all72h leads are scored.'))
registry=json.loads((a.repo/'soilsens/models/verified/registry.json').read_text());selected=registry['selected_replicated_variant'];entry=registry['models'][selected]
predpath=a.repo/entry['predictions']['eval_all'].replace('\\','/');z=np.load(predpath);b=np.load(T.CACHE/'eval_all.npz',allow_pickle=True)
pred=z['M'];truth=b['yM'];valid=b['mM'] & np.isfinite(pred);raw=pred-truth;delivered=np.maximum(pred,0)-truth
save('nonnegative_moisture_effect.json',dict(selected=selected,n_masked_targets=int(valid.sum()),n_negative_predictions=int((pred<0).sum()),n_negative_predictions_on_mask=int(((pred<0)&valid).sum()),raw_MAE=float(np.abs(raw[valid]).mean()),delivered_nonnegative_MAE=float(np.abs(delivered[valid]).mean()),n_zero_targets=int(((truth==0)&valid).sum()),n_negative_targets=int(((truth<0)&valid).sum()),scope='Exact stored evaluation predictions; identical valid-target mask. Clipping is delivered prediction treatment, not alteration of experimental observations.'))
training=[]
for folder in sorted((a.repo/'soilsens/results/framework_20261217/training').glob('V*_s*')):
    receipt=json.loads((folder/'COMPLETED.json').read_text());curve=pd.read_csv(folder/'learning_curve.csv')
    training.append(dict(model=folder.name,epochs=receipt['epochs'],best_epoch=receipt['best_epoch'],best_val_loss=receipt['best_val_loss'],at_60_epoch_cap=receipt['epochs']>=60,last_val_loss=float(curve.val_loss.iloc[-1])))
save('training_stop_choices.json',training)

# Width gate only; the raw archived columns are retained to prevent overclaims.
tab=pd.read_csv(a.repo/'results/03_phase3_events_and_pilotA/archive_pre_diag/pilotA_part2_dev.csv');cols=list(tab.columns);out=[]
for prefix in ['w1','w2']:
    lc=[c for c in cols if c.startswith(prefix) and ('lo' in c or 'hi' in c)]
    out.append(dict(window=prefix,candidate_interval_columns=lc,n_stored_identified=int(tab[prefix+'_ident'].sum()) if prefix+'_ident' in tab else None))
save('identifiability_gate_reconciliation.json',out)
