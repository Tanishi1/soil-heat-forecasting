# Complete840h storage/table verification and remaining material exposure

All three matched MFIII sand controls completed840h successfully. The original interrupted attempts,resume commands,source archives,immutable accepted states,prefixes,issue states and final states are preserved. These are numerical/constitutive controls for one historical experiment,not three independent validation cases or an expanded n=4 forecast-rating population. Stage2 is OPEN.

Same measured electrical loading,retrospective weather/rainfall,Ra25 demand scenario,20C conductivity-reference scenario,96h thermal-only assumed prehistory,4mm cable mesh,20mm maximum vertical spacing,8sectors and.25h requested timestep. No future measured cable temperature/moisture is imposed. Existing guards and source material values are unchanged. The numerical meshes and initialization are declared study controls,not a final field-validated release.

## Complete matched observation metrics

Full evaluation24–840h uses4865 sheath-temperature observations and1474 moisture-probe observations,with identical timestamp hashes across all controls. Primary24–648h and rewetting648–840h masks are separately retained in MATCHED_OBSERVATION_METRICS.csv. MFIII's observable is sheath,not conductor temperature.

|Control|Sheath MAE(C)|RMSE(C)|Bias(C)|Peak error(C)|Moisture MAE|Drying recovery(%)|
|---|---:|---:|---:|---:|---:|---:|
|fixed600|7.387920|8.302264|-7.139941|-12.499395|0.031949|77.9419|
|integrated600|7.294076|8.220269|-7.036783|-12.460229|0.031744|78.2471|
|integrated2400|7.297570|8.224704|-7.041352|-12.469171|0.031739|78.2498|

Integrated storage changes the complete temperature trajectory by at most0.175502C and moisture by0.000716517m3/m3 relative to fixed storage. Refining its hydraulic table600→2400 changes temperature by at most0.010289C and moisture by0.000025427m3/m3. The combined maximum temperature change is0.173400C. These small effects do not explain the remaining systematic temperature underprediction,slow modeled drying or delayed rewetting. The minor score improvements are not a basis for choosing physical parameters.

Drying recovery uses the initial-to-minimum moisture drop through648h;observed drop is0.11193845m3/m3. It is not the nearly zero net change between0 and840h after rainfall. Rewetting amplitudes,predicted and observed,are separately recorded. Whole-trajectory moisture errors remain material even when an endpoint drying percentage is favorable. All failed/incomplete-prefix metrics remain excluded from complete-window comparisons.

## Numerical and source verification

Final production/source verification remains337 passing live tests;no physical source changed during these three runs. Sources and seven material/experiment inputs match each original request exactly;all97 previously frozen material/model/scaler/prediction inputs remain unchanged. Analytical score/mask and incomplete/refused-case gates were separately verified by synthetic fixtures in scoring_verification,which are not research cases.

The reported maximum assessment-step relative water defects across the controls are1.31302e-11;maximum absolute global energy defect is3.33512e-06J/m. These extrema cover t>=0,including saved prefix accumulators. Warm-up guards were also enforced,but the original runner did not retain warm-up extrema;the historical 'Complete run' budget label must not be read as a saved936h maximum. No guard or convergence threshold was weakened. Conservation is numerical verification,not validation of physical closures or observables.

## Exposure to unmeasured constitutive regions

The accepted24h states were read without rerunning the solver. Geometry,grid,material-table and water-option signatures match the reconstructed model;theta/head consistency uses the original2e-10 tolerance. Model finite-volume weights,not cell counts,define exposure. Thirty-six states per control cover0–840h. These are sampled volumes/liquid storage,not heat-flux attribution or a bound on intermediate unsaved states.

At648h the entire modeled moisture-probe volume is below the measured sandK range(0.0584–0.1325m3/m3). In the fixed control,the maximum sampled whole-domain volume below that range is about0.996%,while up to46.485% lies above it. Whole-domain averages therefore conceal strong local dry-range dependence. Some modeled cells also enter the assumed dry retention tail andK floor;their actual volumes are tabulated. No sampled thermal wet-support violation occurs. The modeled probe can spend substantial volume within interpolated thermal-curve gaps;this is exposed separately for raw and processed gaps. Do not infer that a small support-exposure volume contributes little to cable thermal resistance.

Saved-state figures show the full modeled temperature/moisture fields at648h and840h for integrated2400. The field plots are model reconstructions with the original assumed initialization,not measured fields or prospective forecasts. Matched comparisons do not establish independent spatial/angular/timestep convergence. Existing fine historical runs retain their own versions;they are not silently relabelled as these new controls.

## Additional bounded material checks

The actual productionVG continuation,which is different from the exploratoryPDI fit,was checked over original and expanded parameter boxes with four starts each for all four materials. All original K tables were reconstructed bitwise exactly. The largest resulting table change is0.000154853log10K(about0.036%),with fit-RMS improvements under8e-11. The tested original bounds are inactive;their limits are not demonstrated as the cause of major current errors. Missing dry-range data and the source fit's limited adequacy remain unresolved. See constitutive_resolution/production_bounds_v1.

Thermal-source processing was also screened independently:raw unique-theta interpolation and bin widths.0025/.005/.01 retain identical original endpoints. The current.005 curves reproduce bitwise. Across the full raw thermal ranges,raw-versus-current maximum relative conductivity changes are2.334%(sand),6.479%(silt),0.819%(loam),4.730%(FBF). Those full-source ranges may extend above assigned hydraulic porosity. On actual accepted sand states,the raw-versus-current maximum is2.318%;inside the modeled probe it is2.125%. These are direct material-relation differences,not recomputed coupled temperatures or confidence intervals. Binning remains an exposed material-processing assumption;no width is selected from cable error. See thermal_curve_processing/probe_v1.

## Adoption and remaining work

Keep integrated sensible enthalpy and2400-node controls available as explicit verified study options. Historical defaults/profiles stay versioned;no universal material assignment or release promotion is asserted here. Source support,missing-K refusal,material scope and corrected0.5 capillary diagnostics remain adopted in their previously stated scopes. The exploratoryPDI alternative remains unintegrated;its loam saturated scale is not physically identified. No physical parameter was fitted to these cable scores.

Next bounded work:complete a same-source fine spatial/angular/surface reference with recoverable warm-up;then test consequential thermal-curve processing through the coupled assessment interface. Reconcile conductivity measurement convention,bulk-versus-laboratory sample pairing,dry-rangeK,material-specific liquid/vapour closures and native-site properties. Pierre remains unsupported for site-specific assessment. Silt/loam and boundary/prehistory limitations are preserved. No GRU retraining,UI work,main merge or journal-readiness claim.

## Reproduction

Use the archived exact sources,Python3.12 and one BLAS/OpenMP thread. All completed controls skip on matching-source resume;do not restart them. Regenerate analysis with consolidate_drying_exposure.py --out <NEW_ANALYSIS_DIRECTORY>. drying_constitutive_exposure.py reads accepted state generations only. NumPy's trapz deprecation warning is preserved;its sampled trapezoidal integral is not an exact all-step exposure history. REQUEST.json,completed receipts,source/input hashes,analysis source copies and ARTIFACT_MANIFEST.json provide the reproducibility chain.
