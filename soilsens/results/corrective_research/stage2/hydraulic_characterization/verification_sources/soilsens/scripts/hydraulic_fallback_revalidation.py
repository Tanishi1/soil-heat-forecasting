"""Capture/verify exact active-material identity around removal of missing-K fallback."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.physics import hydro as H

def main(a):
    a.out.mkdir(parents=True,exist_ok=True);archive=a.out/'BEFORE_TABLES.npz'
    mats={'sand':('DARM_SAND',.391),'silt':('DARM_SILT',.356),'loam':('DARM_LOAM',.364),'fbf':('DARM_FBF',.404)}
    arrays={};metadata={}
    for name,(dataset,phi) in mats.items():
        for law in ['baseline','cass_dry_tail']:
            m=H.HydraulicMaterial(name,dataset,phi) if law=='baseline' else H.CassSaitoMaterial(name,dataset,phi,clay_fraction=.01,dry_endpoint_head_m=-1e5)
            for key in ['th_tab','psi_tab','K_tab','C_tab','dK_tab']:arrays[name+'_'+law+'_'+key]=getattr(m,key)
            metadata[name+'_'+law]=dict(measured_K_range=m.measured_K_range,vg_alpha=m.vg_alpha,vg_n=m.vg_n,fit_rms=m.fit_rms_log10_suction)
    source=Path(H.__file__);digest=hashlib.sha256(source.read_bytes()).hexdigest()
    if a.capture:
        if archive.exists():raise ValueError('Preserve existing before snapshot')
        np.savez_compressed(archive,**arrays)
        (a.out/'BEFORE_SOURCE.py').write_bytes(source.read_bytes())
        (a.out/'BEFORE_METADATA.json').write_text(json.dumps(dict(source_sha256=digest,materials=metadata),indent=2))
        print('CAPTURED',len(arrays),'arrays')
    else:
        with np.load(archive) as z:
            assert set(z.files)==set(arrays)
            checks={key:bool(np.array_equal(z[key],value)) for key,value in arrays.items()}
        before=json.loads((a.out/'BEFORE_METADATA.json').read_text());assert before['materials']==json.loads(json.dumps(metadata))
        assert all(checks.values()),checks
        result=dict(checked_arrays=len(checks),all_bitwise_identical=True,checks=checks,after_source_sha256=digest,
            before_source_sha256=before['source_sha256'],materials=metadata,
            scope='All four active measured materials, original and Cass dry-tail configurations. This missing-data correction does not change their transport. Cass clay .01 for non-sand is a mathematical control, not recommended material characterization.')
        (a.out/'ACTIVE_MATERIAL_IDENTITY.json').write_text(json.dumps(result,indent=2));print('VERIFIED',len(checks),'exactly identical arrays')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--capture',action='store_true');main(p.parse_args())
