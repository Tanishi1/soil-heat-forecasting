## Latest terminal-control checkpoint

All12 material controls are now complete;read COMPLETE_THERMAL_CONTROLS.md. Both840h replays remain active with separate numerical-version provenance. The records below describe their earlier capture times.

# Source-exact measured conductivity and material-transfer controls

The conductivity acceleration table introduced a second interpolation of the already configured source curve. At1500 nodes,the maximum sand discrepancy was0.186% for the historical binned relation and1.068% for raw unique theta;silt raw reached1.097%,FBF raw1.211%. Raw sand's3000-node maximum was larger than at1500 because irregular source-knot alignment need not give monotone error reduction. Direct vectorized interpolation of the measured relation removes this avoidable approximation without estimating a physical parameter or selecting a cable score.

The measured thermal-conductivity relation is now evaluated directly at its configured piecewise-linear source knots(PROPERTY_LOOKUP_VERSION=measured_source_relation_exact_v4). This removes the additional uniform-grid interpolation,which changed values at interior source knots. Source endpoints,gap refusals,dry-extension declarations,moisture observations,electrical losses,hydraulic capillary exponent0.5 and conservation guards are unchanged. Auxiliary capacity/Johansen lookup remains separately identifiable.

Verification:368 full-suite tests pass;16 source-knot/midpoint regressions fail before and pass after;all24 material/processing/table-resolution probes now have exactly zero measured-conductivity discrepancy. Eight real short solver runs verify repaired capacity,table-resolution and cable-construction entry points;four interface tests cover their profiles and the integrated reference runner. Native characterization and nonlinear Johansen approximation are not resolved by this correction. All97 frozen numerical inputs remain unchanged.

The earlier six complete96h+72h thermal-processing controls are terminal and preserved in full_v2/comparison_v2. Raw-minus-binned conductor peaks:sand+0.031771C,silt+0.001546C,loam+0.009303C. Every binned recorded column and missing-value position exactly matches its older archived2400-node control. These are hypothetical engineering sensitivities,not Darmstadt material validation. Numerical-correction revalidation is kept separately in full_v3_exact(3/6 complete at capture);never relabel the older results as the new lookup version.

The original source-isolated fine840h run remains active;immutable checkpoint_003 preserves complete96h warm-up and assessment288.25h. Its original numerical version is retained for convergence/control evidence. A separate source-frozen840h replay of the corrected lookup is the next targeted revalidation;no state can migrate between the numerical versions. Live accepted pointers may be newer than this captured time. Stage2 remains OPEN;no incomplete-prefix scoring,GRU retraining,UI work,main merge or validation claim.

## Evidence and scope

`comparison_v2/MATCHED_PROCESSING_DIFFERENCES.csv` and its PNG/SVG figures contain all three complete pre-correction pairs. `lookup_probe_v1` and `lookup_probe_v2` bind the before/after numerical proofs. The source-curve domain is restricted to measured support within published bulk porosity;it is a constitutive-relation discrepancy,not a volume/time-weighted prediction error. Existing strict endpoint/gap/nonfinite guards and same-method restart tests pass. The fullsuite log and deliberately failing pre-correction tests are in verification_v1.

Four old research runners had stale case-key partitions. Cable capacity/layer/source-processing options and optional surface vertical caps now go to build_case;hydraulic/transport options go to make_model. The available-profile interface tests exposed both the original errors and the optional-cap routing error,all preserved. Eight short numerical executions are execution verification only. They do not replace full-duration engineering or rating comparisons.

The full_v2 consolidated verifier initially needed absolute-path normalization and an exact pandas column comparator for object columns containing matching NaNs. Neither correction adds a numerical tolerance;the simulation data and observation masks were not altered. An overbroad input check also included intentionally corrected Stage1 registry epoch metadata;the established97-input numerical baseline remains unchanged. Original wall-time logs have large gaps relative to CPU time and must not be interpreted as solver runtime benchmarks.

## Reproduce

From a matching source checkout with Python3.12 and one OpenMP/OpenBLAS/MKL thread:

```powershell
python -X utf8 -B -m pytest soilsens/tests proposal/code/07_local_ground_model -q
python -X utf8 -B soilsens/scripts/thermal_property_lookup_probe.py --out NEW_OUTPUT
python -X utf8 -B soilsens/scripts/thermal_processing_campaign.py --out soilsens/results/corrective_research/stage2/thermal_curve_processing/full_v3_exact
```

Check active workers before resuming;OS locks refuse duplicates. Sources/input identities must match;completed runs skip and accepted journals resume. Earlier full_v2 requires its recorded26496409 source checkout or its exact archived sources,not migration into current physics. After all six corrected controls complete:

```powershell
python -X utf8 -B soilsens/scripts/consolidate_thermal_processing.py --campaign soilsens/results/corrective_research/stage2/thermal_curve_processing/full_v3_exact --out NEW_COMPARISON --numerical-correction
```

That explicit mode keeps identical configurations/timestamps and reports changes against the older numerical version rather than falsely demanding old-value identity. It cannot admit a changed physical configuration. Historical forecasts and physical results retain their original provenance;new-version engineering evidence requires targeted reruns. The three earlier coarse840h results and the original fine reference remain numerical controls,not final new-version evidence. Broad material/boundary/initialization/field-validation limitations persist.
