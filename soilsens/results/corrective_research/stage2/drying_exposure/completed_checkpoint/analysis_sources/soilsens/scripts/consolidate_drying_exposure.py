"""Score only complete matched840h numerical controls;retain refused prefixes."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'proposal/code/07_local_ground_model')]
import reconstruct_darmstadt as D
from soilsens.scripts.drying_exposure_campaign import CASE,VARIANTS
WINDOWS=[('primary',24.,648.),('rewetting',648.,840.),('full',24.,840.)]
def score(frame,times,values,column,lo,hi):
    mask=(times>=lo)&(times<=hi);observed=values[mask];predicted=np.interp(times[mask],frame.t_h,frame[column])
    assert len(observed)>0 and np.isfinite(predicted).all()
    error=predicted-observed
    return dict(n=len(observed),MAE=float(abs(error).mean()),RMSE=float(np.sqrt(np.mean(error**2))),bias=float(error.mean()),
        peak_error=float(predicted.max()-observed.max()),evaluated_timestamps_sha256=hashlib.sha256(np.ascontiguousarray(times[mask]).tobytes()).hexdigest())
def main(a):
    base=ROOT/'soilsens/results/corrective_research/stage2/drying_exposure';out=a.out or base/'comparison_v1';out.mkdir(parents=True,exist_ok=True)
    register=[];frames={};details={}
    for variant in VARIANTS:
        folder=base/'full_v1'/variant;complete=folder/'COMPLETED.json'
        if not complete.exists():register.append(dict(variant=variant,status='active_or_incomplete',full_horizon_metrics_valid=False));continue
        receipt=json.loads(complete.read_text());result=folder/receipt['result'];assert hashlib.sha256(result.read_bytes()).hexdigest()==receipt['result_sha256']
        data=json.loads(result.read_text());valid=receipt['status']=='ok' and data['status']=='ok' and data['completed_end_h']==840.
        register.append(dict(variant=variant,status=receipt['status'],completed_h=data['completed_end_h'],full_horizon_metrics_valid=valid,error=data.get('error')))
        if valid:
            frame=pd.read_csv(result.with_suffix('.csv'));assert frame.t_h.iloc[0]==0. and frame.t_h.iloc[-1]==840.
            frames[variant]=frame;details[variant]=data
    pd.DataFrame(register).to_csv(out/'EXPERIMENT_REGISTER.csv',index=False)
    if len(frames)!=3:
        (out/'STATUS.json').write_text(json.dumps(dict(complete_matched_cases=len(frames),requested=3,comparison_ready=False,
            reason='No full-window comparison or figure produced until all three matched controls are complete and valid.'),indent=2)+'\n')
        print('MATCHED_COMPARISON_PENDING',len(frames),'/3');return
    T,L,W,M=D.load();ts,vs=D.ser_of(T,'MF_III_CL_sheath_sand','temperature_C')
    water=M[(M.sensor_id=='MF_III_CL_VWC_sand')&(M.volumetric_water_content_pct>0)&(M.volumetric_water_content_pct<100)].sort_values('elapsed_time_h')
    tm=water.elapsed_time_h.to_numpy();vm=water.volumetric_water_content_pct.to_numpy()/100.
    observed_drop=float(vm[0]-vm[tm<=648.].min());rows=[]
    for variant,frame in frames.items():
        drydrop=float(frame.theta_probe.iloc[0]-frame.loc[frame.t_h<=648.,'theta_probe'].min())
        rewet=float(np.interp(840.,frame.t_h,frame.theta_probe)-np.interp(648.,frame.t_h,frame.theta_probe))
        for name,lo,hi in WINDOWS:
            row=dict(variant=variant,window=name,start_h=lo,end_h=hi,drying_drop=drydrop,observed_drying_drop=observed_drop,
                drying_recovery_pct=100.*drydrop/observed_drop,rewetting_delta=rewet,observed_rewetting_delta=float(np.interp(840.,tm,vm)-np.interp(648.,tm,vm)),
                max_mass_relative=details[variant]['max_mass_relative'],max_energy_defect_J_m=details[variant]['max_step_energy_defect_J_m'])
            row.update({'temperature_'+k:v for k,v in score(frame,ts,vs,'T_sheath_C',lo,hi).items()})
            row.update({'moisture_'+k:v for k,v in score(frame,tm,vm,'theta_probe',lo,hi).items()});rows.append(row)
    table=pd.DataFrame(rows)
    for column in ['temperature_evaluated_timestamps_sha256','moisture_evaluated_timestamps_sha256']:
        assert (table.groupby('window')[column].nunique()==1).all()
    table.to_csv(out/'MATCHED_OBSERVATION_METRICS.csv',index=False)
    deltas=[];times=np.linspace(0.,840.,3361)
    for old,new in [('fixed600','integrated600'),('integrated600','integrated2400'),('fixed600','integrated2400')]:
        change=np.interp(times,frames[new].t_h,frames[new].T_sheath_C)-np.interp(times,frames[old].t_h,frames[old].T_sheath_C)
        moisture=np.interp(times,frames[new].t_h,frames[new].theta_probe)-np.interp(times,frames[old].t_h,frames[old].theta_probe)
        deltas.append(dict(reference=old,alternative=new,max_abs_temperature_change_C=float(abs(change).max()),rms_temperature_change_C=float(np.sqrt(np.mean(change**2))),
            temperature_peak_change_C=float(frames[new].T_sheath_C.max()-frames[old].T_sheath_C.max()),max_abs_moisture_change=float(abs(moisture).max()),
            final_temperature_change_C=float(change[-1]),final_moisture_change=float(moisture[-1]),horizon_h=840.,common_samples=len(times)))
    pd.DataFrame(deltas).to_csv(out/'MATCHED_MODEL_DIFFERENCES.csv',index=False)
    fig,axes=plt.subplots(2,1,figsize=(11,7),sharex=True,layout='constrained')
    axes[0].plot(ts,vs,'k.',ms=.7,label='Observed sheath');axes[1].plot(tm,vm,'k.',ms=.8,label='Observed moisture probe')
    for variant,frame in frames.items():
        axes[0].plot(frame.t_h,frame.T_sheath_C,label=variant);axes[1].plot(frame.t_h,frame.theta_probe,label=variant)
    for ax in axes:ax.axvline(648.,color='grey',ls=':');ax.grid(alpha=.2);ax.legend(fontsize=8);ax.set_xlim(0.,840.)
    axes[0].set_ylabel('Sheath temperature(C)');axes[1].set_ylabel('Volumetric moisture');axes[1].set_xlabel('Hours from experimental issue')
    fig.suptitle('MFIII sand:matched840h storage/table controls;original initialization')
    for extension in ['png','svg']:fig.savefig(out/f'MFIII_Complete_Exposure.{extension}',dpi=180)
    plt.close(fig)
    (out/'STATUS.json').write_text(json.dumps(dict(complete_matched_cases=3,comparison_ready=True,windows=WINDOWS,
        numerical_controls=deltas,scope='Numerical/storage exposure under original declared initialization,material closures and retrospective weather. Not independent material or forecast validation.'),indent=2)+'\n')
    print(table[['variant','window','temperature_MAE','temperature_bias','moisture_MAE','drying_recovery_pct']].to_string(index=False))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path);main(p.parse_args())
