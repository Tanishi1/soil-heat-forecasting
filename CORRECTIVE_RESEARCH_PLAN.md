# Corrective research program

The governing request is preserved in `soilsens/results/corrective_research/stage0/USER_REQUEST.txt`. Work proceeds on `codex/corrective-research`; main, UI and the prior correction branch remain preserved. The scientific reference is the exact pre-correction tree, not an assertion that all of its assumptions are established.

|Stage|Deliverable|Current status|
|---|---|---|
|0|Freeze reference, reconcile branches, inventory all 86 findings|Complete: reference frozen,233 baseline tests, pre-correction commit/tag|
|1|Copper reference, exact thermal support, accepted-state metadata, genuine ensemble scoring|Complete:259 tests and matched thermal/current revalidation; no retraining|
|2|Material characterization,Pierre,conductivity convention,hydraulic/thermal support|Open:368 tests;3 complete coarse840h and12 matched material controls;204-state wet-range exposure;two fine840h replays active;characterization,source convention and material-law applicability remain|
|3|Boundary, initialization and installation physics|Pending; historical sensitivities retained|
|4|Constitutive, numerical and guarded-search verification|Existing scope preserved; targeted extensions pending|
|5|Darmstadt and independent experimental evidence|Historical reconstruction preserved; loam/silt unresolved|
|6|Environmental/forecasting rigor, population and statistics|Frozen GRUr reference; new training only for a justified changed hypothesis|
|7|Matched engineering and uncertainty propagation|Pending adoption of corrected reference|
|8|Primary literature, differentiation and journal suitability|Pending structured review|
|9|Manuscript evidence and backend handover|Pending; UI excluded|

## Execution gates

Every correction needs a failing/analytical case, controlled implementation, numerical verification, affected-result classification and immutable old evidence. Expensive campaigns require a recorded cost/value estimate and restart checkpoints. Old source-bound journals cannot migrate silently. New outputs use new directories. Completed stages receive commits; scientific promotion requires justification and applicability, not lower MAE. All C001–C086 remain in the resolution register, including blocked or inactive findings.

## Immediate bounded campaign

Stage-0 SHA256/reference capture and baseline tests are read-only, estimated minutes and <20 MB new artifacts. Stage-1 unit tests and stored-prediction rescoring require minutes and no retraining; checkpoint identity scans require sequential I/O, not optimization. Matched 72 h screening copper replays cost about 1–4 minutes each from prior audit timings. Current-search cost must be measured/estimated from candidate cost before launch; use independent directories and source-bound accepted-state journals.


## Stage2 characterization continuation

C016 missing-data fallback is corrected and verified; existing measured-material results are unchanged. C014 four-material constitutive screening is complete; exposed table resolution and complete trajectory refinements are the next bounded campaign. C004/native characterization, conductivity convention, dry laws and cable properties remain open.


## Active C014 full-trajectory campaign

Expose600/1200/2400-node numerical controls and compare complete96h+72h hypothetical sand/silt/loam cases.300 tests pass. Numerical reference selection and interpretation await terminal matched results; no physical calibration or final-stage completion is implied.


## Active cable-inventory substage

C033/C034 configuration alternatives are verified by323 tests and short/API controls. Complete constant/cyclic and numerical-fidelity comparisons before reference adoption. Exact polymer/semiconducting and strand-lay properties remain open.


## Cable-inventory substage terminal

C033/C034:325 tests,11 full matched controls,12 short controls,API and fine refinement complete. Explicit usable alternatives retained;unmeasured product properties remain bounded rather than established. No active workers. Next Stage2:material-source pairing/site characterization,original thermal measurement convention,dry-range constitutive applicability and severe-drying/rainfall exposure. OverallStage2 stays open.


## Active full-exposure continuation

330 live backend/original-solver tests pass. C002/C004 API scope is explicit:hypothetical library-material installations,not station-characterized soils;the metadata-only change preserves AST/numerical controls and97 frozen inputs. C029/C014 are exposed in the Darmstadt runner,whose default24h replay is exact. Three full840h controls are ACTIVE with immutable24h recovery receipts;checkpoint_001 preserves accepted prefixes and source identities. Read stage2/drying_exposure/PROTOCOL_AND_RESUME.md. Interruption recovery reused120h(fixed600) and72h(both integrated) prefixes. No full-horizon result or convergence claim yet;Stage2 stays OPEN.


## Corrected laboratory alternative and ongoing exposure

337 live tests pass. The exploratory laboratory pipeline now uses capillary connectivity0.5 throughout every current fit,K prediction,score,figure and bound calculation;the downstream consolidator rejects any other value. Earlier0.66 comparisons are preserved and superseded. Production always used0.5;its temperature/ampacity results and the running840h cases were unaffected. Read stage2/pdi_laboratory/LABORATORY_RESULTS.md and corrected_results/DOWNSTREAM_VERIFIED.json.

PDI remains a diagnostic,not an adopted production correction. SandK representation improves in the conditional laboratory comparison;loam/siltK does not. Loam's extrapolated capillary scale varies by about1e8 under numerical-bound changes while measured-range predictions barely change. Do not insert that unidentifiable scale into the solver. The separate productionVG loam fit is not at the exploratory bound.

Three840h C029/C014 runs remain ACTIVE with source-bound24h journals and immutable checkpoint_002 backups. Read their actual latest pointers before resuming;do not restart accepted computation or compare prefixes against complete history. All97 frozen inputs remain unchanged. Stage2 is OPEN;no UI work,GRU retraining,main merge or final freeze.


## Complete severe-drying exposure

All three840h C029/C014 controls are COMPLETE and source-verified. Sheath MAE:fixed6007.387920C,integrated6007.294076C,integrated24007.297570C;drying recovery77.9419→78.2498%. Maximum table-refinement trajectory effect0.010289C;integrated-storage effect0.175502C. Remaining systematic bias and rewetting error are not resolved. Read stage2/drying_exposure/DRYING_EXPOSURE_RESULTS.md;do not restart completed runs.337 live tests remain verified and97 frozen inputs unchanged.

Constitutive exposure is now quantified from36 accepted states per control:at648h the full modeled probe volume is below measuredK support. ProductionVG bounds/start effects are tiny in the tested boxes;thermal-source binning changes the direct sand relation by up to2.318%on accepted states. These are separately scoped diagnostics,not independent validation or uncertainty intervals. Next:source-isolated fine reference with warm-up recovery and coupled material-processing controls. Stage2 remains OPEN;no final freeze or main/UI changes.


## Active same-source fine reference

340 live tests pass. All three coarse840h controls remain complete atdc212ce1. A source-isolated fine reference is ACTIVE:2mm cable/10mm maximum vertical spacing/32sectors,integrated sensible enthalpy,2400 hydraulic nodes,96h thermal-only warm-up plus840h electrical reconstruction. Its pilot and real partial-warm/partial-future restarts reproduce the final physical state exactly. Copied source/data and immutable recovery generations are in stage2/drying_reference;read REFERENCE_RUN_AND_RESUME.md. Estimated2–6CPUh;one numerical worker. Do not restart it or use an incomplete prefix for full-window metrics.

Stage2 remains OPEN. This refines numerical evidence,not the missing material measurements or original initial/boundary assumptions. No production capillary-exponent change(0.5),GRU retraining,UI work or main merge. After full completion,evaluate the joint refinement and then coupled thermal-source processing;retain unresolved loam/silt/Pierre and source-convention limitations.


## Thermal source-processing controlled implementation

348 live numerical/integration tests pass. Thermal source processing is now explicit in the radial/cross-section/coupled solver and assessment service: historical binned_0p005 remains default; raw_unique is a source-point interpolation alternative with median exact duplicates and the existing endpoint conventions. Ground-cell application, support/gap classification, schema validation, API execution and cross-method restart refusal are verified. All74 default arrays/metadata match the frozen implementation bit for bit. Six short material/processing pilots pass. Six full96h+72h electrical controls across sand,silt,loam are ACTIVE,not yet completed results. Original physical settings and conservation guards are fixed; no processing choice is selected from cable error.

The first six full-control launches were refused before model construction because a copied older runner template routed new profile cable-construction keys to make_model rather than build_case. Their sources,requests and refusals are preserved in full_v1;the corrected pilot_v2 and full_v2 use new directories. This does not invalidate older completed table campaigns,whose executed sources/profile definitions remain archived. An initial new test used a nonexistent last_diag attribute;it was corrected to the actual step return contract without changing numerical code or criteria.

The source-isolated fine840h run remains ACTIVE;checkpoint_002 preserves complete96h warm-up and accepted192.25h assessment. Live pointers may be newer. The three coarse840h controls remain complete atdc212ce1. Never compare the fine prefix with complete840h metrics. Follow drying_reference/REFERENCE_RUN_AND_RESUME.md to restore immutable generations and run its frozen worker,not current-tree physics.

Stage2 remains OPEN. Silt/loam source pairing,Pierre incompatibility,conductivity measurement convention,prehistory and rainfall/front limitations remain. No raw-curve default promotion,forecast retraining,UI change,main merge or final research freeze.


## Adopted source-exact lookup and targeted revalidation

The measured thermal-conductivity relation is now evaluated directly at its configured piecewise-linear source knots(PROPERTY_LOOKUP_VERSION=measured_source_relation_exact_v4). This removes the additional uniform-grid interpolation,which changed values at interior source knots. Source endpoints,gap refusals,dry-extension declarations,moisture observations,electrical losses,hydraulic capillary exponent0.5 and conservation guards are unchanged. Auxiliary capacity/Johansen lookup remains separately identifiable.

Verification:368 full-suite tests pass;16 source-knot/midpoint regressions fail before and pass after;all24 material/processing/table-resolution probes now have exactly zero measured-conductivity discrepancy. Eight real short solver runs verify repaired capacity,table-resolution and cable-construction entry points;four interface tests cover their profiles and the integrated reference runner. Native characterization and nonlinear Johansen approximation are not resolved by this correction. All97 frozen numerical inputs remain unchanged.

The earlier six complete96h+72h thermal-processing controls are terminal and preserved in full_v2/comparison_v2. Raw-minus-binned conductor peaks:sand+0.031771C,silt+0.001546C,loam+0.009303C. Every binned recorded column and missing-value position exactly matches its older archived2400-node control. These are hypothetical engineering sensitivities,not Darmstadt material validation. Numerical-correction revalidation is kept separately in full_v3_exact(3/6 complete at capture);never relabel the older results as the new lookup version.

The original source-isolated fine840h run remains active;immutable checkpoint_003 preserves complete96h warm-up and assessment288.25h. Its original numerical version is retained for convergence/control evidence. A separate source-frozen840h replay of the corrected lookup is the next targeted revalidation;no state can migrate between the numerical versions. Live accepted pointers may be newer than this captured time. Stage2 remains OPEN;no incomplete-prefix scoring,GRU retraining,UI work,main merge or validation claim.


## Full material controls complete;840h paired revalidation active

All12 matched96h+72h electrical controls are COMPLETE:two thermal source-processing methods across sand,silt,loam under both old and source-exact lookup. The accepted source-exact numerical correction changes a complete72h conductor trajectory by at most0.00289699108C and near-cable moisture by at most2.53780317e-08m3/m3 within these controls. This is a small numerical correction,not an explanation or experimental validation of Darmstadt discrepancies.

368 full-suite tests,24 zero-discrepancy source-relation probes and8 real runner smokes remain verified. The final source-exact raw-minus-binned peak changes are+0.031726C(sand),+0.001679C(silt),+0.008694C(loam). No processing option is selected from these cable outputs;historical0.005 binning remains an exposed assumption. Material-specific hydraulic closures and all acceptance guards are preserved. All97 frozen numerical inputs remain unchanged;GRU weights/scalers/predictions are not retrained or replaced.

Two separately source-frozen840h runs are ACTIVE. Original fine numerical control:complete96h warm-up and accepted assessment336.25h in checkpoint_004. Source-exact fine replay:accepted thermal prehistory t=-71.75h(24.25/96h) in exact_lookup_v2/checkpoint_002. These are captured durable times,not live in-memory times;do not score them as complete840h runs or mix their states. The new replay freezes85 source/input files at1fa8acca;its RUN_AND_RESUME.md gives the exact command. Both preserve accepted24h journal generations automatically;resume only if the corresponding worker has exited. Stage2 remains OPEN;loam/silt material consistency,Pierre,measurement convention,prehistory and rainfall/front discrepancies are unresolved. No main merge or UI changes.


## Source-exact warm-up complete;assessment recovery checkpoint

The source-exact840h replay has completed all96h of thermal-only warm-up and accepted its first.25h electrical-assessment step. Both phases are backed up with source/config/state/row hashes in drying_reference/exact_lookup_v2/checkpoint_003. Original fine control remains active with its latest pushed assessment snapshot336.25h(checkpoint_004). Both live journals may be newer. Resume only the matching frozen worker after verifying that its process has exited;do not recompute accepted warm-up or migrate states between versions. Twelve matched material controls and368 tests remain complete. Stage2 stays OPEN;full840h scoring awaits complete trajectories.


## Wet-range assumptions bounded by saved-state exposure

Wet-range exposure is now quantified from204 accepted saved states:96 across six complete source-exact engineering controls and108 across three complete840h coarse sand controls. All saved active-cell heads remain negative;no saved state enters the positive-pressure/compressible-storage branch or touches the20m support cap. Closest saved coarse-sand cap distance is20.526495m. This bounds sampled exposure only,not unsaved transients or all parameter consequences.

Silt engineering warm-up does use the assumed unsampled wet retention continuation:maximum36.3547% of active silt volume at a saved state exceeds the retained-source maximum0.3555m3/m3. Its final negative-head knot is0.3558 at about-0.01m,with bulk porosity0.356. The saved assessment states no longer occupy that continuation. Material sample/porosity consistency and initialization sensitivity therefore remain relevant;no porosity,moisture observation,constitutive law,pressure cap or guard was changed. The pressure-cap/saturated-storage assumptions have no demonstrated sampled activation here;they are retained as numerical safeguards rather than validated material properties.

Both fine840h replays are ACTIVE,with complete96h thermal warm-ups. New immutable backups:original numerical control432.25h(checkpoint_005),source-exact replay72.25h(exact_lookup_v2/checkpoint_004). These are durable captured assessment times,not complete-run scores.368-test solver verification and12 complete material controls remain unchanged. All97 frozen numerical inputs match. Stage2 remains OPEN;physical source convention,site characterization,dry-range laws,material transfer and full-period numerical evaluation remain limited or pending.
