"""Analytical score check and complete-window gate fixtures,not research cases."""
from pathlib import Path
from types import SimpleNamespace
import hashlib,json,sys
import numpy as np
import pandas as pd
ROOT=Path.cwd();sys.path.insert(0,str(ROOT))
from soilsens.scripts import consolidate_drying_exposure as A
out=ROOT/'soilsens/results/corrective_research/stage2/drying_exposure/scoring_verification';out.mkdir(exist_ok=False)
frame=pd.DataFrame(dict(t_h=[0.,24.,648.,840.],T_sheath_C=[20.,20.+24/420.,20.+648/420.,22.],theta_probe=[.1,.1,.1,.1]))
times=np.array([12.,24.,120.,648.,840.]);observed=20.+times/420.-1.
result=A.score(frame,times,observed,'T_sheath_C',24.,648.)
assert result['n']==3
for key in ['MAE','RMSE','bias','peak_error']:assert abs(result[key]-1.)<1e-12
moisture=A.score(frame,times,np.full(len(times),.11),'theta_probe',24.,840.)
assert moisture['n']==4 and abs(moisture['MAE']-.01)<1e-12 and abs(moisture['bias']+.01)<1e-12
gates=[]
for name,status,end in [('all_pending',None,None),('one_complete','ok',840.),('one_refused','failed',144.)]:
    fixture=out/name;folder=fixture/'soilsens/results/corrective_research/stage2/drying_exposure/full_v1/fixed600';folder.mkdir(parents=True)
    if status is not None:
        data=folder/(A.CASE+'.json');data.write_text(json.dumps(dict(status=status,completed_end_h=end,error=None)))
        frame.to_csv(data.with_suffix('.csv'),index=False)
        (folder/'COMPLETED.json').write_text(json.dumps(dict(status='ok' if status=='ok' else 'failed_or_refused',result=data.name,result_sha256=hashlib.sha256(data.read_bytes()).hexdigest())))
    A.ROOT=fixture;output=fixture/'output';A.main(SimpleNamespace(out=output))
    gate=json.loads((output/'STATUS.json').read_text());assert gate['comparison_ready'] is False
    assert not (output/'MATCHED_OBSERVATION_METRICS.csv').exists() and not list(output.glob('*.png'))
    gates.append(dict(fixture=name,gate=gate,full_scores_and_plots_absent=True))
(out/'VERIFIED.json').write_text(json.dumps(dict(temperature_analytic=result,moisture_analytic=moisture,gates=gates,
    analysis_source_sha256=hashlib.sha256(Path(A.__file__).read_bytes()).hexdigest(),scope='Synthetic analysis self-checks only;not physical simulations or independent experimental cases.'),indent=2)+'\n')
print('VERIFIED analytical metrics,masks and3 complete-window gating fixtures')
