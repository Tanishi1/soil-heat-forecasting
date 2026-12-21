# Corrective research progress

- Branch `codex/corrective-research`; main, UI and previous correction branch preserved.
- Stage0 complete: pre-correction tag, all-file inventory, critical hashes, all86 findings, original233 tests.
- Stage1 complete at `corrective-stage1-verified` (`1bed54a7`): C030/C057/C067 and ensemble attribution;259 tests; full matched copper750A peak89.472019→89.007601C; current751.462698→752.850652A. Weights/predictions unchanged; V4 epoch28; no research-model retraining.
- Stage2 source reconciliation and C055 endpoint correction verified:264 full tests,40 targeted,11 backend checks. Complete matched endpoint replay unchanged. True sand wet endpoint .3525; wet failures .3680/.3832 remain unsupported. Small table-stencil effect retained in evidence, not hidden.
- Pierre reproduced377/845 above sand phi;387 historical altered readings; no observations changed. Site-specific material support remains inadequate.
- Primary field measurement temperature unresolved. Related tank20C evidence is separately scoped. Clay descriptor, dry-range laws, variable enthalpy, loam/silt discrepancies and other Stage2 issues remain open.

## Resume safely

Read `soilsens/results/corrective_research/stage2/ENDPOINT_CORRECTION_RESULTS.md` and `CURRENT_IMPLEMENTED_CONFIGURATION.json`, then the86-row resolution register. Use new output directories when source or requests change. Do not enter Stage1 journals with Stage2 source or restore the old source archive over new work. All current jobs are complete unless a subsequent campaign status states otherwise. Check running processes before launching a duplicate numerical worker.

Next: controlled conductivity-reference alternatives across matched environments/load conditions and reference-grid checks; continue Stage2 independently supported material/constitutive work before Stages3–9. No UI work or branch merge is authorized. Journal/manuscript completion is not claimed.

## Prepared next campaign — C005

Nine source/data-bound requests are frozen at `soilsens/results/corrective_research/stage2/C005_v3/REQUESTED_CAMPAIGN.json`: Fairhope reference case and highest issue-moisture admissible comparison (Northgate), three reference temperatures, plus Fairhope reference-grid controls. Two earlier unexecuted preparations are explicitly superseded and retained. Cost/value estimate is in the request. Launch/resume:

```powershell
python -X utf8 -B soilsens/scripts/conductivity_reference_campaign.py --out soilsens/results/corrective_research/stage2/C005_v3 --checkpoint --push
```

The worker writes12h accepted-state journals, complete-only metrics/failure classifications and `LIVE_STATUS.json`, commits completed cases and pushes only the corrective branch. Check process state before launching; never start two workers on the same journal. Source/data mismatch requires a new directory. No Tref is selected automatically. Current numerical source must remain fixed during this campaign.
