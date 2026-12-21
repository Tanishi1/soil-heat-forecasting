# Adopted source-endpoint correction and targeted revalidation

Stage2 has begun; this is a completed C055 support substage, not completion of all material research.

The source-level defect was reproduced before changing the solver: five tests failed for the four workbook endpoints and a duplicate endpoint. Binning moved wet support in both directions. The correction now retains the actual wet endpoint, using the existing median policy for duplicate wet points, and removes binned centres beyond the true range. Interior binning, heat generation, material parameters, gap policy and all numerical guards are unchanged. Lookup/restart version is `raw_endpoints_exact_support_v3`; old source-bound states are not silently migrated.

| material   |   raw_theta_max |   configured_curve_max |   corrected_curve_max |
|:-----------|----------------:|-----------------------:|----------------------:|
| silt       |          0.3834 |                  0.385 |                0.3834 |
| sand       |          0.3525 |                  0.35  |                0.3525 |
| fbf        |          0.4058 |                  0.405 |                0.4058 |
| loam       |          0.3698 |                  0.37  |                0.3698 |

The targeted gate passes40 tests; the complete numerical suite passes264;11 existing backend/forecast integration tests pass after additive API provenance fields. The public design manifest now exposes actual checkpoint epoch/score, numerical support version and electrical reference convention. No UI changes were made.

The complete matched96h+72h750A replay has peak **89.007601460932°C**, maximum temperature trajectory difference **0°C**, and near-cable moisture difference **0m³/m³** from the corrected-copper Stage1 replay. It does not add a field-validation sample.

## Negative diagnostic result and numerical scope

The initial hypothesis that *all* lookup values would remain bitwise identical was false. Its script and failure log are retained. Original constitutive relations agree on the tested previously accepted states within each published hydraulic porosity, but newly available endpoint stencils change lookup conductivity by up to **2.14140216355e-05W/(m·K)** in the tested queries. This is measured numerical change, not a fitted physical coefficient. The diagnostic was revised to quantify the change; no solver convergence, conservation or physical-validity threshold was relaxed. The one full electrical replay above is unchanged; do not generalize that to all wet fronts or materials.

## Evidence disposition

Frozen raw workbook/data, historical reconstructions, Stage1 source archives and pre-correction endpoint tests remain intact. Previously reported current and temperature results retain their exact source versions. C055's endpoint-support defect is corrected; the scientific adequacy of0.005 binning and C056's0.02 gap rule remains unresolved. Values0.3680 and0.3832 remain outside the original sand support0.3525, so previous wet-case failure classifications remain substantive.

Pierre was independently reproduced:377/845 readings exceed the assigned sand porosity and387 would be changed by the historical clip. Actual observations were not modified. Wilson's clay-dominated descriptors do not establish missing all-depth porosity, retention, K or sensor calibration; retain unsupported site-specific status.

C005 remains unresolved for the field workbook. The distinct tank primary source explicitly supports apparent conductivity at20C in that study; it does not establish the field measurement temperature or calibrate the SoilSens vapour law. Keep10/20/30C alternatives as declared scenarios and do not select a default from cable error. No research forecasting model was retrained.

## Reproduction

Read `CURRENT_IMPLEMENTED_CONFIGURATION.json`, original Stage0 freeze and Stage1 verified tag. Use NEW output/journal directories for new source-bound numerical runs. Do not overwrite the initial source reconciliation by rerunning it under corrected source. Endpoint replay command:

```powershell
python -X utf8 -B soilsens/scripts/stage1_revalidate.py --out soilsens/results/corrective_research/stage2/endpoint_replay --tasks fixed --conventions corrected_alpha25
python -X utf8 -B -m pytest soilsens/tests proposal/code/07_local_ground_model -q -p no:cacheprovider
```

Existing complete endpoint replay requests are idempotent under their exact source and parameters. Source changes require a separate directory. The remaining Stage2 work is conductivity measurement convention, constitutive applicability/dry-range identification, temperature-dependent enthalpy adoption and material uncertainty. Stages3–9 remain pending; neither264 passing tests nor this correction establishes journal readiness.
