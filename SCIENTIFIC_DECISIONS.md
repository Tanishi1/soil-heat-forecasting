# Scientific decisions

## CR-D001 — Preserve and freeze before correcting

Adopted: the previous exact correction tree, registered GRUr weights/scalers/predictions and historical main results are the pre-correction reference. This is a provenance decision, not validation of uncertain physical assumptions. See Stage-0 manifest and all-file Git inventory.

## CR-D002 — Fix confirmed defects before introducing new formulations

Accepted for implementation: C030 reference-consistent copper resistance, C057 exact physical support without interpolation across unsupported intervals, C067 actual threshold-accepted model-selection metadata and historical ensemble aggregation. Copper correction does not imply an aluminium correction. Metadata repair does not change weights or require training. Corrected results will be versioned separately.

## CR-D003 — No silent journal migration

Old simulations remain bound to their executed source and requests. Reuse completed evidence only when unaffected and explicitly justified; unfinished experiments require matching signatures. New scientific code uses new simulation/journal directories. No guard or acceptance tolerance is relaxed.
