# PR #1 review and isolated UI branch

Reviewed PR head `c01632b27457b5f89cc9e91bb51f208b19eb870e` against corrected research checkpoint `9eef56c615db7a83834db368c9407d9e84ae9590`.

**Disposition: smoke tests pass; changes are needed before approval for engineering use.** The `UI` branch includes the full correction-branch tree and the exact six-file PR addition. Main and the correction branch have not been merged with UI or changed. The website, adapter and optional inference fallback are separate additions; no existing solver, model weights, data or frozen results are overwritten.

## What was exercised

Tests loaded the exact PR adapter in an isolated review harness against the unchanged corrected backend. Job files were redirected to a temporary review directory; no frozen results were written. This is functional smoke testing, not a complete visual/browser test or independent scientific validation.

- HTTP page, health, station list, results and cached assessment routes returned HTTP 200.
- Actual registered `GRUr_V4` inference returned five depths, 72 future hours and 240 history-plus-future samples; 39 stations were discoverable.
- The Northgate 2021-08-17 request returned the expected cached 776.302576065 A. Instrumentation confirmed **zero numerical worker calls** for that benchmark request. This checks cached routing, not a newly recomputed 72-hour rating.
- A real short physical smoke assessment (one-hour prehistory and one-hour horizon, 250 A fixed load) completed with status `ok` and peak 20.874555216 C. It is not a replacement for the frozen full-duration engineering evidence.
- JavaScript and Python probes reproduced the problems below. The NumPy fallback was inspected statically; its claimed full parity was not independently established by these smoke tests.

Additional verification launched the unmodified CLI server from the complete `UI` checkout itself. Health reported commit `c01632b`, final design `consolidated_design_20261218_v1`, and `GRUr_V4`; HTTP inference returned five depths and 72 hours, and the benchmark request returned the same cached 776.302576065 A. The temporary server was stopped afterward. No full 72-hour rating was recomputed.

Machine-readable results: [review_smoke_results.json](review_smoke_results.json).

## Findings to address

### P1 — Do not present an unverified current as a safe rating

[SoilSens_Website.html:816](SoilSens_Website.html#L816) checks only `status`, then [line 817](SoilSens_Website.html#L817) prints “Safe current” and the numeric current even when `usable_rating` is false. A probe with status `ok`, I=800 A, no passing verification flags and `usable_rating=false` rendered “Safe current / 800.0 A”. The adapter correctly computes `usable_rating`; the UI must enforce it. Otherwise an unresolved/failed verification probe can still appear as a usable engineering limit. Do not substitute 0 C when a peak is missing. Handle multiplier/fixed-assessment responses explicitly, or reject those request types at this UI endpoint.

### P1 — Bind cache identity and verification to actual source/provenance

[soilsens_api.py:166](soilsens_api.py#L166) hashes only the submitted request. A cached result survives changes to solver, model, scaler, data and defaults. [Lines 180–183](soilsens_api.py#L180) manufacture three successful verification flags from CSV status rather than reading the original source-bound completion receipt. Existing benchmark rows have valid historical evidence, but this code does not verify it and never refreshes an existing cache file. Bind canonical resolved requests, source/model/scaler/environment identity and the seed receipt SHA. Preserve the real verification record and distinguish reused compatible screening evidence from newly executed reference runs.

### P1 — Preserve typed numerical failures

[soilsens_api.py:211](soilsens_api.py#L211) reclassifies any error containing “wet”, “unsampled gap” or “outside the measured conductivity curve” as `out_of_scope_wet`. A probe returning **status `solver_failure`** with “wetting-front solver failed to converge” was changed to a completed wet-soil refusal. Keep the backend status/error; add a presentation label only for specifically identified material-support refusals. A numerical failure must remain a numerical failure. Global claims that SoilSens targets only hot/dry soil also change the research scope; the limitation is currently the characterized material/measurement support.

### P2 — Long runs need the handover's persistence and provenance

[soilsens_api.py:144](soilsens_api.py#L144) forces `save=False` and does not supply a per-job `search_checkpoint_dir`. Requests/in-flight states are held in memory, and only completed filtered results are cached. Restarting loses progress and the API drops environmental/physics source identities, initialization, trajectories and actual thermal brackets. Supply unique source-bound journals, persist request/state atomically, recover jobs on startup and retain the canonical result/provenance. One ProcessPool worker is useful but is not durable checkpoint/resume support.

### P2 — Keep old assessment screens separate from the final backend

The default flow still starts with `GRUp_V3`, legacy archived cases and the multiplicative `scale()`/`rating()` rules ([HTML:293–300](SoilSens_Website.html#L293)). Installation sliders and “Plan & act” use archived sensitivities/a JavaScript surrogate rather than `assess_final`. The separate Final ratings page is a useful start, and some notes identify the old campaign, but the main assessment flow still labels these outputs as safe currents while the global badge says the final backend is live. Disable or visibly mark superseded outputs, and wire supported settings to the final API. Preserve retrospective model references as model references, not measured cable safety or ground truth. The evidence page also still includes the older 151-test state and superseded matched comparisons.

### P2 — Optional NumPy inference must preserve the canonical checks

[nptorch_shim.py:16](nptorch_shim.py#L16) replaces `registered_models.replicated_forecast` globally when Torch is absent, but omits the canonical scaler checksum validation. It also changes the inference implementation used by assessment without retaining that engine identity in the filtered rating result/cache. Keep scaler/model checks, record the actual inference engine/version, and supply reproducible parity tests across variants/cases before using this path for verified engineering runs.

## Safe workflow

Use branch `UI` for interface/adapter fixes and review. It already inherits all committed research assets from the correction checkpoint. Regenerable ignored data and separately licensed external workbook requirements remain as documented in the repository. Keep numeric/core-model changes on the research correction workflow and propagate verified updates into UI deliberately. PR #1 remains open and unapproved; no review/comment was sent to the author and no branch was merged.
