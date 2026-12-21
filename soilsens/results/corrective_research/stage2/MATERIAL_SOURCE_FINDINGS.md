# Focused material-source findings and next controlled correction

Source acquisition for Stage2 proceeds while the Stage1 numerical worker finishes; no new physical formulation is enabled here.

## Conductivity convention

The [field paper](https://doi.org/10.3390/en14217189) points to a modified evaporation method. The original workbook and committed copy are byte-identical. Its thermal-curve headers do not state a measurement temperature; the20/70C entries describe solid heat capacity. The [related tank paper](https://doi.org/10.1002/vzj2.20173), section2.2.3, explicitly identifies KD2 Pro apparent conductivity at20C. That supports a possible convention but does not uniquely identify the field workbook. The [2017 method](https://doi.org/10.1520/GTJ20160027) is identified; full text remains unavailable in this retrieval. Keep C005 unresolved and do not select Tref from cable error. Preserve the completed10/20/30C sensitivities as scenarios, not a confidence interval.

## C055 processing changes support before the C057 lookup

C057 now respects the exact domain of the **configured conductivity relation**. A separate source-level issue remains: rounding raw moisture to0.005 bins changes the configured wet endpoint, sometimes shrinking it and sometimes extending it beyond the workbook. The dry endpoint was already preserved. The table below comes directly from workbook points and the executed configured evaluator.

| material   |   raw_theta_max |   configured_curve_max |   wet_support_shift |   raw_points_outside_configured |
|:-----------|----------------:|-----------------------:|--------------------:|--------------------------------:|
| silt       |          0.3834 |                  0.385 |              0.0016 |                               0 |
| sand       |          0.3525 |                  0.35  |             -0.0025 |                               1 |
| fbf        |          0.4058 |                  0.405 |             -0.0008 |                               1 |
| loam       |          0.3698 |                  0.37  |              0.0002 |                               0 |

Thus the raw sand endpoint is0.3525, while the old configured endpoint is0.3500. The refused wet cohort at0.3680/0.3832 remains outside even the original raw sand curve. This finding neither justifies increasing porosity nor rescuing those cases.

Hypothesis for a bounded corrective step: binning may regularize noisy observations but must not silently extrapolate or discard endpoint support. Preserve the original wet endpoint just as the existing dry endpoint is preserved, retaining interior binning and its unresolved sensitivity. Required tests: original raw extrema accepted, one representable step beyond refused, genuine gaps retained, duplicate endpoints deterministic, material-specific support; quantify changed conductivity and complete matched replay effects before adoption. This is a support correction, not a selection of a lower-MAE curve. Do not edit numerical source until the active Stage1 searches are complete and checkpointed.

## Pierre and characterization

The Wilson source remains depth-specific. Pierre is clay-dominated; shallow density is missing, and one1m bulk-density value does not establish all-depth porosity, retention or hydraulic conductivity. Its measurement-calibration uncertainty remains unresolved. Existing377/845 incompatible sand readings and387 historical clipped values remain preserved. No alternative porosity is fitted and Pierre remains unsupported as a site-characterized coupled cable assessment.

## Scope and next step

This is a source-reconciliation substage, not completion of Stage2. C005, dry-range constitutive identification, temperature-dependent enthalpy adoption and other material uncertainties still require controlled work. The implementation must not be described as exact HYDRUS/Saito or the distinct tank model. Preserve original material curves and all historical reconstructions.
