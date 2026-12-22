# Scientific decisions

## CR-D001 — Preserve and freeze before correcting

Adopted: the previous exact correction tree, registered GRUr weights/scalers/predictions and historical main results are the pre-correction reference. This is a provenance decision, not validation of uncertain physical assumptions. See Stage-0 manifest and all-file Git inventory.

## CR-D002 — Fix confirmed defects before introducing new formulations

Accepted for implementation: C030 reference-consistent copper resistance, C057 exact physical support without interpolation across unsupported intervals, C067 actual threshold-accepted model-selection metadata and historical ensemble aggregation. Copper correction does not imply an aluminium correction. Metadata repair does not change weights or require training. Corrected results will be versioned separately.

## CR-D003 — No silent journal migration

Old simulations remain bound to their executed source and requests. Reuse completed evidence only when unaffected and explicitly justified; unfinished experiments require matching signatures. New scientific code uses new simulation/journal directories. No guard or acceptance tolerance is relaxed.

## CR-D004 — Reference-consistent copper source

Implemented and analytically verified: convert the assumed alpha20=.00393/K to the catalogue resistance reference, retaining its physical R(T) line. At R25 this gives .0038542637179424318/K. Catalogue changes to another reference convert again; no aluminium coefficient is changed. Matched full-window 750A replays quantify the effect without thermal-property fitting. Previous copper ratings retain their historical provenance and require targeted current-search revalidation.

## CR-D005 — Exact support without extrapolation

Implemented and verified: use existing fast interpolation in its previously accepted interior; fall back to the configured raw relation at valid boundaries/knots. Do not erode measured support because of table spacing. Genuine gaps and raw wet/dry limits remain enforced. Expose directional refusal reasons and bind the numerical lookup version into checkpoint signatures. Previously accepted probe values are bitwise unchanged; this is not proof of general physical validity or mesh convergence.

## CR-D006 — Metadata and ensemble attribution

Implemented and verified: metadata identifies threshold-accepted states, preserving old tensors/receipts/predictions byte-for-byte with correction overlays. The selected V4 seed3 remains epoch28; no retraining. Historical mean individual-seed errors remain seed-performance evidence; separately score errors of averaged predictions for actual ensembles. The 716-event original baselines and current selected-model predictions remain unchanged.

## CR-D007 — Preserve original wet endpoints through binning

Adopted after source-level failing cases, numerical verification and complete matched replay. Binning retains original wet support instead of shrinking sand/FBF or extending silt/loam beyond measured extrema. Interior denoising and true gap assumptions remain separately unresolved. Small lookup-stencil differences are quantified; the failed exact-table-identity hypothesis is preserved. Source/restart version changes explicitly; no physical guard, parameter fitting or observation repair is introduced.

## CR-D008 — Bound conductivity-reference alternatives without choosing by fit

C005 remains unresolved for the field workbook. A distinct tank primary study supports apparent conductivity at20C for that study; no field temperature is invented. Predeclare10/20/30C scenarios on the corrected source, two environment regimes selected without cable errors, and fine-grid controls. Cases remain hypothetical installations driven by observed environments, with full exclusion and failure denominators. Scenario spread is not a probabilistic interval. Do not select a reference temperature from these outcomes.

## CR-D009 — Separate thermodynamic diagnostic accuracy from model adoption

Reference saturation-property checks quantify C020/C021 without changing production functions. The finite derivative step contributes only a few ppm relative to its analytic correlation; empirical/ideal-fluid approximations have larger reference differences at high temperature. This does not establish their end-to-end cable effect. Retain the current source during controlled scenarios; any later fluid-property adoption must preserve phase storage, transported enthalpy and conservation consistently. The IAPWS primary release and its unrestricted publication permission are archived.


## CR-D010 — Integrate measured capacity as enthalpy

Implement C029 explicitly with the integral of existing cs20/cs70, preserving phase references, conservative transport and all guards.276 suite tests,14 final targeted checks, six complete electrical runs and a service replay pass. Effects below0.080C do not explain the large Darmstadt discrepancy. Keep historical v2 profiles/default evidence fixed; enable integrated studies and defer new reference-profile promotion to material/integrated revalidation. No fitting or forecasting retraining.


## CR-D011 — Refuse missing conductivity; distinguish table resolution

Remove only the hidden C0161e-6m/s fallback. Require explicit positive K_s and provenance when measured K is absent.40 active-material tables remain exact and291 tests pass. C014 probing finds material-dependent constitutive resolution effects; do not confuse pointwise synthetic flux changes with experimental or complete cable errors. Continue controlled full trajectories before changing numerical defaults.


## CR-D012 — Expose numerical resolution before selecting a reference

Keep the600-node algorithm/default and expose hydraulic_table_nodes end-to-end.300 tests pass. Preserve pointwise constitutive discrepancies and recovered bookkeeping failures. Compare full trajectories across sand/silt/loam before interpreting effects or changing a reference; do not choose physical parameters by cable error.


## CR-D013 — Source mismatch is visible; numerical controls do not establish material validation

Nine full table refinements and the combined fine-grid reference pass unchanged guards. Retain600 with scoped evidence and expose refinement;do not infer long-drying/rainfall convergence from these cases. Published bulk porosities remain unchanged despite source curves extending above them. Expose actual omitted points and correct generic-versus-published provenance.80 arrays remain exact and306 tests pass;no curve repair or arbitrary porosity increase. The new joint study configuration is explicit,not a silently promoted production profile.97 original material/model/scaler inputs remain unchanged.


## CR-D014 — Separate core inventory from source-supported screen construction

Use explicit nominal-metal and continuous-annulus copper-tape alternatives,not a heat-generation multiplier. Keep existing electrical law and all guards. Frozen source provenance takes precedence over differing online dimensions. Source-weight consistency does not identify conductor-only mass.323 tests and short/API controls pass;full loading transfer is active. No automatic application to Darmstadt or silent redefinition of legacy profiles.


## CR-D015 — Construction inventory is bounded;cooling is retained as a negative finding

Eleven full controls and325 tests verify explicit source-based construction options without changing electrical heating. Fine combined effects(-0.915502/-0.911643C) survive refinement and lower temperature;do not tune resistance or reject physics to repair underprediction. Nominal-metal storage neglects void heat/strand lay;uniform tape replaces part of the original jacket. Keep source/material scope,defensive refusals and default compatibility explicit. No release promotion or generic Al/multicore transfer. Full results and97-input preservation:stage2/cable_inventory/CABLE_INVENTORY_RESULTS.md.


## CR-D016 — Station environments do not characterize native materials

Current coupled API labels every outcome as a specified hypothetical installation and exposes the assigned native proxy. No site characterization is inferred from station names or observations. Source-metadata AST identity and independent API replay prove numerics unchanged;330 tests pass. Pierre remains unsupported. Severe-drying storage/table exposure is separate active numerical evidence,not a physical parameter fit.


## CR-D017 — Correct diagnostic connectivity;do not promote unidentified loam scales

337 live tests pass. The exploratory laboratory pipeline now uses capillary connectivity0.5 throughout every current fit,K prediction,score,figure and bound calculation;the downstream consolidator rejects any other value. Earlier0.66 comparisons are preserved and superseded. Production always used0.5;its temperature/ampacity results and the running840h cases were unaffected. Read stage2/pdi_laboratory/LABORATORY_RESULTS.md and corrected_results/DOWNSTREAM_VERIFIED.json.

PDI remains a diagnostic,not an adopted production correction. SandK representation improves in the conditional laboratory comparison;loam/siltK does not. Loam's extrapolated capillary scale varies by about1e8 under numerical-bound changes while measured-range predictions barely change. Do not insert that unidentifiable scale into the solver. The separate productionVG loam fit is not at the exploratory bound.

Three840h C029/C014 runs remain ACTIVE with source-bound24h journals and immutable checkpoint_002 backups. Read their actual latest pointers before resuming;do not restart accepted computation or compare prefixes against complete history. All97 frozen inputs remain unchanged. Stage2 is OPEN;no UI work,GRU retraining,main merge or final freeze.


## CR-D018 — Complete exposure bounds numerical effects;retained physical limitations

All three840h C029/C014 controls are COMPLETE and source-verified. Sheath MAE:fixed6007.387920C,integrated6007.294076C,integrated24007.297570C;drying recovery77.9419→78.2498%. Maximum table-refinement trajectory effect0.010289C;integrated-storage effect0.175502C. Remaining systematic bias and rewetting error are not resolved. Read stage2/drying_exposure/DRYING_EXPOSURE_RESULTS.md;do not restart completed runs.337 live tests remain verified and97 frozen inputs unchanged.

Constitutive exposure is now quantified from36 accepted states per control:at648h the full modeled probe volume is below measuredK support. ProductionVG bounds/start effects are tiny in the tested boxes;thermal-source binning changes the direct sand relation by up to2.318%on accepted states. These are separately scoped diagnostics,not independent validation or uncertainty intervals. Next:source-isolated fine reference with warm-up recovery and coupled material-processing controls. Stage2 remains OPEN;no final freeze or main/UI changes.


## CR-D019 — Freeze long-run source/data and recover both phases

340 live tests pass. All three coarse840h controls remain complete atdc212ce1. A source-isolated fine reference is ACTIVE:2mm cable/10mm maximum vertical spacing/32sectors,integrated sensible enthalpy,2400 hydraulic nodes,96h thermal-only warm-up plus840h electrical reconstruction. Its pilot and real partial-warm/partial-future restarts reproduce the final physical state exactly. Copied source/data and immutable recovery generations are in stage2/drying_reference;read REFERENCE_RUN_AND_RESUME.md. Estimated2–6CPUh;one numerical worker. Do not restart it or use an incomplete prefix for full-window metrics.

Stage2 remains OPEN. This refines numerical evidence,not the missing material measurements or original initial/boundary assumptions. No production capillary-exponent change(0.5),GRU retraining,UI work or main merge. After full completion,evaluate the joint refinement and then coupled thermal-source processing;retain unresolved loam/silt/Pierre and source-convention limitations.


## CR-D020 — Expose thermal source processing;retain historical default pending evidence

348 live numerical/integration tests pass. Thermal source processing is now explicit in the radial/cross-section/coupled solver and assessment service: historical binned_0p005 remains default; raw_unique is a source-point interpolation alternative with median exact duplicates and the existing endpoint conventions. Ground-cell application, support/gap classification, schema validation, API execution and cross-method restart refusal are verified. All74 default arrays/metadata match the frozen implementation bit for bit. Six short material/processing pilots pass. Six full96h+72h electrical controls across sand,silt,loam are ACTIVE,not yet completed results. Original physical settings and conservation guards are fixed; no processing choice is selected from cable error.

The first six full-control launches were refused before model construction because a copied older runner template routed new profile cable-construction keys to make_model rather than build_case. Their sources,requests and refusals are preserved in full_v1;the corrected pilot_v2 and full_v2 use new directories. This does not invalidate older completed table campaigns,whose executed sources/profile definitions remain archived. An initial new test used a nonexistent last_diag attribute;it was corrected to the actual step return contract without changing numerical code or criteria.

The source-isolated fine840h run remains ACTIVE;checkpoint_002 preserves complete96h warm-up and accepted192.25h assessment. Live pointers may be newer. The three coarse840h controls remain complete atdc212ce1. Never compare the fine prefix with complete840h metrics. Follow drying_reference/REFERENCE_RUN_AND_RESUME.md to restore immutable generations and run its frozen worker,not current-tree physics.

Stage2 remains OPEN. Silt/loam source pairing,Pierre incompatibility,conductivity measurement convention,prehistory and rainfall/front limitations remain. No raw-curve default promotion,forecast retraining,UI change,main merge or final research freeze.


## CR-D021 — Preserve the configured measured relation;repair campaign interfaces

The measured thermal-conductivity relation is now evaluated directly at its configured piecewise-linear source knots(PROPERTY_LOOKUP_VERSION=measured_source_relation_exact_v4). This removes the additional uniform-grid interpolation,which changed values at interior source knots. Source endpoints,gap refusals,dry-extension declarations,moisture observations,electrical losses,hydraulic capillary exponent0.5 and conservation guards are unchanged. Auxiliary capacity/Johansen lookup remains separately identifiable.

Verification:368 full-suite tests pass;16 source-knot/midpoint regressions fail before and pass after;all24 material/processing/table-resolution probes now have exactly zero measured-conductivity discrepancy. Eight real short solver runs verify repaired capacity,table-resolution and cable-construction entry points;four interface tests cover their profiles and the integrated reference runner. Native characterization and nonlinear Johansen approximation are not resolved by this correction. All97 frozen numerical inputs remain unchanged.

The earlier six complete96h+72h thermal-processing controls are terminal and preserved in full_v2/comparison_v2. Raw-minus-binned conductor peaks:sand+0.031771C,silt+0.001546C,loam+0.009303C. Every binned recorded column and missing-value position exactly matches its older archived2400-node control. These are hypothetical engineering sensitivities,not Darmstadt material validation. Numerical-correction revalidation is kept separately in full_v3_exact(3/6 complete at capture);never relabel the older results as the new lookup version.

The original source-isolated fine840h run remains active;immutable checkpoint_003 preserves complete96h warm-up and assessment288.25h. Its original numerical version is retained for convergence/control evidence. A separate source-frozen840h replay of the corrected lookup is the next targeted revalidation;no state can migrate between the numerical versions. Live accepted pointers may be newer than this captured time. Stage2 remains OPEN;no incomplete-prefix scoring,GRU retraining,UI work,main merge or validation claim.


## CR-D022 — Retain source-exact lookup and bound its matched engineering effect

All12 matched96h+72h electrical controls are COMPLETE:two thermal source-processing methods across sand,silt,loam under both old and source-exact lookup. The accepted source-exact numerical correction changes a complete72h conductor trajectory by at most0.00289699108C and near-cable moisture by at most2.53780317e-08m3/m3 within these controls. This is a small numerical correction,not an explanation or experimental validation of Darmstadt discrepancies.

368 full-suite tests,24 zero-discrepancy source-relation probes and8 real runner smokes remain verified. The final source-exact raw-minus-binned peak changes are+0.031726C(sand),+0.001679C(silt),+0.008694C(loam). No processing option is selected from these cable outputs;historical0.005 binning remains an exposed assumption. Material-specific hydraulic closures and all acceptance guards are preserved. All97 frozen numerical inputs remain unchanged;GRU weights/scalers/predictions are not retrained or replaced.

Two separately source-frozen840h runs are ACTIVE. Original fine numerical control:complete96h warm-up and accepted assessment336.25h in checkpoint_004. Source-exact fine replay:accepted thermal prehistory t=-71.75h(24.25/96h) in exact_lookup_v2/checkpoint_002. These are captured durable times,not live in-memory times;do not score them as complete840h runs or mix their states. The new replay freezes85 source/input files at1fa8acca;its RUN_AND_RESUME.md gives the exact command. Both preserve accepted24h journal generations automatically;resume only if the corresponding worker has exited. Stage2 remains OPEN;loam/silt material consistency,Pierre,measurement convention,prehistory and rainfall/front discrepancies are unresolved. No main merge or UI changes.


## Source-exact warm-up complete;assessment recovery checkpoint

The source-exact840h replay has completed all96h of thermal-only warm-up and accepted its first.25h electrical-assessment step. Both phases are backed up with source/config/state/row hashes in drying_reference/exact_lookup_v2/checkpoint_003. Original fine control remains active with its latest pushed assessment snapshot336.25h(checkpoint_004). Both live journals may be newer. Resume only the matching frozen worker after verifying that its process has exited;do not recompute accepted warm-up or migrate states between versions. Twelve matched material controls and368 tests remain complete. Stage2 stays OPEN;full840h scoring awaits complete trajectories.


## CR-D023 — Retain wet-end numerical safeguards;expose initialization use

Wet-range exposure is now quantified from204 accepted saved states:96 across six complete source-exact engineering controls and108 across three complete840h coarse sand controls. All saved active-cell heads remain negative;no saved state enters the positive-pressure/compressible-storage branch or touches the20m support cap. Closest saved coarse-sand cap distance is20.526495m. This bounds sampled exposure only,not unsaved transients or all parameter consequences.

Silt engineering warm-up does use the assumed unsampled wet retention continuation:maximum36.3547% of active silt volume at a saved state exceeds the retained-source maximum0.3555m3/m3. Its final negative-head knot is0.3558 at about-0.01m,with bulk porosity0.356. The saved assessment states no longer occupy that continuation. Material sample/porosity consistency and initialization sensitivity therefore remain relevant;no porosity,moisture observation,constitutive law,pressure cap or guard was changed. The pressure-cap/saturated-storage assumptions have no demonstrated sampled activation here;they are retained as numerical safeguards rather than validated material properties.

Both fine840h replays are ACTIVE,with complete96h thermal warm-ups. New immutable backups:original numerical control432.25h(checkpoint_005),source-exact replay72.25h(exact_lookup_v2/checkpoint_004). These are durable captured assessment times,not complete-run scores.368-test solver verification and12 complete material controls remain unchanged. All97 frozen numerical inputs match. Stage2 remains OPEN;physical source convention,site characterization,dry-range laws,material transfer and full-period numerical evaluation remain limited or pending.
