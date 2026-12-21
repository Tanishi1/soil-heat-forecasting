"""Finalize terminal construction controls and preservation evidence;Stage2 stays open."""
from pathlib import Path
import csv,hashlib,importlib.metadata,json,platform,shutil,subprocess
ROOT=Path(__file__).resolve().parents[2];stage=ROOT/'soilsens/results/corrective_research/stage2';base=stage/'cable_inventory'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert '325 passed' in (base/'full_suite_v5.txt').read_text()
summary=json.loads((base/'comparison_final/SUMMARY.json').read_text());assert summary['full_successes']==11
folders=['full_screening_v1','full_reference_v1','finer1mm64_base_v1','finer1mm64_both_v1',
    'pilot_v1','transient_1min_v1','transient_30s_v1','transient_15s_v1']
terminal={name:json.loads((base/name/'LIVE_STATUS.json').read_text()) for name in folders}
for value in terminal.values():assert value['requested']==value['successful']==value['terminal']
api=json.loads((base/'api_final/VERIFIED.json').read_text());assert abs(api['peak_C']-66.24029155508464)<1e-11
frozen=stage/'endpoint_correction/SOURCE_BINDINGS.json';inputs=json.loads(frozen.read_text())['immutable_inputs_verified']
for item in inputs:assert sha(ROOT/item['path'])==item['sha256'],item['path']
proof=json.loads((base/'final_contract/GUARD_REVALIDATION.json').read_text());assert len(proof['checks'])==4
report='''# Verified cable construction and heat-inventory alternatives

Stage2 remains OPEN. All23 numerical controls in this substage are terminal:11 complete96h+72h controls and12 complete short controls(4 pilots,4 one-minute load-step cases,2 at30s and2 at15s). Three API replays occupy separate source-bound namespaces. These are hypothetical installation controls,not23 independent observations,measured ratings or a larger n=4 matched forecast-rating population.

## Implemented physical scope

The frozen Southwire350kcmil template has177.3mm2 nominal conductor metal within a192.27mm2 circular strand envelope. `conductor_capacity_basis="nominal_metal"` applies intrinsic configured metal capacity to nominal volume,uniformly distributed over the existing core. Core capacity changes663.342517→611.685J/(m K). Conductivity,geometry,electrical resistance,temperature coefficient,skin/proximity factor,screen-loss factor and dielectric losses are unchanged. This is a controlled approximation:strand-lay extra length and void/filler heat remain unmeasured. It is not a uniquely measured effective conductor capacity or conductivity.

The frozen manufacturer construction explicitly includes5mil copper tape with25% overlap outside the semiconducting insulation shield. `cable_layer_model="catalogue_copper_tape"` restores that thermal region as a continuous annulus of thickness5mil/(1-.25),with fixed overall diameter and a correspondingly thinner existing PVC jacket. Copper remains thermally active when the electrical screen-loss factor is zero. Unmeasured semiconductor regions retain the original representative polymer properties;nominal dimensions/tolerances,helical tape contact and homogenization remain uncertainties. The resulting effective jacket thickness2.1167mm differs from the nominal80mil(2.032mm);this dimensional mismatch is exposed rather than fitted away.

Combined cable capacity changes2300.682203→2271.922009J/(m K) and nonconductor shell resistance0.468134→0.459059K m/W. Restored copper mass partly cancels the nominal-core capacity reduction. Manufacturer total copper weight is only a consistency diagnostic;it is not used as conductor-only mass or a fitting target.

These explicit alternatives propagate through installation builders,assessment service,applied configuration,reported inventories and numerical-source checkpoint identity. Historical profiles explicitly retain `envelope` and `legacy_polymer`. Options require `physics_profile=None` when their values differ from a pinned profile. Reapplication refuses;the default on an already constructed configuration is identity,not a reset. Unsupported multicore reductions,nominal area greater than envelope and unmatched tape templates refuse. Darmstadt aluminum/wire-screen cables do not inherit the Southwire tape model;rounded150mm2/6.9mm examples require source geometry reconciliation before nominal-volume use.

## Matched complete results

Same Fairhope2020-11-26 observed environmental field,specified hypothetical sand/backfill/native proxy,96h at250A prior loading,and72h assessment. Common electrical law,initialization,closed surface,integrated porous enthalpy,2400-node hydraulic tables and dt=.25h. Screening uses4mm/8sectors. The cyclic waveform alternates750/250A every12h;configuration and actually applied intervals match exactly. `MATCHED_FULL_DIFFERENCES.csv` uses identical289 evaluation times over the complete72h window.

|Loading|Frozen-template peak(C)|Nominal only change(C)|Tape only change(C)|Combined change(C)|
|---|---:|---:|---:|---:|
|Constant750A|89.030890|+0.008761|-1.029217|-1.019084|
|Cyclic750/250A|73.850719|+0.014720|-0.903292|-0.890885|

The nominal-only full-trajectory effect reaches0.382052C(constant) and0.391098C(cyclic). Near-cable final moisture changes from combined construction are+0.0000814481 and+0.0000237462m3/m3,respectively. There are no observed cable/moisture targets in these hypothetical controls;model-difference RMS must not be called observational RMSE or validation accuracy.

At2mm/32sectors,the baseline and combined peaks are89.090166 and88.174664C(effect-0.915502C). At1mm/64sectors,they are89.161400 and88.249757C(effect-0.911643C). The2mm→1mm joint spatial/angular refinement changes full trajectories by at most0.109599C(baseline) and0.124928C(combined),not merely their0.071234/0.075093C peak changes. The construction-effect trajectory changes by at most0.053815C and its peak effect by0.003859C. Screening→2mm combined maximum trajectory change is0.316521C. These coupled refinement levels do not establish an independent asymptotic mesh or angular order,or fullDarmstadt convergence.

In the separate complete2h load-step diagnostic after6h prehistory,the nominal-only effect reaches0.484143C at60s,0.490425C at30s and0.493682C at15s;the2h effect is0.052410,0.052043 and0.051862C. Actual baseline/nominal trajectories differ between60s and30s by at most0.187597/0.195206C,and between30s and15s by0.095802/0.099767C. This refinement trend is scoped to that transient. At60s,tape-only lowers2h temperature by0.689625C and combined by0.639001C. Short windows are not scored against full72h outputs.

The tape alternative lowers predicted temperature. It therefore cannot explain existing systematic underprediction by a missing thermal resistance,and no parameter was selected from cable error. Its effect still matters for copper engineering predictions. No measured-ampacity,improvedDarmstadt MAE,or universal cable characterization claim follows.

## Numerical verification and result compatibility

325 live backend and original-solver tests pass,including19 construction tests covering independent Qdt/C heating,capacity inventory,analytical shell resistance,steady capacity invariance,radial/angular accounting,conservation,source invariance,incompatible restarts,source applicability,multicore refusal and repeat-transform refusal. A separate273-test backend-directory run also passes;it is narrower than the325-test live suite. An unrestricted repository collection incorrectly included archived copies of historical test sources and produced403 collection/import mismatches;that failed command is retained in full_suite_v4.txt. The final command explicitly includes both live test directories and excludes no active test. Initial fixture failures(unresolved32-sector4mm geometry and nonadiabatic boundary forcing) remain preserved. No guard or solver tolerance was relaxed.

Across the11 full controls,maximum relative water defect is7.1018543e-11,maximum relative energy defect5.1891560e-14,and maximum local energy defect5.5515081e-6J/m below the unchanged1e-5 absolute floor. The thin highly conductive tape increases conditioning sensitivity;report the absolute local defect alongside relative figures. All full future steps remain.25h without nested timestep reduction. API-final peak66.24029155508464C exactly reproduces the separate6h+6h low-level control and reports the actual core/tape inventory.

The default screening replay is exactly identical to the earlier table2400 control in all four saved temperature/moisture aggregates and every final accepted-state array(T,theta,u,time,water input,balance flags,metadata). Reuse of the earlier2mm baseline is justified by exact configuration/environment equality,unchanged numerical kernels,and the no-op default;the proof is `REFERENCE_BASELINE_REUSE.json`. The two final defensive guards change no accepted single-pass configuration or inventory;`final_contract/GUARD_REVALIDATION.json` proves all four alternatives identical. No rerun of unaffected accepted controls is required.

All97 frozen material/model/scaler/prediction inputs remain byte-identical. Forecasting inputs,targets,weights and scalers are unchanged,so no retraining was required. Existing default numerical evidence remains valid in its original provenance;alternative results are not retroactively relabelled as old defaults. A future promotion of these construction options requires affected engineering comparisons under the declared version. No default release promotion was made here.

## Sources,remaining evidence and continuation

`source_review/FROZEN_SOURCE.json` binds the visually reviewed local manufacturer PDF;factual inventories and hashes are public,not full copyrighted pages. A mutable online copy with the same revision text has different dimensions/weights;frozen inputs were retained. `LITERATURE_FOLLOWUP.json` records a primaryBalzer2020 check:its20C undisturbed ampacity/environmental assumption does not establish the original field-workbook conductivity measurement temperature. C005 remains unresolved. Secondary IEC property leads were not adopted without verification of the original table/product applicability. EPR/PVC/semiconductor properties,lay,voids and tape contact remain explicit uncertainties(C033/C034).

Next Stage2 priorities remain material pairing/site characterization(C001-C005),independently supported dry-range transport(C006-C022),and complete severe-drying/rainfall numerical exposure. This construction substage is terminal;do not restart its completed controls. Source-bound journals,failed fixtures,executed sources and original results remain preserved. Stage2 and subsequent boundary,Darmstadt,forecasting and integrated engineering stages are not declared complete.

## Reproduction

Python3.12;set OMP_NUM_THREADS,OPENBLAS_NUM_THREADS,MKL_NUM_THREADS=1. Use a new output directory when source or protocol changes;old journals require their archived source version.

```powershell
python -X utf8 -B -m pytest -q soilsens/tests proposal/code/07_local_ground_model
python -X utf8 -B soilsens/scripts/consolidate_cable_inventory_final.py
python -X utf8 -B soilsens/scripts/cable_inventory_campaign.py --out <NEW_DIRECTORY> --variants base,nominal,tape,both --loads constant,cyclic
python -X utf8 -B soilsens/scripts/cable_inventory_campaign.py --out <NEW_DIRECTORY> --variants base,both --loads constant --fidelity reference --h-fine-m .001 --angular-sectors 64
```

The last commands are fresh replication,not instructions to repeat saved accepted computation. Exact request JSON,full trajectories,applied inventories,source archives,12h atomic journals and final terminal status are present in each campaign. `comparison_final` contains matched CSV tables and PNG/SVG figures;`comparison_v1` and prior implementation reports retain historical checkpoint scope.
'''
(base/'CABLE_INVENTORY_RESULTS.md').write_text(report,encoding='utf8')
configuration=json.loads((base/'full_reference_v1/constant_both/request.json').read_text())
(base/'EXPLICIT_STUDY_CONFIGURATION.json').write_text(json.dumps(dict(options=configuration['options'],case=dict(arrangement='single_direct',prior_A=250.,future_A=750.,pre_h=96.,horizon_h=72.,dt_h=.25),
    API='Pass options with physics_profile=None;not a promoted release profile.',applicability='Frozen Southwire single-core template;hypothetical characterized-proxy installation;not generic Darmstadt or station validation.',
    fine1mm64_override=dict(h_fine_m=.001,angular_sectors=64)),indent=2)+'\n')
def upsert(rel,marker,text):
    p=ROOT/rel;s=p.read_text();s=s.split('\n\n'+marker)[0];p.write_text(s+'\n\n'+marker+'\n\n'+text+'\n',encoding='utf8')
headline='## Latest verified cable-construction continuation'
latest='''325 repository-wide tests pass. C033/C034 alternatives and API propagation are verified;11 complete96h+72h controls and12 complete short controls are terminal with all journals preserved. Read `soilsens/results/corrective_research/stage2/cable_inventory/CABLE_INVENTORY_RESULTS.md` for exact matched results and configuration. No active numerical worker remains in this substage. Stage2 is OPEN.

Combined construction lowers the constant-load peak by0.915502C at2mm/32sectors and0.911643C at1mm/64sectors. Fine refinement changes trajectories by at most0.124928C;the construction-effect change is0.053815C. Nominal-only capacity affects fast transients by up to0.493682C,but full-window peaks by only0.009-0.015C. This does not explain systematic underprediction. These are model controls,not additional independent validation or matched forecast-rating cases.

Default full traces and final-state arrays reproduce the earlier control exactly.97 frozen inputs remain unchanged. Historical profiles retain envelope/polymer defaults;the source-supported nominal/tape approximations are explicit,not silently promoted. Material characterization,dry-range/rainfall convergence,loam/silt and later integrated rating work remain open. No GRU retraining,UI change,main merge or research freeze. The active sections below describe historical checkpoints superseded by this terminal summary.'''
p=ROOT/'RESEARCH_PROGRESS.md';s=p.read_text();title='# Corrective research progress';assert s.startswith(title);p.write_text(title+'\n\n'+headline+'\n\n'+latest+'\n\n'+s[len(title):].lstrip(),encoding='utf8')
upsert('SCIENTIFIC_DECISIONS.md','## CR-D015 — Construction inventory is bounded;cooling is retained as a negative finding',
    'Eleven full controls and325 tests verify explicit source-based construction options without changing electrical heating. Fine combined effects(-0.915502/-0.911643C) survive refinement and lower temperature;do not tune resistance or reject physics to repair underprediction. Nominal-metal storage neglects void heat/strand lay;uniform tape replaces part of the original jacket. Keep source/material scope,defensive refusals and default compatibility explicit. No release promotion or generic Al/multicore transfer. Full results and97-input preservation:stage2/cable_inventory/CABLE_INVENTORY_RESULTS.md.')
upsert('CORRECTIVE_RESEARCH_PLAN.md','## Cable-inventory substage terminal',
    'C033/C034:325 tests,11 full matched controls,12 short controls,API and fine refinement complete. Explicit usable alternatives retained;unmeasured product properties remain bounded rather than established. No active workers. Next Stage2:material-source pairing/site characterization,original thermal measurement convention,dry-range constitutive applicability and severe-drying/rainfall exposure. OverallStage2 stays open.')
p=ROOT/'CORRECTIVE_RESEARCH_PLAN.md';s=p.read_text();s='\n'.join('|2|Material characterization,Pierre,conductivity convention,hydraulic/thermal support|In progress:C029/C016/C014 andC033/C034 explicit controls verified;325 tests;source pairing,dry laws,severe-drying/rainfall and exact cable properties remain open|' if line.startswith('|2|') else line for line in s.splitlines());p.write_text(s+'\n',encoding='utf8')
for rel in ['soilsens/PROGRESS.md','soilsens/V4_TRACEABILITY.md']:
    upsert(rel,'## Corrective Stage2 cable-inventory verified checkpoint',
        '[Implementation,exact configurations,complete matched tables and numerical checks](results/corrective_research/stage2/cable_inventory/CABLE_INVENTORY_RESULTS.md):325 tests,11 full construction controls,12 short controls andAPI propagation. Fine1mm/64sector combined peak change-0.911643C;this is not an experimental accuracy improvement. Historical defaults and97 frozen inputs remain unchanged. Stage2 is open;these controls do not expand n=4 forecast-rating evidence or resolve silt/loam.')
p=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv';rows=list(csv.DictReader(p.open(encoding='utf8',newline='')));fields=list(rows[0]);assert len(rows)==len({r['id'] for r in rows})==86
for row in rows:
    if row['id'] in ['C033','C034']:
        row.update(implementation_status='Explicit source-scoped construction options and API inventories;defaults pinned;multicore/reapplication refuse',
            revalidation_status='325 full-suite tests;11 full controls;12 short controls;three separate API replays;2mm32 versus1mm64 check;97 inputs unchanged',
            disposition='Implemented/verified alternatives;exact product properties remain unresolved;not promoted default',
            commit='Verified continuation after7aeae464;see path history and archived sources',
            artifacts='soilsens/results/corrective_research/stage2/cable_inventory/CABLE_INVENTORY_RESULTS.md')
    if row['id']=='C033':row.update(demonstrated_consequence='Constant/cyclic tape-only peak changes-1.029217/-0.903292C;fine combined-0.915502C then-0.911643C;cannot explain underprediction.',remaining_uncertainty='Actual EPR/PVC/semiconductor properties,tape contact/homogenization,nominal dimensional tolerances and product-specific characterization.')
    if row['id']=='C034':row.update(demonstrated_consequence='Nominal core capacity663.342517→611.685J/mK;up to0.493682C fast-transient effect;full constant/cyclic peak effects+0.008761/+0.014720C.',remaining_uncertainty='Strand-lay extra length,void/filler heat,effective core conductivity and rounded Darmstadt nominal/envelope mismatch;no multicore reduction.')
with p.open('w',encoding='utf8',newline='') as f:w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows)
p=stage/'CURRENT_IMPLEMENTED_CONFIGURATION.json';obj=json.loads(p.read_text());obj['verification']='325 repository-wide tests;11 terminal full construction controls plus12 short;API;97 unchanged frozen inputs'
obj['available_verified_alternatives']['cable_inventory']=dict(configuration='cable_inventory/EXPLICIT_STUDY_CONFIGURATION.json',report='cable_inventory/CABLE_INVENTORY_RESULTS.md',promotion='Source-scoped verified alternatives,not a default release;uncertain product properties retained.')
p.write_text(json.dumps(obj,indent=2)+'\n')
# Preserve the exact currently verified source separately from historical workers.
paths=set((ROOT/'soilsens/src/physics').glob('*.py'))|set((ROOT/'soilsens/src/assessment').glob('*.py'))
paths.update((ROOT/'soilsens/scripts').glob('*cable*inventory*.py'));paths.add(ROOT/'soilsens/scripts/cable_source_followup.py')
paths.update([ROOT/'soilsens/tests/test_cable_inventory.py',ROOT/'proposal/code/07_local_ground_model/radial_thermal_solver.py',ROOT/'proposal/code/07_local_ground_model/cross_section_thermal_solver.py',ROOT/'proposal/code/07_local_ground_model/make_examples.py'])
for p in paths:
    dest=base/'final_verified_sources'/p.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
provenance=dict(inputs=inputs,input_count=len(inputs),all_match_prior_freeze=True,prior_binding_sha256=sha(frozen),
    current_source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(paths)},terminal_campaigns=terminal,
    tests=dict(repository=325,backend_directory=273),api_peak_C=api['peak_C'],
    python=platform.python_version(),versions={n:importlib.metadata.version(n) for n in ['numpy','scipy','pandas','pytest']},
    parent_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
    scope='Current verification source archive supplements original immutable worker source archives. Final guards do not change any accepted single-pass configuration. No old request rewritten.')
(base/'FINAL_PROVENANCE.json').write_text(json.dumps(provenance,indent=2)+'\n')
# Keep data and executed-source bytes unchanged across future checkouts.
p=ROOT/'.gitattributes';s=p.read_text()
for line in ['soilsens/results/corrective_research/stage2/cable_inventory/** -text whitespace=cr-at-eol']+[str(p.relative_to(ROOT)).replace('\\','/')+' -text whitespace=cr-at-eol' for p in paths if 'scripts' in p.parts]:
    if line not in s.splitlines():s+=line+'\n'
p.write_text(s)
files=[dict(path=p.relative_to(base).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(base.rglob('*')) if p.is_file() and p.name!='ARTIFACT_MANIFEST.json']
manifest=base/'ARTIFACT_MANIFEST.json';manifest.write_text(json.dumps(dict(file_count=len(files),files=files,scope='Terminal construction substage only;earlier manifests remain preserved.'),indent=2)+'\n')
p=ROOT/'EVIDENCE_MANIFEST.json';obj=json.loads(p.read_text());item=obj['stages']['2'];item['status']='C033_C034_verified_325_tests_11_full_controls_stage2_open'
item['cable_inventory']='soilsens/results/corrective_research/stage2/cable_inventory/CABLE_INVENTORY_RESULTS.md'
item['cable_inventory_manifest']=dict(path=manifest.relative_to(ROOT).as_posix(),sha256=sha(manifest),files=len(files))
p.write_text(json.dumps(obj,indent=2)+'\n')
print('FINALIZED',len(files),'artifacts;',len(inputs),'unchanged inputs;325 tests;11 full controls;Stage2 OPEN')
