"""Controlled bounds check of actual productionVG continuation;no field fitting."""
from pathlib import Path
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(key,'1')
import argparse,hashlib,json,platform,sys
import numpy as np
import pandas as pd
import scipy
from scipy.optimize import least_squares
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.physics import hydro as H
from soilsens.src.assessment import coupled_service as S

def log_suction(parameters,theta,phi,residual):
    alpha,n=parameters
    Se=np.clip((theta-residual)/(phi-residual),1e-9,1.-1e-9)
    z=-n/(n-1.)*np.log(Se)
    # Algebraic equivalent avoids overflow in deliberately expanded n boxes.
    return ((z+np.log(-np.expm1(-z)))/n-np.log(alpha))/np.log(10.)

def K_continuation(th,curves,phi,residual,parameters):
    alpha,n=parameters;m=1.-1./n
    def relative(theta):
        Se=np.clip((theta-residual)/(phi-residual),1e-9,1.-1e-9)
        # Deliberately retain the existing capillary expression and0.5.
        return Se**.5*(1.-(1.-Se**(1./m))**m)**2
    order=np.argsort(curves['K_theta']);kx=curves['K_theta'][order];ky=curves['K_m_s'][order];lo,hi=kx[0],kx[-1]
    inside=np.interp(th,kx,np.log10(np.maximum(ky,1e-22)))
    alo=np.log10(ky[0])-np.log10(np.maximum(relative(lo),1e-300));ahi=np.log10(ky[-1])-np.log10(np.maximum(relative(hi),1e-300))
    logK=np.where(th<lo,np.log10(np.maximum(relative(th),1e-300))+alo,
        np.where(th>hi,np.log10(np.maximum(relative(th),1e-300))+ahi,inside))
    return 10.**np.maximum(logK,-22)

def main(a):
    out=a.out;out.mkdir(parents=True,exist_ok=False)
    paths=[Path(__file__),Path(H.__file__),Path(H.LMT.__file__),Path(S.__file__),
        ROOT/'SoilSens_Ampacity_Dataset/03_Installation_and_Materials/Material_Curves.csv',ROOT/'SoilSens_Ampacity_Dataset/03_Installation_and_Materials/Material_Properties.csv']
    request=dict(source_and_inputs_sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        objective='Exactly the production log-suction residual,theta_r=.001,original source mask and measuredK anchors. Bounds/multistart are numerical controls,not new physical parameters. No cable/forecast observations read.',
        boxes=dict(original=([1e-4,1.05],[50.,8.]),expanded=([1e-6,1.001],[5000.,30.])),
        fixed_constants=dict(capillary_exponent=.5,Se_clip=[1e-9,1.-1e-9],K_floor_m_s=1e-22,log_guard=1e-300),
        scope='Four measured library materials;bounds activity/functional consequences only. No site characterization,physical calibration to cable temperatures or parameter promotion.',
        python=platform.python_version(),scipy=scipy.__version__)
    (out/'REQUEST.json').write_text(json.dumps(request,indent=2)+'\n')
    for p in paths[:4]:
        target=out/'executed_sources'/p.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes())
    rows=[];checks=[]
    for name in ['sand','silt','loam','fbf']:
        material=S.hyd(name);curves=H.LMT._load_curves(material.dataset_id);phi=material.theta_s;residual=material.theta_r
        original=np.array([material.vg_alpha,material.vg_n]);th=material.th_tab
        baseline=K_continuation(th,curves,phi,residual,original);np.testing.assert_array_equal(baseline,material.K_tab)
        sel=(curves['retention_theta']>residual+2e-3)&(curves['retention_theta']<phi-3e-3)&(curves['retention_psi_m']<0.)
        theta=curves['retention_theta'][sel];target=np.log10(-curves['retention_psi_m'][sel])
        Se=np.clip((theta-residual)/(phi-residual),1e-9,1.-1e-9)
        direct=np.log10((Se**(-original[1]/(original[1]-1.))-1.)**(1./original[1])/original[0])
        error=float(abs(direct-log_suction(original,theta,phi,residual)).max());assert error<1e-11
        checks.append(dict(material=name,K_table_reconstruction_bitwise_identical=True,max_log_suction_algebra_difference=error,
            source_points=int(sel.sum()),source_fit_RMS_log10_suction=material.fit_rms_log10_suction))
        for box,(lower,upper) in request['boxes'].items():
            starts=[[1.,1.6],original.tolist(),[.01,1.2],[10.,5.]]
            fits=[least_squares(lambda p:log_suction(p,theta,phi,residual)-target,start,bounds=(lower,upper)) for start in starts]
            for i,fit in enumerate(fits):
                if not fit.success or not np.isfinite(fit.fun).all():raise RuntimeError('Fit failed: '+name+box)
                K=K_continuation(th,curves,phi,residual,fit.x)
                rows.append(dict(material=name,box=box,start_index=i,alpha=float(fit.x[0]),n=float(fit.x[1]),active_bounds=str(fit.active_mask.tolist()),
                    RMS_log10_suction=float(np.sqrt(np.mean(fit.fun**2))),source_RMS_log10_suction=material.fit_rms_log10_suction,
                    max_abs_log10K_table_change=float(abs(np.log10(K)-np.log10(baseline)).max()),
                    max_abs_K_table_change_m_s=float(abs(K-baseline).max()),max_abs_alpha_change=float(abs(fit.x[0]-original[0])),max_abs_n_change=float(abs(fit.x[1]-original[1]))))
        np.savez_compressed(out/f'{name}_production_baseline.npz',theta=th,head=material.psi_tab,K=baseline,parameters=original)
    table=pd.DataFrame(rows);table.to_csv(out/'FIT_BOUND_AND_START_RESULTS.csv',index=False)
    (out/'VERIFICATION.json').write_text(json.dumps(dict(checks=checks,all_baseline_tables_bitwise_identical=True,
        maximum_log10K_change=float(table.max_abs_log10K_table_change.max()),
        maximum_fit_RMS_improvement=float((table.source_RMS_log10_suction-table.RMS_log10_suction).max()),
        interpretation='These controls assess production fit-box/start activity. They do not establish missing dry-range data or identify unique physicalPDI parameters.'),indent=2)+'\n')
    print(table.groupby(['material','box'])[['max_abs_log10K_table_change','RMS_log10_suction']].max().to_string())
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);main(p.parse_args())
