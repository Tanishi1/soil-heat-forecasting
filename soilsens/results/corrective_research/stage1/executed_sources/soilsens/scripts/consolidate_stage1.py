"""Complete-only corrective-stage tables, plots and persistent tracking."""
from pathlib import Path
import csv,datetime,hashlib,json,sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'soilsens/results/corrective_research';OUT=BASE/'stage1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,obj):p.write_text(json.dumps(obj,indent=2)+'\n',encoding='utf8')
rows=[];traces={};searches=[]
for convention in ['legacy_alpha25','corrected_alpha25']:
    folder=OUT/'copper'/f'{convention}_fixed';r=json.loads((folder/'COMPLETED.json').read_text(encoding='utf8'))
    t=pd.read_csv(folder/'trajectory.csv');w=pd.read_csv(folder/'warmup.csv')
    assert r['status']=='ok' and len(t)==289 and t.t_h.iloc[0]==0. and t.t_h.iloc[-1]==72. and w.t_h.iloc[0]==-96.
    combined=pd.concat([w,t.iloc[1:]],ignore_index=True);traces[convention]=t
    rows.append(dict(convention=convention,current_A=750.,pre_h=96.,end_h=72.,n_future=len(t),profile=r['profile'],
        peak_C=t.T_conductor_max_C.max(),issue_C=t.T_conductor_max_C.iloc[0],end_near_cable_theta=t.theta_near_cable_mean.iloc[-1],
        max_water_relative=combined.mass_residual.max(),max_energy_J_m=combined.energy_residual_J_per_m.abs().max(),runtime_s=r['runtime_s']))
    file=OUT/'copper'/f'{convention}_search/COMPLETED.json'
    if file.exists():
        search=json.loads(file.read_text(encoding='utf8'))
        searches.append(dict(convention=convention,status=search['status'],current_A=search.get('I_star_A'),peak_C=search.get('peak_C'),
            thermal_bracket=search.get('thermal_bracket'),coarse_bracket=search.get('coarse_thermal_bracket'),
            refined_bracket=search.get('refined_thermal_bracket'),end_h=search['completed_h'],evaluations=search.get('evaluations')))
pd.DataFrame(rows).to_csv(OUT/'COPPER_MATCHED_FIXED.csv',index=False)
pd.DataFrame(searches).to_csv(OUT/'COPPER_MATCHED_CURRENT_SEARCH.csv',index=False)
allsearch=len(searches)==2 and all(r['status']=='ok' and r['end_h']==72. for r in searches)
figure,axes=plt.subplots(1,2,figsize=(10,3.4),layout='constrained')
for key,label in [('legacy_alpha25','Legacy inconsistent coefficient'),('corrected_alpha25','Reference-consistent coefficient')]:
    t=traces[key];axes[0].plot(t.t_h,t.T_conductor_max_C,label=label);axes[1].plot(t.t_h,t.theta_near_cable_mean,label=label)
axes[0].set(xlabel='Hours after issue',ylabel='Maximum conductor temperature (°C)');axes[0].legend(fontsize=8)
axes[1].set(xlabel='Hours after issue',ylabel='Mean near-cable moisture (m³/m³)')
figure.suptitle('Matched 750 A electrical replay; hypothetical sand installation, screening grid',fontsize=10)
for suffix in ['png','pdf']:figure.savefig(OUT/f'Copper_Fixed_Comparison.{suffix}',dpi=190)
plt.close(figure)
ens=pd.read_csv(OUT/'ensemble/individual_seed_vs_ensemble.csv');v4=ens[(ens.variant=='V4')&(ens.horizon_h==72)&(ens.n_seeds==3)]
reg=json.loads((ROOT/'soilsens/models/verified/registry.json').read_text(encoding='utf8'));entry=reg['models']['GRUr_V4']
verification=json.loads((OUT/'PRESERVATION_AND_EQUIVALENCE.json').read_text(encoding='utf8'))
text=f'''# Stage 1: confirmed corrections and controlled revalidation

Stage 0 is frozen at commit `64884e0e` and tag `corrective-research-pre-correction`; the underlying scientific reference is `eeb0c6fe`. The original 233-test gate passed before changes. The corrected full suite passes **258 tests**, and a subsequent 26-test focused run includes the additional accepted-state restart test. These are numerical/implementation checks, not field validation.

## C030: copper resistance reference

For the linear law R(T)=Ra[1+alpha_a(T-a)], representing the same line at b requires alpha_b=alpha_a/[1+alpha_a(b-a)]. Thus assumed copper alpha20=0.00393/K becomes alpha25=0.0038542637179424318/K for the catalogue R25. This agrees with [NBS Circular 31, section 1.1b and Table 3](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular31e4.pdf). The coefficient remains an assumed annealed-copper property, not a product measurement. Catalogue replacement also converts coefficients when its reference temperature changes. Darmstadt aluminium R20 and alpha20=0.00403/K are unchanged.

The matched 96 h at 250 A plus complete 72 h at 750 A replays use identical measured-future environment, sand physics, 4 mm/8-sector grid and 0.25 h step. Legacy peak **{rows[0]['peak_C']:.9f}°C**, corrected peak **{rows[1]['peak_C']:.9f}°C**, difference **{rows[1]['peak_C']-rows[0]['peak_C']:+.9f}°C**. Legacy control reproduces the pre-correction audit value. The correction reduces electrical losses; it was not selected to improve experimental error. Current-search revalidation: **{'complete, both searches successful' if allsearch else 'pending/in progress; see checkpoints'}**.

## C057: exact physical support

The lookup preserves its old interior interpolation and directly evaluates the configured relation near unsupported table stencils. All exact supported raw knots/endpoints pass for sand, silt, loam and FBF at 150/1500/3000 nodes. Open genuine gaps remain refused under strict policy; one representable step outside support remains refused. A declared dry extension includes its zero endpoint. Johansen retains its own strict domain. Wet, dry, gap and numerical refusals now carry separate statuses; the legacy exception base remains catchable. The lookup version is in physical checkpoint signatures, preventing silent old-state migration.

Direct old/new probes show bitwise-identical conductivity and capacity on all previously accepted queries tested: 8,282 FBF and 11,631 native-sand queries. Existing completed evidence is preserved with its old source identity; these checks do not claim every future scenario is converged. Sand observations above 0.35 remain unsupported: 0.3832 and 0.3680 are refused. The previous wet cohort is not rescued.

## C067: accepted-state metadata and ensemble reporting

All 12 corrected-family checkpoints match their saved accepted-best tensors. The registered V4 seed20260003 remains **epoch {entry['best_state_epoch']}**, accepted standardized validation loss **{entry['validation_loss']:.12f}**. Raw minimum at epoch36 is a distinct, unaccepted improvement below min_delta. Restart files now persist the actual best-state epoch; metadata reconstructs the exact threshold rule and verifies old restarts against their stored score. Original checkpoints, receipts, prediction arrays and historical reports are unchanged; `forecast_metadata/CHECKPOINT_METADATA_CORRECTIONS.json` is the correction overlay (32 current/historical records). Training and registry/report builders now use accepted scores. No model training was performed.

Historical multi-seed reports now score the **mean prediction** and retain mean individual-seed errors and seed SD separately. The cumulative, paired-bootstrap, ablation, stratum and station tables were regenerated under `ensemble/` using the same 716 events, 99 date clusters and original target masks. Cluster-sum bootstrap is verified against the original event-concatenation algorithm. Independent prior audit rescoring matches all eight 72 h ensemble entries.

|Historical V4 target|Mean seed MAE|Prediction ensemble MAE|
|---|---:|---:|
'''
for r in v4.itertuples():text+=f'|{r.depth}|{r.mean_seed_MAE:.6f}|{r.ensemble_MAE:.6f}|\n'
text+='''
## Result applicability and remaining work

Old copper thermal/current outputs are superseded as current source-convention predictions; they remain usable as historical controls and reported sensitivities. The original 716-event baselines and selected GRUr predictions are unaffected. Historical mean-seed tables remain mean-seed evidence but must not be called ensemble forecasts. New paired ensemble tables replace that attribution. Aluminium inputs and historical Darmstadt artifacts are preserved; no new loam/silt agreement or experimental validation is claimed.

No material parameter, conductivity convention, conservation tolerance or observation validity rule was tuned. The original water/energy/physical guards remain enforced. The first restart unit-test invocation encountered a Windows native pyarrow import access violation before training; its logs remain preserved. Reordering the test's imports to follow the production driver and rerunning passed. No physical acceptance criterion was changed. Raw long-wall-time test logs are retained rather than normalized.

Stage 1 cannot be called complete until both matched guarded searches finish and their brackets/replays are checked. Stage 2 then addresses measurement convention, material characterization and constitutive support. Larger journal claims remain blocked by characterized-material limitations, unresolved loam/silt discrepancies, limited matched rating coverage and familiar retrospective evaluation data.
'''
if allsearch:
    text+='\n## Completed current-search revalidation\n\n'+pd.DataFrame(searches).to_markdown(index=False)+'\n'
(OUT/'STAGE1_RESULTS.md').write_text(text,encoding='utf8')
path=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv';data=list(csv.DictReader(path.open(encoding='utf-8-sig',newline='')))
for row in data:
    if row['id'] in ['C030','C057','C067']:
        row.update(implementation_status='Corrected and integrated',revalidation_status='Passed analytical/regression and controlled thermal replay; guarded current search '+('complete' if allsearch else 'pending') if row['id']=='C030' else 'Passed independent targeted verification; historical results retained',
            disposition='Corrected' if row['id']!='C030' or allsearch else 'Corrected; targeted current revalidation pending',
            commit='64884e0e pre-correction freeze; Stage-1 correction commit in Git history',artifacts='soilsens/results/corrective_research/stage1/STAGE1_RESULTS.md')
        if row['id']=='C030':row['acceptance_criteria']='Consistent R(T) under reference conversion; Al unchanged; full 72h matched thermal/current replays; resolved coarse/refined thermal brackets and guards unchanged.'
        if row['id']=='C057':row['acceptance_criteria']='Exact raw endpoints/knots independent of table n; true gaps and wet/dry limits refused; old accepted interpolation unchanged; classified failures.'
        if row['id']=='C067':row['acceptance_criteria']='12 accepted-state tensor identities verified; actual epoch/score and restart metadata consistent; weights/predictions unchanged; true ensemble error separated from mean seed error.'
with path.open('w',encoding='utf8',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
progress=f'''# Corrective research progress

## Current checkpoint

- Branch `codex/corrective-research`; original main/correction/UI refs preserved.
- Stage 0 complete: reference manifest, all-file Git inventory, all 86 findings, pre-correction commit/tag, original 233-test gate.
- Stage 1 code corrections integrated: C030, C057, C067 and historical ensemble attribution. Corrected full gate 258 passes; subsequent focused 26 passes includes additional restart test.
- Copper fixed-current pair complete: peak89.472019→89.007601°C at750A, matched full96+72h.
- Copper current-search pair: {'complete' if allsearch else 'running; preserve/resume each source-bound journal'}.
- Forecast metadata: 12 actual best tensors verified; 32 metadata overlays; V4 seed3 epoch28; no retraining or tensor changes.
- Historical ensemble rescoring complete in separate output directory; original716 baselines unaffected.
- All uncertainty/material/convergence findings remain in `CONSTANTS_RESOLUTION_REGISTER.csv`.

## Resume commands

From the research repository root, use recorded Python3.12 with `-X utf8 -B` and one BLAS/OpenMP thread.

```powershell
python -X utf8 -B soilsens/scripts/stage1_revalidate.py --out soilsens/results/corrective_research/stage1/copper --tasks search
python -X utf8 -B soilsens/scripts/stage1_extra_checks.py --root . --out soilsens/results/corrective_research/stage1
python -X utf8 -B soilsens/scripts/consolidate_stage1.py
```

Do not launch a second worker while the same journal is active. Complete source-bound requests are skipped; unfinished candidates restore accepted state. Any source mismatch requires a new directory, never weakened signatures. The one-case screening ratings are not a completed broad engineering campaign. After Stage1 search verification, proceed to Stage2 primary measurement/material reconciliation. Do not run the historical final-design controllers against new sources or overwrite frozen results.

Details, commands, artifacts and affected evidence: `soilsens/results/corrective_research/stage1/STAGE1_RESULTS.md`. No UI edits or branch merges.
'''
(ROOT/'RESEARCH_PROGRESS.md').write_text(progress,encoding='utf8')
manifest=json.loads((ROOT/'EVIDENCE_MANIFEST.json').read_text(encoding='utf8'))
manifest['stages']['0']['status']='complete_reference_frozen_baseline_233_passed'
manifest['stages']['1']=dict(status='complete' if allsearch else 'implementation_verified_current_search_revalidation_running',
    path=OUT.relative_to(ROOT).as_posix(),report_sha256=sha(OUT/'STAGE1_RESULTS.md'),model_artifacts_unchanged=True)
dump(ROOT/'EVIDENCE_MANIFEST.json',manifest)
print('Consolidated Stage1; current-search pair complete:',allsearch)
