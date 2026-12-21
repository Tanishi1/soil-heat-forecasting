"""Reconcile published bulk porosity with original laboratory-curve support."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
import openpyxl
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.physics import hydro as H
from soilsens.src.assessment import coupled_service as S

def main(a):
    a.out.mkdir(parents=True,exist_ok=True)
    workbook=ROOT/'research/20261217_physics_checkpoint/inputs/Data_CableTestSite_VerschaffelDrefkeetal2021.xlsx'
    w=openpyxl.load_workbook(workbook,read_only=True,data_only=True)
    basic=list(w['Basic Bedding Properties'].values);raw=list(w['TH Bedding Characteristic'].values)
    rows=[];excluded=[]
    for name,column,thermal_column in [('silt',5,5),('sand',6,11),('fbf',7,17),('loam',8,23)]:
        dataset,phi=S._DS[name];rho=float(basic[13][column])*1000.;grain=float(basic[7][column])*1000.
        phi_workbook=float(basic[14][column])/100.;assert abs(phi-phi_workbook)<1e-15
        curves=H.LMT._load_curves(dataset);theta=curves['retention_theta'];psi=curves['retention_psi_m']
        used=(psi<0)&(theta<phi-1e-4)
        thermal=np.array([r[thermal_column]/100. for r in raw[4:] if isinstance(r[thermal_column],(int,float))])
        row=dict(material=name,phi_configured=phi,phi_workbook=phi_workbook,phi_from_bulk_and_grain_density=1.-rho/grain,
            dry_bulk_density_kg_m3=rho,grain_density_kg_m3=grain,
            cs20_J_kgK=float(basic[9][column])*1000.,cs70_J_kgK=float(basic[10][column])*1000.,
            retention_points=len(theta),retention_theta_max=float(theta.max()),retention_above_phi=int((theta>phi).sum()),
            retention_used_by_current_filter=int(used.sum()),retention_excluded_by_current_filter=int((~used).sum()),
            measured_K_points=len(curves['K_theta']),measured_K_above_phi=int((curves['K_theta']>phi).sum()),
            raw_thermal_theta_max=float(thermal.max()),thermal_wet_minus_phi=float(thermal.max()-phi))
        rows.append(row)
        for x,h,keep in zip(theta,psi,used):
            if not keep:excluded.append(dict(material=name,theta=float(x),head_m=float(h),phi=phi,
                reason='Current retention construction retains theta < phi-1e-4; raw source point preserved in dataset'))
    pd.DataFrame(rows).to_csv(a.out/'BULK_VERSUS_CURVE_SUPPORT.csv',index=False)
    pd.DataFrame(excluded).to_csv(a.out/'RETENTION_POINTS_NOT_USED.csv',index=False)
    sourcepaths=[workbook,Path(H.__file__),Path(H.LMT.__file__),Path(S.__file__),Path(__file__)]
    (a.out/'SOURCE_PROVENANCE.json').write_text(json.dumps(dict(
        sources={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sourcepaths},
        primary_paper='https://doi.org/10.3390/en14217189',primary_locations='Table2, section2.1.1 and Figure3',
        workbook_locations='Basic Bedding Properties rows8,10,11,14,15; TH Bedding Characteristic volumetric-water-content percent headers/columns',
        interpretation='Data-consistency diagnostic only. No porosity, measured observation or raw curve changed; do not infer porosity from a measured maximum without saturation/sample-volume evidence.'),indent=2))
    print(pd.DataFrame(rows).to_string(index=False))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);main(p.parse_args())
