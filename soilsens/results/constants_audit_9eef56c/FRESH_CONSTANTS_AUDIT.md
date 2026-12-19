# SoilSens: fresh constants, thresholds and assumptions audit

Audited scientific checkpoint: `9eef56c615db7a83834db368c9407d9e84ae9590`, branch `codex/physics-audit-corrections`. This audit changes no production solver, forecasts, model weights, registry, observations or frozen research results. Diagnostic parameter alternatives run in separate processes/output folders. This is an audit of justification and consequence, not a new calibration or validation campaign.

## Answer

**Some numbers are well supported; some are explicit but weakly identified assumptions; some are computational choices; and several are actual implementation/provenance defects. Consequential assumptions and thresholds have affected results.** A literature citation, an `assumed` label, a passing conservation test or a lower MAE cannot establish that a number is appropriate for the material, experiment and operating condition being simulated.

SD Pierre is principally a **material-assignment problem combined with historical clipping**, rather than evidence that a measured water content above 0.391 is erroneous. The audit also establishes a large sensitivity to the assumed conductivity measurement temperature, a copper electrical-coefficient reference inconsistency, an actual early-stopping metadata defect, and excess lookup-table support refusals.

The original environmental observations/thermal-memory evidence are not thereby erased. The physical and engineering outputs remain reproducible conditional simulations of their recorded configurations. Their interpretation, generalization and uncertainty require more work than numerical conservation alone establishes.

## Coverage and limits

* Parsed every tracked Python source at the checkpoint: **4,159 parsed files**, including **3,862 historical/evidence copies**. Six additional archived, intentionally indented method fragments are not standalone parseable modules; no active-source parse failure was found.
* The primary inventory contains **297 files and 14,451 numeric literals**: 40 scientific-library files, 215 runners/research files, 36 test files and six other files. The active Cartesian/radial solver dependencies under `proposal/code` are included in the runner/research group. Tests, array indices, quadrature factors and unit conversions are inventoried but are not all independent physical parameters.
* Inspected ten governing/runtime JSON documents, recording **1,607 numbers** with key paths and available basis/source metadata. These include schema/examples, final configurations, model registry and executed training/engineering protocols.
* Traced consequential choices through data construction, original inverse research, GRU/LightGBM training/inference, constitutive laws, cable/ground transport, boundaries, initialization, current search, experiment selection and results reporting. **86 semantic groups** are documented with source-file/line anchors in `CONSTANTS_REGISTER.csv`.
* Cross-checked all Python files in the three scattered source folders: 19 in `ampacity`, 28 in `soil_review_package`, 201 in the original `soil-heat-forecasting` folder, plus three Python files in the separate UI API. Byte mismatches often include old paths/line endings/version differences; they are not automatically new scientific bugs. The additional-source manifest records these distinctions. The original `ampacity` folder principally holds retrieval/extraction/rendering helpers.

The repository-wide literal inventory is **not a claim that every archived duplicate has been independently reread or every number independently measured**. The semantic register identifies both checked reasoning and unresolved sensitivity/provenance. No claim that all constants are justified is made. UI/demonstration code was not modified or promoted into research evidence.

## 1. SD Pierre: reproduced causal chain

The assigned hydraulic model uses Darmstadt sand porosity **0.391**, genuinely measured for that material (Darmstadt paper, Table 2). Wilson's station-specific descriptors identify Pierre predominantly as clay: approximately **57–64% clay**, not Darmstadt sand. Replacing its label with the Darmstadt silt or loam also fails to characterize Pierre; their measured porosities are even smaller. Shallow porosity is not established by a single deeper density measurement.

For the actual archived **23 August 2020, 08:00** issue, the observed window from −96 through +72 h contains 845 moisture readings:

| Diagnostic | Reproduced value |
|---|---:|
| Values exceeding assigned sand porosity | 377 |
| Values altered by the old residual/porosity margin policy | 387 |
| Old upper clipping value | 0.3907 m³/m³ |
| Maximum raw reading in this window | 0.521 m³/m³ |
| Largest removal by legacy clipping | 0.1303 m³/m³ |
| Earlier illustrative 0.399 reading after old clipping | 0.3907 m³/m³ |

This can change native initialization, boundary head, backfill equilibrium, local water redistribution and thermal properties. The current strict service refuses the incompatible mapping instead. **That refusal is preferable to an invented rating, but reduces coverage and changes the evaluated population.** It does not resolve the real site's soil parameters. Neither this audit nor the old code establishes that every Pierre sensor reading is accurate; sensor calibration/measurement conventions still need reconciliation. There is no defensible corrected-clay ampacity counterfactual yet.

`pierre_reproduced.json` records the exact window, depth-specific ranges, counts and refusal. Historical clipped results must retain their historical-policy provenance.

## 2. Six complete, controlled electrical simulations

To test consequence rather than merely list assumptions, six runs used the same frozen Fairhope observed-environment case (26 November 2020), **250 A for 96 h**, then **750 A for the full 72 h**. All used the final **closed sand screening profile**, 4 mm Cartesian cable resolution, eight sectors and 0.25 h steps. Only the stated assumption changed. No future cable temperature or local moisture target was supplied. Subsequently observed environmental boundary conditions make this a retrospective diagnostic, not a deployable forecast or experimentally validated rating.

| One changed choice | Peak conductor temperature | Change from retained configuration |
|---|---:|---:|
| Retained: conductivity reference 20°C, clay 0.01, fixed porous capacity at 30°C | 89.472019°C | — |
| Conductivity reference 10°C | 87.639022°C | −1.832997°C |
| Conductivity reference 30°C | 92.489242°C | +3.017223°C |
| Clay fraction 0.001 instead of 0.01 | 89.932580°C | +0.460561°C |
| Fixed porous heat capacity evaluated at 70°C instead of 30°C | 89.031478°C | −0.440541°C |
| Copper coefficient converted consistently to its 25°C resistance reference | 89.007601°C | −0.464418°C |

**The conductivity-reference assumption changes the 90°C classification of this same electrical case.** Its 10–30°C diagnostic span is 4.850220°C. These endpoints are sensitivity scenarios, **not measured uncertainty bounds or a confidence interval**, and are not selected by experimental MAE. Capacity70 is also a sensitivity scenario, not a replacement temperature-dependent enthalpy model. These runs are screening-grid results; their absolute peaks are not substituted for existing reference-grid results.

Every comparison covers the identical full window and observation-free electrical loading. Each contains 672 accepted quarter-hour steps including warm-up. Maximum hydraulic relative residual is below **7.1×10⁻¹¹**, maximum per-step energy defect below **2.5×10⁻⁶ J/m**. The clay0.001 case took substantially longer because the equations became harder to solve, despite the same temporal/grid settings. No validity guards were relaxed. Checkpoints and full trajectories are retained per variant. Exact values are in `FULL_WINDOW_SENSITIVITY.csv`.

![Controlled full-window electrical sensitivity](evidence/constant_sensitivity.png)

### Why these physical numbers need different treatment

* **Conductivity reference 20°C:** subtracting a reference vapour contribution from measured apparent conductivity is physically motivated. The related primary experiments support separating apparent and conductive transport. The field workbook's exact measurement-temperature convention remains unidentified. The value20 is an exposed hypothesis, not established material truth. It warrants priority over trying to squeeze subampere forecasting gains from one configuration.
* **Clay fraction 0.01:** the Cass/Saito coefficients are published empirical coefficients; the material's clay fraction is an input descriptor. The available Darmstadt table does not establish0.01. Its consequence depends strongly on local wetness; one moderately wet engineering case does not bound effects over the full sand dry-out.
* **Thermal-liquid gain7:** the HYDRUS manual explicitly gives7 for sand, so it is not an invented error-minimizing multiplier. That does not authorize its universal use for silt, loam or unrelated backfill.
* **Dry head−10⁵m:** this is pF7 when head is expressed in centimetres and is consistent with a conventional oven-dry scale. There is no demonstrated factor-of100/metres-versus-centimetres bug in this value. The particular unmeasured dry retention splice and continued capillary conductivity remain assumptions; this is not a complete PDI/film-flow formulation.
* **Fixed porous capacity at30°C:** the Cartesian/coupled path freezes the solid-specific-heat temperature dependence at30°C despite having20/70°C material values. It conserves energy for its adopted capacity, but conservation does not establish that capacity's physical adequacy.
* **Copper alpha reference:** the code combines catalogue resistance at25°C with0.00393/K as though it were the coefficient at25°C. The standard value refers to20°C. Converting it gives0.0038542637/K at25°C. At90°C the existing approximation overstates resistance/heating by0.39366%. The full diagnostic confirms a0.4644°C peak effect here. **A physically justified correction reduces temperature; it must not be rejected merely because some reconstructions already underpredict.** Darmstadt aluminium uses a20°C resistance reference and is not implicated by this particular copper inconsistency. Exact field-cable resistance/metal conductivity still deserve manufacturer reconciliation.

## 3. Two newly verified implementation/provenance defects

### Early-stopping threshold and selected model metadata

The trainer accepts a new saved best state only when validation loss improves by more than **10⁻⁴**. It reports `best_epoch` and the completed validation score using the **unthresholded** minimum over the learning curve instead.

For selected `GRUr_V4`, seed20260003:

| Item | Actual retained state | Reported metadata |
|---|---:|---:|
| Epoch | 28 | 36 |
| Joint standardized validation loss | 0.785510001491303 | 0.785419872349318 |

Epoch36 improves the joint score by only0.00009012914, below the threshold; eight such nonqualifying epochs trigger normal stopping at36. This is **not a missing training run or corrupted weights**. All12 model states match their saved best-state tensors, and recomputing the validation loss from their saved predictions agrees with the actual retained states. Only this selected run has the epoch mismatch. Correcting the reported score still leaves V4seed20260003 selected by the declared joint objective. Saved forecast and engineering predictions are not numerically invalidated by repairing this metadata alone.

The early-stopping threshold itself is a normal hyperparameter; **using incompatible definitions for the saved state and its metadata is the defect**. The appropriate repair is to persist the actual accepted best epoch/score explicitly. It does not require retraining simply to fix provenance.

Separate objective sensitivity: among the existing saved checkpoints, temperature-only or temperature+0.25×moisture validation chooses **V3seed20260002**, whereas the current equal-weight joint objective chooses **V4seed20260003**. This is validation-only re-selection among existing weights, not a retraining experiment or permission to select on evaluation-set ampacity. Equal normalized weights are a modeling choice, not a physical law.

### Lookup-table support erosion

The thermal property table samples1500 uniformly spaced moisture nodes and erodes validity around invalid neighbors; the evaluation applies an additional neighboring-validity check. Consequently a valid measured endpoint can be refused. With labelled gap interpolation, the raw sand curve supports theta≤0.350000, but the table accepts only approximately **0.349231** at the wet end. The precise excess rejection changes with table resolution.

This is a numerical support defect, separate from missing wet-range measurements. The two recorded wet-failure groups include values up to **0.3832** and **0.3680**, above the genuine0.35 raw sand thermal-curve limit. **Fixing the extra erosion alone does not justify rescuing either group or claiming that n=4 automatically becomes n=5.** The legacy exception name `dry_range_unsupported` also obscures these wet-end refusals.

## 4. Other quantitative checks

* **History-fill tolerance:** in the original20 engineering cases, complete moisture histories number18 with no fill,19 with6h fill and20 with12h fill. Raising12 to24 or48h adds no cases in this cohort. These are causal input policies, not actual observations. Forecast training uses6h filling; engineering/persistence uses24h; that distinction must remain explicit.
* **Zero-moisture convention:** the390-file canonical archive contains685 finite zeros, no negative moisture and no values above1. Its maximum0.733 cannot be rejected merely for exceeding sand porosity. Forecast masks accept finite zeros; engineering history treats≤0 as missing. The selected evaluation includes116 zero targets. This convention needs sensor-specific evidence rather than an arbitrary universal cutoff.
* **Nonnegative forecast delivery:** the selected model has93 negative moisture outputs,75 on its target-valid mask. Clipping predicted moisture at0 changes its moisture MAE by only **2.794×10⁻⁸ m³/m³** on this identical mask. It does not explain the broad moisture-persistence result. These own-mask scores are not substituted for the campaign's common-mask tables.
* **Original inverse threshold:** changing the practical log-diffusivity interval-width gate from0.6 to0.3 or1.2 changes stored-window identification counts from55 to49 or70 for window1 (52/64/75 for window2). All other interior-grid criteria are retained and the0.6 classification reproduces the archive exactly. This threshold affects the strength/counts of the inverse-study claim; it is not a formal universal identifiability boundary. The negative identifiability evidence should be supported by continuous profiles/boundary sensitivity, not a binary threshold alone.
* **Retention smoothing:** the numerical minimum-slope regularization changes sand suction by at most a factor1.0001124 on the constructed table. This fresh probe does not implicate that smoothing as the major thermal discrepancy. Conversely,300/600/1200-node constitutive tables do change interpolated dry head/conductivity and still need end-to-end convergence when relevant.
* **Duct radiation:** fixing the linearization temperature at333K is an assumption. In the reference concentric annulus calculation, its air-space resistance is2.2094Km/W at333K versus2.9735 at293K and1.6653 at373K. These are component resistances, not total cable resistance or observed ampacity errors. Emissivity0.9, concentric geometry and omitted natural convection also need physical scope.
* **Prehistory dominates small gains:** preserved same-physics48/96/144h engineering cases give852.66/841.42/832.00A. That is an initialization scenario spread, distinct from the now-corrected unused-buffer bug. It is much larger than the reported small mean forecast-rating advantage.
* **Historical unmatched ampacity:** the old pipeline compares different cable counts/geometry,90 versus105°C limits and load factors1 versus0.66. The earlier V4 audit attributes approximately109% apparent headroom to changed assumptions at fixed soil. Those older numbers remain historical evidence, not benefits of the final matched hybrid system.

## 5. What is justified, and what remains open

**Retain:** unit conversions, geometry-derived finite-volume weights, I²R(T), conservative phase enthalpy, actual sourced material measurements in their own scope, strict support/rollback, explicit failure classifications and whole-horizon resolved search brackets. Parameters such as mass/energy tolerances and Newton/work limits are computational criteria, not laws of nature. They must be tested and reported, rather than loosened to make a desired result pass. A work-budget refusal is not physical infeasibility.

**Keep as uncertain assumptions requiring evidence/sensitivity:** native thermal descriptors, station hydraulic proxies, conductive-reference temperature, clay fraction, dry/wet retention continuations, fixed heat capacity, vapour tortuosity/diffusion law, conductivity binning/gap policy, sensor support/azimuth, air/soil surface-temperature equivalence, deep boundary, domain extent, prior load/warm-up, evaporation law/radiation and material applicability. The code's constant0.66 tortuosity and2.17×10⁻⁵(T/273.15)^1.75 air diffusivity mean that adding Cass enhancement does not reproduce every Saito/HYDRUS closure verbatim.

**Statistical/engineering choices requiring protocol justification:** issue hour, history/horizon, chronological split/stride, GRU64/dropout0.1/lr0.002, LightGBM anchors/complexity, equal normalized head weights, stopping patience/cap, event percentiles, station-QC gates, seed42/n=4-per-stratum sampling, first-admissible rating case per stratum, current tolerance0.5A and12 residual trajectories. Five of12 primary GRU fits reached60 epochs; three seeds do not establish hyperparameter optimality or training convergence. A12-path scenario sample is not a calibrated safety interval. Strict material/curve exclusions can preferentially remove wet or difficult cases.

## 6. Consequences for evidence and next corrections

| Finding | Evidence consequence | Required next work after this audit |
|---|---|---|
| Pierre sand assignment/old clipping | Historical clipped-site results cannot support site-specific claims; current refusal/coverage counts remain informative | Characterize site/material and sensor calibration; no porosity inflation or clipping |
| Conductivity-reference sensitivity | Existing20°C results remain conditional; universal accuracy/safety claims unsupported | Reconcile original measurement protocol and physically bounded parameter uncertainty; targeted dry-out/reference-grid checks |
| Cu coefficient reference inconsistency | Cu engineering absolute predictions require a corrected version and matched reruns; no effect on Al-specific correction | Correct reference convention and verify electrical/thermal regressions; rerun representative affected comparisons |
| Epoch/score mismatch | Selected model metadata/registry selection score inaccurate; saved weights/predictions remain verified | Repair reporting/provenance; no retraining needed for metadata-only correction |
| Table support erosion | Some supported edge states falsely refused; true wet-range deficiencies persist | Correct support checks independently, test endpoint behavior, retry only affected supported cases |
| FixedCp, native proxy, boundaries, dry-tail/tortuosity | Conditional model-form uncertainty, not resolved by233tests | Material-specific controlled checks and independent evidence; no error-only adoption |
| Event/QC/cohort/objective thresholds | Counts, populations and rankings conditional on choices | Predeclare journal protocol, demonstrate sensitivity and preserve failure denominators |

The audit does **not** establish that loam/silt failures have a single arbitrary-number cause, nor that tightening one numerical threshold fixes them. They remain unresolved material/model/initialization discrepancies. It does establish that the system's engineering credibility currently depends on several incompletely identified choices whose effects can exceed the forecast-driven benefit. Those should be addressed before expanding a paper's accuracy or safety claims.

## Reproduction

Run from the folder containing the audit scripts. Substitute the audited correction worktree for `$repoPath`. Outputs are separate from frozen evidence:

```powershell
$repoPath = 'C:\Users\jtani\.codex\worktrees\soilsens-physics\soil-heat-forecasting'
$pyPath = 'C:\Users\jtani\AppData\Local\Programs\Python\Python312\python.exe'
& $pyPath -B .\inventory.py --repo $repoPath --out .\evidence
& $pyPath -B .\probe_constants.py --repo $repoPath --out .\evidence
& $pyPath -B .\reconcile_evidence.py --repo $repoPath --out .\evidence
& $pyPath -B .\check_training_selection.py --repo $repoPath --out .\evidence
& $pyPath -B .\run_sensitivity.py --repo $repoPath --out .\evidence\screening
& $pyPath -B .\build_register.py --repo $repoPath --out .\evidence
& $pyPath -B .\finish_audit.py --repo $repoPath --out .\evidence
```

`run_sensitivity.py` skips completed variants and saves accepted-state checkpoints every12h. Partial states are preserved; automatic partial restoration is deliberately not claimed for this small diagnostic driver. The established campaign's source-bound checkpoint/resume architecture is unchanged. The first-five execution preceded a driver extension adding the copper alternative and an extra request field; physics-module and environmental-source hashes are recorded per run. This extension does not alter those five parameter sets or trajectories. The full inventory includes historical duplicates and can be large; the committed compact inventory retains primary literals, all source-file hashes and inventory counts.

No full campaign rerun, retraining, production parameter change or UI change was made. The six complete electrical sensitivities and read-only evidence checks, rather than rerunning unchanged233tests, provide this audit's new numerical evidence.

## Primary-source checks

* [Darmstadt field experiment, Verschaffel-Drefke et al.2021](https://www.mdpi.com/1996-1073/14/21/7189): Table2 porosities; modified evaporation measurement; explicit sensor/geometry/low-voltage restrictions.
* [Wilson et al., site-specific USCRN soil properties](https://repository.library.noaa.gov/view/noaa/45305/noaa_45305_DS1.pdf): station-specific characterization; Pierre supplemental-table data/provenance retained in the project reconciliation JSON.
* [Saito, Šimůnek and Mohanty2006](https://doi.org/10.2136/vzj2006.0007) and [HYDRUS-1D manual, section2.3.2](https://www.pc-progress.com/Downloads/Pgm_hydrus1D/HYDRUS1D-4.08.pdf): coupled transport and sand thermal-liquid gain7. Empirical closure coefficients are not measurements of the Darmstadt soil.
* [Peters2013](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1002/wrcr.20548): finite oven-dry suction convention and need to distinguish capillary/adsorptive retention and film conductivity. A justified endpoint scale does not identify an entire dry-range law.
* [NBS/NIST Copper Wire Tables, reference-temperature relations](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular31e4.pdf): alpha is referenced to the resistance's reference temperature;0.00393/K is the20°C value, not the25°C value.

Source coefficients described as representative or weakly traced in the register have not been promoted to independently measured values by these checks.
