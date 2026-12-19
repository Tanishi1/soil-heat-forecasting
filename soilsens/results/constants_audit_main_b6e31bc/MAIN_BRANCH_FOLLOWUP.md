# Main branch and original forecasting experiments: audit follow-up

Main was fetched and verified at **b6e31bc7dfba6a46e7b47704497cd4ce39f650f2**. The correction checkpoint for comparison is **8ba0d66e4a4d2f43f1661c621125fe25e5c95061**. The main working tree was clean before and after this check. Main, UI, model weights and production scientific code were not edited.

## Scope correction

The previous detailed constants audit was anchored to the correction branch, not an independent claim that every changed implementation on main had been cleared. It did include the original forecasting/inverse code present in that branch. This follow-up explicitly establishes which findings transfer to main by Git object identity and by replaying main's original experiments.

The following are byte-identical Git blobs across the branches: all five original `src` library files; five original forecasting benchmark runners;16original event/inverse runners; five core data/training drivers; and30historical saved model files. The main/correction baseline inventory and canonical original forecast-score CSVs are also identical. See `MAIN_BRANCH_COMPARISON.json` and `MAIN_FORECAST_RESULT_CHECK.json`.

Main's **local cable physics is older and different**. It still contains the clipped native-initialization policy and lacks the current angular cable, integral mobility, final design profiles/API and later conservation/search/initialization corrections. Passing the environmental forecast checks below does not validate that old coupled cable solver. Do not use main's legacy ampacity outputs as though they came from the corrected reference system.

## Original B1/B2/C1/C2/C3/RECON experiments actually rerun

Exact source blobs from main were extracted into an isolated folder. The original verification script was rerun there: all checks passed. Forecasts remained unchanged when future observations were corrupted; the RECON positive control changed when its future boundary inputs were changed. Synthetic time alignment and conduction checks passed; the exact-profile/exact-boundary numerical RMS error was0.0098°C. That is a verification case, not a universal error bound.

Then **all716original matched evaluation events** were rerun at the original width gate0.6, including B1, B2, C1, C2, C3 and RECON at20/50cm. The maximum difference from archived per-event72h MAE is **4.44×10⁻¹⁶°C**. All main-policy scores are finite. This reproduces the original benchmark; it is not a new independent evaluation population.

| Method | What it receives/does | Mean event72h MAE20cm | Mean event72h MAE50cm |
|---|---|---:|---:|
| B1 | Issue-time/past-valid temperature persistence | 0.859928 | 0.395062 |
| B2 | Development climatology plus past anomaly | 0.864882 | 0.456743 |
| C1 | Conduction, development global diffusivity, past-only forecast boundaries | 0.962912 | 0.444730 |
| C2 | Conduction, recently fitted diffusivity if identified, otherwise global fallback | 0.941215 | 0.433463 |
| C3 | Conduction with supported development station diffusivity/fallback | 0.963135 | 0.449962 |
| RECON | Conduction with observed future boundary temperatures | 0.388804 | 0.294662 |
| Current corrected GRUr_V4 | Existing development-selected corrected checkpoint, re-scored on the same events | 0.585537 | 0.296615 |

RECON remains an observed-boundary reconstruction diagnostic. It is not a deployable forecast, and GRU is not shown to beat it. At20cm B1 has lower **mean** error than C2; do not call C2 the strongest baseline under every scoring statistic simply because it is the designated conduction comparator.

### Did the original identification threshold affect C1/C2?

Yes. Two predeclared alternatives0.3 and1.2 were evaluated alongside0.6. Each applies the same width gate both to development reference diffusivity selection and to C2's issue-time fit acceptance. Other source/data/target rules are unchanged. This is a consistent gate-policy sensitivity, not a fit to evaluation MAE and not an isolated change to only one of those two gate uses.

| Width gate | Development windows used for global alpha | Global alpha(m²/s) | C2 recent fits accepted(/716) | C2 MAE20cm | C2 MAE50cm |
|---|---:|---:|---:|---:|---:|
| 0.3 |42|4.449765×10⁻⁷|259|0.958017|0.447190|
| 0.6(original)|48|4.321941×10⁻⁷|408|0.941215|0.433463|
| 1.2 |62|4.077204×10⁻⁷|530|0.917870|0.418984|

C1's20cm MAE ranges0.955922–0.966538°C; C2 ranges0.917870–0.958017°C. Thus the gate materially changes identification counts and modestly changes forecast accuracy. Across these tested policies, C2 remains worse in mean error than B1 and the current corrected GRU. This limited sensitivity does not resolve every other heuristic in station selection, event definitions, missing-data processing or inverse identification.

All2148issue-policy evaluations and per-method errors are preserved in `ORIGINAL716_GATE_REPLAY.csv`. The original gate's exact reproduction is verified separately in `ORIGINAL716_REPLAY_VERIFICATION.json`. Historical empty24h blocks can emit `Mean of empty slice` warnings in the harmonic-boundary rule; the existing missing-block/minimum-data behavior is retained, not silently changed. Verification stdout/stderr is preserved.

## GRU families on main versus the correction branch

| Family | Present on main? | Meaning |
|---|---|---|
| `GRU_V1`–`GRU_V4` |Yes|Historical single-seed,18epoch-cap family; original unpurged protocol|
| `GRUs_...`/`GRUens_...` |Yes:12weights|Historical three seeds per variant, up to60epochs; original unpurged protocol|
| `GRUp_V1`–`GRUp_V4` |Yes|Purged single-seed family; still uses older batch-ratio validation aggregation. A separate geographic-holdout weight also exists.|
| `GRUr_V1`–`GRUr_V4` |**No**|New corrected purged/valid-count family:12weights plus atomic restart/provenance and the verified registry, on the correction branch|

All30historical model files compared are identical between branches. New corrected weights are **not replacements inside the old filenames**. The current engineering default uses **one development-selected seed** from the new replicated family; training three seeds does not mean the operational default is a three-model ensemble. All seeds are retained for variability/evaluation.

The corrected family already removes39train issues and37validation issues whose72h targets cross split boundaries, and selects with exact valid-target-count aggregation. Those corrections required the earlier new training campaign; its12completed runs already exist. The metadata discrepancy found in the latest audit does not undo that retraining.

### Additional main-specific reporting findings

1. Of20historical GRU learning curves checked, `multiseed/V3_s20260002` also has the thresholded-versus-raw-minimum discrepancy: the training rule retains epoch29, while the raw minimum is epoch34. Its saved validation predictions recompute to0.798258918, agreeing with the epoch29criterion0.798258913 rather than the raw minimum0.798183593. Unlike the new family, no independent historical best-state tensor restart is claimed. Correct provenance/summary definitions; do not invent new weights or call this corruption.
2. The historical original-event comparator labels `GRU_ens3` while averaging **individual-seed errors**. A true ensemble first averages predictions, then calculates error. Historical V4 at20cm gives0.580325°C mean seed MAE versus0.568876°C true ensemble MAE; at50cm the values are0.293272 versus0.287877°C. Both are valid statistics when correctly named. The `common_mask` evaluator already averages predictions correctly. The current `GRUr` selected-checkpoint table is unaffected by this aggregation issue.
3. Recomputing all144current corrected-GRU original-event comparison rows(V1–V4,20/50cm,24/48/72h,B1/B2/C1/C2/C3/RECON) agrees with the saved corrected table to **5.56×10⁻¹⁷°C**. No stale weight substitution was found in those tables.

## Does GRU need retraining or rerunning?

| Proposed change | Retrain GRU? | What must rerun/update? |
|---|---|---|
| Repair best-epoch/validation-score metadata while retaining the actual selected weights and policy |**No**|Metadata, registry selection score/provenance and corresponding report labels. Existing predictions remain bound to the same valid weights.|
| Correct seed-average versus ensemble reporting |**No**|Re-score stored predictions or label as mean individual-seed performance; regenerate affected ensemble comparison tables/intervals.|
| Correct cable copper coefficient, local soil physics, contact, surface boundary or ampacity numerics without changing environmental learning data |**No**|Affected cable-temperature/current-search experiments using the same forecasts. Soil T/M observation targets are separate from the local cable solver.|
| Use already-trained `GRUr` instead of a historical model in an older runner/main deployment |**No new training**|Explicit model/scaler/registry integration and fresh matched predictions/comparisons wherever the old family was actually used. Preserve historical outputs.|
| Change feature construction, zero/missing-data policy, target definitions, scaler, architecture, training loss or selection/stopping protocol |**Usually yes: a new versioned fit/continuation**|Rebuild affected caches, train/select using development evidence, regenerate forecast predictions and affected engineering outputs. Do not choose from familiar evaluation results.|
| Improve the capped V1/V2 convergence evidence or investigate a different scientific objective |New controlled training may be warranted|A predeclared development experiment, not required merely because local physical parameters changed.|

The appropriate next action is **not blanket retraining**. Preserve the verified weights, fix reporting/provenance defects, retain the original reproducible benchmarks, and target downstream engineering reruns when physical corrections are adopted. A changed best-weight policy must be explicit; replacing epoch28 with36 silently is not a metadata repair.

## Reproducibility

The source main commit is pinned above; the original data/prediction blobs remain in the repository. From this follow-up folder, using a correction checkout containing the recorded inputs:

```powershell
python -B check_main_branch.py --repo <correction-repo> --out <new-output> --main-ref b6e31bc7dfba6a46e7b47704497cd4ce39f650f2 --replay
python -B replay_main_original716.py --repo <correction-repo> --out <new-output>
python -B check_main_forecast_results.py --repo <correction-repo> --out <new-output>
```

The first command extracts main source and creates isolated auxiliary inputs. The second saves issue-policy progress and resumes completed rows. The third re-scores saved GRU predictions; it does not train. The large unchanged inputs/weights are referenced, not copied into this follow-up. This is a scientific audit checkpoint on the correction branch only, with no main merge or UI change.
