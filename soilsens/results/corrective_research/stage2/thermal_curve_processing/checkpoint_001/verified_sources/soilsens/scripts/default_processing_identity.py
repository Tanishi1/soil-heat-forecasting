"""Run against an explicit project root; compare old and new default physical outputs."""
import argparse,sys,json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.root))
from soilsens.src.assessment import coupled_service as S
from soilsens.src.physics import environment as E
assert Path(S.__file__).is_relative_to(a.root)
t=np.arange(-1.,1.01,.25);env=E.Environment(t,np.full((5,len(t)),20.),np.full((5,len(t)),.1),np.zeros(len(t)),'persistence');saved={}
for dataset in ['DARM_SAND','DARM_SILT','DARM_LOAM','DARM_FBF']:
    x,y=S.C.R.measured_curve(dataset);saved[dataset+'_x']=x;saved[dataset+'_y']=y
for material in ['sand','silt','loam']:
    cfg,hmap=S.build_case(env,backfill_material=material+'_bed',arrangement='single_direct',h_fine_m=.004,initial_time_h=-.5,horizon_h=.5)
    saved[material+'_config']=np.array(json.dumps(cfg,sort_keys=True))
    model,_,_=S.make_model(env,cfg,hmap,balanced=False,angular_sectors=8,liquid_face='integral',initial_time_h=-.5)
    for name in model.tables.k:
        saved[material+'_'+name+'_k']=model.tables.k[name];saved[material+'_'+name+'_C']=model.tables.C[name];saved[material+'_'+name+'_ok']=model.tables.ok[name]
    model.initialise(-.5)
    for i,current in enumerate([250.,250.,400.,400.]):
        diag=model.step(current,.25);saved[f'{material}_{i}_T']=model.th.T.copy();saved[f'{material}_{i}_theta']=model.hy.theta.copy()
        saved[f'{material}_{i}_diag']=np.array(json.dumps(diag,sort_keys=True,default=float))
np.savez_compressed(a.out,**saved)
print('Wrote default identities:',len(saved),'from',a.root)
