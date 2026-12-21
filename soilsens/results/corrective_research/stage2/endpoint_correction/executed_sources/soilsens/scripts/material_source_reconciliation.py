"""Focused source reconciliation for C001-C005/C055-C057; no parameter fitting."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
import pandas as pd
import openpyxl
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.assessment import coupled_service as S
from soilsens.src.physics import installation as I
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
workbook=ROOT/'research/20261217_physics_checkpoint/inputs/Data_CableTestSite_VerschaffelDrefkeetal2021.xlsx'
original=Path(r'C:/Users/jtani/.gemini/antigravity/scratch/ampacity/data/Data_CableTestSite_VerschaffelDrefkeetal2021.xlsx')
w=openpyxl.load_workbook(workbook,read_only=True,data_only=True)
sheet=w['TH Bedding Characteristic'];rows=list(sheet.iter_rows(values_only=True));records=[]
for name,start in [('silt',1),('sand',7),('fbf',13),('loam',19)]:
    ds,phi=S._DS[name];raw=np.array([[r[start+4]/100.,r[start+5]] for r in rows[4:] if isinstance(r[start+4],(int,float)) and isinstance(r[start+5],(int,float))],float)
    xs,ys=I.R.measured_curve(ds)
    inside=(raw[:,0]>=xs[0])&(raw[:,0]<=xs[-1]);pred=np.interp(raw[inside,0],xs,ys);error=pred-raw[inside,1]
    records.append(dict(material=name,dataset_id=ds,measured_field_porosity=phi,n_raw=len(raw),
        raw_theta_min=raw[:,0].min(),raw_theta_max=raw[:,0].max(),configured_curve_min=xs[0],configured_curve_max=xs[-1],
        wet_support_shift=xs[-1]-raw[:,0].max(),raw_points_outside_configured=int((~inside).sum()),
        configured_points=len(xs),within_support_raw_comparison_MAE_W_mK=np.abs(error).mean(),within_support_raw_comparison_max_error_W_mK=np.abs(error).max(),
        raw_curve_samples_above_field_porosity=int((raw[:,0]>phi).sum()),
        scope='Comparison with binned median configured curve; raw samples are not independent specimens. Error includes measured variation and processing, not a calibrated uncertainty interval.'))
    pd.DataFrame(raw,columns=['raw_theta','raw_k_W_mK']).to_csv(a.out/f'{name}_raw_thermal_curve.csv',index=False)
pd.DataFrame(records).to_csv(a.out/'RAW_VS_CONFIGURED_THERMAL_SUPPORT.csv',index=False)
wilson_path=ROOT/'results/02_soil_properties/wilson/wilson_T1_tidy.csv';wilson=pd.read_csv(wilson_path)
pierre=wilson[(wilson.state=='SD')&wilson.wname.str.contains('Pierre',case=False)].iloc[0]
depths=['0.05','0.1','0.2','0.5','1.0'];soil=[]
for d in depths:
    soil.append(dict(depth_m=float(d),clay_pct=pierre['clay_'+d],sand_pct=pierre['sand_'+d],silt_pct=pierre['silt_'+d],
        bulk_density_g_cm3=None if pd.isna(pierre['bd_'+d]) else float(pierre['bd_'+d]),
        nominal_porosity_if_rhos2650=None if pd.isna(pierre['bd_'+d]) else 1.-float(pierre['bd_'+d])/2.65,
        interpretation='Particle density assumption is not a measured site porosity; no hydraulic curve or sensor calibration inferred.'))
metadata=dict(workbook_sha256=sha(workbook),original_workbook_sha256=sha(original) if original.exists() else None,
    original_matches=original.exists() and sha(original)==sha(workbook),workbook_sheets=[s.title for s in w],
    thermal_header_rows=[[str(v) if v is not None else None for v in row] for row in rows[:4]],
    field_curve_measurement_temperature_C=None,
    temperature_evidence='No conductivity measurement temperature in TH header or Basic Bedding Properties thermal-conductivity rows. Basic heat-capacity rows at20/70C do not establish conductivity temperature.',
    related_tank_primary_source=dict(doi='10.1002/vzj2.20173',section='2.2.3; Table1; Eq31',measurement='KD2 Pro apparent conductivity at20C in that distinct tank study',
        transfer_scope='Independent support for the convention and a plausible20C scenario, not proof of temperature of this workbook.'),
    method_primary_source=dict(doi='10.1520/GTJ20160027',status='Method cited by field paper; full methods not accessible from current retrieval. No unsupported temperature attribution.'),
    wilson_source_sha256=sha(wilson_path),pierre_depth_properties=soil,
    pierre_disposition='Unsupported for site-specific coupled cable assessment. Hypothetical installations need separately explicit material/environment compatibility. Do not enlarge porosity, remap to Darmstadt loam, or clip observations.',
    numerical_interpretation='C057 repair covers the exact domain of the configured conductivity relation. C055 binning changes that relation relative to original workbook endpoints; these are separate issues.',
    sources={str(Path(m.__file__).relative_to(ROOT)):sha(Path(m.__file__)) for m in [I,I.R,S]})
(a.out/'MATERIAL_SOURCE_RECONCILIATION.json').write_text(json.dumps(metadata,indent=2)+'\n',encoding='utf8')
print(pd.DataFrame(records).to_string(index=False))
