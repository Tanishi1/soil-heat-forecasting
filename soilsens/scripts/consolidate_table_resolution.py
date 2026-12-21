"""Score complete matched table-refinement trajectories, not observed errors."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def main(a):
    request=json.loads((a.campaign/'REQUESTED_CAMPAIGN.json').read_text())
    assert request['pre_h']==96. and request['horizon_h']==72.
    frames={};warmups={};results=[]
    for job in request['jobs']:
        directory=a.campaign/job['id'];result=json.loads((directory/'COMPLETED.json').read_text())
        results.append(dict(**job,**result))
        if result['status']!='ok':continue
        trace=pd.read_csv(directory/'trajectory.csv');warm=pd.read_csv(directory/'warmup.csv')
        assert trace.t_h.iloc[0]==0. and trace.t_h.iloc[-1]==72. and warm.t_h.iloc[0]==-96. and warm.t_h.iloc[-1]==0.
        frames[(job['material'],job['nodes'])]=trace;warmups[(job['material'],job['nodes'])]=warm
    a.out.mkdir(parents=True,exist_ok=True);pd.DataFrame(results).to_csv(a.out/'COMPLETE_CASES.csv',index=False)
    differences=[]
    for material in sorted(set(k[0] for k in frames)):
        nodes=sorted(k[1] for k in frames if k[0]==material)
        for i,coarse in enumerate(nodes):
            for fine in nodes[i+1:]:
                old=frames[(material,coarse)];new=frames[(material,fine)]
                np.testing.assert_array_equal(old.t_h,new.t_h)
                dT=new.T_conductor_max_C-old.T_conductor_max_C;dM=new.theta_near_cable_mean-old.theta_near_cable_mean
                differences.append(dict(material=material,coarse_nodes=coarse,fine_nodes=fine,
                    peak_temperature_difference_C=float(new.T_conductor_max_C.max()-old.T_conductor_max_C.max()),
                    max_abs_temperature_difference_C=float(abs(dT).max()),rms_temperature_difference_C=float(np.sqrt(np.mean(dT**2))),
                    max_abs_near_theta_difference=float(abs(dM).max()),final_near_theta_difference=float(dM.iloc[-1]),
                    initial_warmup_near_theta_difference=float(warmups[(material,fine)].theta_near_cable_mean.iloc[0]-warmups[(material,coarse)].theta_near_cable_mean.iloc[0]),
                    comparison='Same complete72h forecast window, identical times; numerical differences, not errors versus measurements.'))
    pd.DataFrame(differences).to_csv(a.out/'MATCHED_RESOLUTION_DIFFERENCES.csv',index=False)
    # Independently bind the default-table replay to the completed C029 control.
    old=a.campaign.parents[1]/'enthalpy_capacity/full_v1/C18_screening_integrated_capacity/trajectory.csv'
    default_check=None
    if ('sand',600) in frames and old.exists():
        earlier=pd.read_csv(old);now=frames[('sand',600)];np.testing.assert_array_equal(earlier.t_h,now.t_h)
        default_check={key:float(abs(earlier[key]-now[key]).max()) for key in ['T_conductor_max_C','theta_near_cable_mean','theta_native_mean','theta_backfill_mean']}
        assert all(value==0. for value in default_check.values())
    materials=sorted(set(k[0] for k in frames));fig,axes=plt.subplots(len(materials),2,figsize=(10,3.0*len(materials)),squeeze=False)
    for i,material in enumerate(materials):
        nodes=sorted(k[1] for k in frames if k[0]==material);base=frames[(material,min(nodes))]
        for n in nodes[1:]:
            frame=frames[(material,n)]
            axes[i,0].plot(frame.t_h,frame.T_conductor_max_C-base.T_conductor_max_C,label=f'{n} minus {min(nodes)} nodes')
            axes[i,1].plot(frame.t_h,frame.theta_near_cable_mean-base.theta_near_cable_mean,label=f'{n} minus {min(nodes)} nodes')
        axes[i,0].set_ylabel('Conductor difference (C)');axes[i,1].set_ylabel('Near-cable moisture difference (m3/m3)')
        for ax in axes[i]:ax.set_title(material.capitalize()+' bedding');ax.set_xlabel('Hours after forecast issue');ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle('Hydraulic table refinement at fixed physical inputs within each material',fontsize=11);fig.tight_layout()
    fig.savefig(a.out/'Table_Resolution_Differences.png',dpi=180);fig.savefig(a.out/'Table_Resolution_Differences.pdf');plt.close(fig)
    summary=dict(requested=len(results),full_successes=sum(r['status']=='ok' for r in results),differences=differences,default_replay=default_check,
        max_water_relative=max(r['max_water_relative'] for r in results if r['status']=='ok'),
        max_energy_relative=max(r['max_energy_relative'] for r in results if r['status']=='ok'),
        max_local_energy_J_m=max(r['max_local_energy_J_m'] for r in results if r['status']=='ok'),
        request_sha256=hashlib.sha256((a.campaign/'REQUESTED_CAMPAIGN.json').read_bytes()).hexdigest(),
        consolidator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        interpretation='No new measured validation or rating population; material-specific closures differ across materials but stay fixed within each refinement. Severe840h drying/rainfall and spatial/timestep interactions are not established by these cases.')
    (a.out/'SUMMARY.json').write_text(json.dumps(summary,indent=2))
    print(pd.DataFrame(differences).to_string(index=False))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--campaign',type=Path,required=True);p.add_argument('--out',type=Path,required=True);main(p.parse_args())
