# Severe-drying exposure:active controlled campaign

The cable-construction substage is terminal at7b7b7014(325 tests,11 full controls,12 short controls). This is a separate C029/C014 numerical/material-state exposure campaign,not another cable-parameter calibration.

Three matched MFIII sand runs:fixed_reference/600,integrated_capacity/600 andintegrated_capacity/2400. All use the identical measured electrical loading,retrospective environmental/rainfall inputs,96h thermal-only assumed prehistory,Ra25 reference-demand scenario,20C conductivity-reference scenario,4mm cable mesh,20mm maximum vertical spacing,8 sectors,.25h timestep and840h target. No future measured cable temperature or moisture is imposed. Existing physical/conservation/convergence guards are unchanged. Original initialization,material closures,surface mesh and radiation assumptions are not certified by this campaign.

The runner now explicitly passes storage mode and table nodes into the existing tested model/material constructors,and records actual applied configuration. Its default complete24h pilot is exactly identical to the unextended current-source runner in the full trajectory and final physical arrays. The pilot's one24h observation score is not a full-duration result or a basis for parameter selection.

Cost/value:estimated.25–2.5CPUh per case,at most3 single-BLAS-thread numerical workers,under.5GB per case. The purpose is to test whether the small72h engineering effects survive the complete severe-drying and rainfall exposure. Accepting or rejecting a physical law must not be based on lower cable error alone.

Each worker has an OS-held Windows lock,strict source/input/request identity,and immutable accepted24h generations with checksummed state,observation-prefix CSV and original issue state. Publication waits for matching state/row time and fsyncs each copied file before publishing the pointer. Two manufactured recovery tests verify that an in-flight newer CSV never replaces the last consistent accepted state. All previous attempts remain preserved;resume creates a new attempt and restores the accepted prefix. Full failed/refused runs remain terminal;they are not silently retried with changed physics. Cross-platform scheduler execution is not independently verified.

An execution interruption left no active numerical processes. Recovery restored fixed600 from120h and both integrated cases from72h after source,physical-state and row checks. No earlier accepted computation was repeated. The interrupted330-test log remains as material_applicability/full_suite_v1.txt;the complete re-execution is full_suite_v2.txt. The earlier327-test complete gate also remains preserved.

Scoring is fixed before full results:primary24–648h,rewetting648–840h,full24–840h,with identical original observation timestamps/masks for each material observable. MFIII measures sheath temperature,not conductor temperature. Drying magnitude uses the initial-to-minimum drop through648h;rewetting uses theta840−theta648. Endpoint net drying across840h is not a substitute for severe drying. These historical windows are inherited from final_design_20261218/control_sources/consolidate_final_design.py. Complete matched model differences use common.25h times over0–840h. No full comparison plot or scored comparison table is published until all3 controls are valid and complete. Failed/incomplete prefixes remain in a separate execution register.

Run status and exact source/input identities are in full_v1/<variant>/REQUEST.json,LIVE_STATUS.json,journal/latest.json and the attempt logs. Checkpoint_001 is an immutable remote-backup snapshot of accepted prefixes,not a completed experiment. Current live journals may advance beyond it. Sources in each request/executed_sources directory remain authoritative. No GRU retraining,UI changes,release promotion or main merge.

Resume only when the previous worker is no longer running:

```powershell
python -X utf8 -B soilsens/scripts/drying_exposure_campaign.py --variant fixed600 --resume
python -X utf8 -B soilsens/scripts/drying_exposure_campaign.py --variant integrated600 --resume
python -X utf8 -B soilsens/scripts/drying_exposure_campaign.py --variant integrated2400 --resume
python -X utf8 -B soilsens/scripts/consolidate_drying_exposure.py
```

If restoring a fresh matching checkout from checkpoint_001,copy each saved journal subtree into full_v1/<variant>/journal and create an empty attempt001 directory before --resume. Never overwrite a newer local journal;verify saved hashes and exact source identity first. Ordinary continuation on this laptop uses existing newer journals directly. Completed cases are skipped;do not restart them.
