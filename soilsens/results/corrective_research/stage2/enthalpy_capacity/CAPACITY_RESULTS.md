# C029: temperature-dependent porous enthalpy

The coupled solver and assessment service now support explicit `heat_storage="integrated_capacity"`. The default and all historical v2 profiles remain `fixed_reference`; overrides cannot silently redefine a named profile. Physical checkpoint signatures distinguish the storage laws and reject incompatible restarts. Old evidence is unchanged.

The Darmstadt workbook `Basic Bedding Properties` rows10/11 provide solid specific heats at20/70C: sand740/860, silt770/870, loam800/890, FBF750/890 J/(kg K). Dry bulk density, rather than grain density, converts these to bulk capacity. The generic native material still uses its explicitly assumed constant800 J/(kg K); this correction does not characterize a station soil.

For `a=(cs70-cs20)/50`, the sensible state function is:

`Hs(theta,T)=(rho_d*cs20+theta*rho_w*cw)*T+rho_d*a*[0.5*clip(T-20,0,50)^2+50*max(T-70,0)]`.

Its derivative is the existing piecewise-linear heat capacity. Linear interpolation20-70C and endpoint holding outside that interval remain assumptions. Actual conserved water storage, including pressure storage above porosity, enters enthalpy. Conductivity still uses pore occupancy. The backward-Euler solve uses the enthalpy difference with temperature-dependent Newton tangents; it does not substitute `C(T)*T`. The existing liquid/vapour enthalpy reference, conservative face transport, phase projection and acceptance tolerances are preserved. Cable-layer properties and electrical losses are unchanged.

## Verification and numerical consequences

The full suite passed276 tests. The final targeted file passed14 tests, including independent manufactured heating/cooling integrals at10/20/45/70/80C, the constant-cs limit, closed coupled conservation with/without an angular cable, derivative checks, incompatible restart/profile refusal and rollback. Initial fixture/regex failures and their passing corrections are retained. A6h-prehistory+6h assessment-service replay matches the low-level pilot exactly and identifies the selected storage version.

All six96h-prehistory+72h runs completed with0.25h nominal steps. Each pair uses identical environment arrays,250A prehistory,750A future load,20C conductivity reference and all other physical options. Screening is4mm/8sectors; reference is2mm/32sectors. These are hypothetical sand installations driven by subsequently observed environmental profiles, not measured cable validation or prospective forecasts.

|Environment/fidelity|Fixed-capacity peak C|Integrated peak C|Change C|
|---|---:|---:|---:|
|Fairhope screening|89.007601|89.033957|+0.026355|
|Fairhope reference|89.069017|89.093259|+0.024242|
|Northgate screening|66.087119|66.139414|+0.052295|

The largest complete-trajectory change is0.079933C; largest near-cable moisture difference is0.000051679m3/m3. Integrated reference/screening temperature trajectories differ by at most0.154178C. This is a combined spatial/angular two-level comparison, not a separate timestep convergence study. Across all six cases, maximum local energy defect is2.021e-7J/m, global relative energy defect1.037e-14 and relative water defect1.065e-10. All guards pass unchanged. Full-run CPU cost rises about20-25%.

All three fixed-reference temperature and recorded moisture trajectories match archived C005T20 controls exactly. Historical default evidence remains valid under its original assumptions; it must not be relabelled as integrated-capacity evidence. This small correction does not explain major Darmstadt discrepancies. No new observed-cable MAE, expanded rating population, uncertainty interval or field validation is claimed.

## Decision and continuation

Retain the integrated state function as a numerically verified, explicitly selectable correction using the existing measured capacity relation, independent of favourable experimental error. Promotion into a new recommended research profile and affected Darmstadt/ampacity results still requires subsequent material and integrated revalidation. Historical v2 profiles retain their meaning. No GRU retraining is indicated.

Stage2 remains open: native characterization, conductivity convention, dry-range laws, silt/loam reconstruction, polymer properties and conductor strand heat inventory are separate unresolved issues. C033/C034 are not corrected here.

`full_v1/REQUESTED_CAMPAIGN.json` binds executed sources and environments; exact sources, atomic12h journals, tables and visually inspected PNG/PDF figures are preserved. Changed sources require new output directories. Python3.12 reproduction commands (one BLAS/OpenMP thread):

```
python -X utf8 -B soilsens/scripts/capacity_campaign.py --out NEW_DIRECTORY
python -X utf8 -B soilsens/scripts/consolidate_capacity.py --campaign NEW_DIRECTORY --out NEW_COMPARISON_DIRECTORY
python -X utf8 -B -m pytest soilsens/tests/test_integrated_capacity.py -q -p no:cacheprovider
```
