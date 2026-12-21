# Bulk characterization versus raw laboratory-curve support

The configured Darmstadt porosities reproduce Table2 of the [primary field paper](https://doi.org/10.3390/en14217189) and `Basic Bedding Properties` row15 in the original workbook. They agree with `1-rho_bulk/rho_grain` to rounding. These numbers are measured material descriptors, not universal station-soil bounds. The paper describes the modified-evaporation characterization and supplementary dry-range measurements in section2.1.1.

Independent workbook inspection confirms that the curve x-axis is **volumetric** water content in percent. The inconsistency below is therefore not resolved by relabelling the values as gravimetric moisture.

|Material|Assigned bulk porosity|Maximum raw retention theta|Retention points above porosity|Points omitted by existing filter|Maximum thermal-curve theta|
|---|---:|---:|---:|---:|---:|
|Sand|0.391|0.3546|0/206|0/206|0.3525|
|Silt|0.356|0.3837|94/205|95/205|0.3834|
|Loam|0.364|0.3687|44/204|45/204|0.3698|
|FBF|0.404|0.4007|0/204|0/204|0.4058|

The existing constructor selects negative-head retention points with `theta < phi-1e-4` before duplicate merging, monotone-envelope and smoothing operations. For silt/loam, one additional point beyond the strictly-above-porosity count is excluded by that existing margin. Eight silt hydraulic-conductivity points also exceed the assigned porosity. Raw source points remain unchanged on disk.

This is a concrete cross-source consistency problem for the material characterization. It does not establish whether sample packing, volume/calibration, sample differences or another cause explains the disagreement. A measured moisture maximum alone does not identify porosity or justify inflating it. The margin itself remains part of C011 wet-range numerical/sensitivity work.

## Implemented reporting correction

HydraulicMaterial now records the assigned porosity, raw point counts, raw maximum, exact source-filter cutoff, retained/excluded counts and conductivity points above porosity. The assessment API exposes `hydraulic_characterization` alongside its existing assumptions and active-material identifiers. Generic constructor inputs are labelled assigned values; only the measured service factory labels its actual Table2/workbook assignment as published. This prevents an arbitrary caller-supplied porosity from being described as a published value.

No material value, raw observation, retention filter, constitutive curve, acceptance guard or thermal/electrical equation changes.80 before/after material arrays are bitwise identical across four materials,600/2400 nodes and baseline/Cass dry-tail mathematical controls. Non-sand Cass controls are numerical invariance tests, not recommended clay assignments. The final full suite passes306 tests, including six source-accounting checks. A short active-silt API replay reports94 above-porosity and95 excluded retention points and exactly reproduces its prior temperature control.

The nine material/table-resolution runs remain numerical hypothetical-installation evidence. They do not resolve this source mismatch or validate silt/loam against Darmstadt. Pierre remains a separate incompatible station/material assignment; these findings give no reason to clip its measurements or enlarge porosity.

## Reproduction and next evidence

`BULK_VERSUS_CURVE_SUPPORT.csv`, `RETENTION_POINTS_NOT_USED.csv`, `SOURCE_PROVENANCE.json`, before/after sources, `NUMERICAL_IDENTITY.json` and API/test records preserve the evidence. Regenerate the data reconciliation in a new directory:

```
python -X utf8 -B soilsens/scripts/material_support_consistency.py --out NEW_DIRECTORY
python -X utf8 -B -m pytest soilsens/tests/test_material_source_accounting.py -q -p no:cacheprovider
```

Obtain/reconcile sample-specific dry density, volume basis and calibration before adopting a different porosity/retention pairing or rescaling curves. Existing source inputs remain available. C001 values are retained; their cross-curve applicability and C002/C004/C011 characterization issues remain explicitly open.
