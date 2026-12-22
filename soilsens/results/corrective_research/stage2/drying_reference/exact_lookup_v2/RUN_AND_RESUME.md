# Source-exact measured conductivity:paired840h revalidation

This run uses the same2mm/32sector/10mm-vertical sand scenario as the original fine reference. Only the numerical evaluation of the configured measured conductivity changes:direct piecewise-linear source interpolation replaces the additional uniform1500-node interpolation. Hydraulic capillary exponent0.5,measured data,0.005-moisture binning,original initialization,96h thermal-only prehistory,840h electrical loading,20C reference andRa25 demand scenarios remain. Physical assumptions and strict numerical acceptance guards remain exposed.

The copied execution_tree and FROZEN_PROJECT_MANIFEST make the new correction independent of future checkout edits. It does not share state/journals with the earlier fine reference. A full warm-up and future replay are necessary to keep temperature/moisture feedback self-consistent. Estimate2–6CPUh and up to2GB disk for one worker. Do not terminate or restart another active reference. Both runs preserve accepted24h recovery generations and phase endpoints. Scores require both complete840h trajectories and identical observation masks.

From the repository root,with one OpenMP/OpenBLAS/MKL thread:

```powershell
python -X utf8 -B soilsens/results/corrective_research/stage2/drying_reference/exact_lookup_v2/execution_tree/soilsens/scripts/darmstadt_reference_worker.py --out soilsens/results/corrective_research/stage2/drying_reference/exact_lookup_v2/full_v1 --accept-cost
```

Use this same command to resume only if the worker is no longer active. The OS lock refuses duplicates. Never restore an earlier-lookup state into this source tree;its source/config/physical-option identities differ. Preserve any FAILED.json for diagnosis. This revalidation is conditional on the declared original material and initial/boundary assumptions;it cannot establish independent field accuracy or resolve loam/silt.


## Complete warm-up recovery

checkpoint_003 backs up the complete96h thermal-only warm-up plus first accepted.25h electrical step. Restore its immutable journal generations into an empty matching run directory only;never overwrite newer live journals. Both source-version signatures and all state/row/source hashes must agree. No repeated initialization or accepted warm-up computation is necessary.
