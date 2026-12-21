# Corrective research progress

## Current checkpoint

- Branch `codex/corrective-research`; original main/correction/UI refs preserved.
- Stage 0 complete: reference manifest, all-file Git inventory, all 86 findings, pre-correction commit/tag, original 233-test gate.
- Stage 1 code corrections integrated: C030, C057, C067 and historical ensemble attribution. Corrected full gate259 passes including restart test; old gates/logs retained.
- Copper fixed-current pair complete: peak89.472019→89.007601°C at750A, matched full96+72h.
- Copper current-search pair: complete.
- Forecast metadata: 12 actual best tensors verified; 32 metadata overlays; V4 seed3 epoch28; no retraining or tensor changes.
- Historical ensemble rescoring complete in separate output directory; original716 baselines unaffected.
- All uncertainty/material/convergence findings remain in `CONSTANTS_RESOLUTION_REGISTER.csv`.

## Resume commands

From the research repository root, use recorded Python3.12 with `-X utf8 -B` and one BLAS/OpenMP thread.

```powershell
python -X utf8 -B soilsens/scripts/stage1_revalidate.py --out soilsens/results/corrective_research/stage1/copper --tasks search
python -X utf8 -B soilsens/scripts/stage1_extra_checks.py --root . --out soilsens/results/corrective_research/stage1
python -X utf8 -B soilsens/scripts/consolidate_stage1.py
```

Do not launch a second worker while the same journal is active. Complete source-bound requests are skipped; unfinished candidates restore accepted state. Any source mismatch requires a new directory, never weakened signatures. The one-case screening ratings are not a completed broad engineering campaign. After Stage1 search verification, proceed to Stage2 primary measurement/material reconciliation. Do not run the historical final-design controllers against new sources or overwrite frozen results.

Details, commands, artifacts and affected evidence: `soilsens/results/corrective_research/stage1/STAGE1_RESULTS.md`. No UI edits or branch merges.

## Next material-source substage

Stage1 completed; exact source is `stage1/SOURCE_BINDINGS.json` and current-search evidence is `stage1/COPPER_SEARCH_VERIFIED.csv`. Stage2 source reconciliation and Pierre reproduction are preserved. Five C055 endpoint tests fail before correction. Next: preserve original wet endpoints, keep interior binning unchanged, version restart signatures, pass targeted/full tests and one matched full-window electrical replay in a NEW directory. Do not re-enter completed Stage1 journals after the source changes. Conductivity-reference temperature remains unresolved for the field workbook; the related tank study is separate evidence.
