"""Reconcile main's historical GRU reporting and updated original-event results."""
import argparse,json,pickle,subprocess,sys
from pathlib import Path
import numpy as np,pandas as pd
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();r=a.repo;a.out.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(r))
mainpaths=set(subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main'],cwd=r,text=True).splitlines())
histories=[]
for path in sorted((r/'soilsens/results/forecast').rglob('learning_curve_gru_*.csv')):
    rel=path.relative_to(r).as_posix()
    if rel not in mainpaths:continue
    curve=pd.read_csv(path);best=1e9;accepted=None
    for row in curve.itertuples():
        if row.val_loss<best-1e-4:best=float(row.val_loss);accepted=int(row.epoch)
    argmin=curve.loc[curve.val_loss.idxmin()]
    histories.append(dict(path=rel,epochs=len(curve),thresholded_best_epoch=accepted,raw_min_epoch=int(argmin.epoch),thresholded_best_value=best,raw_min_value=float(argmin.val_loss),definitions_differ=accepted!=int(argmin.epoch),scope='Replay of main trainer selection rule on saved learning curve; independent tensor-best-state verification is available only for new verified family.'))
from soilsens.src.forecasting import data as D
sc=pickle.load(open(r/'soilsens/models/cache/scaler.pkl','rb'))
for h in histories:
    if not h['definitions_differ']:continue
    path=r/h['path'];predpath=path.parent/('pred_'+path.stem.removeprefix('learning_curve_')+'_val.npz')
    with np.load(predpath) as z:pt=z['dT']/sc.dT_sd[None,None,:];pm=(z['M']-sc.sm_mu[None,None,:])/sc.sm_sd[None,None,:]
    with np.load(r/'soilsens/models/cache/val.npz',allow_pickle=True) as z:
        yt=z['yT']/sc.dT_sd[None,None,:];ym=(z['yM']-sc.sm_mu[None,None,:])/sc.sm_sd[None,None,:];mt=z['mT'];mm=z['mM']
    total=0.
    for i in range(0,len(pt),1024):
        sl=slice(i,i+1024);lt=np.sum(abs(pt[sl]-yt[sl])*mt[sl])/mt[sl].sum();lm=np.sum(abs(pm[sl]-ym[sl])*mm[sl])/mm[sl].sum();total+=(lt+lm)*len(pt[sl])
    h['saved_prediction_recomputed_original_batch_weighted_val_loss']=float(total/len(pt))
    h['prediction_source']=predpath.relative_to(r).as_posix()
    assert abs(h['saved_prediction_recomputed_original_batch_weighted_val_loss']-h['thresholded_best_value'])<1e-6
    del pt,pm,yt,ym,mt,mm
(a.out/'MAIN_HISTORICAL_TRAINING_RULE_REPLAY.json').write_text(json.dumps(histories,indent=2),encoding='utf8')

with np.load(r/'soilsens/models/cache/eval_spell.npz',allow_pickle=True) as z:b={k:z[k] for k in ['yT','mT','station','time']}
inv=pd.read_csv(r/'results/06_forecast_benchmark/issue_inventory.csv',parse_dates=['issue']);scores=pd.read_csv(r/'results/06_forecast_benchmark/forecast_scores.csv',parse_dates=['issue'])
pop=inv[(inv.split=='val')&inv.init_ok&inv.past_ok&inv.out20_ok&inv.out50_ok][['station','issue']]
key=pd.DataFrame(dict(station=b['station'],issue=pd.to_datetime(b['time']),row=np.arange(len(b['time']))))
events=key.merge(scores.merge(pop,on=['station','issue']),on=['station','issue']);assert len(events)==716
idx=events.row.to_numpy();aggregation=[];latest=[];registry=json.loads((r/'soilsens/models/verified/registry.json').read_text())['models']
for v in ['V1','V2','V3','V4']:
    predictions=[np.load(path)['dT'][idx] for path in sorted((r/'soilsens/results/forecast/multiseed').glob(f'pred_gru_{v}_s*_eval_spell.npz'))];assert len(predictions)==3
    selected=np.load(r/registry['GRUr_'+v]['predictions']['eval_spell'])['dT'][idx]
    for di,depth in [(2,20),(3,50)]:
        for horizon in [24,48,72]:
            mask=b['mT'][idx,:horizon,di];truth=b['yT'][idx,:horizon,di];n=mask.sum(1);assert (n>0).all()
            def eventmae(pred):return np.where(mask,abs(pred[:,:horizon,di]-truth),0).sum(1)/n
            mean_seed_error=np.mean([eventmae(pred) for pred in predictions],axis=0)
            ensemble_error=eventmae(np.mean(predictions,axis=0))
            aggregation.append(dict(variant=v,depth_cm=depth,horizon_h=horizon,events=716,mean_individual_seed_MAE=float(mean_seed_error.mean()),true_mean_prediction_ensemble_MAE=float(ensemble_error.mean()),difference=float(mean_seed_error.mean()-ensemble_error.mean())))
            err=eventmae(selected)
            for baseline in ['B1','B2','C1','C2','C3','RECON']:
                ref=events[f'{baseline}_T{depth}_h1_{horizon}_mae'].to_numpy()
                latest.append(dict(model='GRUr_'+v,depth_cm=depth,horizon_h=horizon,baseline=baseline,events=716,model_MAE=float(err.mean()),baseline_MAE=float(ref.mean()),difference=float(np.mean(ref-err))))
pd.DataFrame(aggregation).to_csv(a.out/'MAIN_HISTORICAL_SEED_VS_ENSEMBLE.csv',index=False)
pd.DataFrame(latest).to_csv(a.out/'RECOMPUTED_CORRECTED_GRU_ORIGINAL716.csv',index=False)
stored=pd.read_csv(r/'soilsens/results/framework_20261217/consolidated/Original716_Updated_Baseline_Comparison.csv');delta=[]
for row in latest:
    m=stored[(stored.model==row['model'])&(stored.depth_cm==row['depth_cm'])&(stored.horizon_h==row['horizon_h'])&(stored.baseline==row['baseline'])]
    assert len(m)==1
    delta.append(abs(float(m.model_mean_event_MAE.iloc[0])-row['model_MAE']))
summary=dict(historical_learning_curves_checked=len(histories),historical_curves_where_thresholded_and_raw_minimum_epochs_differ=[x for x in histories if x['definitions_differ']],
    updated_event_table_rows_recomputed=len(latest),max_difference_from_saved_corrected_model_MAE=max(delta),
    ensemble_scope='Historical identical_event_vs_baselines.py/evaluate_vs_baselines averages individual-seed MAEs despite GRU_ens3 naming; common_mask evaluator averages predictions correctly. New registered selected-checkpoint comparison uses one selected seed and is not affected.',
    baseline_canonical_files_identical_to_main=all(subprocess.check_output(['git','rev-parse','origin/main:'+path],cwd=r)==subprocess.check_output(['git','rev-parse','HEAD:'+path],cwd=r) for path in ['results/06_forecast_benchmark/forecast_scores.csv','results/06_forecast_benchmark/issue_inventory.csv']),
    scope='No retraining, model changes, source edits or full historical benchmark re-execution. Saved-prediction re-scoring on identical716events plus exact source replay records accompany this check.')
(a.out/'MAIN_FORECAST_RESULT_CHECK.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
print(json.dumps(summary,indent=2));print(pd.DataFrame(aggregation).query('horizon_h==72').to_string(index=False));print(pd.DataFrame(latest).query('model=="GRUr_V4" and horizon_h==72').to_string(index=False))
