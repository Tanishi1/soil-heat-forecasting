"""Expose raw retention/porosity incompatibility without changing a curve."""
from pathlib import Path
import hashlib,json
root=Path.cwd();base=root/'soilsens/results/corrective_research/stage2/material_support_consistency/source_accounting';base.mkdir(parents=True,exist_ok=True)
full=root/'soilsens/results/corrective_research/stage2/constitutive_resolution/full_v1/LIVE_STATUS.json'
assert json.loads(full.read_text())==dict(requested=9,successful=9,terminal=9),'Finish the source-bound numerical worker first'
paths=['soilsens/src/physics/hydro.py','soilsens/src/assessment/coupled_service.py'];before={}
for rel in paths:
    p=root/rel;dest=base/'before'/rel;dest.parent.mkdir(parents=True,exist_ok=True);assert not dest.exists()
    dest.write_bytes(p.read_bytes());before[rel]=hashlib.sha256(p.read_bytes()).hexdigest()
def edit(rel,changes):
    p=root/rel;s=p.read_bytes().decode();nl='\r\n' if '\r\n' in s else '\n'
    for old,new in changes:
        old=old.replace('\n',nl);new=new.replace('\n',nl);assert s.count(old)==1,old;s=s.replace(old,new)
    p.write_bytes(s.encode())
edit(paths[0],[('        sel = (r_psi < 0) & (r_th < self.theta_s - 1e-4)\n        order =',
'''        sel = (r_psi < 0) & (r_th < self.theta_s - 1e-4)
        # Accounting only: never alter raw observations or infer porosity from
        # a laboratory maximum. Published bulk and curve supports can differ.
        self.characterization = dict(version="raw_curve_porosity_accounting_v1",dataset_id=dataset_id,
            assigned_porosity=self.theta_s,raw_retention_points=int(len(r_th)),
            raw_retention_theta_max=float(np.max(r_th)),raw_retention_above_porosity=int(np.sum(r_th>self.theta_s)),
            retained_by_porosity_filter=int(np.sum(sel)),excluded_by_porosity_filter=int(np.sum(~sel)),
            retention_filter_upper_theta=self.theta_s-1e-4,
            measured_K_above_porosity=int(np.sum(np.asarray(curves.get("K_theta",[]))>self.theta_s)))
        order ='''),
 ('"theta_s": "published Darmstadt porosity (V4 section 16.7)",',
  '"theta_s": f"Assigned porosity={self.theta_s}; caller must establish measured or scenario provenance",'),
 ('        if not has_measured_K:\n            self.assumptions["K_range"] =',
'''        self.assumptions["retention_source_filter"] = (f"Uses {int(np.sum(sel))}/{len(r_th)} raw retention points before duplicate/envelope/smoothing steps; "
            f"retains head<0 and theta<{self.theta_s-1e-4}; raw source points are preserved, not repaired")
        if self.characterization["raw_retention_above_porosity"]:
            self.assumptions["porosity_curve_mismatch"] = "Raw laboratory retention exceeds assigned bulk porosity; sample density/calibration provenance unresolved; no porosity inflation"
        if not has_measured_K:
            self.assumptions["K_range"] =''')])
edit(paths[1],[('        _HCACHE[key] = factory(name, ds, ths, **kw)\n    return _HCACHE[key]',
'''        _HCACHE[key] = factory(name, ds, ths, **kw)
        _HCACHE[key].assumptions["theta_s"] = f"Darmstadt Table2/workbook bulk porosity={ths} for {ds}; not a universal station-soil bound"
    return _HCACHE[key]'''),
 ('        out["hydraulic_assumptions"] = {n: m.assumptions for n, m in mdl.hmat.items()}',
  '        out["hydraulic_assumptions"] = {n: m.assumptions for n, m in mdl.hmat.items()}\n        out["hydraulic_characterization"] = {n:dict(m.characterization) for n,m in mdl.hmat.items()}')])
(base/'SOURCE_CHANGE.json').write_text(json.dumps(dict(before=before,after={rel:hashlib.sha256((root/rel).read_bytes()).hexdigest() for rel in paths},
    scope='Additive source accounting/provenance only. Retention filter, numerical arrays, material values and guards unchanged.'),indent=2))
print('EXPOSED source/porosity accounting; numerical formulas unchanged')
