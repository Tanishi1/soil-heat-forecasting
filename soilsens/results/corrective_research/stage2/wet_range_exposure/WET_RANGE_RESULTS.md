# Wet-range numerical assumptions:accepted-state exposure

Wet-range exposure is now quantified from204 accepted saved states:96 across six complete source-exact engineering controls and108 across three complete840h coarse sand controls. All saved active-cell heads remain negative;no saved state enters the positive-pressure/compressible-storage branch or touches the20m support cap. Closest saved coarse-sand cap distance is20.526495m. This bounds sampled exposure only,not unsaved transients or all parameter consequences.

Silt engineering warm-up does use the assumed unsampled wet retention continuation:maximum36.3547% of active silt volume at a saved state exceeds the retained-source maximum0.3555m3/m3. Its final negative-head knot is0.3558 at about-0.01m,with bulk porosity0.356. The saved assessment states no longer occupy that continuation. Material sample/porosity consistency and initialization sensitivity therefore remain relevant;no porosity,moisture observation,constitutive law,pressure cap or guard was changed. The pressure-cap/saturated-storage assumptions have no demonstrated sampled activation here;they are retained as numerical safeguards rather than validated material properties.

Both fine840h replays are ACTIVE,with complete96h thermal warm-ups. New immutable backups:original numerical control432.25h(checkpoint_005),source-exact replay72.25h(exact_lookup_v2/checkpoint_004). These are durable captured assessment times,not complete-run scores.368-test solver verification and12 complete material controls remain unchanged. All97 frozen numerical inputs match. Stage2 remains OPEN;physical source convention,site characterization,dry-range laws,material transfer and full-period numerical evaluation remain limited or pending.

## Verification and interpretation

Engineering states are matched to their committed Git blobs and reconstructed exact config,grid,material,water and physical-option signatures. The original840h models are reconstructed using their original copied v3 physics,not the current source-exact v4 implementation;loaded numerical module hashes match their original requests. All classified state arrays satisfy their actual theta(head) relation within2e-10. Modeled-volume weights use the actual active finite-volume cells. No simulation was rerun and no physical or numerical parameter was selected from experimental error.

These findings do not justify claiming that specific storage or the cap is physically measured,or that they can never matter. Engineering states were saved roughly every12h,coarse840h states every24h. Unsaved rain events and their internal substeps may differ. Six engineering controls are the same hypothetical installation/environment with material and processing alternatives,not six independent site validations. The silt continuation exposure occurs during the assumed initialization/history and warrants carrying C011 into the initialization and material-characterization decisions.

The positive-pressure table is implemented as theta_i=theta_minus+Ss*(psi_i+abs(psi_sat)) at its added positive-pressure knots,then evaluated by the common interpolant. Theta_minus is the last unsaturated numerical node,typically phi-0.0002;the nearby code comment theta=phi+Ss*psi is therefore schematic rather than an exact equation. No formulation change follows from this documentation finding without a separate justified and tested correction. At the sampled heads,this positive-pressure branch is inactive.

`engineering_v1` contains all96 state bindings,thresholds and material/phase summaries. `drying_v2` contains108 state bindings and uses the minimum pressure-cap distance in its summary. `drying_v1` is preserved:its generic maximum aggregation gave a maximum cap distance,which is not the closest approach. Its individual-state values and exposure fractions are unchanged. The initial analysis-only signature refusal is preserved;the rerun explicitly verifies the recorded surface_water_exchange version while comparing all remaining physical options exactly. No numerical acceptance criterion was relaxed.

## Reproduce

From the repository root,Python3.12,one OpenMP/OpenBLAS/MKL thread:

```powershell
python -X utf8 -B soilsens/scripts/wet_range_state_exposure.py --out NEW_ENGINEERING_OUTPUT
python -X utf8 -B soilsens/scripts/wet_range_drying_exposure.py --out NEW_DRYING_OUTPUT
```

The second script intentionally imports the original frozen execution_tree_v1. Do not substitute current physics into historical state reconstruction. The producer hashes and immutable result/state bindings identify the actual numerical versions. No new full-suite run is claimed:the368-test solver and numerical sources are unchanged;this checkpoint adds read-only analysis with configuration,source,state and inverse-consistency verification.
