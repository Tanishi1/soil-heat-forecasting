"""Independently parameterize constitutive hypotheses from laboratory curves only."""
from pathlib import Path
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(key,'1')
import argparse,dataclasses,hashlib,json,sys,time
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.experiments.soil import pdi_constitutive_probe as P
from soilsens.src.physics import hydro as H
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def model(phi,family,x):return P.LabModel(phi,phi*x[0],10.**x[1],x[2],family)
def fit(phi,family,h,water,*,n_lower=1.001):
    lower=np.array([0.,-6.,n_lower]);upper=np.array([1.-1e-8,6.,30.]);attempts=[]
    for q in [.01,.2]:
        for factor in [.1,1.,10.]:
            for n in [1.2,1.7,3.,6.]:
                start=[q,float(np.clip(np.log10(factor/np.median(h)),-5.9,5.9)),n]
                result=least_squares(lambda x:(model(phi,family,x).water(h)-water)/phi,start,bounds=(lower,upper),
                    max_nfev=800,ftol=1e-10,xtol=1e-10,gtol=1e-10)
                attempts.append(result)
    best=min(attempts,key=lambda x:float(x.fun@x.fun));chosen=model(phi,family,best.x)
    return chosen,dict(parameters=dataclasses.asdict(chosen),cost=float(best.fun@best.fun),optimizer_success=bool(best.success),
        nfev=int(best.nfev),all_start_costs=[float(x.fun@x.fun) for x in attempts],
        active_bounds=best.active_mask.tolist(),optimizer_box=dict(lower=lower.tolist(),upper=upper.tolist()),
        meaning='Only laboratory retention residuals choose a solution within each declared model;no cable data or K evaluation target read for retention fitting.')
def score(x):return dict(n=int(len(x)),MAE=float(abs(x).mean()),RMSE=float(np.sqrt(np.mean(x*x))),bias=float(x.mean()))
def main(a):
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    material_dir=ROOT/'SoilSens_Ampacity_Dataset/03_Installation_and_Materials'
    provenance=dict(source_sha256={str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__),Path(P.__file__),Path(H.__file__),Path(H.LMT.__file__)]},
        input_sha256={str(p.relative_to(ROOT)):sha(p) for p in [material_dir/'Material_Curves.csv',material_dir/'Material_Properties.csv']},
        primary='https://doi.org/10.5194/hess-27-1565-2023',equations='AppendixA1-A12;constrained vanGenuchten m=1-1/n;Peters2021 noncapillary coefficient1.35e-8',
        fixed=dict(oven_dry_head_m=P.OVEN_DRY_HEAD_M,film_coefficient=P.FILM_COEFFICIENT,capillary_quantile=P.CAPILLARY_QUANTILE,connectivity=P.LabModel.__dataclass_fields__['connectivity'].default),
        protocol='ComparePDI with fitted capillary-onlyVG,both conditional on published bulk porosity. Fit complete admissible retention and separately fit only wet80%of log-head span;evaluate withheld dry20%. Largest admissible K-theta point alone anchors capillary scale;all other K values are held out from scaling. Report liquid and separately added20C isothermal-vapour diagnostic. No model chosen by evaluation errors.',
        source_exclusion='Expose same phi-1e-4 retention cutoff as current constructor;do not inflate phi or clip any data. Positive admissible K points used;all excluded points saved.',
        limitations='Curves may be fitted/digitized rather than independent raw samples;not independent material/field validation. Published bulk-versus-sample packing mismatch remains. h0,c,quantile and connectivity are fixed literature/current assumptions;optimizer boxes are numerical exploration limits,not physical confidence intervals.20C vapour diagnostic is not established measurement temperature. PDI finite-oven-dry convention leaves a tiny nonzero filmK at zero modeled water;prototype only.',
        resources='At most384 small deterministic least-squares fits;minutes,one BLAS thread;each completed fit checkpointed;no coupled simulation or GRU training.')
    request=out/'PROTOCOL.json'
    if request.exists():assert json.loads(request.read_text())==provenance,'Changed source/protocol;use a new directory'
    else:
        request.write_text(json.dumps(provenance,indent=2)+'\n')
        for rel in provenance['source_sha256']:
            target=out/'executed_sources'/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((ROOT/rel).read_bytes())
    properties=pd.read_csv(material_dir/'Material_Properties.csv');rows=[];krows=[];source_counts=[];exclusions=[];curves=[]
    started=time.process_time()
    for name in ['sand','silt','loam','fbf']:
        dataset='DARM_'+name.upper();row=properties[(properties.material_id==dataset)&properties.property.str.contains('Porosity',case=False)].iloc[0]
        assert row.unit=='%';phi=float(row.value)/100.
        raw=H.LMT._load_curves(dataset);h=-raw['retention_psi_m'];water=raw['retention_theta']
        mask=np.isfinite(h)&np.isfinite(water)&(h>0.)&(h<=P.OVEN_DRY_HEAD_M)&(water>=0.)&(water<phi-1e-4)
        source_counts.append(dict(material=name,phi=phi,phi_source=row.source_reference,raw_retention=len(h),admissible_retention=int(mask.sum()),
            above_porosity=int(np.sum(water>phi)),excluded_retention=int(np.sum(~mask))))
        exclusions.extend(dict(material=name,kind='retention',theta=float(t),head_m=float(head),reason='Outside declared phi-margin/finite-head admissibility;raw input unchanged') for t,head in zip(water[~mask],h[~mask]))
        h,water=h[mask],water[mask];cut=10.**(np.log10(h.min())+.8*(np.log10(h.max())-np.log10(h.min())));dry=h>cut
        models={}
        for family in ['vg','pdi']:
            for split,train in [('all',np.ones(len(h),bool)),('wet_only',~dry)]:
                dest=out/f'{name}_{family}_{split}.json'
                if dest.exists():saved=json.loads(dest.read_text());m=P.LabModel(**saved['parameters'])
                else:
                    m,saved=fit(phi,family,h[train],water[train]);dest.write_text(json.dumps(saved,indent=2)+'\n')
                models[(family,split)]=m
                for part,sel in [('train',train),('dry_holdout',dry)] if split=='wet_only' else [('all',train)]:
                    rows.append(dict(material=name,family=family,fit=split,evaluation=part,dry_cut_head_m=cut,
                        **score(m.water(h[sel])-water[sel]),optimizer_success=saved['optimizer_success'],active_bounds=str(saved['active_bounds'])))
                print('FIT_COMPLETED',name,family,split,saved['cost'],flush=True)
                grid=np.r_[0.,np.geomspace(1e-5,m.h0,500)]
                curves.extend(dict(material=name,family=family,fit=split,head_m=float(x),theta=float(y)) for x,y in zip(grid,m.water(grid)))
        kt=np.asarray(raw['K_theta']);kv=np.asarray(raw['K_m_s']);admissible=np.isfinite(kt)&np.isfinite(kv)&(kv>0.)&(kt>=0.)&(kt<phi-1e-4)
        exclusions.extend(dict(material=name,kind='conductivity',theta=float(t),K_m_s=float(k),reason='Outside phi-margin/positive finiteK admissibility;raw input unchanged') for t,k in zip(kt[~admissible],kv[~admissible]))
        kt,kv=kt[admissible],kv[admissible];anchor=int(np.argmax(kt));preds={}
        for family in ['vg','pdi']:
            m=models[(family,'all')];heads=m.inverse(kt);supported=np.isfinite(heads);cap=np.full(len(kt),np.nan);film=cap.copy();vapour=cap.copy()
            cap[supported]=m.relative_capillary(heads[supported]);film[supported]=m.film(heads[supported])
            TK=293.15;rh=np.exp(-H.G*heads[supported]/(H.R_V*TK))
            D=H.D_A0*(TK/273.15)**1.8*np.maximum(phi-kt[supported],0.)**(10./3.)/phi**2
            vapour[supported]=D*H.rho_vs(20.)/H.RHO_W*rh*H.G/(H.R_V*TK)
            valid=bool(supported[anchor] and cap[anchor]>0. and kv[anchor]>film[anchor])
            ks=float((kv[anchor]-film[anchor])/cap[anchor]) if valid else None
            liquid=ks*cap+film if valid else np.full(len(kt),np.nan)
            total=liquid+vapour
            supported&=np.isfinite(liquid)&(liquid>0.)
            preds[family]=(supported,liquid,total)
            calibration=dict(status='ok' if valid else 'refused_incompatible_anchor',K_capillary_scale_m_s=ks,anchor_theta=float(kt[anchor]),anchor_K_m_s=float(kv[anchor]),
                anchor_film_K_m_s=float(film[anchor]),anchor_vapour20C_K_m_s=float(vapour[anchor]),supported_points=int(supported.sum()),heldout_points=len(kt)-1,
                interpretation='Only wettest admissible conductivity point anchors scale. All other conductivity values do not influence retention fit or scale;source curves are not independent field samples.')
            (out/f'{name}_{family}_K_anchor.json').write_text(json.dumps(calibration,indent=2)+'\n')
            pd.DataFrame(dict(theta=kt,observed_K_m_s=kv,head_from_retention_m=heads,K_capillary=ks*cap if valid else cap*np.nan,
                K_film=film,K_liquid=liquid,K_vapour_20C=vapour,K_total_20C=total,is_anchor=np.arange(len(kt))==anchor,supported=supported)).to_csv(out/f'{name}_{family}_K_predictions.csv',index=False)
        common=preds['vg'][0]&preds['pdi'][0]&(np.arange(len(kt))!=anchor)
        for family in ['vg','pdi']:
            supported,liquid,total=preds[family]
            for mode,prediction in [('liquid',liquid),('liquid_plus_vapour20C',total)]:
                krows.append(dict(material=name,family=family,quantity=mode,common_points=int(common.sum()),unsupported_points=int((~supported).sum()),
                    **{f'log10K_{k}':v for k,v in score(np.log10(prediction[common])-np.log10(kv[common])).items()}))
        pd.DataFrame(rows).to_csv(out/'RETENTION_METRICS.csv',index=False);pd.DataFrame(krows).to_csv(out/'HELDOUT_K_METRICS.csv',index=False)
        pd.DataFrame(source_counts).to_csv(out/'SOURCE_COUNTS.csv',index=False);pd.DataFrame(exclusions).to_csv(out/'EXCLUDED_SOURCE_POINTS.csv',index=False)
    curveframe=pd.DataFrame(curves);curveframe.to_csv(out/'FITTED_RETENTION_CURVES.csv',index=False)
    fig,axes=plt.subplots(2,4,figsize=(15,7),layout='constrained')
    for i,name in enumerate(['sand','silt','loam','fbf']):
        raw=H.LMT._load_curves('DARM_'+name.upper());axes[0,i].semilogx(-raw['retention_psi_m'],raw['retention_theta'],'k.',ms=2,label='All source points')
        for family,color in [('vg','#2563eb'),('pdi','#b45309')]:
            data=curveframe[(curveframe.material==name)&(curveframe.family==family)&(curveframe.fit=='all')]
            axes[0,i].semilogx(data.head_m[data.head_m>0],data.theta[data.head_m>0],color=color,label=family.upper())
            pred=pd.read_csv(out/f'{name}_{family}_K_predictions.csv');axes[1,i].semilogy(pred.theta,pred.K_liquid,color=color,label=family.upper()+' liquid')
            if family=='pdi':axes[1,i].semilogy(pred.theta,pred.K_film,':',color=color,label='PDI film')
        axes[1,i].semilogy(raw['K_theta'],raw['K_m_s'],'k.',ms=3,label='SourceK;one wet anchor')
        axes[0,i].set_title(name.capitalize());axes[0,i].set_xlabel('Suction head(m)');axes[1,i].set_xlabel('Volumetric water content')
        for ax in axes[:,i]:ax.grid(alpha=.2);ax.legend(fontsize=7)
    axes[0,0].set_ylabel('Volumetric water content');axes[1,0].set_ylabel('Hydraulic conductivity(m/s)')
    fig.suptitle('Laboratory-only constitutive hypotheses;conditional on published bulk porosity')
    for ext in ['png','svg']:fig.savefig(out/f'PDI_Laboratory_Comparison.{ext}',dpi=180)
    plt.close(fig)
    (out/'COMPLETED.json').write_text(json.dumps(dict(status='complete_laboratory_diagnostic',materials=4,retention_fits=16,CPU_s=time.process_time()-started,
        model_adopted=False,independent_field_validation=False,protocol_sha256=sha(request)),indent=2)+'\n')
    print(pd.DataFrame(krows).to_string(index=False))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);main(p.parse_args())
