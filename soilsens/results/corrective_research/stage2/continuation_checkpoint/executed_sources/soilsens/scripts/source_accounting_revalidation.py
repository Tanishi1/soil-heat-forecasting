"""Prove additive characterization diagnostics preserve80 material arrays."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.physics import hydro as H

def main(a):
    a.out.mkdir(parents=True,exist_ok=True);arrays={}
    for name,ds,phi in [('sand','DARM_SAND',.391),('silt','DARM_SILT',.356),('loam','DARM_LOAM',.364),('fbf','DARM_FBF',.404)]:
        for n in [600,2400]:
            for law in ['baseline','cass_dry']:
                m=H.HydraulicMaterial(name,ds,phi,n_tab=n) if law=='baseline' else H.CassSaitoMaterial(name,ds,phi,n_tab=n,clay_fraction=.01,dry_endpoint_head_m=-1e5)
                for key in ['th_tab','psi_tab','K_tab','C_tab','dK_tab']:arrays[f'{name}_{n}_{law}_{key}']=getattr(m,key)
    table=a.out/'BEFORE_TABLES.npz';source=hashlib.sha256(Path(H.__file__).read_bytes()).hexdigest()
    if a.capture:
        assert not table.exists();np.savez_compressed(table,**arrays)
        (a.out/'BEFORE_NUMERICAL_SOURCE.json').write_text(json.dumps(dict(hydro_sha256=source,array_count=len(arrays))))
    else:
        with np.load(table) as z:checks={key:bool(np.array_equal(z[key],value)) for key,value in arrays.items()}
        assert all(checks.values())
        (a.out/'NUMERICAL_IDENTITY.json').write_text(json.dumps(dict(arrays=len(checks),all_bitwise_identical=True,
            hydro_sha256=source,checks=checks,scope='Four materials,600/2400 nodes, baseline/Cass dry-tail mathematical controls; not a non-sand Cass material recommendation.'),indent=2))
    print('MATERIAL_ARRAYS',len(arrays),'captured' if a.capture else 'exactly identical')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--capture',action='store_true');main(p.parse_args())
