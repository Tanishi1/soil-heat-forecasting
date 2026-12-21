"""C016 removes only the hidden missing-data scale; no material fitting."""
from pathlib import Path
import shutil
root=Path.cwd();p=root/'soilsens/src/physics/hydro.py';raw=p.read_bytes();s=raw.decode();nl='\r\n' if '\r\n' in s else '\n'
def change(old,new):
    global s
    old=old.replace('\n',nl);new=new.replace('\n',nl)
    assert s.count(old)==1,old[:100]
    s=s.replace(old,new)
change('stefan=False, pressure_Pa=101325., mobility_reference_C=20.):','stefan=False, pressure_Pa=101325., mobility_reference_C=20., K_s_source=None):')
change('        curves = LMT._load_curves(dataset_id)\n        r_th, r_psi',
'''        curves = LMT._load_curves(dataset_id)
        has_measured_K = "K_theta" in curves and len(curves["K_theta"]) > 0
        if not has_measured_K:
            try:
                valid_Ks = K_s is not None and not isinstance(K_s,(bool,np.bool_)) and np.isfinite(float(K_s)) and float(K_s)>0.
            except (TypeError,ValueError):
                valid_Ks = False
            if not valid_Ks:
                raise ValueError("Missing measured hydraulic conductivity: provide a finite positive K_s [m/s] and K_s_source; no generic fallback")
            if not isinstance(K_s_source,str) or not K_s_source.strip():
                raise ValueError("Missing measured hydraulic conductivity: explicit K_s_source provenance required")
        r_th, r_psi''')
change('        if "K_theta" in curves and len(curves["K_theta"]):','        if has_measured_K:')
change('            Ks = K_s or 1e-6','            Ks = float(K_s)')
change('        if self.liquid_viscosity:self.assumptions["liquid_viscosity"]=',
'''        if not has_measured_K:
            self.assumptions["K_range"] = (f"No measured K: explicit K_s={float(K_s)} m/s; source={K_s_source.strip()}; "
                "retention-derived Mualem-van Genuchten relation; not measured conductivity or identified dry-film transport")
        if self.liquid_viscosity:self.assumptions["liquid_viscosity"]=''')
p.write_bytes(s.encode())
source=root/'soilsens/results/corrective_research/stage2/hydraulic_characterization'
(source/'AFTER_SOURCE.py').write_bytes(p.read_bytes())
workspace=Path(__file__).resolve().parent
shutil.copyfile(workspace/'test_hydraulic_characterization.py',root/'soilsens/tests/test_hydraulic_characterization.py')
p=root/'.gitattributes';s=p.read_text()
for rel in ['soilsens/src/physics/hydro.py','soilsens/tests/test_hydraulic_characterization.py','soilsens/scripts/hydraulic_fallback_revalidation.py']:
    s+=rel+' -text whitespace=cr-at-eol\n'
p.write_text(s)
print('IMPLEMENTED C016; existing measured branch arithmetic unchanged')
