"""C055: source endpoints survive denoising; rounding is not extrapolation."""
import copy
import numpy as np
import pandas as pd
import pytest
from soilsens.src.physics import installation as I,coupled as C


@pytest.mark.parametrize('dataset',['DARM_SAND','DARM_SILT','DARM_LOAM','DARM_FBF'])
def test_configured_curve_preserves_original_workbook_domain(dataset):
    source=pd.read_csv(I.R.PKG/'03_Installation_and_Materials/Material_Curves.csv',low_memory=False)
    raw=source[(source.material_id==dataset)&(source.curve_type=='thermal_conductivity_dryout')]
    lower=float(raw.x_value.min()/100.);upper=float(raw.x_value.max()/100.)
    xs,ys=I.R.measured_curve(dataset)
    assert xs[0]==lower and xs[-1]==upper
    assert np.all(np.diff(xs)>0.) and np.isfinite(ys).all()
    mat=copy.deepcopy(I.MX.pge_example()['materials']['backfill_FBF'])
    mat['conductivity'].update(dataset_material_id=dataset,gap_policy='error')
    assert np.isfinite(I.R.conductivity(mat,lower)) and np.isfinite(I.R.conductivity(mat,upper))
    for theta in [np.nextafter(lower,-np.inf),np.nextafter(upper,np.inf)]:
        with pytest.raises(ValueError):I.R.conductivity(mat,theta)
    table=C.PropertyTables({'material':mat},n=1500)
    assert not table.evaluate('material',np.array([lower,upper]))[2].any()


def test_duplicate_wet_endpoint_uses_existing_median_policy(monkeypatch):
    source=pd.DataFrame(dict(material_id=['FAKE']*4,curve_type=['thermal_conductivity_dryout']*4,
        x_unit=['%']*4,x_value=[.1,5.,10.001,10.001],y_value=[.5,1.,2.,2.2]))
    monkeypatch.setattr(I.R.pd,'read_csv',lambda *args,**kwargs:source)
    I.R._CURVE_CACHE.pop('FAKE',None)
    try:
        xs,ys=I.R.measured_curve('FAKE')
        assert xs[-1]==pytest.approx(.10001,abs=1e-15,rel=0.) and ys[-1]==pytest.approx(2.1)
        assert xs[0]==.001
    finally:I.R._CURVE_CACHE.pop('FAKE',None)
