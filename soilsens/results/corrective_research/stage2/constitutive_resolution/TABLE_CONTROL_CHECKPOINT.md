# C014 table-resolution control: verified implementation checkpoint

`hydraulic_table_nodes` now propagates through the assessment service into every hydraulic material and is reported with effective table sizes. It uses the existing n_tab algorithm; no physical coefficient, data curve, conservation tolerance or solver guard changes. The600-node default is preserved. Named study profiles permit explicit refinement; coarser diagnostics require explicit options. Invalid/noninteger counts refuse before cached-material construction, and checkpoint signatures bind actual table arrays.

The full suite passes300 tests, including nine new propagation/default-identity/refusal/restart checks. Four-material300/600/1200/2400 probes and their negative/positive findings remain in probe_v2. All six short material pilots completed; a summary-counter error was independently recovered from checksummed complete journals and matching raw trajectories. Original failed labels and executed sources remain. The runner now records accepted-row count instead of converting an unavailable aggregate column to integer.

The nine full96h+72h comparisons are RUNNING at this checkpoint: 1 terminal/9 requested. Each material compares600/1200/2400 nodes at fixed physical inputs and4mm/8sectors. Sand retains its prior declared Cass descriptor; silt/loam use the constant-enhancement baseline, not transferred sand-specific clay/gain values. All use integrated capacity and the same generic native-sand proxy/environment. These are hypothetical numerical controls, not a new Darmstadt reconstruction or material validation. No numerical reference is selected before complete results.

Resume without repeating accepted work, using the archived exact source checkpoint:

```
python -X utf8 -B soilsens/scripts/table_resolution_campaign.py --out soilsens/results/corrective_research/stage2/constitutive_resolution/full_v1
```

The runner skips completed cases, restores atomic12h accepted journals and refuses changed source/configuration identities. Do not run that directory against later changed sources. Global completion registers are live; per-case COMPLETED.json is terminal. Stage2 remains open, including native characterization, source convention, dry-tail identifiability, cable properties and experimental transfer.
