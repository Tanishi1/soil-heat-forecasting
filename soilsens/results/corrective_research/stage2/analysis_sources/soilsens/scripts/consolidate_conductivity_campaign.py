"""Consolidate complete C005 scenarios without selecting the best score."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--campaign',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
a.campaign=a.campaign.resolve();a.out=a.out.resolve();a.out.mkdir(exist_ok=True,parents=True)
manifest=json.loads((a.campaign/'REQUESTED_CAMPAIGN.json').read_text(encoding='utf8'));rows=[]
for job in manifest['jobs']:
    folder=a.campaign/job['id'];receipt=folder/'COMPLETED.json'
    if not receipt.exists():raise SystemExit('Campaign is incomplete; do not score a prefix: '+job['id'])
    result=json.loads(receipt.read_text(encoding='utf8'))
    row=dict(job_id=job['id'],case=job['case']['case'],fidelity=job['fidelity'],reference_C=job['reference_C'],status=result['status'],completed_h=result.get('completed_h'))
    if result['status']=='ok':
        t=pd.read_csv(folder/'trajectory.csv');assert t.t_h.iloc[0]==0. and t.t_h.iloc[-1]==72. and len(t)>=289
        row.update(peak_C=result['peak_C'],near_drying_drop=result['near_drying_drop'],final_near_theta=result['final_near_theta'],
            max_water_relative=result['max_water_relative'],max_abs_energy_J_m=result['max_abs_energy_J_m'],cpu_s=result['cpu_s'],
            t_peak_h=float(t.loc[t.T_conductor_max_C.idxmax(),'t_h']))
    else:row['error']=result.get('error')
    rows.append(row)
table=pd.DataFrame(rows);table.to_csv(a.out/'COMPLETE_SCENARIO_TABLE.csv',index=False)
changes=[];fidelity=[]
for (case,grid),g in table[table.status=='ok'].groupby(['case','fidelity']):
    base=g[g.reference_C==20.]
    if len(base)==1:
        for r in g.itertuples():changes.append(dict(case=case,fidelity=grid,reference_C=r.reference_C,peak_C=r.peak_C,delta_from20_C=r.peak_C-float(base.peak_C.iloc[0])))
for case in table.case.unique():
    for ref in [10.,20.,30.]:
        pair=table[(table.case==case)&(table.reference_C==ref)&(table.status=='ok')]
        if set(pair.fidelity)=={'screening','reference'}:
            x=pd.read_csv(a.campaign/pair[pair.fidelity=='screening'].job_id.iloc[0]/'trajectory.csv')
            y=pd.read_csv(a.campaign/pair[pair.fidelity=='reference'].job_id.iloc[0]/'trajectory.csv')
            assert np.array_equal(x.t_h,y.t_h)
            fidelity.append(dict(case=case,reference_C=ref,peak_delta_reference_minus_screening_C=float(y.T_conductor_max_C.max()-x.T_conductor_max_C.max()),
                max_absolute_trajectory_difference_C=float(np.max(abs(y.T_conductor_max_C-x.T_conductor_max_C)))))
pd.DataFrame(changes).to_csv(a.out/'REFERENCE_SCENARIO_DIFFERENCES.csv',index=False)
pd.DataFrame(fidelity).to_csv(a.out/'TWO_LEVEL_NUMERICAL_DIFFERENCES.csv',index=False)
figure,axes=plt.subplots(1,2,figsize=(10,3.6),layout='constrained')
for (case,grid),g in table[table.status=='ok'].groupby(['case','fidelity']):
    g=g.sort_values('reference_C');label=case.split('_',1)[1]+' ('+grid+')'
    axes[0].plot(g.reference_C,g.peak_C,'o-',label=label)
    axes[1].plot(g.reference_C,g.near_drying_drop,'o-',label=label)
axes[0].axhline(90.,color='grey',ls='--',lw=1);axes[0].set(xlabel='Assumed conductivity reference (°C)',ylabel='Peak conductor temperature (°C)')
axes[1].set(xlabel='Assumed conductivity reference (°C)',ylabel='Near-cable mean drying (m³/m³)');axes[0].legend(fontsize=7)
figure.suptitle('750 A coupled electrical scenarios; no reference temperature selected',fontsize=10)
for ext in ['png','pdf']:figure.savefig(a.out/f'Conductivity_Reference_Scenarios.{ext}',dpi=190)
plt.close(figure)
inventory=manifest['population_inventory'];valid=sum(r['admissible'] for r in inventory)
original=ROOT/'soilsens/results/framework_20261217/engineering_population/case_admissibility.csv'
original_count=len(pd.read_csv(original))
flow=dict(original_intended_cases=original_count,preserved_common_environment_cases=len(inventory),current_sand_preflight_admissible=valid,selected_environment_examples=2,declared_scenarios=len(rows),successful=int((table.status=='ok').sum()),source_population_register=str(original.relative_to(ROOT)),source_population_sha256=hashlib.sha256(original.read_bytes()).hexdigest())
(a.out/'POPULATION_FLOW.json').write_text(json.dumps(flow,indent=2)+'\n',encoding='utf8')
text=f'''# Corrected-source conductivity-reference scenarios

All{len(rows)} declared requests reached a terminal state;{int((table.status=='ok').sum())} completed successfully. Failures remain in the complete register with no partial-horizon score. The prior intended population has{original_count} cases, of which{len(inventory)} have preserved common-environment files after the earlier cross-mode admissibility gate;{valid} pass the current conservative sand-scenario preflight. The full inventory, reasons and deterministic selection are retained in REQUESTED_CAMPAIGN.json. Selection used environmental moisture and scope support, never cable errors.

The Fairhope reference case and highest issue-moisture admissible comparison (Northgate) represent two environmental histories driving the same declared hypothetical sand installation. They are not two characterized cable sites. Both use96h at250A followed by72h at750A, closed water surface, corrected copper reference, source-preserved thermal endpoints and unchanged conservation/physical guards. Six screening requests use4mm/8sectors; three Fairhope controls use2mm/32sectors. Timestep is0.25h throughout. Base profile parameters remain in CURRENT_IMPLEMENTED_CONFIGURATION.json; only the stated10/20/30C reference assumption varies within each matched group.

These are subsequently observed environmental drivers, not deployable forecasts. Temperature outputs are model predictions, not experimentally measured ampacity. Local cable moisture is self-consistent; future measured cable temperature or moisture is not supplied.

'''+table[['case','fidelity','reference_C','status','completed_h','peak_C','near_drying_drop']].to_markdown(index=False)+'''

## Interpretation

This campaign quantifies a consequential measurement-convention assumption. It does not identify the field-workbook measurement temperature and does not calibrate Tref from temperature errors. The distinct tank study supports20C apparent conductivity for that experiment; the field workbook does not explicitly state the conductivity measurement temperature. The scenario span is neither a confidence interval nor a proven bound on all physical uncertainty.

The two grid levels quantify sensitivity in these cases only; they do not establish general mesh/angular convergence. The same physical/material assumptions remain; agreement between discretizations cannot validate them. Changes in local drying and temperatures must be interpreted together. No scenario is silently promoted because it produces a preferred temperature.

Source, raw material data, environment arrays, profiles, model parameters and journal identities are bound in the campaign request and each job request. A GitHub500 interruption after the third case was preserved; the successful push retry and resumed worker skipped all completed cases. No complete run was repeated because of that interruption.

## Remaining Stage2 work

Resolve the original measurement protocol if further primary evidence becomes available; otherwise retain explicit alternatives. Constitutive applicability, dry-range parameter identification, heat-capacity/enthalpy adoption, material-specific loam/silt discrepancies and site characterization remain unresolved. Stages3–9 are not complete, and this campaign does not establish journal readiness.
'''
(a.out/'CONDUCTIVITY_REFERENCE_RESULTS.md').write_text(text,encoding='utf8')
print(table.to_string(index=False));print('Two-level comparisons',len(fidelity))
