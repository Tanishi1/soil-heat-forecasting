"""Compare complete matched electrical controls; no observed-error or calibration claim."""
from pathlib import Path
import argparse,copy,hashlib,json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main(a):
    a.campaign=a.campaign.resolve();a.out=a.out.resolve()
    request_path=a.campaign/'REQUESTED_CAMPAIGN.json';request=json.loads(request_path.read_text())
    assert request['pre_h']==96. and request['horizon_h']==72. and len(request['jobs'])==6
    # Read only complete terminal jobs, with the same source and input binding.
    for rel,digest in request['source_sha256'].items():assert sha(a.campaign/'executed_sources'/rel)==digest,rel
    for rel,digest in request['input_sha256'].items():assert sha(ROOT/rel)==digest,rel
    frames={};warm={};results=[];configs={};artifacts={}
    for job in request['jobs']:
        folder=a.campaign/job['id'];result=json.loads((folder/'COMPLETED.json').read_text())
        assert result['status']=='ok',(job['id'],result)
        trace=pd.read_csv(folder/'trajectory.csv');history=pd.read_csv(folder/'warmup.csv')
        assert trace.t_h.iloc[0]==0. and trace.t_h.iloc[-1]==72. and history.t_h.iloc[0]==-96. and history.t_h.iloc[-1]==0.
        assert trace.t_h.is_unique and history.t_h.is_unique
        assert np.isfinite(trace[['t_h','T_conductor_max_C','theta_near_cable_mean']]).all().all()
        key=(job['material'],job['processing']);frames[key]=trace;warm[key]=history
        cfg=json.loads((folder/'request.json').read_text())['config'];configs[key]=cfg
        results.append(dict(**job,**result))
        for name in ['trajectory.csv','warmup.csv','COMPLETED.json','request.json','EFFECTIVE_MATERIALS.json']:
            p=folder/name;artifacts[p.relative_to(ROOT).as_posix()]=sha(p)
    differences=[];identities=[]
    for material in ['sand','silt','loam']:
        old=frames[(material,'binned_0p005')];new=frames[(material,'raw_unique')]
        np.testing.assert_array_equal(old.t_h,new.t_h)
        np.testing.assert_array_equal(warm[(material,'binned_0p005')].t_h,warm[(material,'raw_unique')].t_h)
        old_cfg=copy.deepcopy(configs[(material,'binned_0p005')]);new_cfg=copy.deepcopy(configs[(material,'raw_unique')])
        for cfg in [old_cfg,new_cfg]:
            for m in cfg['materials'].values():m.get('conductivity',{}).pop('processing',None)
        assert old_cfg==new_cfg,'A change other than thermal processing entered the paired model'
        dT=new.T_conductor_max_C-old.T_conductor_max_C;dM=new.theta_near_cable_mean-old.theta_near_cable_mean
        dt=np.diff(old.t_h.to_numpy());values=dT.to_numpy()
        # Exact squared integral of the piecewise-linear trajectory difference.
        rms=np.sqrt(np.sum(dt*(values[:-1]**2+values[:-1]*values[1:]+values[1:]**2)/3.)/72.)
        differences.append(dict(material=material,peak_binned_C=float(old.T_conductor_max_C.max()),peak_raw_C=float(new.T_conductor_max_C.max()),
            peak_difference_C=float(new.T_conductor_max_C.max()-old.T_conductor_max_C.max()),max_abs_temperature_difference_C=float(abs(dT).max()),
            time_weighted_RMS_temperature_difference_C=float(rms),max_abs_near_theta_difference=float(abs(dM).max()),
            final_near_theta_difference=float(dM.iloc[-1]),binned_drying_drop=float(old.theta_near_cable_mean.iloc[0]-old.theta_near_cable_mean.iloc[-1]),
            raw_drying_drop=float(new.theta_near_cable_mean.iloc[0]-new.theta_near_cable_mean.iloc[-1]),
            comparison='Complete72h matched electrical predictions;differences are not errors against cable observations.'))
        previous=ROOT/f'soilsens/results/corrective_research/stage2/constitutive_resolution/full_v1/{material}_N2400'
        verified=[]
        for name,now in [('trajectory.csv',old),('warmup.csv',warm[(material,'binned_0p005')])]:
            archived=pd.read_csv(previous/name)
            assert list(archived.columns)==list(now.columns)
            if not a.numerical_correction:
                for column in archived:
                    pd.testing.assert_series_equal(archived[column],now[column],check_exact=True,obj=material+'/'+name+'/'+column)
            else:
                np.testing.assert_array_equal(archived.t_h,now.t_h)
                previous_config=json.loads((previous/'request.json').read_text())['config']
                assert previous_config==configs[(material,'binned_0p005')],'Physical configuration changed beyond numerical lookup'
            physical_differences={column:float(abs(now[column]-archived[column]).max()) for column in ['T_conductor_max_C','theta_near_cable_mean','theta_native_mean','theta_backfill_mean']}
            verified.append(dict(file=name,columns=len(archived.columns),rows=len(archived),archived_sha256=sha(previous/name),current_sha256=sha(a.campaign/(material+'_binned_0p005')/name),max_physical_differences=physical_differences))
        identities.append(dict(material=material,historical_identity_required=not a.numerical_correction,all_recorded_columns_exactly_equal_with_matching_missing_values=all(pd.read_csv(previous/f['file']).equals(frames[(material,'binned_0p005')] if f['file']=='trajectory.csv' else warm[(material,'binned_0p005')]) for f in verified),files=verified))
    a.out.mkdir(parents=True,exist_ok=False)
    pd.DataFrame(results).to_csv(a.out/'COMPLETE_CASE_REGISTER.csv',index=False)
    pd.DataFrame(differences).to_csv(a.out/'MATCHED_PROCESSING_DIFFERENCES.csv',index=False)
    fig,axes=plt.subplots(3,2,figsize=(11,9),layout='constrained')
    fig2,delta_axes=plt.subplots(3,2,figsize=(11,9),layout='constrained')
    for i,material in enumerate(['sand','silt','loam']):
        for processing,label in [('binned_0p005','Historical0.005 bins'),('raw_unique','Raw unique moisture')]:
            trace=frames[(material,processing)]
            axes[i,0].plot(trace.t_h,trace.T_conductor_max_C,label=label)
            axes[i,1].plot(trace.t_h,trace.theta_near_cable_mean,label=label)
        old=frames[(material,'binned_0p005')];new=frames[(material,'raw_unique')]
        delta_axes[i,0].plot(old.t_h,new.T_conductor_max_C-old.T_conductor_max_C)
        delta_axes[i,1].plot(old.t_h,new.theta_near_cable_mean-old.theta_near_cable_mean)
        for panels in [axes,delta_axes]:
            for ax in panels[i]:ax.set_title(material.capitalize()+' bedding');ax.set_xlabel('Hours after issue');ax.grid(alpha=.2)
        axes[i,0].set_ylabel('Conductor maximum (C)');axes[i,1].set_ylabel('Near-cable moisture (m3/m3)')
        delta_axes[i,0].set_ylabel('Raw minus binned conductor (C)');delta_axes[i,1].set_ylabel('Raw minus binned moisture (m3/m3)')
        axes[i,0].legend(fontsize=8);axes[i,1].legend(fontsize=8)
    fig.suptitle('Thermal source processing:complete matched electrical assessments')
    fig2.suptitle('Thermal source processing:paired trajectory differences')
    for figure,name in [(fig,'Thermal_Processing_Trajectories'),(fig2,'Thermal_Processing_Differences')]:
        for ext in ['png','svg']:figure.savefig(a.out/f'{name}.{ext}',dpi=180)
        plt.close(figure)
    result=dict(successes=6,numerical_correction_mode=a.numerical_correction,differences=differences,historical_default_identities=identities,
        max_water_relative=max(r['max_water_relative'] for r in results),max_energy_relative=max(r['max_energy_relative'] for r in results),
        max_abs_energy_J_m=max(r['max_abs_energy_J_m'] for r in results),max_local_energy_J_m=max(r['max_local_energy_J_m'] for r in results),
        request_sha256=sha(request_path),input_result_sha256=artifacts,consolidator_sha256=sha(Path(__file__)),
        interpretation='No calibration or default promotion. Material-specific closures are held fixed within pairs. Source uncertainty and severe840h drying are not resolved by a72h hypothetical installation. No new observed ampacity specimens or matched-rating sample count.')
    (a.out/'VERIFIED.json').write_text(json.dumps(result,indent=2)+'\n')
    print(pd.DataFrame(differences).to_string(index=False))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--campaign',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--numerical-correction',action='store_true');main(p.parse_args())
