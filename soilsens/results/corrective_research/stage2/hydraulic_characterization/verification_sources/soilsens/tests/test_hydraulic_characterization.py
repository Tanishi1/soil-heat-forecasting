"""Missing conductivity cannot silently acquire generic material properties."""
import numpy as np
import pytest
from soilsens.src.physics import hydro as H

@pytest.fixture
def retention_only(monkeypatch):
    original=H.LMT._load_curves
    def data(dataset):
        result=dict(original(dataset));result.pop('K_theta',None);result.pop('K_m_s',None);return result
    monkeypatch.setattr(H.LMT,'_load_curves',data)

@pytest.mark.parametrize('value',[None,0.,-1.,np.nan,np.inf])
def test_missing_measured_K_requires_finite_positive_explicit_value(retention_only,value):
    with pytest.raises(ValueError,match='Missing measured hydraulic conductivity'):
        H.HydraulicMaterial('test','DARM_SAND',.391,K_s=value,K_s_source='Independent manufactured input')

@pytest.mark.parametrize('source',[None,'','   '])
def test_explicit_conductivity_needs_provenance(retention_only,source):
    with pytest.raises(ValueError,match='K_s_source'):
        H.HydraulicMaterial('test','DARM_SAND',.391,K_s=2e-6,K_s_source=source)

def test_explicit_Ks_scales_the_missing_K_relation_and_is_labelled(retention_only):
    low=H.HydraulicMaterial('test','DARM_SAND',.391,K_s=2e-6,K_s_source='Manufactured constitutive verification; not measured material')
    high=H.HydraulicMaterial('test','DARM_SAND',.391,K_s=4e-6,K_s_source='Manufactured constitutive verification; not measured material')
    assert low.measured_K_range is None
    assert 'explicit K_s=' in low.assumptions['K_range']
    assert 'Manufactured constitutive verification' in low.assumptions['K_range']
    mask=low.K_tab>1e-21
    np.testing.assert_allclose(high.K_tab[mask],2*low.K_tab[mask],rtol=5e-15)
    assert np.isfinite(low.K_tab).all() and np.all(low.K_tab>0.)

@pytest.mark.parametrize('dataset,phi',[('DARM_SAND',.391),('DARM_SILT',.356),('DARM_LOAM',.364),('DARM_FBF',.404)])
def test_existing_measured_materials_need_no_Ks(dataset,phi):
    material=H.HydraulicMaterial('test',dataset,phi)
    assert material.measured_K_range is not None
    assert 'measured K' in material.assumptions['K_range']
