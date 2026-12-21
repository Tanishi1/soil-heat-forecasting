"""Refuse repeated construction transforms; prove accepted single passes unchanged."""
from pathlib import Path
import ast,hashlib,json,runpy,shutil,sys
ROOT=Path.cwd();base=ROOT/'soilsens/results/corrective_research/stage2/cable_inventory'
for directory in ['finer1mm64_base_v1','finer1mm64_both_v1']:
    assert json.loads((base/directory/'LIVE_STATUS.json').read_text())['successful']==1,'Finish numerical workers before editing their source'
p=ROOT/'soilsens/src/physics/cable_construction.py';before=p.read_bytes();s=before.decode()
old="        conductor=ct['conductor'];original_ref=conductor['material_ref'];material=result['materials'][original_ref]"
new="""        conductor=ct['conductor'];original_ref=conductor['material_ref'];material=result['materials'][original_ref]
        if '_nominal_capacity_' in original_ref or any(x['name']=='screen_copper_tape' for x in ct['layers']):
            raise ValueError('Construction alternative already applied;start from a pristine configuration')"""
assert s.count(old)==1
nl='\r\n' if '\r\n' in s else '\n'
s=s.replace(old,new.replace('\n',nl))
definition="def configure(cfg,*,conductor_capacity_basis='envelope',cable_layer_model='legacy_polymer'):"
assert s.count(definition)==1
s=s.replace(definition,definition+nl+'    """Apply once to a pristine configuration;the default is identity,not reset."""',1)
proof=base/'final_contract';proof.mkdir(exist_ok=True);(proof/'construction_before_repeat_guard.py').write_bytes(before);p.write_bytes(s.encode())
p=ROOT/'soilsens/tests/test_cable_inventory.py';p.write_text(p.read_text()+'''\n\ndef test_configuration_alternatives_refuse_reapplication():
    _,cfg,_=case()
    for options in [dict(conductor_capacity_basis='nominal_metal'),dict(cable_layer_model='catalogue_copper_tape'),
        dict(conductor_capacity_basis='nominal_metal',cable_layer_model='catalogue_copper_tape')]:
        once=CC.configure(cfg,**options)
        assert CC.configure(once) is once
        with pytest.raises(ValueError,match='already applied'):CC.configure(once,**options)
''')
sys.path.insert(0,str(ROOT));from soilsens.src.physics import cable_construction as current
previous=runpy.run_path(str(proof/'construction_before_repeat_guard.py'))
cfg=json.loads((base/'full_screening_v1/constant_base/request.json').read_text())['config'];checks=[]
for storage in current.STORAGE_BASES:
    for layers in current.LAYER_MODELS:
        kw=dict(conductor_capacity_basis=storage,cable_layer_model=layers)
        old=previous['configure'](cfg,**kw);new=current.configure(cfg,**kw)
        assert old==new and previous['inventory'](old)==current.inventory(new)
        checks.append(dict(**kw,single_pass_config_identical=True,reported_inventory_identical=True))
(proof/'GUARD_REVALIDATION.json').write_text(json.dumps(dict(checks=checks,
    before_sha256=hashlib.sha256(before).hexdigest(),after_sha256=hashlib.sha256((ROOT/'soilsens/src/physics/cable_construction.py').read_bytes()).hexdigest(),
    meaning='Accepted runs use fresh configurations;single-pass outputs are exactly identical. Repeated transformations now explicitly refuse. Default remains identity rather than a reset.'),indent=2))
print('GUARDED reapplication;all4 single-pass configurations and inventories exactly unchanged')
