"""C020/C021 reference-property comparison; production physics is unchanged."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.physics import hydro as H
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
TC,PC,RC=647.096,22.064e6,322.
PA=np.array([-7.85951783,1.84408259,-11.7866497,22.6807411,-15.9618719,1.80122502])
PN=np.array([1.,1.5,3.,3.5,4.,7.5])
VA=np.array([-2.03150240,-2.68302940,-5.38626492,-17.2991605,-44.7586581,-63.9201063])
VN=np.array([2.,4.,8.,18.,37.,71.])/6.
LA=np.array([1.99274064,1.09965342,-.510839303,-1.75493479,-45.5170352,-6.74694450e5])
LN=np.array([1.,2.,5.,16.,43.,110.])/3.
def reference(T_C):
    T=np.asarray(T_C,float)+273.15;tau=1-T/TC
    if np.any((np.asarray(T_C,float)<.01)|(T>=TC)):raise ValueError('Reference domain is triple point to below critical')
    f=np.sum(PA*tau[:,None]**PN,axis=1);df=np.sum(PA*PN*tau[:,None]**(PN-1),axis=1)
    pressure=PC*np.exp(TC/T*f);dp=pressure*(-TC/T**2*f-df/T)
    rv=RC*np.exp(np.sum(VA*tau[:,None]**VN,axis=1))
    drv=-rv/TC*np.sum(VA*VN*tau[:,None]**(VN-1),axis=1)
    rl=RC*(1+np.sum(LA*tau[:,None]**LN,axis=1))
    latent=T*dp*(1/rv-1/rl)
    return pressure,dp,rv,drv,rl,latent
# Independent rounded Table1 values from the primary release p7.
pr,dp,rv,drv,rl,lv=reference(np.array([.01,373.1243-273.15]))
np.testing.assert_allclose(pr,[611.657,101325.],rtol=2e-6)
np.testing.assert_allclose(rv,[.00485426,.597586],rtol=2e-6)
np.testing.assert_allclose(rl,[999.789,958.365],rtol=2e-6)
T=np.unique(np.r_[np.linspace(.01,95.,501),20.,50.,80.,95.])
pr,dp,rv,drv,rl,lv=reference(T);rho=H.rho_vs(T);pressure=rho*H.R_V*(T+273.15)
analytic=rho*(17.67*243.5/(T+243.5)**2-1/(T+273.15));fd=H.drho_vs_dT(T)
df=pd.DataFrame(dict(T_C=T,current_pressure_Pa=pressure,iapws_pressure_Pa=pr,
    pressure_relative_error=pressure/pr-1,current_rho_kg_m3=rho,iapws_saturated_rho_kg_m3=rv,
    vapour_density_relative_error=rho/rv-1,current_drho_dT=fd,analytic_current_drho_dT=analytic,
    central_derivative_relative_error=fd/analytic-1,iapws_drho_dT=drv,derivative_vs_iapws_relative_error=fd/drv-1,
    iapws_liquid_rho_kg_m3=rl,constant_liquid_density_relative_error=H.RHO_W/rl-1,
    model_latent_J_kg=H.vapour_specific_enthalpy(T)-H.C_W*T,iapws_clapeyron_latent_J_kg=lv,
    latent_relative_error=(H.vapour_specific_enthalpy(T)-H.C_W*T)/lv-1))
df.to_csv(a.out/'REFERENCE_PROPERTY_COMPARISON.csv',index=False)
rows=df[df.T_C.isin([20.,50.,80.,95.])]
summary=dict(scope='Diagnostic reference comparison only; no production function, coefficient or guard changed. Pure-fluid saturation references are not experimental validation of soil transport.',
    primary_source='https://iapws.org/public/documents/6dGkr/Supp-sat.pdf',release='IAPWS SR1-86(1992), Eq1-3 pp3-4, independent table checks p7',
    source_sha256=hashlib.sha256(Path(H.__file__).read_bytes()).hexdigest(),
    tabular_reference_checks='pressure and saturated liquid/vapour densities at triple point and373.1243K match rounded Table1 within2e-6 relative',
    derivative_difference_max_relative=float(abs(df.central_derivative_relative_error).max()),
    pressure_difference_max_relative=float(abs(df.pressure_relative_error).max()),
    records=rows.to_dict('records'),
    interpretation='Separate empirical pressure accuracy, ideal-gas density approximation, derivative discretization and constant fluid properties. A pressure substitution alone is not a fully consistent new phase/enthalpy formulation. Coupled sensitivity/adoption is deferred while C005 source is frozen.')
(a.out/'VAPOUR_REFERENCE_DIAGNOSTIC.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
print(rows.to_string(index=False))
