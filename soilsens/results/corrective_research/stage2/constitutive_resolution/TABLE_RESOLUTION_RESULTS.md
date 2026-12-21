# C014: complete hydraulic table-resolution comparisons

All nine96h-prehistory+72h runs succeeded at600/1200/2400 nodes for sand, silt and loam bedding. Electrical load is250A in prehistory and750A afterward; nominal timestep0.25h, spatial mesh4mm and eight cable sectors. Environment arrays and physical options stay fixed within each material. All cases use integrated capacity and the same generic native-sand proxy. Sand retains its declared Cass descriptor; silt/loam use the constant-enhancement baseline, with no transferred sand-specific clay/gain assignment.

These are numerical controls for hypothetical installations under observed environmental boundary profiles. No new experimental cable error or expanded matched forecast-rating population is inferred. Different physical closures across material rows preclude treating the rows as a calibrated material ranking.

|Bedding|Peak600 C|Peak1200 C|Peak2400 C|Largest trajectory difference600→2400 C|
|---|---:|---:|---:|---:|
|Sand|89.033957|89.031847|89.030890|0.003067|
|Silt|73.926548|73.926489|73.926488|0.000065|
|Loam|79.273707|79.273512|79.273453|0.000281|

Largest600→2400 near-cable moisture difference is1.630e-5m3/m3, in loam. Initial equilibrium water states also depend slightly on the interpolated hydraulic relations; their differences are tabulated, not hidden. Sand's full600-node replay exactly matches the prior C029 control for temperature and all recorded moisture aggregates. Across all nine runs, maximum relative water defect is7.061e-11, relative energy defect5.776e-15 and local energy defect1.622e-7J/m; unchanged numerical guards pass.

The earlier four-material pointwise probes show materially larger conductivity/flux differences at some states, particularly sand. Small complete-run effects therefore support adequacy only for these tested trajectories and observables. They do not prove uniform constitutive convergence, asymptotic order, the full840h severe-drying reconstruction, rainfall wet fronts, or independent spatial/timestep convergence. The latter remain open.

`hydraulic_table_nodes` is propagated through the assessment service, checked before material-cache construction, reported with effective table sizes and bound through actual checkpoint table arrays. The legacy600-node default is retained with this scoped evidence; explicit refinement is available. No material parameter or physical guard was selected from experimental error. A separate combined2mm/32sector/2400-node/integrated-capacity replay tests compatibility of the numerical choices; its results are reported with the continuation checkpoint.

300 tests passed after table-control implementation; the subsequent additive source-accounting correction passes306 tests and preserves80 arrays. The table-refinement API control verifies actual2400-node materials. Six short pilots completed but initially received failed summary labels because a counter column was unavailable; checksummed complete journals and matching raw trajectories allowed recovery without rerunning. Original labels, sources and the recovery record remain.

Exact executed sources and12h atomic journals are in `full_v1`; all requests are terminal. `comparison_v1` contains matched tables and visually inspected PNG/PDF figures. Numerical differences are not labelled observational MAE/RMSE. To reproduce, use the archived source/`aa089fa2` checkpoint in an isolated checkout and a **new** output directory; current source adds reporting fields, and old source-bound journals must not migrate silently.

```
python -X utf8 -B soilsens/scripts/table_resolution_campaign.py --out NEW_DIRECTORY
python -X utf8 -B soilsens/scripts/consolidate_table_resolution.py --campaign NEW_DIRECTORY --out NEW_COMPARISON_DIRECTORY
```
