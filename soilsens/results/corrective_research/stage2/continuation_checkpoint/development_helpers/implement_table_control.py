"""Expose existing constitutive-table resolution; keep default600."""
from pathlib import Path
import hashlib,json
root=Path.cwd();out=root/'soilsens/results/corrective_research/stage2/constitutive_resolution/control_sources';out.mkdir(parents=True,exist_ok=True)
files=['soilsens/src/physics/hydro.py','soilsens/src/assessment/coupled_service.py','soilsens/src/assessment/physics_profiles.py'];before={}
for rel in files:
    p=root/rel;dest=out/'before'/rel;dest.parent.mkdir(parents=True,exist_ok=True)
    assert not dest.exists();dest.write_bytes(p.read_bytes());before[rel]=hashlib.sha256(p.read_bytes()).hexdigest()
def edit(rel,changes):
    p=root/rel;s=p.read_bytes().decode();nl='\r\n' if '\r\n' in s else '\n'
    for old,new in changes:
        old=old.replace('\n',nl);new=new.replace('\n',nl);assert s.count(old)==1,old;s=s.replace(old,new)
    p.write_bytes(s.encode())
edit(files[0],[('        from scipy.optimize import least_squares\n        self.liquid_viscosity=',
'''        from scipy.optimize import least_squares
        if isinstance(n_tab,(bool,np.bool_)) or not isinstance(n_tab,(int,np.integer)) or n_tab<2:
            raise ValueError("Hydraulic table needs an integer n_tab >=2")
        self.table_nodes=int(n_tab)
        self.liquid_viscosity=''')])
edit(files[1],[('initial_time_h=None, heat_storage="fixed_reference"):', 'initial_time_h=None, heat_storage="fixed_reference", hydraulic_table_nodes=600):'),
 ('    names = set(hmap.values())','''    if isinstance(hydraulic_table_nodes,(bool,np.bool_)) or not isinstance(hydraulic_table_nodes,(int,np.integer)) or hydraulic_table_nodes<2:
        raise ValueError("hydraulic_table_nodes must be an integer >=2")
    names = set(hmap.values())'''),
 ('liquid_viscosity=liquid_viscosity,stefan=stefan,dry_endpoint_head_m=dry_endpoint_head_m) for n in names}',
  'liquid_viscosity=liquid_viscosity,stefan=stefan,dry_endpoint_head_m=dry_endpoint_head_m,n_tab=int(hydraulic_table_nodes)) for n in names}'),
 ('"moisture_policy", "heat_storage")}', '"moisture_policy", "heat_storage", "hydraulic_table_nodes")}'),
 ('        out["active_hydraulic_materials"]=active_hydraulic_names',
  '        out["active_hydraulic_materials"]=active_hydraulic_names\n        out["hydraulic_tables"]={n:dict(requested_nodes=m.table_nodes,total_nodes=len(m.th_tab)) for n,m in mdl.hmat.items()}')])
edit(files[2],[("heat_storage='fixed_reference',moisture_policy=", "heat_storage='fixed_reference',hydraulic_table_nodes=600,moisture_policy="),
 ("        elif key=='angular_sectors':", """        elif key=='hydraulic_table_nodes':
            if isinstance(value,bool) or not isinstance(value,int) or value<base['hydraulic_table_nodes']:raise ValueError('Profile hydraulic table may only be refined; use explicit options for coarser diagnostics')
        elif key=='angular_sectors':""")])
(out/'SOURCE_CHANGE.json').write_text(json.dumps(dict(before=before,after={rel:hashlib.sha256((root/rel).read_bytes()).hexdigest() for rel in files},
    change='Expose n_tab through assessment; validate node count; report table sizes. Default600 and numerical formulas unchanged.'),indent=2))
print('EXPOSED hydraulic_table_nodes; default600 unchanged')
