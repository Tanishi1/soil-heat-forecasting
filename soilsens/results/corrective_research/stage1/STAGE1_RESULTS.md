# Stage 1: confirmed corrections and controlled revalidation

Stage 0 is frozen at commit `64884e0e` and tag `corrective-research-pre-correction`; the underlying scientific reference is `eeb0c6fe`. The original 233-test gate passed before changes. The corrected full suite passes **259 tests**, including the accepted-state restart test. The earlier258-test and focused26-test logs are preserved. These are numerical/implementation checks, not field validation.

## C030: copper resistance reference

For the linear law R(T)=Ra[1+alpha_a(T-a)], representing the same line at b requires alpha_b=alpha_a/[1+alpha_a(b-a)]. Thus assumed copper alpha20=0.00393/K becomes alpha25=0.0038542637179424318/K for the catalogue R25. This agrees with [NBS Circular 31, section 1.1b and Table 3](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular31e4.pdf). The coefficient remains an assumed annealed-copper property, not a product measurement. Catalogue replacement also converts coefficients when its reference temperature changes. Darmstadt aluminium R20 and alpha20=0.00403/K are unchanged.

The matched 96 h at 250 A plus complete 72 h at 750 A replays use identical measured-future environment, sand physics, 4 mm/8-sector grid and 0.25 h step. Legacy peak **89.472019006°C**, corrected peak **89.007601461°C**, difference **-0.464417545°C**. Legacy control reproduces the pre-correction audit value. The correction reduces electrical losses; it was not selected to improve experimental error. Current-search revalidation: **complete, both searches successful**.

## C057: exact physical support

The lookup preserves its old interior interpolation and directly evaluates the configured relation near unsupported table stencils. All exact supported knots/endpoints of the configured underlying relation pass for sand, silt, loam and FBF at 150/1500/3000 nodes. Open genuine gaps remain refused under strict policy; one representable step outside support remains refused. A declared dry extension includes its zero endpoint. Johansen retains its own strict domain. Wet, dry, gap and numerical refusals now carry separate statuses; the legacy exception base remains catchable. The lookup version is in physical checkpoint signatures, preventing silent old-state migration.

Direct old/new probes show bitwise-identical conductivity and capacity on all previously accepted queries tested: 8,282 FBF and 11,631 native-sand queries. Existing completed evidence is preserved with its old source identity; these checks do not claim every future scenario is converged. Sand observations above 0.35 remain unsupported: 0.3832 and 0.3680 are refused. The previous wet cohort is not rescued.

## C067: accepted-state metadata and ensemble reporting

All 12 corrected-family checkpoints match their saved accepted-best tensors. The registered V4 seed20260003 remains **epoch 28**, accepted standardized validation loss **0.785510001491**. Raw minimum at epoch36 is a distinct, unaccepted improvement below min_delta. Restart files now persist the actual best-state epoch; metadata reconstructs the exact threshold rule and verifies old restarts against their stored score. Original checkpoints, receipts, prediction arrays and historical reports are unchanged; `forecast_metadata/CHECKPOINT_METADATA_CORRECTIONS.json` is the correction overlay (32 current/historical records). Training and registry/report builders now use accepted scores. No model training was performed.

Historical multi-seed reports now score the **mean prediction** and retain mean individual-seed errors and seed SD separately. The cumulative, paired-bootstrap, ablation, stratum and station tables were regenerated under `ensemble/` using the same 716 events, 99 date clusters and original target masks. Cluster-sum bootstrap is verified against the original event-concatenation algorithm. Independent prior audit rescoring matches all eight 72 h ensemble entries.

|Historical V4 target|Mean seed MAE|Prediction ensemble MAE|
|---|---:|---:|
|20 cm|0.580325|0.568876|
|50 cm|0.293272|0.287877|

## Result applicability and remaining work

Old copper thermal/current outputs are superseded as current source-convention predictions; they remain usable as historical controls and reported sensitivities. The original 716-event baselines and selected GRUr predictions are unaffected. Historical mean-seed tables remain mean-seed evidence but must not be called ensemble forecasts. New paired ensemble tables replace that attribution. Aluminium inputs and historical Darmstadt artifacts are preserved; no new loam/silt agreement or experimental validation is claimed.

No material parameter, conductivity convention, conservation tolerance or observation validity rule was tuned. The original water/energy/physical guards remain enforced. The first restart unit-test invocation encountered a Windows native pyarrow import access violation before training; its logs remain preserved. Reordering the test's imports to follow the production driver and rerunning passed. No physical acceptance criterion was changed. Raw long-wall-time test logs are retained rather than normalized.

Both matched guarded searches are now complete; both timestep brackets and full-horizon accepted replays pass. Stage1 is complete for C030/C057/C067 and ensemble attribution; the separate C055 source-processing issue is carried into Stage2. Stage 2 then addresses measurement convention, material characterization and constitutive support. Larger journal claims remain blocked by characterized-material limitations, unresolved loam/silt discrepancies, limited matched rating coverage and familiar retrospective evaluation data.

## Completed current-search revalidation

| convention        | status   |   current_A |   peak_C | thermal_bracket                        | coarse_bracket               | refined_bracket                        |   end_h |   evaluations |
|:------------------|:---------|------------:|---------:|:---------------------------------------|:-----------------------------|:---------------------------------------|--------:|--------------:|
| legacy_alpha25    | ok       |     751.463 |  89.9835 | [751.4626979827881, 751.829981803894]  | [751.7578125, 752.197265625] | [751.4626979827881, 751.829981803894]  |      72 |            29 |
| corrected_alpha25 | ok       |     752.851 |  89.9779 | [752.8506517410278, 753.2187938690186] | [753.515625, 753.955078125]  | [752.8506517410278, 753.2187938690186] |      72 |            29 |

## Final stage outcome

The matched screening permissible current changes from **751.462697983 A to 752.850651741 A**, a difference of **+1.387953758 A**. Both use96h at250A, a72h assessment,90C limit,1h search and0.25h verification with≤0.5A brackets. These are model-reference calculations for one hypothetical installation. They do not expand the experimental or population sample. Search tolerance and unmeasured material/initialization uncertainty remain separate.

C057's corrected domain is the configured relation. Stage2 separately demonstrates that C055 binning shifts original workbook wet endpoints (sand0.3525→0.35); see `../stage2/MATERIAL_SOURCE_FINDINGS.md`. This does not rescue observed sand values0.3680/0.3832. The new source-level correction must have its own provenance and tests.
