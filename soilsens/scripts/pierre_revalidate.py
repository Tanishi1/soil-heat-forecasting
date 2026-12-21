"""Reproduce the Pierre assignment refusal without changing observations."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.data import loader
from soilsens.src.physics import environment as E
from soilsens.src.assessment import coupled_service as S
out=ROOT/'soilsens/results/corrective_research/stage2/pierre';out.mkdir(parents=True,exist_ok=True)
issue=pd.Timestamp('2020-08-23 08:00:00');station='SD_Pierre_24_S'
df=loader.load_station_all_years(station);window=df.loc[issue-pd.Timedelta(hours=96):issue+pd.Timedelta(hours=72)]
theta=window[[f'SM_{d}cm' for d in loader.DEPTHS_CM]].to_numpy().T.copy()
env=E.Environment(np.arange(-96.,73.),window[[f'ST_{d}cm' for d in loader.DEPTHS_CM]].to_numpy().T,theta.copy(),np.nan_to_num(window.P_mm),'observed_future')
material=S.hyd('sand',vapour_model='cass_saito',clay_fraction=.01,dry_endpoint_head_m=-1e5)
try:E.validate_material_environment(env,material);refusal=None
except E.MaterialEnvironmentIncompatible as e:refusal=str(e)
counterfactual=np.clip(theta,material.theta_r+.0003,material.theta_s-.0003)
above=(theta>material.phi);changed=theta!=counterfactual
assert theta.size==845 and above.sum()==377 and changed.sum()==387 and refusal is not None
assert np.array_equal(theta,env.theta)
pd.DataFrame(theta.T,index=window.index,columns=[f'raw_theta_{d}cm' for d in loader.DEPTHS_CM]).to_csv(out/'RAW_OBSERVED_WINDOW.csv',index_label='timestamp_lst')
files=sorted((ROOT/'data/phase3_processed_hourly').glob(station+'_*.npy'))
data=dict(station=station,issue=str(issue),n_readings=theta.size,n_above_assigned_sand_porosity=int(above.sum()),n_changed_by_historical_clip=int(changed.sum()),
    above_by_depth=above.sum(1).tolist(),raw_min_by_depth=np.min(theta,axis=1).tolist(),raw_max_by_depth=np.max(theta,axis=1).tolist(),
    strict_refusal=refusal,maximum_historical_removed_m3_m3=float(np.max(theta-counterfactual)),actual_observations_changed=False,
    disposition='Unsupported as site-specific coupled assessment; no porosity fit, substitute Darmstadt loam or calibration correction invented.',
    source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(loader.__file__),Path(E.__file__),Path(S.__file__),*files]})
(out/'PIERRE_REPRODUCTION.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
print(json.dumps({k:v for k,v in data.items() if k!='source_sha256'},indent=2))
