# Verified cable construction and heat-inventory alternatives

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
