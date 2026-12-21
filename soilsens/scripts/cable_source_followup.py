"""Source applicability and literature leads, not unverified property adoption."""
from pathlib import Path
import hashlib,json,math,sys
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.physics import cable_construction as CC
from soilsens.src.assessment import coupled_service as S
base=ROOT/'soilsens/results/corrective_research/stage2/cable_inventory';out=base/'source_review'
paths=[ROOT/'soilsens/results/darmstadt/correction_20261217/transfer_sf/sf_V_sand_corr_config.json',
    ROOT/'soilsens/results/darmstadt/resumed_20261217/transaction_verified_cass6/sand_reconciled_liquid_vapour_config.json']
cases=[('Darmstadt_schema_example',S.INS.MX.darmstadt_trefoil(),None),('Darmstadt_multicore_example',S.INS.MX.darmstadt_lv(),None)]
for p in paths:
    if p.exists():cases.append((p.parent.name+'/'+p.name,json.loads(p.read_text()),p))
rows=[]
for label,cfg,path in cases:
    for name in sorted({c['cable_type'] for c in cfg['cables']}):
        ct=cfg['cable_types'][name];a=float(ct['conductor']['area_m2']['value']);r=float(ct['layers'][0]['r_inner_m']['value'])
        row=dict(source=label,cable_type=name,construction=ct['construction'],n_conductors=ct['n_conductors'],nominal_area_m2=a,
            circular_envelope_m2=math.pi*r*r,scope='Template/reconstruction input audit only,no new experimental validation',
            config_sha256=hashlib.sha256(path.read_bytes()).hexdigest() if path else None)
        for key,options in [('nominal',dict(conductor_capacity_basis='nominal_metal')),('tape',dict(cable_layer_model='catalogue_copper_tape'))]:
            try:CC.configure(cfg,**options);row[key+'_applicability']='supported configuration transform;not a validated property assignment'
            except ValueError as error:row[key+'_applicability']='REFUSED: '+str(error)
        rows.append(row)
pd.DataFrame(rows).to_csv(out/'DARMSTADT_APPLICABILITY.csv',index=False)
literature=Path(r'C:/Users/jtani/Documents/Codex/2026-12-17/c-users-jtani-gemini-antigravity-scratch/stage2_cable_inventory/literature')
record=dict(primary_thesis=json.loads((literature/'REQUESTS_RETRIEVAL.json').read_text()),
    primary_title='Constantin Balzer(2020),Calculation of ampacity ratings of power cable systems by the use of thermal quadrupoles under consideration of soil properties',
    reviewed_pages=dict(reference_temperature='printed75,PDF95,section6.4.6',evaporation_method='printed80,PDF100,section7.1'),
    outcome='20C here is an undisturbed rating reference,not an identification of the field workbook thermal measurement temperature. C005 remains unresolved;no measurement temperature was inferred from this passage.',
    polymer_lead=dict(url='https://www.cableizer.com/documentation/sigma_i/',reported_reference='IEC60853-2 Ed1.0',
        secondary_values_J_m3K=dict(EPR=2e6,PVC=1.7e6,XLPE=2.4e6),
        disposition='Secondary documentation only;not a measurement of Southwire polymers or independently checked primary table. Current representative values remain unchanged;verify primary standard/product evidence before adoption.'),
    full_method='GTJ20160027 original method full text not obtained in this follow-up. No new constitutive formulation adopted.')
(out/'LITERATURE_FOLLOWUP.json').write_text(json.dumps(record,indent=2)+'\n')
print(pd.DataFrame(rows)[['source','cable_type','nominal_applicability','tape_applicability']].to_string(index=False))
