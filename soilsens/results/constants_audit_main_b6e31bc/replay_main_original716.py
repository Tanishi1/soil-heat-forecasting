"""Exact main original-event replay and predeclared identification-gate sensitivity.

Only the .3/1.2 diagnostic policies change the width gate and its derived
development diffusivity references. The .6 policy reproduces main unchanged.
No original source/results are written. Completed issue-policy rows resume.
"""
import argparse,json,os,sys,time
from pathlib import Path
import numpy as np,pandas as pd
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();r=a.repo.resolve();out=a.out.resolve()
os.environ['SOIL_WS_ROOT']=str(out/'isolated_workspace');os.environ['NUMBA_CACHE_DIR']=str(out/'isolated_workspace/numba_cache')
sys.path.insert(0,str(out/'main_source/src'))
import forecastlib as F
import pilotA_estimator as P
F.DATA=str(r/'data/phase3_processed_hourly')
with np.load(r/'soilsens/models/cache/eval_spell.npz',allow_pickle=True) as z:keys=pd.DataFrame(dict(station=z['station'],issue=pd.to_datetime(z['time'])))
inv=pd.read_csv(r/'results/06_forecast_benchmark/issue_inventory.csv',parse_dates=['issue']);scores=pd.read_csv(r/'results/06_forecast_benchmark/forecast_scores.csv',parse_dates=['issue'])
pop=inv[(inv.split=='val')&inv.init_ok&inv.past_ok&inv.out20_ok&inv.out50_ok][['station','issue']];events=keys.merge(scores.merge(pop,on=['station','issue']),on=['station','issue']);assert len(events)==716
table=pd.read_csv(r/'results/03_phase3_events_and_pilotA/archive_pre_diag/pilotA_part2_dev.csv');valid=table.usable&pd.to_datetime(table.start).dt.year.le(2017)
interior=(table.w1_lna>P.LA[0])&(table.w1_lna<P.LA[-1])&(table.w1_lo>P.LA[0])&(table.w1_hi<P.LA[-1]);references={}
for width in [.3,.6,1.2]:
    use=valid&interior&((table.w1_hi-table.w1_lo)<=width);selected=table[use];group=selected.groupby('station').w1_lna.agg(['median','count'])
    references[width]=dict(global_alpha=float(np.exp(selected.w1_lna.median())),n=int(use.sum()),station_alpha={s:float(np.exp(row['median'])) for s,row in group.iterrows() if row['count']>=2})
(out/'MAIN_ALPHA_GATE_REFERENCES.json').write_text(json.dumps(references,indent=2),encoding='utf8')
path=out/'ORIGINAL716_GATE_REPLAY.csv';rows=pd.read_csv(path).to_dict('records') if path.exists() else [];done={(x['station'],str(pd.Timestamp(x['issue'])),float(x['width_gate'])) for x in rows}
width_current=.6;original_fit=F.fit_window;cache={}
def fit_with_gate(hf):
    key=hf.to_numpy().tobytes()
    if key not in cache:cache[key]=original_fit(hf)
    result=dict(cache[key]);result['ident']=bool(P.LA[0]<result['lna']<P.LA[-1] and result['lo']>P.LA[0] and result['hi']<P.LA[-1] and result['hi']-result['lo']<=width_current)
    return result
F.fit_window=fit_with_gate;start=time.time();count=0
for station,group in events.groupby('station'):
    cache.clear();st=F.Station(station,references[.6]['global_alpha'],references[.6]['station_alpha'].get(station,references[.6]['global_alpha']))
    for row in group.itertuples():
        issue=pd.Timestamp(row.issue);i=st.df.index.get_loc(issue);truth=st.df.iloc[i+1:i+73]
        for width_current in [.3,.6,1.2]:
            key=(station,str(issue),width_current)
            if key in done:continue
            ref=references[width_current];st.alpha_global=ref['global_alpha'];st.alpha_station=ref['station_alpha'].get(station,ref['global_alpha'])
            fc=F.forecast_all(st,issue,with_recon=width_current==.6)
            result=dict(station=station,issue=str(issue),width_gate=width_current,alpha_C2=fc['alpha_C2'],alpha_C2_fitted=fc['alpha_C2_fitted'])
            for di,depth in enumerate([20,50]):
                obs=truth[f'T{depth}'].to_numpy()
                for model in ['B1','B2','C1','C2','C3']+(['RECON'] if width_current==.6 else []):
                    value=float(np.nanmean(abs(fc[model][:,di]-obs)));result[f'{model}_T{depth}_MAE72']=value
                    if width_current==.6:result[f'{model}_T{depth}_delta_from_archive']=value-float(getattr(row,f'{model}_T{depth}_h1_72_mae'))
            rows.append(result);done.add(key);count+=1
        if count and count%75==0:
            pd.DataFrame(rows).to_csv(path,index=False);print('SAVED',len(rows),'of',716*3,'elapsed',round(time.time()-start,1),flush=True)
pd.DataFrame(rows).to_csv(path,index=False);df=pd.DataFrame(rows);summary=[]
assert len(df)==716*3
for width,g in df.groupby('width_gate'):
    assert len(g)==716
    for depth in [20,50]:
        for model in ['B1','B2','C1','C2','C3']+(['RECON'] if width==.6 else []):
            summary.append(dict(width_gate=width,depth_cm=depth,model=model,n_events=len(g),mean_event_MAE=float(g[f'{model}_T{depth}_MAE72'].mean()),n_recent_alpha_identified=int(g.alpha_C2_fitted.sum())))
pd.DataFrame(summary).to_csv(out/'ORIGINAL716_GATE_SUMMARY.csv',index=False)
base=df[df.width_gate==.6];columns=[c for c in base if c.endswith('_delta_from_archive')];worst=float(np.nanmax(abs(base[columns].to_numpy())))
receipt=dict(events_per_policy=716,n_policy_runs=len(df),policies=[.3,.6,1.2],main_policy=.6,max_abs_main_MAE_difference_from_archive=worst,all_finite_main=bool(np.isfinite(base[[f'{m}_T{d}_MAE72' for m in ['B1','B2','C1','C2','C3','RECON'] for d in [20,50]]]).all().all()),elapsed_s=time.time()-start,scope='All716original evaluation issues replayed from exact main source. Sensitivity changes identification width and the development references derived with that same gate; empirical choices are not optimized on evaluation error. No GRU retraining or local cable-model run.')
assert worst<1e-10 and receipt['all_finite_main']
(out/'ORIGINAL716_REPLAY_VERIFICATION.json').write_text(json.dumps(receipt,indent=2),encoding='utf8');print(json.dumps(receipt,indent=2));print(pd.DataFrame(summary).to_string(index=False))
