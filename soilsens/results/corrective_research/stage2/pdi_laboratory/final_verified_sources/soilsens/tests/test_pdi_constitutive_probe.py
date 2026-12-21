"""Independent constitutive checks;no coupled-model adoption is implied."""
import numpy as np
import pytest
from scipy.integrate import quad
from soilsens.experiments.soil.pdi_constitutive_probe import LabModel,FILM_COEFFICIENT

@pytest.mark.parametrize('n',[1.000001,1.2,1.7,3.])
def test_water_storage_limits_monotonicity_and_inverse(n):
    model=LabModel(.391,.04,2.,n);h=np.r_[0.,np.geomspace(1e-8,model.h0,700)]
    water=model.water(h);assert water[0]==pytest.approx(model.phi,abs=1e-14) and water[-1]==0.
    assert np.all(np.diff(water)<=0.) and np.all(water>=0.)
    sample=np.geomspace(1e-3,model.h0*.99,18)
    np.testing.assert_allclose(model.inverse(model.water(sample)),sample,rtol=2e-8,atol=1e-8)
    assert np.isnan(model.inverse(np.array([model.phi+.001]))).all()
    assert float(model.saturations(model.ha)[0])==pytest.approx(.75,abs=1e-12)

@pytest.mark.parametrize('n',[1.5,2.5])
def test_capillary_conductivity_matches_independent_mualem_quadrature(n):
    model=LabModel(.36,.08,3.,n);g0=float(model.gamma(model.h0))
    def inv_h(g):return model.alpha/np.expm1(-np.log(g)/model.m)**(1./model.n)
    denominator=quad(inv_h,g0,1.,epsabs=1e-9,epsrel=1e-8)[0]
    for h in [.01,.3,3.,300.]:
        g=float(model.gamma(h));sc=(g-g0)/(1.-g0)
        numerical=sc**model.connectivity*(quad(inv_h,g0,g,epsabs=1e-12,epsrel=1e-8)[0]/denominator)**2
        assert float(model.relative_capillary(h))==pytest.approx(numerical,rel=2e-6,abs=1e-18)

def test_film_slope_scale_and_finite_dry_endpoint_are_explicit():
    model=LabModel(.391,.04,2.,2.);ha=model.ha
    h=np.geomspace(ha*30.,model.h0*.9,100);film=model.film(h)
    assert np.all(np.diff(film)<0.)
    slope=np.polyfit(np.log(h),np.log(film),1)[0];assert slope==pytest.approx(-1.5,abs=1e-8)
    # Published A6 has a tiny nonzero liquid-film conductivity at its finite
    # oven-dry convention. Preserve/report that limitation rather than hide it.
    assert float(model.film(model.h0))==pytest.approx(FILM_COEFFICIENT*float(model.water(1000.))*model.h0**(-1.5),rel=1e-12)
    assert float(model.relative_capillary(0.))==pytest.approx(1.,abs=1e-14)
    assert float(model.relative_capillary(model.h0))==0.
    with pytest.raises(ValueError,match='oven-dry support'):model.water(model.h0*1.01)
