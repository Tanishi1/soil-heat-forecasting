"""A numerical accelerator must preserve the configured piecewise-linear measured relation."""
import copy
import numpy as np
import pytest
from soilsens.src.physics import installation as I,coupled as C


@pytest.mark.parametrize('dataset',['DARM_SAND','DARM_SILT','DARM_LOAM','DARM_FBF'])
@pytest.mark.parametrize('processing',['binned_0p005','raw_unique'])
@pytest.mark.parametrize('nodes',[37,1500])
def test_measured_relation_is_exact_at_all_knots_and_interval_midpoints(dataset,processing,nodes):
    mat=copy.deepcopy(I.MX.pge_example()['materials']['backfill_FBF'])
    mat['conductivity'].update(dataset_material_id=dataset,processing=processing,gap_policy='interpolate_labelled')
    x,y=I.R.measured_curve(dataset,processing)
    theta=np.sort(np.r_[x,(x[:-1]+x[1:])/2.])
    table=C.PropertyTables({'measured':mat},n=nodes)
    actual,capacity,unsupported=table.evaluate('measured',theta)
    assert not unsupported.any() and (capacity>0.).all()
    np.testing.assert_array_equal(actual,np.interp(theta,x,y))
