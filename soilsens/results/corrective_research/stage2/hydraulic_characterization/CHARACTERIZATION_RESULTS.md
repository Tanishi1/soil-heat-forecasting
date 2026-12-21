# C016: no generic conductivity for an uncharacterized material

The active HydraulicMaterial constructor now refuses a dataset without measured hydraulic conductivity unless the caller provides finite positive K_s[m/s] and nonempty K_s_source provenance. The previous hidden fallback1e-6m/s is removed. Explicit missing-data conductivity remains a retention-derived Mualem-van Genuchten assumption and is labelled as such; a source string does not establish independent validation. The measured-K branch is unchanged.

All four active Darmstadt materials already have measured K.40 retention, conductivity and derivative arrays are bitwise identical before/after, across the baseline and Cass/dry-tail mathematical controls. Fit parameters/ranges are also identical. The non-sand Cass controls use the same descriptor only to check code invariance; they are not recommended material profiles.

13 targeted tests pass: missing/zero/negative/nonfinite K_s refuses, missing provenance refuses, explicit scale has its expected proportional effect above the existing floor, and all four measured datasets require no new inputs. The complete suite passes291 tests. No conservation, convergence or observation guard was changed. C029 outputs and older active-material predictions are unaffected by this missing-data branch correction. Existing unsupported station characterization, including Pierre, is not rescued.

Before/after sources, exact table arrays, tests and identity report are preserved here. Reproduce the posterior check with:

```
python -X utf8 -B soilsens/scripts/hydraulic_fallback_revalidation.py --out soilsens/results/corrective_research/stage2/hydraulic_characterization
python -X utf8 -B -m pytest soilsens/tests/test_hydraulic_characterization.py -q -p no:cacheprovider
```

## Separate C013/C014 probe

The fixed-data300/600/1200/2400-node probe in `../constitutive_resolution/probe_v2` covers sand, silt, loam and FBF. All VG fits retain the same parameters and none is at a fit bound. Inverse errors are at most4.313e-13m3/m3 in the sampled states. Smoothing departures are small, but K and prescribed-head integral fluxes are not uniformly insensitive to resolution. For sand,600→1200 changes K by up to0.2104log10 and synthetic horizontal flux by0.3385log10.1200→2400 changes these by0.1009/0.1131log10. These are pointwise constitutive differences, not measured errors or whole-system temperature changes.

Keep C014 open. Expose table resolution explicitly and run controlled complete trajectories before choosing a numerical reference. The initial synthetic probe failed because its nominal dry head lay infinitesimally outside the constructed endpoint; the original support guard was retained, the failure/source preserved in probe_v1, and probe_v2 uses the actual common interval. No physical parameter was tuned.
