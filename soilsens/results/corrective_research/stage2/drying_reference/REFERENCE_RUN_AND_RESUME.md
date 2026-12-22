# Isolated same-source fine reference:active

The three coarse840h controls are complete and pushed atdc212ce1. This is the remaining joint spatial/angular/surface reference for the integrated-capacity/2400-node model:2mm cable spacing,10mm maximum vertical spacing,32sectors,.25h requested steps,96h thermal-only prehistory and840h assessment. Original weather,RMS electrical loading,20C conductivity-reference andRa25 demand scenarios are unchanged. No physical parameter is selected from cable error. This is not independent field or prospective-forecast validation.

Estimated cost2–6CPUh,one numerical worker,up to2GB state/history storage. The complete85-file execution_tree_v1 contains copied source and requireddata,with exact hashes in FROZEN_PROJECT_MANIFEST.json. It does not link to the live checkout. Module-origin checks verify that numerical code is loaded from that tree;source/input identity is checked before and after execution. Subsequent master-tree edits cannot silently migrate into the running calculation. No model weights or training/scaler files were needed or changed.

Separate SearchCheckpointStore journals persist thermal warm-up and electrical assessment,including first accepted steps,24h callback intervals and phase endpoints. Callbacks observe accepted states without inserting time boundaries. Warm-up and assessment conservation extrema are separately retained. The recorder keeps all seven primary observables and complete angular-node state arrays;the older per-sector trace columns are not claimed in this recorder. The physical state remains available for sector postprocessing.

A complete96h+24h pilot reproduces all seven common original observables and every final physical array exactly. Two real restart checks resume from-23.75h warm-up and.25h assessment,respectively;both reproduce the uninterrupted final state bit for bit and its primary trajectories exactly. Independent analyticRMS tests cover linear-current intervals and a loading knot. The final live test suite passes340 tests. These pilots/restarts are numerical verification,not additional experimental specimens.

The initial freeze verifier asked for per-sector trace columns that this recorder intentionally does not emit;that was a verifier-schema mismatch,not a physical-run failure. The corrected gate explicitly verifies the seven common primary observables plus the complete state. No solver,conservation or physical-validity criterion changed.

LIVE_STATUS.json identifies the current phase;the latest.json pointers under full_v1/warm_journal and future_journal identify durable model times. They may advance beyond checkpoint_001. This immutable checkpoint backs up the latest accepted warm/future generations captured here. A saved pointer time is not a live estimate of the in-memory solver time. No full840h comparison may use the current prefix.

Resume with the same command only after the existing worker has exited(the OS lock prevents a duplicate):

```powershell
python -X utf8 -B soilsens/results/corrective_research/stage2/drying_reference/execution_tree_v1/soilsens/scripts/darmstadt_reference_worker.py --out soilsens/results/corrective_research/stage2/drying_reference/full_v1 --accept-cost
```

Run from the repository root with one OpenMP/OpenBLAS/MKL thread. The flag records the declared long-run compute budget;it requires no interactive approval. The same command verifies identity and restores accepted phases automatically. Completed runs skip. A preserved FAILED.json requires diagnosis rather than an automatic changed-physics retry.

For a fresh matching checkout,restore checkpoint_001's REQUEST,APPLIED_CONFIG and phase-journal subtrees into an empty full_v1,never over a newer valid local journal. Verify all saved hashes first. The frozen execution tree and original requests are authoritative;do not substitute the current source tree. Cross-platform scheduler execution is not independently verified.

After full completion,compare only complete matched840h windows and identical observation masks against the integrated2400 coarse control. This is a joint refinement,not separate estimates of spatial,angular or surface order. Source convention,material characterization,loam/silt,prehistory and boundary limitations remain. Stage2 remains OPEN;no UI changes,GRU retraining,main merge or final research freeze.
