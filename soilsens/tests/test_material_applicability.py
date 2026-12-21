"""A station environment is never evidence of native material characterization."""
from types import SimpleNamespace
import numpy as np
import pytest
from soilsens.src.assessment import coupled_service as S

@pytest.mark.parametrize('native',['sand','silt','loam'])
def test_even_refused_assessments_identify_hypothetical_material_assignment(native):
    # Deliberately omit the required prehistory;no physical run should occur.
    result=S.assess_coupled('SD_Pierre_24_S','2020-01-01','observed_future',native_proxy=native,
        env_override=SimpleNamespace(t_h=np.array([0.,1.])),pre_h=1.,horizon_h=1.,search=False,save=False)
    assert result['status']!='ok'
    scope=result['material_applicability']
    assert scope['classification']=='hypothetical_installation'
    assert scope['station_specific_soil_characterization_used'] is False
    assert scope['assigned_native_proxy']==native
    assert 'station-native soil' in scope['scope']
