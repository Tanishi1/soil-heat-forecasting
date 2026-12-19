"""Consolidate audit evidence and check every comparison uses full windows."""
import argparse,csv,hashlib,json,subprocess,sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
base=a.out/'screening';names=['base','reference10','reference30','clay001','capacity70','copper_alpha25'];results=[];frames={}
for name in names:
    r=json.loads((base/name/'COMPLETED.json').read_text());f=pd.read_csv(base/name/'trajectory.csv')
    assert r['status']=='ok' and r['completed_end_h']==72. and r['pre_h']==96. and r['horizon_h']==72. and r['dt_h']==.25
    assert f.t_h.iloc[0]==-95.75 and f.t_h.iloc[-1]==72. and len(f)==672
    assert np.isfinite(f.T_conductor_max_C).all()
    assert r['max_mass_relative']<1e-8
    frames[name]=f;results.append(dict(case=name,peak_C=r['peak_C'],final_C=r['final_C'],max_mass_relative=r['max_mass_relative'],max_energy_J_m=r['max_energy_J_m'],runtime_s=r['runtime_s'],completed_h=r['completed_end_h'],n_steps=r['steps']))
reference=frames['base'];peak0=results[0]['peak_C']
for row in results:
    f=frames[row['case']];assert np.array_equal(reference.t_h,f.t_h)
    mask=f.t_h>=0
    row['peak_delta_from_base_C']=row['peak_C']-peak0
    row['max_abs_trajectory_delta_C']=float(abs(f.loc[mask,'T_conductor_max_C']-reference.loc[mask,'T_conductor_max_C']).max())
pd.DataFrame(results).to_csv(a.out/'FULL_WINDOW_SENSITIVITY.csv',index=False)
fig,axes=plt.subplots(1,2,figsize=(11,4.3),layout='constrained')
labels={'base':'20°C reference (retained)','reference10':'10°C reference scenario','reference30':'30°C reference scenario','clay001':'Clay fraction 0.001','capacity70':'Fixed porous capacity at 70°C','copper_alpha25':'Cu coefficient converted to 25°C'}
for name in names[:3]:
    f=frames[name];m=f.t_h>=0;axes[0].plot(f.loc[m,'t_h'],f.loc[m,'T_conductor_max_C'],label=labels[name])
axes[0].axhline(90,color='black',ls='--',lw=1);axes[0].set(xlabel='Assessment time (h)',ylabel='Conductor hotspot (°C)',title='Same environment, loading, grid and 96 h history');axes[0].legend(fontsize=8)
vals=[r['peak_delta_from_base_C'] for r in results[1:]];axes[1].barh([labels[n] for n in names[1:]],vals,color=['#4c78a8' if v<0 else '#e08339' for v in vals]);axes[1].axvline(0,color='black',lw=.8);axes[1].set(xlabel='Peak temperature change from retained case (°C)',title='One changed assumption per full-window run')
fig.suptitle('Audit sensitivity: Fairhope, 26 Nov 2020; 750 A, 72 h; 4 mm / 8 sectors / 0.25 h\nRetrospective observed environment; screening evidence, not experimental validation',fontsize=10)
fig.savefig(a.out/'constant_sensitivity.png',dpi=180);plt.close(fig)

# Reproduce full original inverse gating from saved intervals/grid positions.
tab=pd.read_csv(a.repo/'results/03_phase3_events_and_pilotA/archive_pre_diag/pilotA_part2_dev.csv');lo=np.log(5e-8);hi=np.log(5e-6);gates=[]
for prefix in ['w1','w2']:
    finite=tab[prefix+'_lna'].notna();inside=(tab[prefix+'_lna']>lo)&(tab[prefix+'_lna']<hi)&(tab[prefix+'_lo']>lo)&(tab[prefix+'_hi']<hi)
    for width in [.3,.6,1.2]:
        selected=finite&inside&((tab[prefix+'_hi']-tab[prefix+'_lo'])<=width)
        if width==.6:assert np.array_equal(selected,tab[prefix+'_ident'].fillna(False).astype(bool))
        gates.append(dict(window=prefix,width_gate=width,n_identified=int(selected.sum()),n_finite=int(finite.sum()),median_alpha_m2_s=float(np.exp(tab.loc[selected,prefix+'_lna'].median()))))
(a.out/'inverse_full_gate_sensitivity.json').write_text(json.dumps(gates,indent=2),encoding='utf8')

# Runtime configuration numbers require JSON inspection in addition to Python.
paths=['proposal/code/07_local_ground_model/installation_schema.json','proposal/code/07_local_ground_model/examples/example_pge_reference_single_cable_radial.json','proposal/code/07_local_ground_model/examples/example_darmstadt_config_IV_trefoil_direct_buried.json','proposal/code/07_local_ground_model/examples/example_darmstadt_LV_multicore_config_I.json','soilsens/experiments/registry.json','soilsens/models/verified/registry.json','soilsens/results/final_design_20261218/RECOMMENDED_CONFIGURATIONS.json','soilsens/results/final_design_20261218/DEFAULT_INSTALLATION_GEOMETRY.json','soilsens/results/framework_20261217/engineering_population/protocol.json','soilsens/results/framework_20261217/training/protocol.json']
rows=[]
def walk(value,path,trail,context=None):
    if isinstance(value,dict):
        for k,v in value.items():walk(v,path,trail+'/'+str(k),value)
    elif isinstance(value,list):
        for k,v in enumerate(value):walk(v,path,trail+'/'+str(k),None)
    elif isinstance(value,(float,int)) and not isinstance(value,bool):rows.append(dict(path=path,key=trail,value=value,basis=context.get('basis') if isinstance(context,dict) else None,source=context.get('source') if isinstance(context,dict) else None))
for path in paths:walk(json.loads((a.repo/path).read_text(encoding='utf-8')),path,'')
with (a.out/'runtime_configuration_numbers.csv').open('w',newline='',encoding='utf8') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
summary=dict(n_full_window_sensitivities=len(results),all_completed=True,n_configuration_json_files=len(paths),n_configuration_numbers=len(rows),source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=a.repo,text=True).strip(),tracked_code_diff=subprocess.check_output(['git','diff','--stat'],cwd=a.repo,text=True),status=subprocess.check_output(['git','status','--short'],cwd=a.repo,text=True),scope='Audit artifacts only. No production solver, model weights, registry, original observations, or frozen research results were edited.')
(a.out/'AUDIT_VERIFICATION.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps(summary,indent=2));print(pd.DataFrame(results).to_string(index=False))
