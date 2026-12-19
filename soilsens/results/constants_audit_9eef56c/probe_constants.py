"""Read-only constitutive/data probes for the constants audit; no fitting to outcomes."""
import argparse, csv, hashlib, json, math, sys
from pathlib import Path
import numpy as np
import pandas as pd

p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.repo));a.out.mkdir(parents=True,exist_ok=True)
from soilsens.src.assessment import coupled_service as S
from soilsens.src.physics import hydro as H, coupled as C, environment as E, installation as INS
from soilsens.src.data import loader
R=C.R
def save(name,value):
    (a.out/name).write_text(json.dumps(value,indent=2,default=lambda v: v.tolist() if hasattr(v,'tolist') else str(v)),encoding='utf8')
    print('SAVED',name,flush=True)

materials=[];table_probes=[];retention=[];curves=R.PKG/'03_Installation_and_Materials/Material_Curves.csv';raw=pd.read_csv(curves,low_memory=False)
cfg=S.INS.MX.pge_example()
for bed in S.BED:S.add_bedding(cfg,bed)
tables=C.PropertyTables(cfg['materials'])
for name,(ds,phi) in S._DS.items():
    m=H.HydraulicMaterial(name,ds,phi);md=H.CassSaitoMaterial(name,ds,phi,clay_fraction=.01,dry_endpoint_head_m=-1e5)
    xs,ys=R.measured_curve(ds)
    matches=[k for k,v in cfg['materials'].items() if v.get('conductivity',{}).get('dataset_material_id')==ds]
    if matches:
        matname=matches[0];tv=np.linspace(xs[0],xs[-1],10001);_,_,bad=tables.evaluate(matname,tv)
        endpoint={label:{'theta':float(t),'raw_conductivity':float(R.conductivity(cfg['materials'][matname],t)),'table_refuses':bool(tables.evaluate(matname,np.array([t]))[-1][0])} for label,t in [('first',xs[0]),('last',xs[-1])]}
    else:endpoint={}
    fit={'name':name,'phi':phi,'theta_r':m.theta_r,'vg_alpha':m.vg_alpha,'vg_n':m.vg_n,'fit_rms_log10_head':m.fit_rms_log10_suction,
         'retention_smoothing_max_dlog10':m.retention_smoothing_max_dlog10,'smoothing_max_suction_ratio':10**m.retention_smoothing_max_dlog10,
         'head_min_original_m':float(m.psi_tab.min()),'theta_min_original':float(m.th_tab.min()),'K_min_original_m_s':float(m.K_tab.min()),
         'measured_K_range':m.measured_K_range,'thermal_theta_min':float(xs[0]),'thermal_theta_max':float(xs[-1]),
         'thermal_gap_intervals':[(float(x),float(y)) for x,y in zip(xs[:-1],xs[1:]) if y-x>R.GAP_PTS],
         'measured_range_endpoints':endpoint,'table_reject_fraction_inside_raw_minmax':float(bad.mean()) if matches else None}
    materials.append(fit)
    for n in [300,600,1200]:
        q=H.HydraulicMaterial(name,ds,phi,n_tab=n,dry_endpoint_head_m=-1e5)
        theta=np.linspace(.005,phi-.002,1000)
        retention.append({'material':name,'n_tab':n,'theta':theta,'head':q.psi_of(theta),'K':q.K_of(theta)})
    for theta in [.02,.05,.1,.2,.3]:
        for ref in [0.,10.,20.,30.,40.,60.]:
            latent=float(H.vapour_specific_enthalpy(ref)-H.C_W*ref)
            correction=float(latent*md.D_vT(np.array([theta]),np.array([ref]))[0])
            table_probes.append(dict(material=name,theta=theta,reference_C=ref,latent_subtraction_W_mK=correction,enhancement=float(md.enhancement(theta))))
save('hydraulic_and_thermal_support.json',materials)
pd.DataFrame(table_probes).to_csv(a.out/'conductivity_reference_sensitivity.csv',index=False)
comparison=[]
for name in S._DS:
    group=[x for x in retention if x['material']==name];base=next(x for x in group if x['n_tab']==600)
    for r in group:
        comparison.append(dict(material=name,n_tab=r['n_tab'],max_abs_head_change_m=float(abs(r['head']-base['head']).max()),max_abs_log10_K_change=float(abs(np.log10(r['K'])-np.log10(base['K'])).max())))
save('constitutive_table_resolution.json',comparison)
clays=[]
for clay in [.001,.01,.05,.1,.6]:
    m=H.CassSaitoMaterial('sand','DARM_SAND',.391,clay_fraction=clay,dry_endpoint_head_m=-1e5)
    for theta in [.01,.02,.05,.1,.2,.3]:clays.append(dict(clay_fraction=clay,theta=theta,enhancement=float(m.enhancement(theta)),D_vT_20=float(m.D_vT(np.array([theta]),np.array([20.]))[0])))
pd.DataFrame(clays).to_csv(a.out/'clay_descriptor_sensitivity.csv',index=False)
humidity=[dict(dry_head_m=head,T_C=t,relative_humidity=math.exp(head*H.G/(H.R_V*(t+273.15)))) for head in [-1e4,-1e5,-1e6] for t in [20.,60.,90.]]
save('dry_endpoint_kelvin_sensitivity.json',humidity)

# Exact historical Pierre window: no learned output needed to reproduce refusal.
df=loader.load_station_all_years('SD_Pierre_24_S');issue=pd.Timestamp('2020-08-23 08:00:00')
win=df.loc[issue-pd.Timedelta(hours=96):issue+pd.Timedelta(hours=72)]
theta=win[[f'SM_{d}cm' for d in loader.DEPTHS_CM]].to_numpy().T
env=E.Environment(np.arange(-96.,73.),win[[f'ST_{d}cm' for d in loader.DEPTHS_CM]].to_numpy().T,theta,np.nan_to_num(win.P_mm),'observed_future')
m=S.hyd('sand',vapour_model='cass_saito',clay_fraction=.01,dry_endpoint_head_m=-1e5)
try:E.validate_material_environment(env,m);refusal=None
except Exception as exc:refusal=str(exc)
legacy=np.clip(theta,m.theta_r+.0003,m.theta_s-.0003)
pierre=dict(station='SD_Pierre_24_S',issue=str(issue),n_values=theta.size,strict_refusal=refusal,
    raw_min_per_depth=np.nanmin(theta,axis=1),raw_max_per_depth=np.nanmax(theta,axis=1),count_above_phi_per_depth=(theta>m.phi).sum(axis=1),
    n_legacy_clipped=int((theta!=legacy).sum()),legacy_upper=m.phi-.0003,max_removed_water_fraction=float(np.nanmax(theta-legacy)),
    mean_removed_water_fraction=float(np.nanmean(theta-legacy)),example_theta=.399,example_legacy_theta=float(np.clip(.399,m.theta_r+.0003,m.theta_s-.0003)),
    scope='Archived observed environment. Clipped values are a counterfactual reproduction of legacy policy, not corrected clay-site moisture or an ampacity rerun.')
save('pierre_reproduced.json',pierre)

# Amount of effective history filling and physical-support exclusion in existing case cohort.
casefile=a.repo/'soilsens/results/coupled/case_strata.csv';cases=pd.read_csv(casefile);casesrows=[]
for row in cases.itertuples():
    frame=loader.load_station_all_years(row.station);ts=pd.Timestamp(row.issue)
    h=frame.loc[ts-pd.Timedelta(hours=167):ts,[f'SM_{d}cm' for d in loader.DEPTHS_CM]].to_numpy();h[h<=0]=np.nan
    counts={}
    for cap in [0,6,12,24,48]:
        filled=pd.DataFrame(h).ffill(limit=cap).to_numpy() if cap else h
        tail=filled[-97:];counts[str(cap)]=dict(finite=bool(np.isfinite(tail).all()),filled_values=int((np.isnan(h[-97:])&np.isfinite(tail)).sum()))
    casesrows.append(dict(station=row.station,issue=str(row.issue),stratum=row.stratum,history_fill_caps=counts))
save('engineering_history_fill_sensitivity.json',casesrows)

# Engineering source-level approximations: no claims of complete cable T effect.
r=.616*.0254/2;ri=.1006/2;eps=.9;sigma=5.67e-8
duct=[]
for t in [293.,313.,333.,353.,373.]:
    eps_eff=1/(1/eps+r/ri*(1/eps-1));Gcond=2*math.pi*.026/math.log(ri/r);Grad=4*sigma*eps_eff*t**3*math.pi*2*r
    duct.append(dict(linearization_K=t,k_air_effective=math.log(ri/r)*(Gcond+Grad)/(2*math.pi),air_resistance_K_m_W=1/(Gcond+Grad)))
alpha20=.00393;alpha25=alpha20/(1+alpha20*5);old=1+alpha20*65;converted=1+alpha25*65
capacities=[]
for bed in S.BED:
    mat=cfg['materials'][bed]
    for th in [.05,.15,.30]:
        capacities.append(dict(material=bed,theta=th,Cv_fixed30=float(R.heat_capacity(mat,th,30)),Cv20=float(R.heat_capacity(mat,th,20)),Cv70=float(R.heat_capacity(mat,th,70))))
save('engineering_approximation_probes.json',dict(duct=duct,capacities=capacities,copper_alpha_reference=dict(assumed_alpha20=alpha20,converted_alpha25=alpha25,
    R90_over_R25_code=old,R90_over_R25_reference_converted=converted,relative_heating_difference=old/converted-1,
    relative_fixed_temperature_rating_difference=math.sqrt(converted/old)-1,
    interpretation='Conditional reference-temperature consistency diagnostic: catalogue R is at25C; standard alpha=.00393 usually refers to20C. Verify manufacturer alpha before correction.'),
    stranded_conductor_nominal_area_m2=177.3e-6,geometric_conductor_area_m2=math.pi*r*r,
    raw_Kfloor_extreme_840h_water_mm=1e-22*(1e5/.001)*(840*3600)*1000))

# Diagnose how the hand-defined identifiability width affects accepted archived fits.
fitpath=a.repo/'results/03_phase3_events_and_pilotA/archive_pre_diag/pilotA_part2_dev.csv'
tab=pd.read_csv(fitpath);cols=tab.columns.tolist();save('original_identifiability_columns.json',cols)
widthresults=[]
for prefix in ['w1','w2','w3']:
    lo=next((c for c in [prefix+'_lo',prefix+'_lna_lo'] if c in tab),None);hi=next((c for c in [prefix+'_hi',prefix+'_lna_hi'] if c in tab),None)
    if lo and hi:
        valid=tab[lo].notna()&tab[hi].notna()
        for threshold in [.3,.6,1.2]:widthresults.append(dict(window=prefix,width_threshold=threshold,n_finite=int(valid.sum()),n_width_pass=int((valid&((tab[hi]-tab[lo])<=threshold)).sum()),note='Width criterion only; not full interior-grid or residual-identifiability criteria.'))
save('identifiability_width_sensitivity.json',widthresults)
save('probe_provenance.json',dict(source_commit='9eef56c615db7a83834db368c9407d9e84ae9590',probe_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),scope='Read-only data and constitutive diagnostics; no production parameter modifications, optimization, retraining, or experimental full-run claims.'))
