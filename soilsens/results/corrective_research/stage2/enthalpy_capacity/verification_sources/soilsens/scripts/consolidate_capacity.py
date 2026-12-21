"""Consolidate only terminal, full-window C029 comparisons; preserve raw runs."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.assessment.search_checkpoint import atomic_json

def main(a):
    manifest=json.loads((a.campaign/'REQUESTED_CAMPAIGN.json').read_text())
    assert manifest['pre_h']==96. and manifest['horizon_h']==72.
    rows=[];traces={};oldcheck=[]
    for job in manifest['jobs']:
        folder=a.campaign/job['id'];result=json.loads((folder/'COMPLETED.json').read_text())
        rows.append(dict(job_id=job['id'],case=job['case']['case'],fidelity=job['fidelity'],storage=job['storage'],**result))
        if result['status']!='ok':continue
        frame=pd.read_csv(folder/'trajectory.csv');warm=pd.read_csv(folder/'warmup.csv')
        assert frame.t_h.iloc[0]==0. and frame.t_h.iloc[-1]==72. and warm.t_h.iloc[0]==-96. and warm.t_h.iloc[-1]==0.
        traces[(job['case']['case'],job['fidelity'],job['storage'])]=frame
        if job['storage']=='fixed_reference':
            old=ROOT/f"soilsens/results/corrective_research/stage2/C005_v3/C{job['case']['case'].split('_')[0]}_{job['fidelity'][0]}_T20"
            previous=pd.read_csv(old/'trajectory.csv')
            np.testing.assert_array_equal(frame.t_h,previous.t_h)
            check=dict(case=job['case']['case'],fidelity=job['fidelity'])
            for key in ['T_conductor_max_C','theta_near_cable_mean','theta_native_mean','theta_backfill_mean']:
                check[key+'_max_abs_difference']=float(np.max(abs(frame[key]-previous[key])))
            oldcheck.append(check)
    a.out.mkdir(parents=True,exist_ok=True);pd.DataFrame(rows).to_csv(a.out/'COMPLETE_CASE_REGISTER.csv',index=False)
    pd.DataFrame(oldcheck).to_csv(a.out/'HISTORICAL_REPLAY_CHECK.csv',index=False)
    comparisons=[];grid=[]
    for case,fidelity in sorted(set((k[0],k[1]) for k in traces)):
        if not all((case,fidelity,m) in traces for m in ['fixed_reference','integrated_capacity']):continue
        old=traces[(case,fidelity,'fixed_reference')];new=traces[(case,fidelity,'integrated_capacity')]
        row=dict(case=case,fidelity=fidelity,window_h=72.,mask='All identical forecast-window times; no observations supplied to score.')
        for key in ['T_conductor_max_C','theta_near_cable_mean']:
            np.testing.assert_array_equal(new.t_h,old.t_h)
            difference=new[key]-old[key]
            row.update({key+'_max_abs_change':float(abs(difference).max()),key+'_mean_change':float(difference.mean()),
                key+'_final_change':float(difference.iloc[-1])})
        row['peak_temperature_change_C']=float(new.T_conductor_max_C.max()-old.T_conductor_max_C.max());comparisons.append(row)
    for case,mode in sorted(set((k[0],k[2]) for k in traces)):
        if not all((case,f,mode) in traces for f in ['screening','reference']):continue
        coarse=traces[(case,'screening',mode)];fine=traces[(case,'reference',mode)]
        grid.append(dict(case=case,storage=mode,two_level_max_abs_T_C=float(abs(coarse.T_conductor_max_C-fine.T_conductor_max_C).max()),
            two_level_max_abs_near_theta=float(abs(coarse.theta_near_cable_mean-fine.theta_near_cable_mean).max()),
            scope='Combined spatial/angular two-level comparison; not asymptotic convergence order or separate timestep assessment.'))
    pd.DataFrame(comparisons).to_csv(a.out/'MATCHED_STORAGE_DIFFERENCES.csv',index=False)
    pd.DataFrame(grid).to_csv(a.out/'TWO_LEVEL_NUMERICAL_DIFFERENCES.csv',index=False)
    cases=sorted(set(k[0] for k in traces));fig,axes=plt.subplots(len(cases),2,figsize=(11,3.5*len(cases)),squeeze=False)
    for i,case in enumerate(cases):
        for mode,label in [('fixed_reference','Fixed 30 C solid capacity'),('integrated_capacity','Integrated measured capacity')]:
            data=traces.get((case,'screening',mode))
            if data is None:continue
            axes[i,0].plot(data.t_h,data.T_conductor_max_C,label=label)
            axes[i,1].plot(data.t_h,data.theta_near_cable_mean,label=label)
        axes[i,0].set_ylabel('Conductor hotspot (C)');axes[i,1].set_ylabel('Near-cable water content (m3/m3)')
        for ax in axes[i]:ax.set_title(case);ax.set_xlabel('Hours after forecast issue');ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle('Matched 750 A hypothetical sand cases; observed environmental boundary reference',fontsize=11)
    fig.tight_layout();fig.savefig(a.out/'Capacity_Storage_Comparison.png',dpi=180);fig.savefig(a.out/'Capacity_Storage_Comparison.pdf');plt.close(fig)
    atomic_json(a.out/'SUMMARY.json',dict(requested=len(rows),full_successes=sum(r['status']=='ok' for r in rows),
        failed=[r['job_id'] for r in rows if r['status']!='ok'],comparisons=comparisons,two_level=grid,historical_replay=oldcheck,
        campaign_manifest_sha256=hashlib.sha256((a.campaign/'REQUESTED_CAMPAIGN.json').read_bytes()).hexdigest(),
        consolidator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        interpretation='Numerical and sensitivity evidence, not observed cable validation; no fitted capacity or claimed uncertainty interval.'))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--campaign',type=Path,required=True);p.add_argument('--out',type=Path,required=True);main(p.parse_args())
