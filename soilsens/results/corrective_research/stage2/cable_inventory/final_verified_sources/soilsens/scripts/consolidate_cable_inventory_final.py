"""Matched complete construction comparisons, not observed validation errors."""
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];base=ROOT/'soilsens/results/corrective_research/stage2/cable_inventory';out=base/'comparison_final'
out.mkdir(parents=True,exist_ok=True)
def read_case(directory,horizon):
    done=json.loads((directory/'COMPLETED.json').read_text());assert done['status']=='ok' and abs(done['completed_h']-horizon)<1e-9
    frame=pd.read_csv(directory/'trajectory.csv');assert frame.t_h.iloc[0]==0. and abs(frame.t_h.iloc[-1]-horizon)<1e-9
    return done,frame
def differences(old,new,horizon,dt):
    times=np.linspace(0.,horizon,round(horizon/dt)+1)
    T=np.interp(times,new.t_h,new.T_conductor_max_C)-np.interp(times,old.t_h,old.T_conductor_max_C)
    M=np.interp(times,new.t_h,new.theta_near_cable_mean)-np.interp(times,old.t_h,old.theta_near_cable_mean)
    return dict(peak_temperature_difference_C=float(new.T_conductor_max_C.max()-old.T_conductor_max_C.max()),
        max_abs_temperature_difference_C=float(abs(T).max()),mean_temperature_difference_C=float(T.mean()),
        rms_temperature_difference_C=float(np.sqrt(np.mean(T**2))),final_temperature_difference_C=float(T[-1]),
        max_abs_near_theta_difference=float(abs(M).max()),final_near_theta_difference=float(M[-1]),
        evaluation_horizon_h=horizon,evaluation_samples=len(times),evaluation_dt_h=dt,
        scope='Uniform identical full-window evaluation times;these are model differences,not observed MAE/RMSE.')
frames={};summary=[];deltas=[];electrical=[]
campaign=base/'full_screening_v1';manifest=json.loads((campaign/'REQUESTED_CAMPAIGN.json').read_text())
assert json.loads((campaign/'LIVE_STATUS.json').read_text())==dict(requested=8,successful=8,terminal=8)
for job in manifest['jobs']:
    directory=campaign/job['id'];done,frame=read_case(directory,72.);frames[(job['load'],job['variant'])]=frame
    summary.append(dict(**job,fidelity='screening',**done))
    request=json.loads((directory/'request.json').read_text());cfg=request['config'];assert len(cfg['cables'])==1
    ct=cfg['cable_types'][cfg['cables'][0]['cable_type']];c=ct['conductor'];v=lambda x:float(x['value'])
    Rref=v(c['R_dc_ref_ohm_per_m']);alpha=v(c['alpha_per_K']);Tref=v(c['T_ref_C']);Y=v(ct['losses']['skin_proximity_factor_Y'])
    shape=cfg['loading']['future']['current_A'];tm=(frame.t_h.values[1:]+frame.t_h.values[:-1])/2.
    times=np.asarray(shape['t_h']);currents=np.asarray(shape['values']);declared=currents[np.maximum(0,np.searchsorted(times,tm,side='right')-1)]
    actual=frame.I_interval_A.values[1:];np.testing.assert_array_equal(actual,declared)
    q=actual**2*Rref*(1.+alpha*(frame.T_C1_C.values[1:]-Tref))*(1.+Y)
    electrical.append(dict(**job,R_reference_ohm_m=Rref,alpha_per_K=alpha,T_reference_C=Tref,skin_factor=Y,
        max_abs_declared_vs_applied_A=float(abs(actual-declared).max()),
        future_electrical_energy_J_m=float(np.sum(q*np.diff(frame.t_h.values)*3600.)),
        scope='Same electrical law/parameters;integrated power differs only through physical R(T) feedback. Uses conductor-volume mean,not hotspot,for resistance.'))
for load in ['constant','cyclic']:
    for variant in ['nominal','tape','both']:deltas.append(dict(load=load,variant=variant,**differences(frames[(load,'base')],frames[(load,variant)],72.,.25)))
pd.DataFrame(summary).to_csv(out/'COMPLETE_FULL_CASES.csv',index=False)
pd.DataFrame(deltas).to_csv(out/'MATCHED_FULL_DIFFERENCES.csv',index=False)
pd.DataFrame(electrical).to_csv(out/'ELECTRICAL_SOURCE_AUDIT.csv',index=False)
assert len({(r['R_reference_ohm_m'],r['alpha_per_K'],r['T_reference_C'],r['skin_factor']) for r in electrical})==1
# Reused exact-source-compatible fine-grid baseline is bound separately.
fine_done,fine=read_case(base/'full_reference_v1/constant_both',72.)
_,old_fine=read_case(base.parent/'integrated_reference_v1',72.)
fine_delta=differences(old_fine,fine,72.,.25);grid_delta=differences(frames[('constant','both')],fine,72.,.25)
pd.DataFrame([dict(comparison='combined versus fine baseline',**fine_delta),dict(comparison='combined fine versus screening',**grid_delta)]).to_csv(out/'FINE_REFERENCE_DIFFERENCES.csv',index=False)
transients=[];transient_frames={}
for folder,dt,variants in [('transient_1min_v1',1/60.,['base','nominal','tape','both']),('transient_30s_v1',1/120.,['base','nominal']),('transient_15s_v1',1/240.,['base','nominal'])]:
    old_done,old=read_case(base/folder/'constant_base',2.)
    for variant in variants:
        done,frame=read_case(base/folder/f'constant_{variant}',2.);transient_frames[(dt,variant)]=frame
        if variant!='base':transients.append(dict(dt_s=dt*3600.,variant=variant,**differences(old,frame,2.,dt)))
pd.DataFrame(transients).to_csv(out/'SHORT_TRANSIENT_DIFFERENCES.csv',index=False)
colors=dict(base='black',nominal='#d97706',tape='#2563eb',both='#059669')
labels=dict(base='Frozen template',nominal='Nominal-metal capacity',tape='Explicit Cu tape',both='Both alternatives')
fig,axes=plt.subplots(2,2,figsize=(12,7))
for i,load in enumerate(['constant','cyclic']):
    baseline=frames[(load,'base')]
    for variant in ['base','nominal','tape','both']:
        frame=frames[(load,variant)]
        axes[i,0].plot(frame.t_h,frame.T_conductor_max_C,color=colors[variant],label=labels[variant])
        if variant!='base':
            axes[i,1].plot(frame.t_h,frame.T_conductor_max_C-np.interp(frame.t_h,baseline.t_h,baseline.T_conductor_max_C),color=colors[variant],label=labels[variant])
    axes[i,0].set_title(load.capitalize()+' electrical loading');axes[i,1].set_title('Difference from frozen template')
    axes[i,0].set_ylabel('Conductor hotspot (C)');axes[i,1].set_ylabel('Temperature difference (C)')
    for ax in axes[i]:ax.set_xlabel('Hours after forecast issue');ax.grid(alpha=.2);ax.legend(fontsize=8)
fig.suptitle('Complete72h hypothetical-installation controls after matched96h prior loading',fontsize=11);fig.tight_layout()
for extension in ['png','svg']:fig.savefig(out/f'Cable_Construction_Full_Comparison.{extension}',dpi=180)
plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(11,3.8))
for variant in ['nominal','tape','both']:
    old=transient_frames[(1/60.,'base')];frame=transient_frames[(1/60.,variant)]
    axes[0].plot(frame.t_h*60.,frame.T_conductor_max_C-np.interp(frame.t_h,old.t_h,old.T_conductor_max_C),color=colors[variant],label=labels[variant])
for dt,style in [(1/60.,'-'),(1/120.,'--'),(1/240.,':')]:
    old=transient_frames[(dt,'base')];frame=transient_frames[(dt,'nominal')]
    axes[1].plot(frame.t_h*60.,frame.T_conductor_max_C-np.interp(frame.t_h,old.t_h,old.T_conductor_max_C),linestyle=style,label=f'{dt*3600.:g}s timestep')
axes[0].set_title('Complete2h load-step diagnostic');axes[1].set_title('Nominal-metal effect: timestep refinement')
for ax in axes:ax.set_xlabel('Minutes after load step');ax.set_ylabel('Conductor difference (C)');ax.grid(alpha=.2);ax.legend(fontsize=8)
fig.tight_layout()
for extension in ['png','svg']:fig.savefig(out/f'Cable_Inertia_Transient.{extension}',dpi=180)
plt.close(fig)
_,baseline=read_case(campaign/'constant_base',72.)
previous=pd.read_csv(base.parent/'constitutive_resolution/full_v1/sand_N2400/trajectory.csv')
default_replay={key:float(abs(baseline[key]-previous[key]).max()) for key in ['T_conductor_max_C','theta_near_cable_mean','theta_native_mean','theta_backfill_mean']}
assert all(value==0. for value in default_replay.values())
result=dict(full_successes=11,full_screening=summary,matched_differences=deltas,transient_differences=transients,
    fine_reference_result=fine_done,fine_reference_effect=fine_delta,combined_grid_difference=grid_delta,
    default_replay=default_replay,source_law_audit='ELECTRICAL_SOURCE_AUDIT.csv',
    maximum_water_relative=max(r['max_water_relative'] for r in summary+[fine_done]),
    maximum_energy_relative=max(r['max_energy_relative'] for r in summary+[fine_done]),
    maximum_local_energy_J_m=max(r['max_local_energy_J_m'] for r in summary+[fine_done]),
    source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    interpretation='No parameter selected by experimental error. These hypothetical controls do not validate Darmstadt,station-specific soil or measured ampacity. Nominal capacity neglects void/filler heat and strand lay;screen homogenization/polymer properties remain approximate.')

# Separate two-level spatial/angular checks from timestep controls.
finer=[];finer_frames={};finer_results=[]
for variant,coarse in [('base',old_fine),('both',fine)]:
    done,frame=read_case(base/f'finer1mm64_{variant}_v1'/f'constant_{variant}',72.)
    finer_results.append(done);finer_frames[variant]=frame
    finer.append(dict(comparison=f'{variant}:1mm64 versus2mm32',**differences(coarse,frame,72.,.25)))
finer.append(dict(comparison='combined versus baseline at1mm64',**differences(finer_frames['base'],finer_frames['both'],72.,.25)))
times=np.linspace(0.,72.,289)
fine_effect=np.interp(times,fine.t_h,fine.T_conductor_max_C)-np.interp(times,old_fine.t_h,old_fine.T_conductor_max_C)
finer_effect=np.interp(times,finer_frames['both'].t_h,finer_frames['both'].T_conductor_max_C)-np.interp(times,finer_frames['base'].t_h,finer_frames['base'].T_conductor_max_C)
finer_stability=dict(max_abs_effect_change_C=float(abs(finer_effect-fine_effect).max()),
    peak_effect_change_C=float(finer[-1]['peak_temperature_difference_C']-fine_delta['peak_temperature_difference_C']),
    scope='Two coupled mesh/angular refinement levels;not an independent asymptotic order estimate or a guarantee for other material/load states.')
pd.DataFrame(finer).to_csv(out/'FINER_SPATIAL_ANGULAR_CHECK.csv',index=False)
temporal=[]
for dt in [1/60.,1/120.]:
    for variant in ['base','nominal']:
        temporal.append(dict(coarser_dt_s=dt*3600.,finer_dt_s=dt*1800.,variant=variant,
            **differences(transient_frames[(dt,variant)],transient_frames[(dt/2.,variant)],2.,dt)))
pd.DataFrame(temporal).to_csv(out/'TRANSIENT_TIMESTEP_CHECK.csv',index=False)
fig,axes=plt.subplots(1,2,figsize=(11,3.8))
for variant,color in [('base','black'),('both','#059669')]:
    coarse=old_fine if variant=='base' else fine;frame=finer_frames[variant]
    axes[0].plot(times,np.interp(times,frame.t_h,frame.T_conductor_max_C)-np.interp(times,coarse.t_h,coarse.T_conductor_max_C),color=color,label=labels[variant])
axes[1].plot(times,fine_effect,label='2mm,32sectors');axes[1].plot(times,finer_effect,'--',label='1mm,64sectors')
axes[0].set_title('Joint spatial/angular refinement');axes[0].set_ylabel('1mm64 minus2mm32(C)')
axes[1].set_title('Combined construction effect');axes[1].set_ylabel('Combined minus baseline(C)')
for ax in axes:ax.set_xlabel('Hours after issue');ax.grid(alpha=.2);ax.legend(fontsize=8)
fig.tight_layout()
for extension in ['png','svg']:fig.savefig(out/f'Cable_Inventory_Refinement.{extension}',dpi=180)
plt.close(fig)
def terminal_state(directory):
    candidates=list((directory/'journal').glob('candidate_*/latest.json'));assert len(candidates)==1
    latest=json.loads(candidates[0].read_text())
    pointer=latest.get('state')
    assert pointer is not None,latest
    return candidates[0].parent/pointer
# The initial whole-trajectory identity already establishes the default replay.
# Additionally compare the complete accepted final-state arrays when pointers exist.
directory=campaign/'constant_base';previous_dir=base.parent/'constitutive_resolution/full_v1/sand_N2400'
state_identity={}
try:
    with np.load(terminal_state(directory)) as a,np.load(terminal_state(previous_dir)) as b:
        for key in a.files:
            assert key in b.files
            np.testing.assert_array_equal(a[key],b[key]);state_identity[key]=True
except AssertionError as exc:
    raise AssertionError('Complete final state default identity failed') from exc
result.update(finer_checks=finer,finer_effect_stability=finer_stability,transient_timestep_checks=temporal,
    final_default_state_array_identity=state_identity,
    maximum_water_relative=max(result['maximum_water_relative'],*(x['max_water_relative'] for x in finer_results)),
    maximum_energy_relative=max(result['maximum_energy_relative'],*(x['max_energy_relative'] for x in finer_results)),
    maximum_local_energy_J_m=max(result['maximum_local_energy_J_m'],*(x['max_local_energy_J_m'] for x in finer_results)))

(out/'SUMMARY.json').write_text(json.dumps(result,indent=2)+'\n')
print(pd.DataFrame(deltas)[['load','variant','peak_temperature_difference_C','max_abs_temperature_difference_C','final_near_theta_difference']].to_string(index=False))
print(pd.DataFrame(transients)[['dt_s','variant','max_abs_temperature_difference_C','final_temperature_difference_C']].to_string(index=False))
