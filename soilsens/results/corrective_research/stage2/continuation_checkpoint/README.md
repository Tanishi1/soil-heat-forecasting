# Stage2 continuation: verified implementation and controlled results

Stage2 remains OPEN. All workers and requests from this continuation are terminal; no partial run needs restarting. Branch: codex/corrective-research only. Main/UI and historical outputs/models are preserved.

Implemented: explicit integrated porous enthalpy(C029), explicit source/provenance or refusal for missing hydraulic K(C016), end-to-end hydraulic table resolution(C014), and machine-readable raw-curve/assigned-porosity accounting. The final full suite passes306 tests.40 earlier and80 subsequent array identities confirm inactive/additive corrections preserve measured-material numerics.97 frozen material/model/scaler inputs remain byte-identical.

Six full C029 controls, nine full material/table controls and one combined reference replay completed:16 runs, NOT16 independent experimental cases or a larger forecast-rating sample. Integrated capacity changes tested temperature trajectories by at most0.079933C; table600→2400 effects are at most0.003067C(sand),0.000065C(silt),0.000281C(loam). This does not resolve the major Darmstadt discrepancies.

The combined2mm/32sector/2400-node/integrated-capacity reference gives peak89.090166047C after96h at250A and72h at750A. Its local energy defect is1.858e-07J/m and relative water defect7.1e-11. `COMBINED_REFERENCE_COMPARISONS.csv` separates capacity, table and joint spatial/angular controls. These are hypothetical sand installations driven by observed environments, not measured ampacity or prospective forecasts.

`REFERENCE_STUDY_CONFIGURATION.json` gives exact usable explicit options. Historical v2 profiles retain their defaults and result provenance; no final research-release promotion is asserted. API checks demonstrate that both controls and source-accounting fields propagate. No forecasting weights, targets or features changed, so no retraining was indicated.

Material reconciliation finds94/205 silt and44/204 loam retention points above separately tabulated porosity; the unchanged constructor filter omits95/205 and45/204 respectively. Backend output now exposes this. No porosity inflation, data clipping or curve rescaling was introduced. Lab packing/volume/calibration provenance must be reconciled before changing that pairing.

## Evidence and preservation

- `../enthalpy_capacity/CAPACITY_RESULTS.md`: enthalpy derivation,6 full comparisons, tests and plots.
- `../hydraulic_characterization/CHARACTERIZATION_RESULTS.md`: inactive missing-K fallback correction and40-array identity.
- `../constitutive_resolution/TABLE_RESOLUTION_RESULTS.md`:9 full numerical comparisons, probes, failures/recovery and plots.
- `../material_support_consistency/MATERIAL_SUPPORT_RESULTS.md`: original-workbook reconciliation, API accounting,80-array identity and306 tests.
- `../integrated_reference_v1`: full joint replay with atomic12h journals and exact executed sources.
- `CONTINUATION_PROVENANCE.json`: unchanged97-input verification, dependency versions and source archive. This transparently supplements the original requests' incomplete material-input hash inventory; it does not rewrite those requests.

No previous default result is numerically invalidated by opt-in/inactive/additive changes demonstrated here. Alternatives remain separately versioned; do not relabel old curves. Pointwise constitutive differences remain larger at unvisited states. Full840h severe drying, rainfall wet fronts and independent spatial/timestep interactions are not established by these controls.

## Next Stage2 work

1. Reconcile material-specific bulk density/porosity versus laboratory curves, original method/sample conventions and native/backfill assignments(C001-C005/C011).
2. Complete source-supported dry-range/transport applicability and controlled severe-drying/rainfall exposure work(C006-C022); retain unsupported/negative findings.
3. Reconcile cable-layer properties and nominal metal heat inventory(C033-C034). C029 does not correct these.
4. Promote a new research reference only with applicable material and integrated revalidation. Then proceed through the governing later stages; no universal soil or journal-readiness claim.

Completed numerical campaigns do not need rerunning. Original source-bound journals cannot be silently restored against later changed sources. The table campaign's executed source is archived and available at checkpoint aa089fa2; the capacity implementation checkpoint is26f84b0a. New experiments require new output directories and explicit options. The combined replay supports idempotent SKIP_COMPLETED on its matching source.
