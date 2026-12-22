# Corrective research progress

## Wet-range exposure and advancing840h recovery

Wet-range exposure is now quantified from204 accepted saved states:96 across six complete source-exact engineering controls and108 across three complete840h coarse sand controls. All saved active-cell heads remain negative;no saved state enters the positive-pressure/compressible-storage branch or touches the20m support cap. Closest saved coarse-sand cap distance is20.526495m. This bounds sampled exposure only,not unsaved transients or all parameter consequences.

Silt engineering warm-up does use the assumed unsampled wet retention continuation:maximum36.3547% of active silt volume at a saved state exceeds the retained-source maximum0.3555m3/m3. Its final negative-head knot is0.3558 at about-0.01m,with bulk porosity0.356. The saved assessment states no longer occupy that continuation. Material sample/porosity consistency and initialization sensitivity therefore remain relevant;no porosity,moisture observation,constitutive law,pressure cap or guard was changed. The pressure-cap/saturated-storage assumptions have no demonstrated sampled activation here;they are retained as numerical safeguards rather than validated material properties.

Both fine840h replays are ACTIVE,with complete96h thermal warm-ups. New immutable backups:original numerical control432.25h(checkpoint_005),source-exact replay72.25h(exact_lookup_v2/checkpoint_004). These are durable captured assessment times,not complete-run scores.368-test solver verification and12 complete material controls remain unchanged. All97 frozen numerical inputs match. Stage2 remains OPEN;physical source convention,site characterization,dry-range laws,material transfer and full-period numerical evaluation remain limited or pending.

## Both phases recoverable for corrected840h replay

The source-exact840h replay has completed all96h of thermal-only warm-up and accepted its first.25h electrical-assessment step. Both phases are backed up with source/config/state/row hashes in drying_reference/exact_lookup_v2/checkpoint_003. Original fine control remains active with its latest pushed assessment snapshot336.25h(checkpoint_004). Both live journals may be newer. Resume only the matching frozen worker after verifying that its process has exited;do not recompute accepted warm-up or migrate states between versions. Twelve matched material controls and368 tests remain complete. Stage2 stays OPEN;full840h scoring awaits complete trajectories.

## Complete source-exact controls;two active840h revalidations

All12 matched96h+72h electrical controls are COMPLETE:two thermal source-processing methods across sand,silt,loam under both old and source-exact lookup. The accepted source-exact numerical correction changes a complete72h conductor trajectory by at most0.00289699108C and near-cable moisture by at most2.53780317e-08m3/m3 within these controls. This is a small numerical correction,not an explanation or experimental validation of Darmstadt discrepancies.

368 full-suite tests,24 zero-discrepancy source-relation probes and8 real runner smokes remain verified. The final source-exact raw-minus-binned peak changes are+0.031726C(sand),+0.001679C(silt),+0.008694C(loam). No processing option is selected from these cable outputs;historical0.005 binning remains an exposed assumption. Material-specific hydraulic closures and all acceptance guards are preserved. All97 frozen numerical inputs remain unchanged;GRU weights/scalers/predictions are not retrained or replaced.

Two separately source-frozen840h runs are ACTIVE. Original fine numerical control:complete96h warm-up and accepted assessment336.25h in checkpoint_004. Source-exact fine replay:accepted thermal prehistory t=-71.75h(24.25/96h) in exact_lookup_v2/checkpoint_002. These are captured durable times,not live in-memory times;do not score them as complete840h runs or mix their states. The new replay freezes85 source/input files at1fa8acca;its RUN_AND_RESUME.md gives the exact command. Both preserve accepted24h journal generations automatically;resume only if the corresponding worker has exited. Stage2 remains OPEN;loam/silt material consistency,Pierre,measurement convention,prehistory and rainfall/front discrepancies are unresolved. No main merge or UI changes.

## Source-exact lookup;368-test checkpoint

The measured thermal-conductivity relation is now evaluated directly at its configured piecewise-linear source knots(PROPERTY_LOOKUP_VERSION=measured_source_relation_exact_v4). This removes the additional uniform-grid interpolation,which changed values at interior source knots. Source endpoints,gap refusals,dry-extension declarations,moisture observations,electrical losses,hydraulic capillary exponent0.5 and conservation guards are unchanged. Auxiliary capacity/Johansen lookup remains separately identifiable.

Verification:368 full-suite tests pass;16 source-knot/midpoint regressions fail before and pass after;all24 material/processing/table-resolution probes now have exactly zero measured-conductivity discrepancy. Eight real short solver runs verify repaired capacity,table-resolution and cable-construction entry points;four interface tests cover their profiles and the integrated reference runner. Native characterization and nonlinear Johansen approximation are not resolved by this correction. All97 frozen numerical inputs remain unchanged.

The earlier six complete96h+72h thermal-processing controls are terminal and preserved in full_v2/comparison_v2. Raw-minus-binned conductor peaks:sand+0.031771C,silt+0.001546C,loam+0.009303C. Every binned recorded column and missing-value position exactly matches its older archived2400-node control. These are hypothetical engineering sensitivities,not Darmstadt material validation. Numerical-correction revalidation is kept separately in full_v3_exact(3/6 complete at capture);never relabel the older results as the new lookup version.

The original source-isolated fine840h run remains active;immutable checkpoint_003 preserves complete96h warm-up and assessment288.25h. Its original numerical version is retained for convergence/control evidence. A separate source-frozen840h replay of the corrected lookup is the next targeted revalidation;no state can migrate between the numerical versions. Live accepted pointers may be newer than this captured time. Stage2 remains OPEN;no incomplete-prefix scoring,GRU retraining,UI work,main merge or validation claim.

## Explicit thermal processing;348-test checkpoint

348 live numerical/integration tests pass. Thermal source processing is now explicit in the radial/cross-section/coupled solver and assessment service: historical binned_0p005 remains default; raw_unique is a source-point interpolation alternative with median exact duplicates and the existing endpoint conventions. Ground-cell application, support/gap classification, schema validation, API execution and cross-method restart refusal are verified. All74 default arrays/metadata match the frozen implementation bit for bit. Six short material/processing pilots pass. Six full96h+72h electrical controls across sand,silt,loam are ACTIVE,not yet completed results. Original physical settings and conservation guards are fixed; no processing choice is selected from cable error.

The first six full-control launches were refused before model construction because a copied older runner template routed new profile cable-construction keys to make_model rather than build_case. Their sources,requests and refusals are preserved in full_v1;the corrected pilot_v2 and full_v2 use new directories. This does not invalidate older completed table campaigns,whose executed sources/profile definitions remain archived. An initial new test used a nonexistent last_diag attribute;it was corrected to the actual step return contract without changing numerical code or criteria.

The source-isolated fine840h run remains ACTIVE;checkpoint_002 preserves complete96h warm-up and accepted192.25h assessment. Live pointers may be newer. The three coarse840h controls remain complete atdc212ce1. Never compare the fine prefix with complete840h metrics. Follow drying_reference/REFERENCE_RUN_AND_RESUME.md to restore immutable generations and run its frozen worker,not current-tree physics.

Stage2 remains OPEN. Silt/loam source pairing,Pierre incompatibility,conductivity measurement convention,prehistory and rainfall/front limitations remain. No raw-curve default promotion,forecast retraining,UI change,main merge or final research freeze.

## Active source-isolated fine reference;340-test checkpoint

340 live tests pass. All three coarse840h controls remain complete atdc212ce1. A source-isolated fine reference is ACTIVE:2mm cable/10mm maximum vertical spacing/32sectors,integrated sensible enthalpy,2400 hydraulic nodes,96h thermal-only warm-up plus840h electrical reconstruction. Its pilot and real partial-warm/partial-future restarts reproduce the final physical state exactly. Copied source/data and immutable recovery generations are in stage2/drying_reference;read REFERENCE_RUN_AND_RESUME.md. Estimated2–6CPUh;one numerical worker. Do not restart it or use an incomplete prefix for full-window metrics.

Stage2 remains OPEN. This refines numerical evidence,not the missing material measurements or original initial/boundary assumptions. No production capillary-exponent change(0.5),GRU retraining,UI work or main merge. After full completion,evaluate the joint refinement and then coupled thermal-source processing;retain unresolved loam/silt/Pierre and source-convention limitations.

## Complete840h controls and material exposure

All three840h C029/C014 controls are COMPLETE and source-verified. Sheath MAE:fixed6007.387920C,integrated6007.294076C,integrated24007.297570C;drying recovery77.9419→78.2498%. Maximum table-refinement trajectory effect0.010289C;integrated-storage effect0.175502C. Remaining systematic bias and rewetting error are not resolved. Read stage2/drying_exposure/DRYING_EXPOSURE_RESULTS.md;do not restart completed runs.337 live tests remain verified and97 frozen inputs unchanged.

Constitutive exposure is now quantified from36 accepted states per control:at648h the full modeled probe volume is below measuredK support. ProductionVG bounds/start effects are tiny in the tested boxes;thermal-source binning changes the direct sand relation by up to2.318%on accepted states. These are separately scoped diagnostics,not independent validation or uncertainty intervals. Next:source-isolated fine reference with warm-up recovery and coupled material-processing controls. Stage2 remains OPEN;no final freeze or main/UI changes.

## Verified0.5 diagnostics;active full-exposure controls

337 live tests pass. The exploratory laboratory pipeline now uses capillary connectivity0.5 throughout every current fit,K prediction,score,figure and bound calculation;the downstream consolidator rejects any other value. Earlier0.66 comparisons are preserved and superseded. Production always used0.5;its temperature/ampacity results and the running840h cases were unaffected. Read stage2/pdi_laboratory/LABORATORY_RESULTS.md and corrected_results/DOWNSTREAM_VERIFIED.json.

PDI remains a diagnostic,not an adopted production correction. SandK representation improves in the conditional laboratory comparison;loam/siltK does not. Loam's extrapolated capillary scale varies by about1e8 under numerical-bound changes while measured-range predictions barely change. Do not insert that unidentifiable scale into the solver. The separate productionVG loam fit is not at the exploratory bound.

Three840h C029/C014 runs remain ACTIVE with source-bound24h journals and immutable checkpoint_002 backups. Read their actual latest pointers before resuming;do not restart accepted computation or compare prefixes against complete history. All97 frozen inputs remain unchanged. Stage2 is OPEN;no UI work,GRU retraining,main merge or final freeze.

## Active Stage2 drying exposure and verified material scope

330 live backend/original-solver tests pass. C002/C004 API scope is explicit:hypothetical library-material installations,not station-characterized soils;the metadata-only change preserves AST/numerical controls and97 frozen inputs. C029/C014 are exposed in the Darmstadt runner,whose default24h replay is exact. Three full840h controls are ACTIVE with immutable24h recovery receipts;checkpoint_001 preserves accepted prefixes and source identities. Read stage2/drying_exposure/PROTOCOL_AND_RESUME.md. Interruption recovery reused120h(fixed600) and72h(both integrated) prefixes. No full-horizon result or convergence claim yet;Stage2 stays OPEN.

## Latest verified cable-construction continuation

325 repository-wide tests pass. C033/C034 alternatives and API propagation are verified;11 complete96h+72h controls and12 complete short controls are terminal with all journals preserved. Read `soilsens/results/corrective_research/stage2/cable_inventory/CABLE_INVENTORY_RESULTS.md` for exact matched results and configuration. No active numerical worker remains in this substage. Stage2 is OPEN.

Combined construction lowers the constant-load peak by0.915502C at2mm/32sectors and0.911643C at1mm/64sectors. Fine refinement changes trajectories by at most0.124928C;the construction-effect change is0.053815C. Nominal-only capacity affects fast transients by up to0.493682C,but full-window peaks by only0.009-0.015C. This does not explain systematic underprediction. These are model controls,not additional independent validation or matched forecast-rating cases.

Default full traces and final-state arrays reproduce the earlier control exactly.97 frozen inputs remain unchanged. Historical profiles retain envelope/polymer defaults;the source-supported nominal/tape approximations are explicit,not silently promoted. Material characterization,dry-range/rainfall convergence,loam/silt and later integrated rating work remain open. No GRU retraining,UI change,main merge or research freeze. The active sections below describe historical checkpoints superseded by this terminal summary.

## Active continuation: cable inventory and construction

324 full-suite tests pass. C033/C034 configuration alternatives, analytical checks, four short pilots, four complete one-minute transients and the API replay are verified. Nine full constant/cyclic/reference controls are terminal. An additional1mm/64sector baseline/combined pair is ACTIVE with source-bound12h journals. Read `soilsens/results/corrective_research/stage2/cable_inventory/IMPLEMENTATION_CHECKPOINT.md` and `full_screening_v1/LIVE_STATUS.json`; resume accepted journals and skip completed cases. Historical defaults remain unchanged. Stage2 is OPEN.

## Prior verified continuation checkpoint (7ecb6837)

Stage2 is OPEN; this continuation is terminal with no active workers.306 final tests pass. C029 integrated enthalpy,C016 missing-K refusal,C014 explicit table refinement and raw material-source accounting are implemented.16 full controls completed,with exact source/journal preservation; these are not16 independent validation cases or an expanded rating sample. Read `soilsens/results/corrective_research/stage2/continuation_checkpoint/README.md` and its exact reference-study configuration first.

The largest tested capacity effect is0.079933C;600→2400 table effects are0.003067C sand,0.000065C silt and0.000281C loam. Joint2mm/32sector/2400-node/integrated storage gives89.090166C at the declared750A control. No major Darmstadt discrepancy is resolved by these small changes. Silt/loam raw retention exceeds separately tabulated porosity(94/205 and44/204 points);filtering/provenance is now exposed without changing data or phi.97 frozen inputs remain unchanged. No GRU retraining,UI changes,main merge or final research freeze.

Next: reconcile lab/field/native characterization and measurement conventions,complete source-supported dry/wet constitutive work,and cable-layer/nominal-metal heat inventory(C033-C034). Severe840h drying,rainfall and later integrated rating validation remain. Preserve completed runs;do not rerun them merely because code gained additive reporting fields.

## Verified checkpoint

- Branch: `codex/corrective-research`. Original `main`, `codex/physics-audit-corrections` and `UI` preserved.
- Stage0 complete: `64884e0e`, tag `corrective-research-pre-correction`; baseline233 tests, exact original tree/model/data reference, all86 findings.
- Stage1 complete: `1bed54a7`, tag `corrective-stage1-verified`. C030/C057/C067 and historical ensemble attribution corrected.259 tests. Full96h+72h matched copper750A peak89.472019→89.007601C; guarded permissible current751.462698→752.850652A. Actual selected V4 seed3 weights remain epoch28; no research-model retraining.
- Adopted C055 source-endpoint correction: `fef069f7`;264 tests,11 additional existing backend/integration checks; full matched endpoint replay unchanged. Raw sand support ends .3525, not rounded .35. True wet failures .3680/.3832 remain outside support. Small lookup-stencil effects are quantified and old evidence retained.
- C005 campaign complete: `stage2/C005_v3`, nine full-duration successes, six screening and three reference-grid controls. Fine-grid Fairhope10/20/30C peaks87.308391/89.069017/92.019260C. Maximum tested two-level temperature-trajectory difference .167956C. No reference temperature chosen from outcomes.
- Population accounting: original20 intended cases→14 preserved common-environment cases→12 current conservative preflight-admissible→two selected sensitivity examples. This does not increase the prior n=4 matched forecast-rating population.
- C020/C021 diagnostic: authoritative saturation-property comparisons, a few-ppm derivative-step difference and quantified high-temperature correlation/fluid approximations. No production thermodynamics change.
- Pierre reproduced377/845 above assigned sand phi and387 historical altered readings. Raw observations untouched; site-specific coupled assessment remains unsupported.
- Every C001–C086 now has specific acceptance criteria, original provenance, status and remaining uncertainty. No unresolved item is hidden or marked scientifically established because a test passes.

## Exact continuation point

There are no active research numerical workers after this checkpoint. C005's transient GitHub500 error and successful push retry are retained; completed simulations were skipped on resume. All current numerical requests are terminal. Partial journals and original sources remain available; do not rerun completed campaigns without a changed scientific reason.

Read these files before continuing:

1. `soilsens/results/corrective_research/stage2/ENDPOINT_CORRECTION_RESULTS.md`
2. `soilsens/results/corrective_research/stage2/conductivity_results/CONDUCTIVITY_REFERENCE_RESULTS.md`
3. `soilsens/results/corrective_research/stage2/vapour_reference/REFERENCE_PROPERTY_RESULTS.md`
4. `soilsens/results/corrective_research/stage2/CURRENT_IMPLEMENTED_CONFIGURATION.json`
5. `CONSTANTS_RESOLUTION_REGISTER.csv` and `SCIENTIFIC_DECISIONS.md`

Continue Stage2: independent native/backfill characterization and consistent thermal/hydraulic properties (C001-C004), conductivity measurement convention (C005), material-specific dry-range transport/constitutive applicability (C006-C022), and temperature-dependent enthalpy/capacity (C029/C033-C034). Original field method full text and dry-range measurements remain evidence gaps; do not fit parameters solely to Darmstadt error. C005 scenarios bound a sensitivity, not the true measurement protocol. Loam/silt, prehistory, rainfall and wet-front limitations remain open.

Then proceed sequentially through Stages3-9, reusing unaffected verified evidence. Main's environmental716-event evidence and frozen GRUr predictions remain valid; historical copper/current outputs retain old-version provenance and cannot be relabelled as the final upgraded model. No UI changes, main merge, certification or journal-readiness claim.

## Reproduction and journal rules

Use Python3.12 with `-X utf8 -B` and one BLAS/OpenMP thread. New source/parameters require new output directories. Old source-bound journals must not migrate silently. Stage1 exact source archive and Stage2 source bindings remain separate. To regenerate current C005 tables without rerunning simulations:

```powershell
python -X utf8 -B soilsens/scripts/consolidate_conductivity_campaign.py --campaign soilsens/results/corrective_research/stage2/C005_v3 --out soilsens/results/corrective_research/stage2/conductivity_results
```

The original source reconciliation is pre-correction evidence; do not overwrite it with a post-correction rerun. `CURRENT_IMPLEMENTED_CONFIGURATION.json` describes implemented source corrections and retained assumptions, not completion of all material validation or of the research release.


## C029 continuation checkpoint

Temperature-dependent porous enthalpy is explicitly available through the coupled solver and assessment service. Historical v2 profiles/defaults remain fixed-reference.276 full-suite tests and14 final targeted checks pass. Six complete96h+72h matched runs and an API control completed. Fine-grid Fairhope peak89.069017→89.093259C; largest tested trajectory effect0.079933C. Three fixed-reference controls exactly reproduce archived C005T20 traces. Conservation guards are unchanged. See `stage2/enthalpy_capacity/CAPACITY_RESULTS.md` for tables, figures, sources and commands.

This supersedes the earlier unimplemented-storage status. Stage2 remains open: native characterization, dry-range constitutive properties and cable properties are not resolved here. The next bounded task is C016 missing-K fallback refusal. The capacity campaign is terminal, with all journals preserved. No model weights, main or UI changed.


## C016 verified continuation checkpoint

Missing measured K now requires explicit finite positive K_s and provenance or refusal.13 targeted tests,291 full-suite tests and40 exact table identities pass. No existing four-material prediction changes. See `stage2/hydraulic_characterization/CHARACTERIZATION_RESULTS.md`. The new four-material C014 constitutive probe finds non-negligible pointwise table-resolution effects; complete trajectory refinements are next. All computational workers are terminal at this checkpoint. Stage2 remains open.


## C014 active continuation checkpoint

Numerical table resolution is explicit through the assessment service;300 tests pass and default identity is verified. Nine full material/resolution comparisons are running with12h journals. See stage2/constitutive_resolution/TABLE_CONTROL_CHECKPOINT.md and full_v1/LIVE_STATUS.json. Preserve all completed cases and resume identical-source partial journals; do not restart the campaign. C029 and C016 are pushed; Stage2 remains open.


## Active C033/C034 continuation

323 tests pass. Explicit nominal-metal storage and catalogue-tape alternatives are implemented and API-verified;defaults remain unchanged. Four pilots and four one-minute transients are terminal. Full constant/cyclic comparisons are active;read stage2/cable_inventory/IMPLEMENTATION_CHECKPOINT.md and full_screening_v1/LIVE_STATUS.json. Preserve accepted12h journals and completed cases. No physical fitting or broader validation claim.
