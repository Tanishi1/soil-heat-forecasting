"""Constitutive-table convergence at fixed material data; no cable-error fitting."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.physics import hydro as H,integral_conductivity as IC

def main(a):
    a.out.mkdir(parents=True,exist_ok=True);rows=[];comparisons=[];arrays={}
    for name,dataset,phi in [('sand','DARM_SAND',.391),('silt','DARM_SILT',.356),('loam','DARM_LOAM',.364),('fbf','DARM_FBF',.404)]:
        models={n:H.HydraulicMaterial(name,dataset,phi,n_tab=n,dry_endpoint_head_m=-1e5) for n in [300,600,1200,2400]}
        low=max(m.th_tab[0] for m in models.values());high=min(m.th_tab[-1] for m in models.values())
        theta=np.unique(np.r_[np.geomspace(low,.01,300),np.linspace(.01,phi,3000),np.linspace(phi,high,200)])
        head=-np.geomspace(-max(m.psi_tab[0] for m in models.values()),.01,150)
        head[0]=max(m.psi_tab[0] for m in models.values())
        for n,m in models.items():
            psi=m.psi_of(theta);K=m.K_of(theta)
            # Equal prescribed head pairs on a horizontal4mm link isolate the
            # constitutive mobility from mass/heat evolution and gravity.
            mean,_,_=IC.integral_mean(m,head[:-1],head[1:]);flux=mean*np.diff(head)/.004
            residual=float(np.max(abs(m.theta_of(psi)-theta)))
            rows.append(dict(material=name,n_tab=n,vg_alpha=m.vg_alpha,vg_n=m.vg_n,fit_rms_log_suction=m.fit_rms_log10_suction,
                near_alpha_lower=bool(m.vg_alpha<=1e-4*(1+1e-6)),near_alpha_upper=bool(m.vg_alpha>=50*(1-1e-6)),
                near_n_lower=bool(m.vg_n<=1.05*(1+1e-6)),near_n_upper=bool(m.vg_n>=8*(1-1e-6)),
                retention_smoothing_max_dlog10=m.retention_smoothing_max_dlog10,inverse_max_abs_theta=residual,
                floor_nodes=int(np.sum(m.K_tab<=1.00000001e-22)),total_nodes=len(m.K_tab)))
            arrays[f'{name}_{n}_psi']=psi;arrays[f'{name}_{n}_K']=K;arrays[f'{name}_{n}_flux']=flux
            if n!=300:
                old=models[n//2];oldpsi=old.psi_of(theta);oldK=old.K_of(theta)
                oldmean,_,_=IC.integral_mean(old,head[:-1],head[1:]);oldflux=oldmean*np.diff(head)/.004
                comparisons.append(dict(material=name,coarse_nodes=n//2,fine_nodes=n,
                    max_abs_log10_K_difference=float(np.max(abs(np.log10(K)-np.log10(oldK)))),
                    max_abs_log10_negative_head_difference=float(np.max(abs(np.log10(-psi[theta<phi-.001])-np.log10(-oldpsi[theta<phi-.001])))),
                    max_abs_horizontal_flux_difference_m_s=float(np.max(abs(flux-oldflux))),
                    max_abs_log10_horizontal_flux_difference=float(np.max(abs(np.log10(flux)-np.log10(oldflux))))))
        arrays[name+'_theta']=theta;arrays[name+'_head']=head
    pd.DataFrame(rows).to_csv(a.out/'TABLE_FIT_AND_INVERSE.csv',index=False)
    pd.DataFrame(comparisons).to_csv(a.out/'CONSTITUTIVE_REFINEMENT.csv',index=False)
    np.savez_compressed(a.out/'PROBE_ARRAYS.npz',**arrays)
    manifest=dict(protocol='C013/C014 fixed-data300/600/1200/2400 nodes; compare consecutive refinements, fit bounds and inverse consistency. Synthetic prescribed head-pair fluxes are numerical diagnostics, not observed flux validation.',
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        source_sha256={Path(p).name:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in [H.__file__,IC.__file__,H.LMT.__file__]},
        material_curves_sha256=hashlib.sha256((ROOT/'SoilSens_Ampacity_Dataset/03_Installation_and_Materials/Material_Curves.csv').read_bytes()).hexdigest())
    (a.out/'PROTOCOL_AND_SOURCES.json').write_text(json.dumps(manifest,indent=2))
    print(pd.DataFrame(comparisons).to_string(index=False))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);main(p.parse_args())
