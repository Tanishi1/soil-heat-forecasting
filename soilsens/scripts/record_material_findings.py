"""Record focused Stage-2 source findings; do not alter running physics."""
from pathlib import Path
import csv,hashlib,json
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'soilsens/results/corrective_research/stage2'
OUT.mkdir(exist_ok=True,parents=True)
rows=[
dict(id='C005-FIELD',doi='10.3390/en14217189',location='2.1.1; reference38',establishes='Field material properties measured by modified evaporation test; method DOI10.1520/GTJ20160027',does_not_establish='Explicit conductivity measurement temperature for the field workbook'),
dict(id='C005-WORKBOOK',doi='10.48328/tudatalib-665',location='TH Bedding Characteristic headers; Basic Bedding Properties rows10-17',establishes='Moisture and conductivity units; heat capacity at20/70C; original and committed workbook hashes identical',does_not_establish='Heat-capacity reference temperatures are not evidence for conductivity measurement temperature'),
dict(id='C005-TANK',doi='10.1002/vzj2.20173',location='2.2.3; Table1; Eq31',establishes='Distinct tank study uses KD2 Pro apparent conductivity at20C and separates conductive/latent contributions',does_not_establish='Not a direct identification of the field-workbook measurement temperature or the SoilSens Cass closure'),
dict(id='C005-METHOD',doi='10.1520/GTJ20160027',location='Field method reference; ASTM metadata found',establishes='Primary method identified',does_not_establish='Full text not retrieved; no unobserved procedure or temperature claimed'),
dict(id='C001-WILSON',doi='10.2136/vzj2016.05.0047',location='Site-specific supplement, Pierre row',establishes='Clay-dominated station; shallow bulk density missing; bulk density at1m available',does_not_establish='No complete site retention/K curves or sensor-era calibration; no universal soil porosity')]
with (OUT/'PRIMARY_SOURCE_RECONCILIATION.csv').open('w',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
table=pd.read_csv(OUT/'source_reconciliation/RAW_VS_CONFIGURED_THERMAL_SUPPORT.csv')
text='''# Focused material-source findings and next controlled correction

Source acquisition for Stage2 proceeds while the Stage1 numerical worker finishes; no new physical formulation is enabled here.

## Conductivity convention

The [field paper](https://doi.org/10.3390/en14217189) points to a modified evaporation method. The original workbook and committed copy are byte-identical. Its thermal-curve headers do not state a measurement temperature; the20/70C entries describe solid heat capacity. The [related tank paper](https://doi.org/10.1002/vzj2.20173), section2.2.3, explicitly identifies KD2 Pro apparent conductivity at20C. That supports a possible convention but does not uniquely identify the field workbook. The [2017 method](https://doi.org/10.1520/GTJ20160027) is identified; full text remains unavailable in this retrieval. Keep C005 unresolved and do not select Tref from cable error. Preserve the completed10/20/30C sensitivities as scenarios, not a confidence interval.

## C055 processing changes support before the C057 lookup

C057 now respects the exact domain of the **configured conductivity relation**. A separate source-level issue remains: rounding raw moisture to0.005 bins changes the configured wet endpoint, sometimes shrinking it and sometimes extending it beyond the workbook. The dry endpoint was already preserved. The table below comes directly from workbook points and the executed configured evaluator.

'''+table[['material','raw_theta_max','configured_curve_max','wet_support_shift','raw_points_outside_configured']].to_markdown(index=False)+'''

Thus the raw sand endpoint is0.3525, while the old configured endpoint is0.3500. The refused wet cohort at0.3680/0.3832 remains outside even the original raw sand curve. This finding neither justifies increasing porosity nor rescuing those cases.

Hypothesis for a bounded corrective step: binning may regularize noisy observations but must not silently extrapolate or discard endpoint support. Preserve the original wet endpoint just as the existing dry endpoint is preserved, retaining interior binning and its unresolved sensitivity. Required tests: original raw extrema accepted, one representable step beyond refused, genuine gaps retained, duplicate endpoints deterministic, material-specific support; quantify changed conductivity and complete matched replay effects before adoption. This is a support correction, not a selection of a lower-MAE curve. Do not edit numerical source until the active Stage1 searches are complete and checkpointed.

## Pierre and characterization

The Wilson source remains depth-specific. Pierre is clay-dominated; shallow density is missing, and one1m bulk-density value does not establish all-depth porosity, retention or hydraulic conductivity. Its measurement-calibration uncertainty remains unresolved. Existing377/845 incompatible sand readings and387 historical clipped values remain preserved. No alternative porosity is fitted and Pierre remains unsupported as a site-characterized coupled cable assessment.

## Scope and next step

This is a source-reconciliation substage, not completion of Stage2. C005, dry-range constitutive identification, temperature-dependent enthalpy adoption and other material uncertainties still require controlled work. The implementation must not be described as exact HYDRUS/Saito or the distinct tank model. Preserve original material curves and all historical reconstructions.
'''
(OUT/'MATERIAL_SOURCE_FINDINGS.md').write_text(text,encoding='utf8')
print('Saved source reconciliation and preregistered endpoint correction; no physics changed.')
