"""Expose actual source filtering without changing measured porosity/data."""
import numpy as np
import pytest
from soilsens.src.physics import hydro as H
from soilsens.src.assessment import coupled_service as S

@pytest.mark.parametrize('name,ds,phi,total,above,omitted',[('sand','DARM_SAND',.391,206,0,0),
    ('silt','DARM_SILT',.356,205,94,95),('loam','DARM_LOAM',.364,204,44,45),('fbf','DARM_FBF',.404,204,0,0)])
def test_material_source_accounting_matches_reconciled_workbook(name,ds,phi,total,above,omitted):
    raw=H.LMT._load_curves(ds);saved=raw['retention_theta'].copy();m=H.HydraulicMaterial(name,ds,phi)
    info=m.characterization
    assert info['raw_retention_points']==total and info['raw_retention_above_porosity']==above
    assert info['excluded_by_porosity_filter']==omitted and info['retained_by_porosity_filter']==total-omitted
    assert m.phi==phi;np.testing.assert_array_equal(raw['retention_theta'],saved)
    assert ('porosity_curve_mismatch' in m.assumptions)==bool(above)

def test_generic_constructor_does_not_claim_assigned_porosity_is_published():
    m=H.HydraulicMaterial('hypothetical','DARM_SAND',.4)
    assert 'Assigned porosity=0.4' in m.assumptions['theta_s']
    assert 'caller must establish' in m.assumptions['theta_s']

def test_service_factory_identifies_the_actual_published_assignment():
    m=S.hyd('silt')
    assert m.characterization['assigned_porosity']==.356
    assert 'Darmstadt Table2/workbook' in m.assumptions['theta_s']
    assert m.characterization['measured_K_above_porosity']==8
