"""Close the confirmed-defect stage only after complete matched searches."""
from pathlib import Path
import csv,hashlib,json,subprocess,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'soilsens/results/corrective_research/stage1'
data=[]
for convention in ['legacy_alpha25','corrected_alpha25']:
    folder=OUT/'copper'/f'{convention}_search';result=json.loads((folder/'COMPLETED.json').read_text(encoding='utf8'))
    assert result['status']=='ok' and result['completed_h']==72.
    assert result['verification']['resolved_thermal_upper_bracket']
    assert result['verification']['satisfies_limit_refined']
    assert result['peak_C']<=90.+1e-6
    for name in ['coarse_thermal_bracket','refined_thermal_bracket']:
        lo,hi=result[name];assert 0.<hi-lo<=.5
    trace=pd.read_csv(folder/'trajectory.csv');warm=pd.read_csv(folder/'warmup.csv')
    assert trace.t_h.iloc[0]==0. and trace.t_h.iloc[-1]==72.
    assert trace.T_conductor_max_C.max()<=90.+1e-6
    total=pd.concat([warm,trace.iloc[1:]],ignore_index=True)
    data.append(dict(convention=convention,current_A=result['I_star_A'],peak_C=result['peak_C'],
        coarse_bracket=result['coarse_thermal_bracket'],refined_bracket=result['refined_thermal_bracket'],
        current_shift_from_legacy_A=result['I_star_A'],max_water_relative=float(total.mass_residual.max()),
        max_abs_energy_J_m=float(total.energy_residual_J_per_m.abs().max()),n_future=len(trace),horizon_h=72.,
        status='ok',evaluations=result['evaluations']))
for row in data:row['current_shift_from_legacy_A']-=data[0]['current_A']
assert '259 passed' in (OUT/'full_verification_259.txt').read_text(encoding='utf8')
subprocess.run([sys.executable,'-X','utf8','-B','soilsens/scripts/consolidate_stage1.py'],cwd=ROOT,check=True)
pd.DataFrame(data).to_csv(OUT/'COPPER_SEARCH_VERIFIED.csv',index=False)
p=OUT/'STAGE1_RESULTS.md';text=p.read_text(encoding='utf8')
text=text.replace('passes **258 tests**, and a subsequent 26-test focused run includes the additional accepted-state restart test.',
    'passes **259 tests**, including the accepted-state restart test. The earlier258-test and focused26-test logs are preserved.')
text=text.replace('All exact supported raw knots/endpoints pass','All exact supported knots/endpoints of the configured underlying relation pass')
text=text.replace('Stage 1 cannot be called complete until both matched guarded searches finish and their brackets/replays are checked.',
    'Both matched guarded searches are now complete; both timestep brackets and full-horizon accepted replays pass. Stage1 is complete for C030/C057/C067 and ensemble attribution; the separate C055 source-processing issue is carried into Stage2.')
text+=f'''\n## Final stage outcome\n\nThe matched screening permissible current changes from **{data[0]['current_A']:.9f} A to {data[1]['current_A']:.9f} A**, a difference of **{data[1]['current_A']-data[0]['current_A']:+.9f} A**. Both use96h at250A, a72h assessment,90C limit,1h search and0.25h verification with≤0.5A brackets. These are model-reference calculations for one hypothetical installation. They do not expand the experimental or population sample. Search tolerance and unmeasured material/initialization uncertainty remain separate.\n\nC057's corrected domain is the configured relation. Stage2 separately demonstrates that C055 binning shifts original workbook wet endpoints (sand0.3525→0.35); see `../stage2/MATERIAL_SOURCE_FINDINGS.md`. This does not rescue observed sand values0.3680/0.3832. The new source-level correction must have its own provenance and tests.\n'''
p.write_text(text,encoding='utf8')
register=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv';rows=list(csv.DictReader(register.open(encoding='utf8',newline='')))
for row in rows:
    if row['id']=='C030':row.update(scientific_interpretation=f'Reference conversion corrected; matched750A peak lower by0.464418C; matched permissible current changes by{data[1]["current_A"]-data[0]["current_A"]:.6f}A. Al unchanged.',remaining_uncertainty='Product-specific alpha, loss factors and installation/material representation remain assumptions.')
    if row['id']=='C057':row.update(scientific_interpretation='Exact configured support restored, classified refusals and restart version integrated; strict genuine gaps/ranges retained.',remaining_uncertainty='Original curve processing C055, gap-policy C056 and convergence remain separate.')
    if row['id']=='C067':row.update(scientific_interpretation='Current V4 remains epoch28; accepted-state metadata and true ensemble scoring corrected with old tensors/results preserved.',remaining_uncertainty='Historical families without best-state snapshots have rule-replay proof, not independent tensor snapshots. Generalization/selection uncertainty remains.')
    if row['id']=='C055':row.update(classification='Confirmed implementation defect (source-endpoint support); Numerical approximation requiring convergence assessment (interior binning)',
        classification_evidence='Focused original workbook/configured-curve reconciliation plus five failing endpoint/duplicate tests; old dry endpoint retained, wet endpoint not retained.',
        demonstrated_consequence='Configured wet support shifts: sand-.0025;FBF-.0008;silt+.0016;loam+.0002m3/m3. Does not rescue true wet sand failures.',
        proposed_action='Preserve true source wet endpoint without changing interior binning; independently verify and run matched electrical replay.',
        implementation_status='Diagnosed; correction prepared but not enabled during Stage1 searches',artifacts='soilsens/results/corrective_research/stage2/MATERIAL_SOURCE_FINDINGS.md')
with register.open('w',encoding='utf8',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
progress=ROOT/'RESEARCH_PROGRESS.md';s=progress.read_text(encoding='utf8').replace('Corrected full gate 258 passes; subsequent focused 26 passes includes additional restart test.','Corrected full gate259 passes including restart test; old gates/logs retained.')
s+='''\n## Next material-source substage\n\nStage1 completed; exact source is `stage1/SOURCE_BINDINGS.json` and current-search evidence is `stage1/COPPER_SEARCH_VERIFIED.csv`. Stage2 source reconciliation and Pierre reproduction are preserved. Five C055 endpoint tests fail before correction. Next: preserve original wet endpoints, keep interior binning unchanged, version restart signatures, pass targeted/full tests and one matched full-window electrical replay in a NEW directory. Do not re-enter completed Stage1 journals after the source changes. Conductivity-reference temperature remains unresolved for the field workbook; the related tank study is separate evidence.\n'''
progress.write_text(s,encoding='utf8')
manifest=ROOT/'EVIDENCE_MANIFEST.json';m=json.loads(manifest.read_text(encoding='utf8'));m['stages']['1'].update(status='complete',report_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),verified_search_table='soilsens/results/corrective_research/stage1/COPPER_SEARCH_VERIFIED.csv')
m['stages']['2']=dict(status='source_reconciliation_complete_endpoint_correction_pending',path='soilsens/results/corrective_research/stage2')
manifest.write_text(json.dumps(m,indent=2)+'\n',encoding='utf8')
print(pd.DataFrame(data).to_string(index=False))
