## Latest terminal-control checkpoint

All12 material controls are now complete;read COMPLETE_THERMAL_CONTROLS.md. Both840h replays remain active with separate numerical-version provenance. The records below describe their earlier capture times.

# Current continuation status

The six controls described below are now complete at full_v2/comparison_v2. Their numerical lookup is historical;read EXACT_LOOKUP_RESULTS.md for the adopted source-exact correction and separate targeted revalidation.

## Historical implementation checkpoint26496409

# Thermal source-processing implementation and controlled evaluation

The historical0.005m3/m3 median bins are a processing assumption;their width has not been established from laboratory measurement uncertainty. Removing them is therefore an explicit sensitivity alternative,not an automatically accepted physical correction. The prior pointwise probe remains in probe_v1. Both methods preserve the actual source range and the original first-dry/median-wet endpoint policy. Raw unique theta takes median exact duplicates,without imposing monotonicity or fitting cable observations. Strict unsupported-range and configured gap refusals remain;changing knot spacing also changes which intervals satisfy the declared0.02 gap rule,which is tested and reported through the actual configured relation.

348 live numerical/integration tests pass. Thermal source processing is now explicit in the radial/cross-section/coupled solver and assessment service: historical binned_0p005 remains default; raw_unique is a source-point interpolation alternative with median exact duplicates and the existing endpoint conventions. Ground-cell application, support/gap classification, schema validation, API execution and cross-method restart refusal are verified. All74 default arrays/metadata match the frozen implementation bit for bit. Six short material/processing pilots pass. Six full96h+72h electrical controls across sand,silt,loam are ACTIVE,not yet completed results. Original physical settings and conservation guards are fixed; no processing choice is selected from cable error.

The first six full-control launches were refused before model construction because a copied older runner template routed new profile cable-construction keys to make_model rather than build_case. Their sources,requests and refusals are preserved in full_v1;the corrected pilot_v2 and full_v2 use new directories. This does not invalidate older completed table campaigns,whose executed sources/profile definitions remain archived. An initial new test used a nonexistent last_diag attribute;it was corrected to the actual step return contract without changing numerical code or criteria.

The source-isolated fine840h run remains ACTIVE;checkpoint_002 preserves complete96h warm-up and accepted192.25h assessment. Live pointers may be newer. The three coarse840h controls remain complete atdc212ce1. Never compare the fine prefix with complete840h metrics. Follow drying_reference/REFERENCE_RUN_AND_RESUME.md to restore immutable generations and run its frozen worker,not current-tree physics.

Stage2 remains OPEN. Silt/loam source pairing,Pierre incompatibility,conductivity measurement convention,prehistory and rainfall/front limitations remain. No raw-curve default promotion,forecast retraining,UI change,main merge or final research freeze.

## Reproduce

From the repository root with Python3.12 and one OpenMP/OpenBLAS/MKL thread:

```powershell
python -X utf8 -B -m pytest soilsens/tests proposal/code/07_local_ground_model -q
python -X utf8 -B soilsens/scripts/thermal_processing_campaign.py --out soilsens/results/corrective_research/stage2/thermal_curve_processing/full_v2
```

The second command resumes identical-source accepted journals and skips completed jobs. Check whether its worker is active first;an OS lock refuses duplicate workers. Its manifest binds source,input hashes,96h initialization,72h horizon,250A prior,750A future,.25h steps,2400 hydraulic nodes,4mm/8sector screening geometry and material-specific constitutive options. Environment is the same predeclared Fairhope observed-future case used by earlier numerical controls. Native thermal/hydraulic materials remain the declared generic library/proxy assumptions. No forecast or measured cable target is supplied. These are conditional engineering sensitivities,not Darmstadt material validation or added matched-rating samples. Full-window differences must wait for all relevant runs to finish.

Historical/default results retain their original provenance;the new optional source-processing path does not relabel them. The fine840h reference uses a frozen source tree and is unaffected. Rerun only experiments for an option actually adopted after evidence review.
