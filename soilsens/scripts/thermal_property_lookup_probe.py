"""Exact piecewise-linear conductivity interpolation discrepancy on admissible source support."""
from pathlib import Path
import os
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(name,'1')
import argparse,copy,hashlib,json,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.physics import coupled as C

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main(a):
    source=ROOT/'soilsens/results/darmstadt/resumed_20261217/full_mfiii/sand_reconciled_liquid_vapour_config.json'
    cfg=json.loads(source.read_text());rows=[]
    for name,phi in dict(sand=.391,silt=.356,loam=.364,fbf=.404).items():
        for method in ['binned_0p005','raw_unique']:
            mat=copy.deepcopy(cfg['materials'][name]);mat['conductivity']['processing']=method
            mat['conductivity']['gap_policy']='interpolate_labelled'
            # Probe measured source support, excluding any unmeasured dry tail.
            mat['conductivity'].pop('dry_extension',None)
            x,y=C.R.measured_curve('DARM_'+name.upper(),method)
            lo,hi=x[0],min(x[-1],phi)
            for nodes in [1500,3000,6000]:
                table=C.PropertyTables({'sample':mat},n=nodes)
                knots=np.unique(np.r_[lo,hi,x[(x>lo)&(x<hi)],table.th[(table.th>lo)&(table.th<hi)]])
                actual,_,unsupported=table.evaluate('sample',knots);assert not unsupported.any()
                expected=np.array([C.R.conductivity(mat,float(v)) for v in knots])
                error=actual-expected;relative=abs(error/expected);j=int(np.argmax(relative))
                integral=np.sum(np.diff(knots)*(error[:-1]**2+error[:-1]*error[1:]+error[1:]**2)/3.)
                rows.append(dict(material=name,processing=method,nodes=nodes,theta_lower=float(lo),theta_upper=float(hi),
                    max_abs_lambda_difference_W_mK=float(abs(error).max()),max_abs_relative_difference=float(relative[j]),
                    theta_at_max_relative_difference=float(knots[j]),uniform_theta_RMS_difference_W_mK=float(np.sqrt(integral/(hi-lo))),
                    exact_union_knots=len(knots),scope='Exact relation-table discrepancy on source support within published bulk porosity;not a state-weighted thermal error or validation.'))
    a.out.mkdir(parents=True,exist_ok=False);pd.DataFrame(rows).to_csv(a.out/'THERMAL_LOOKUP_DISCREPANCIES.csv',index=False)
    (a.out/'VERIFIED.json').write_text(json.dumps(dict(results=rows,source_config_sha256=sha(source),
        source_sha256={str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__),Path(C.__file__),Path(C.R.__file__)]},
        measured_csv_sha256=sha(C.R.PKG/'03_Installation_and_Materials/Material_Curves.csv'),
        method='Extrema and squared integral of continuous piecewise-linear differences on union of raw/source and lookup knots,including source endpoints. Exact raw fallbacks preserve support. No changes to physical solver or observed data.'),indent=2)+'\n')
    print(pd.DataFrame(rows)[['material','processing','nodes','max_abs_lambda_difference_W_mK','max_abs_relative_difference']].to_string(index=False))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);main(p.parse_args())
