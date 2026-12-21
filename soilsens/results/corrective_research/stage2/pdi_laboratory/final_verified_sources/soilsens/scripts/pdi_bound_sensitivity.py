"""Expose optimizer-bound and dry-tail parameter identifiability;no cable fit."""
from pathlib import Path
import argparse,dataclasses,hashlib,json,sys,types
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.experiments.soil import pdi_constitutive_probe as P
from soilsens.scripts.fit_pdi_laboratory import fit
from soilsens.src.physics import hydro as H
base=ROOT/'soilsens/results/corrective_research/stage2/pdi_laboratory'
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,required=True);parser.add_argument('--reuse-retention-fits',type=Path);args=parser.parse_args()
out=args.out;out.mkdir(exist_ok=False)
old=types.ModuleType('pdi_before');sys.modules['pdi_before']=old
exec(compile((base/'model_before_cancellation_fix.py').read_text(),str(base/'model_before_cancellation_fix.py'),'exec'),old.__dict__)
changes=[]
for path in sorted((base/'fits_v1').glob('*_all.json')):
    saved=json.loads(path.read_text());before=old.LabModel(**saved['parameters']);after=P.LabModel(**saved['parameters']);h=np.r_[0.,np.geomspace(1e-7,after.h0,500)]
    changes.append(dict(fit=path.name,max_abs_water_difference=float(abs(after.water(h)-before.water(h)).max()),
        max_abs_relative_capillary_difference=float(abs(after.relative_capillary(h)-before.relative_capillary(h)).max())))
assert max(row['max_abs_water_difference'] for row in changes)<1e-11
pd.DataFrame(changes).to_csv(out/'ALGEBRAIC_IDENTITY_CHECK.csv',index=False)
raw=H.LMT._load_curves('DARM_LOAM');phi=.364;h=-raw['retention_psi_m'];water=raw['retention_theta'];mask=(h>0.)&(h<=P.OVEN_DRY_HEAD_M)&(water<phi-1e-4)
kt=raw['K_theta'];kv=raw['K_m_s'];anchor=int(np.argmax(kt));rows=[];predictions=[]
for lower in [1.001,1.00001,1.0000001]:
    if args.reuse_retention_fits:
        saved=json.loads((args.reuse_retention_fits/f'n_lower_{lower}.json').read_text())
        saved['parameters']['connectivity']=P.LabModel.__dataclass_fields__['connectivity'].default
        m=P.LabModel(**saved['parameters'])
        assert m.phi==phi and abs(m.n-lower)<1e-10
    else:m,saved=fit(phi,'pdi',h[mask],water[mask],n_lower=lower)
    heads=m.inverse(kt);cap=m.relative_capillary(heads);film=m.film(heads);ks=float((kv[anchor]-film[anchor])/cap[anchor]);K=ks*cap+film
    held=np.arange(len(kt))!=anchor;error=np.log10(K[held])-np.log10(kv[held])
    rows.append(dict(n_lower=lower,**dataclasses.asdict(m),K_capillary_scale_m_s=ks,retention_RMSE=float(np.sqrt(np.mean((m.water(h[mask])-water[mask])**2))),
        heldout_log10K_RMSE=float(np.sqrt(np.mean(error**2))),active_bounds=str(saved['active_bounds'])))
    predictions.append(K);(out/f'n_lower_{lower}.json').write_text(json.dumps(saved,indent=2)+'\n')
    print('BOUND',lower,'fit n',m.n,'Kcap_sat',ks,flush=True)
pd.DataFrame(rows).to_csv(out/'LOAM_BOUND_SENSITIVITY.csv',index=False)
summary=dict(max_abs_algebraic_water_change=max(row['max_abs_water_difference'] for row in changes),
    maximum_log10K_prediction_change=float(max(abs(np.log10(k)-np.log10(predictions[0])).max() for k in predictions[1:])),
    capillary_scale_ratio=float(max(r['K_capillary_scale_m_s'] for r in rows)/min(r['K_capillary_scale_m_s'] for r in rows)),
    source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),Path(P.__file__),ROOT/'soilsens/scripts/fit_pdi_laboratory.py']},
    interpretation='Numerical lower bounds are not measured n. Bound-hitting fits and unstable inferred saturated capillary scale cannot establish a physically identified loam model. This remains a laboratory-only alternative,not a production correction.')
(out/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
