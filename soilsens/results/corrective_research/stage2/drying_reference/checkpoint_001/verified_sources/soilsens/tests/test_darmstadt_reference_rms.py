"""Electrical interval heating must integrate I²,including source breakpoints."""
import numpy as np
import pytest
pytest.importorskip('msvcrt',reason='Windows research scheduler,not a cross-platform release')
from soilsens.scripts.darmstadt_reference_worker import interval_rms

@pytest.mark.parametrize('lo,hi,expected_squared',[(0.,1.,4800.),(.25,.5,2100.)])
def test_rms_of_linear_current_matches_analytic_integral(lo,hi,expected_squared):
    # I=120tA;average I²=14400*(hi³-lo³)/(3*(hi-lo)).
    assert interval_rms(lo,hi,np.array([0.,1.]),np.array([0.,120.]))**2==pytest.approx(expected_squared,rel=1e-14)

def test_rms_integrates_across_a_loading_knot():
    # Constant60A for.5h then ramp60→120A for.5h:mean square=6000A².
    assert interval_rms(0.,1.,np.array([0.,.5,1.]),np.array([60.,60.,120.]))**2==pytest.approx(6000.,rel=1e-14)
