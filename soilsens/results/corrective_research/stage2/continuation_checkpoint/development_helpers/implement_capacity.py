from pathlib import Path
import hashlib,json,shutil,sys
root=Path(sys.argv[1]);here=Path(__file__).parent
out=root/'soilsens/results/corrective_research/stage2/enthalpy_capacity'
out.mkdir(exist_ok=True,parents=True)
if (out/'PRE_IMPLEMENTATION_REFERENCE.json').exists():raise SystemExit('Already initialized; inspect existing stage instead of overwriting')
files=['soilsens/src/physics/coupled.py','soilsens/src/assessment/coupled_service.py']
records=[]
for f in files:
 p=root/f;dest=out/'before_sources'/f;dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,dest)
 records.append(dict(path=f,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(out/'PRE_IMPLEMENTATION_REFERENCE.json').write_text(json.dumps(dict(commit='ea1816c0f712fd72acc8ad765ab1e423b37f1983',sources=records,scope='No old simulation/result/model overwritten; optional enthalpy law uses existing measured cs20/cs70 and bulk dry density.'),indent=2)+'\n',encoding='utf8')
(out/'PROTOCOL.md').write_text('''# C029 enthalpy implementation protocol

Hypothesis CAP001: the existing temperature-dependent measured solid heat capacity can be integrated into conservative 2D storage without changing mass/enthalpy reference or heat sources. Use Hs=rho_dry*integral(cs(T)dT)+rho_w*cw*theta*T. Retain measured linear20-70C interpolation and endpoint holding as explicit assumptions. Do not substitute C(T)*T for Hs.

CAP002: constant-cs limit reproduces the fixed-capacity solver; default fixed-reference results remain unchanged. CAP003: isolated heating/cooling, closed coupled phase change, boundaries, rollback and restart retain original local/global guards. CAP004: compare complete electrical runs and recorded material distinctions; retain negative/no-improvement results. Do not fit capacity to temperatures.

First gate: unit/analytical tests plus full suite. Then a short pilot to estimate runtime/storage before matched96+72h sand runs. Full-duration and reference-grid comparisons require new directories and source-bound journals. Existing profiles stay unchanged until applicability and controlled revalidation justify an explicit adoption decision. No GRU retraining.
''',encoding='utf8')
def edit(f,old,new):
 p=root/f;s=p.read_text(encoding='utf8');assert old in s,(f,old[:60]);p.write_text(s.replace(old,new),encoding='utf8',newline='\n')
shutil.copyfile(here/'enthalpy_storage.py',root/'soilsens/src/physics/enthalpy_storage.py')
f=files[0]
edit(f,'from . import hydro as H', 'from . import enthalpy_storage as ES\nfrom . import hydro as H')
edit(f,'liquid_face="harmonic", angular_sectors=None):','liquid_face="harmonic", angular_sectors=None, heat_storage="fixed_reference"):' )
edit(f,'        self.conductivity_convention=conductivity_convention','''        if heat_storage not in ("fixed_reference","integrated_capacity"):
            raise ValueError("Unknown sensible heat-storage formulation")
        self.heat_storage=heat_storage
        self.conductivity_convention=conductivity_convention''')
edit(f,'        if thermal_liquid_gain is not None:self.physical_options','''        if heat_storage=="integrated_capacity":self.physical_options["heat_storage"]=ES.VERSION
        if thermal_liquid_gain is not None:self.physical_options''')
edit(f,'        self.kinds = kinds','''        self.kinds = kinds
        self.ground_materials={name:self.ground & (self.th.mat==name) for name in set(self.th.mat[self.ground].tolist())}''')
edit(f,'            cc += H.RHO_W*H.C_W*np.maximum(theta[sel]-self.hy.phi[sel],0.)','''            if self.heat_storage=="integrated_capacity" and hasattr(th,"T"):
                cc=np.broadcast_to(R.heat_capacity(mats[nm],theta[sel],th.T_field()[sel]),theta[sel].shape).copy()
            else:cc += H.RHO_W*H.C_W*np.maximum(theta[sel]-self.hy.phi[sel],0.)''')
edit(f,'            C=self._capacity_field(theta)\n            update=np.divide(energy-hy.vapour_enthalpy(theta,T),C,out=T.copy(),where=hy.active)', '''            if self.heat_storage=="integrated_capacity":
                C=ES.capacity(self,theta,T)
                update=T+np.divide(energy-hy.vapour_enthalpy(theta,T)-ES.density(self,theta,T),C,out=np.zeros_like(T),where=hy.active)
            else:
                C=self._capacity_field(theta)
                update=np.divide(energy-hy.vapour_enthalpy(theta,T),C,out=T.copy(),where=hy.active)''')
edit(f,'        error=(self.th.Cv*T+hy.vapour_enthalpy(theta,T))-energy', '''        sensible=ES.density(self,theta,T) if self.heat_storage=="integrated_capacity" else self.th.Cv*T
        error=(sensible+hy.vapour_enthalpy(theta,T))-energy''')
edit(f,'        E_before=float((C_before*T_before)[th.free].sum())+float((Hv_before*self.hy.V)[self.hy.active].sum())','''        sensible_before=ES.energy_and_capacity(self,T_before)[0] if self.heat_storage=="integrated_capacity" else C_before*T_before
        E_before=float(sensible_before[th.free].sum())+float((Hv_before*self.hy.V)[self.hy.active].sum())''')
edit(f,'        th.thermal_step(I,t_old,t_new,dt_s,picard=40,C_prev=C_before,S_extra=extra)','''        if self.heat_storage=="integrated_capacity":
            ES.thermal_step(self,I,t_old,t_new,dt_s,sensible_before,extra,picard=40)
        else:th.thermal_step(I,t_old,t_new,dt_s,picard=40,C_prev=C_before,S_extra=extra)''')
edit(f,'        before_vector=C_before*T_before','        before_vector=sensible_before.copy()')
edit(f,'            energy=th.Cv*th.T_field()+self.hy.vapour_enthalpy(self.hy.theta,T_old)','''            sensible=ES.density(self,self.hy.theta,th.T_field()) if self.heat_storage=="integrated_capacity" else th.Cv*th.T_field()
            energy=sensible+self.hy.vapour_enthalpy(self.hy.theta,T_old)''')
edit(f,'        E_after=float((th.C*th.T)[th.free].sum())+float((Hv_after*self.hy.V)[self.hy.active].sum())\n        after_vector=th.C*th.T','''        if self.heat_storage=="integrated_capacity":self._apply_props(self.hy.theta)
        sensible_after=ES.energy_and_capacity(self,th.T)[0] if self.heat_storage=="integrated_capacity" else th.C*th.T
        E_after=float(sensible_after[th.free].sum())+float((Hv_after*self.hy.V)[self.hy.active].sum())
        after_vector=sensible_after.copy()''')
f=files[1]
edit(f,'_LOADED_PHYSICS_SOURCE_SHA256={', 'from ..physics import enthalpy_storage as _enthalpy\n_LOADED_PHYSICS_SOURCE_SHA256={')
edit(f,'_integral.__file__,_angular.__file__)', '_integral.__file__,_angular.__file__,_enthalpy.__file__)')
edit(f,'moisture_policy="strict", initial_time_h=None):','moisture_policy="strict", initial_time_h=None, heat_storage="fixed_reference"):')
edit(f,'liquid_face=liquid_face,angular_sectors=angular_sectors)', 'liquid_face=liquid_face,angular_sectors=angular_sectors,heat_storage=heat_storage)')
edit(f,'"angular_sectors", "moisture_policy")}', '"angular_sectors", "moisture_policy", "heat_storage")}')
with (root/'.gitattributes').open('a',encoding='utf8',newline='\n') as s:s.write('soilsens/src/physics/enthalpy_storage.py -text whitespace=cr-at-eol\n')
print('Optional conservative variable-capacity formulation implemented; existing default profiles unchanged')
