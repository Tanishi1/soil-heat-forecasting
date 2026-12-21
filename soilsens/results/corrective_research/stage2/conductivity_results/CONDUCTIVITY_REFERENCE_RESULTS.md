# Corrected-source conductivity-reference scenarios

All9 declared requests reached a terminal state;9 completed successfully. Failures remain in the complete register with no partial-horizon score. The prior intended population has20 cases, of which14 have preserved common-environment files after the earlier cross-mode admissibility gate;12 pass the current conservative sand-scenario preflight. The full inventory, reasons and deterministic selection are retained in REQUESTED_CAMPAIGN.json. Selection used environmental moisture and scope support, never cable errors.

The Fairhope reference case and highest issue-moisture admissible comparison (Northgate) represent two environmental histories driving the same declared hypothetical sand installation. They are not two characterized cable sites. Both use96h at250A followed by72h at750A, closed water surface, corrected copper reference, source-preserved thermal endpoints and unchanged conservation/physical guards. Six screening requests use4mm/8sectors; three Fairhope controls use2mm/32sectors. Timestep is0.25h throughout. Base profile parameters remain in CURRENT_IMPLEMENTED_CONFIGURATION.json; only the stated10/20/30C reference assumption varies within each matched group.

These are subsequently observed environmental drivers, not deployable forecasts. Temperature outputs are model predictions, not experimentally measured ampacity. Local cable moisture is self-consistent; future measured cable temperature or moisture is not supplied.

| case                           | fidelity   |   reference_C | status   |   completed_h |   peak_C |   near_drying_drop |
|:-------------------------------|:-----------|--------------:|:---------|--------------:|---------:|-------------------:|
| 18_AL_Fairhope_3_NE_20201126   | screening  |            10 | ok       |            72 |  87.1905 |          0.0262703 |
| 18_AL_Fairhope_3_NE_20201126   | screening  |            20 | ok       |            72 |  89.0076 |          0.0271601 |
| 18_AL_Fairhope_3_NE_20201126   | screening  |            30 | ok       |            72 |  92.0143 |          0.0287559 |
| 13_ND_Northgate_5_ESE_20200522 | screening  |            10 | ok       |            72 |  65.4822 |          0.0339303 |
| 13_ND_Northgate_5_ESE_20200522 | screening  |            20 | ok       |            72 |  66.0871 |          0.0343898 |
| 13_ND_Northgate_5_ESE_20200522 | screening  |            30 | ok       |            72 |  67.1433 |          0.0351969 |
| 18_AL_Fairhope_3_NE_20201126   | reference  |            10 | ok       |            72 |  87.3084 |          0.0259384 |
| 18_AL_Fairhope_3_NE_20201126   | reference  |            20 | ok       |            72 |  89.069  |          0.0268083 |
| 18_AL_Fairhope_3_NE_20201126   | reference  |            30 | ok       |            72 |  92.0193 |          0.028366  |

## Interpretation

This campaign quantifies a consequential measurement-convention assumption. It does not identify the field-workbook measurement temperature and does not calibrate Tref from temperature errors. The distinct tank study supports20C apparent conductivity for that experiment; the field workbook does not explicitly state the conductivity measurement temperature. The scenario span is neither a confidence interval nor a proven bound on all physical uncertainty.

The two grid levels quantify sensitivity in these cases only; they do not establish general mesh/angular convergence. The same physical/material assumptions remain; agreement between discretizations cannot validate them. Changes in local drying and temperatures must be interpreted together. No scenario is silently promoted because it produces a preferred temperature.

Source, raw material data, environment arrays, profiles, model parameters and journal identities are bound in the campaign request and each job request. A GitHub500 interruption after the third case was preserved; the successful push retry and resumed worker skipped all completed cases. No complete run was repeated because of that interruption.

## Remaining Stage2 work

Resolve the original measurement protocol if further primary evidence becomes available; otherwise retain explicit alternatives. Constitutive applicability, dry-range parameter identification, heat-capacity/enthalpy adoption, material-specific loam/silt discrepancies and site characterization remain unresolved. Stages3–9 are not complete, and this campaign does not establish journal readiness.
