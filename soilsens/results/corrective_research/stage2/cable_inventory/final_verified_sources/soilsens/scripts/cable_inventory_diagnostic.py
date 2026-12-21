"""Frozen catalogue facts and configured inventories; no mass-error fitting."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.physics import cable_construction as CC,environment as E
from soilsens.src.assessment import coupled_service as S
out=ROOT/'soilsens/results/corrective_research/stage2/cable_inventory/source_review'
# Factual Copper Weight column, frozen visually reviewed Table1. These weights
# are not used to tune any model parameter or identify conductor-only mass.
weights={'2':275.,'1':328.,'1/0':401.,'2/0':486.,'3/0':597.,'4/0':739.,'250':860.,'350':1178.,'500':1653.,'600':1963.,'750':2441.,'1000':3219.}
t=np.array([-96.,72.]);env=E.Environment(t,np.full((5,2),20.),np.full((5,2),.12),np.zeros(2),'fixed_reference')
rows=[];facts=[]
catalogue=S.INS.catalogue();selected=catalogue[catalogue.cable_id.isin(S.INS.supported_cables())]
for _,r in selected.iterrows():
    size=str(r.conductor_size_awg_kcmil);facts.append(dict(cable_id=r.cable_id,size=size,copper_weight_lb_kft=weights[size],
        copper_weight_kg_m=weights[size]*.45359237/304.8,conductor_od_mm=r.conductor_od_mm,
        scope='Manufacturer total Copper Weight header, not a separately measured conductor mass. Nominal dimensions/tolerances.'))
for cable_id in [None]+list(selected.cable_id):
    size='350' if cable_id is None else str(selected[selected.cable_id==cable_id].iloc[0].conductor_size_awg_kcmil)
    for storage in CC.STORAGE_BASES:
        for layers in CC.LAYER_MODELS:
            cfg,_=S.build_case(env,arrangement='single_direct',backfill_material='sand_bed',cable_id=cable_id,
                conductor_capacity_basis=storage,cable_layer_model=layers)
            data=CC.inventory(cfg)['SW350'];ct=cfg['cable_types']['SW350'];Cv=S.C.R.val(cfg['materials']['copper']['heat_capacity']['Cv_J_per_m3K'])
            metal_equivalent=data['conductor_capacity_J_per_mK']/Cv+sum(x['area_m2'] for x in data['layers'] if x['material']=='copper')
            rows.append(dict(cable_id=cable_id or 'PG&E_frozen_350_reference',size=size,storage=storage,layer_model=layers,
                conductor_envelope_m2=data['conductor_envelope_area_m2'],nominal_area_m2=data['nominal_conductor_area_m2'],
                nominal_fill=data['nominal_to_envelope_ratio'],conductor_C_J_mK=data['conductor_capacity_J_per_mK'],
                cable_C_J_mK=data['total_cable_capacity_J_per_mK'],shell_R_K_m_W=data['nonconductor_layer_resistance_K_m_per_W'],
                configured_metal_equivalent_area_m2=metal_equivalent,diagnostic_mass_at_existing_8960_kg_m3=metal_equivalent*8960.,
                frozen_catalogue_copper_mass_kg_m=weights[size]*.45359237/304.8,
                scope='Nominal-metal and continuous-annulus alternatives.8960 density is the pre-existing copper assumption, used only for a consistency diagnostic. No catalogue mass fit.'))
pd.DataFrame(facts).to_csv(out/'FROZEN_CATALOGUE_COPPER_WEIGHT_FACTS.csv',index=False)
pd.DataFrame(rows).to_csv(out/'CONFIGURED_INVENTORIES.csv',index=False)
(out/'DIAGNOSTIC_BINDINGS.json').write_text(json.dumps(dict(runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    catalogue_sha256=hashlib.sha256((S.INS.DATASET/'02_Electricity_and_Cables/Cable_Catalogue.csv').read_bytes()).hexdigest(),
    construction_source_sha256=hashlib.sha256(Path(CC.__file__).read_bytes()).hexdigest(),
    source_pdf_binding='FROZEN_SOURCE.json',evaluated_configurations=len(rows),
    interpretation='Area ratio is a geometric inventory comparison, not a measured fill fraction or strand-lay correction. Copper Weight consistency does not identify each component or validate thermal capacity.'),indent=2))
print(pd.DataFrame(rows).query("cable_id=='PG&E_frozen_350_reference'")[['storage','layer_model','nominal_fill','conductor_C_J_mK','cable_C_J_mK','shell_R_K_m_W','diagnostic_mass_at_existing_8960_kg_m3','frozen_catalogue_copper_mass_kg_m']].to_string(index=False))
