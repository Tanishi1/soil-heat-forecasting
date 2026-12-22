"""Source-processing alternatives must change the active relation, not its support or guards."""
import copy
import numpy as np
import pandas as pd
import pytest
from soilsens.src.physics import coupled as C, installation as I, environment as E
from soilsens.src.assessment import coupled_service as S
from soilsens.src.assessment.physics_profiles import resolve_physics_profile, PROFILE_NAME
from soilsens.experiments.darmstadt.checkpoint_io import save_checkpoint, restore_checkpoint


@pytest.mark.parametrize('dataset', ['DARM_SAND', 'DARM_SILT', 'DARM_LOAM', 'DARM_FBF'])
def test_default_is_exact_legacy_curve_and_raw_preserves_source_knots(dataset):
    frame=pd.read_csv(I.R.PKG/'03_Installation_and_Materials/Material_Curves.csv',low_memory=False)
    source=frame[(frame.material_id==dataset)&(frame.curve_type=='thermal_conductivity_dryout')]
    x=source.x_value.to_numpy()/100.;y=source.y_value.to_numpy()
    expected=[]
    for processing in ['binned_0p005','raw_unique']:
        group_x=np.round(x*200)/200 if processing=='binned_0p005' else x
        group=pd.DataFrame(dict(x=group_x,y=y)).groupby('x').y.median()
        inside=(group.index>x.min())&(group.index<x.max())
        pair=(np.r_[x.min(),group.index[inside],x.max()],np.r_[y[np.argmin(x)],group.values[inside],np.median(y[x==x.max()])])
        expected.append(pair)
        actual=I.R.measured_curve(dataset,processing)
        for a,b in zip(actual,pair):np.testing.assert_array_equal(a,b)
    for order in [list(reversed(I.R.THERMAL_CURVE_PROCESSING)),list(I.R.THERMAL_CURVE_PROCESSING)]:
        I.R._CURVE_CACHE.pop(dataset,None);I.R._CURVE_CACHE.pop((dataset,'raw_unique'),None)
        for processing in order:
            for actual,wanted in zip(I.R.measured_curve(dataset,processing),expected[I.R.THERMAL_CURVE_PROCESSING.index(processing)]):
                np.testing.assert_array_equal(actual,wanted)
    for actual,wanted in zip(I.R.measured_curve(dataset),expected[0]):np.testing.assert_array_equal(actual,wanted)


def test_raw_duplicate_and_gap_policies_are_used_by_lookup(monkeypatch):
    frame=pd.DataFrame(dict(material_id=['PROCESS_TEST']*6,curve_type=['thermal_conductivity_dryout']*6,
        x_unit=['%']*6,x_value=[.1,1.05,1.05,3.14,6.,6.],y_value=[.5,1.,1.4,2.,3.,3.4]))
    monkeypatch.setattr(I.R.pd,'read_csv',lambda *a,**k:frame)
    for key in ['PROCESS_TEST',('PROCESS_TEST','raw_unique')]:I.R._CURVE_CACHE.pop(key,None)
    try:
        mat=copy.deepcopy(I.MX.pge_example()['materials']['backfill_FBF'])
        mat['conductivity'].update(dataset_material_id='PROCESS_TEST',gap_policy='error',processing='raw_unique')
        x,y=I.R.measured_curve('PROCESS_TEST','raw_unique')
        assert y[1]==pytest.approx(1.2) and y[-1]==pytest.approx(3.2)
        table=C.PropertyTables({'soil':mat},n=30)
        assert table.support_reasons('soil',np.array([.02]))[0]=='gap'
        assert table.evaluate('soil',np.array([.02]))[2][0]
        with pytest.raises(ValueError,match='gap'):I.R.conductivity(mat,.02)
        mat['conductivity']['processing']='binned_0p005'
        assert C.PropertyTables({'soil':mat},n=30).support_reasons('soil',np.array([.02]))[0]==''
    finally:
        for key in ['PROCESS_TEST',('PROCESS_TEST','raw_unique')]:I.R._CURVE_CACHE.pop(key,None)


def environment():
    t=np.arange(-1.,1.01,.25)
    return E.Environment(t,np.full((5,len(t)),20.),np.full((5,len(t)),.1),np.zeros(len(t)),'persistence')


def build(processing):
    env=environment()
    cfg,hmap=S.build_case(env,backfill_material='sand_bed',arrangement='single_direct',h_fine_m=.004,
        initial_time_h=-.5,horizon_h=.5,thermal_curve_processing=processing)
    model,_,_=S.make_model(env,cfg,hmap,balanced=False,angular_sectors=8,liquid_face='integral',initial_time_h=-.5)
    model.initialise(0.)
    return model


def test_processing_reaches_active_cells_and_checkpoint_rejects_cross_method(tmp_path):
    raw=build('raw_unique');binned=build('binned_0p005')
    assert raw.physical_options['thermal_curve_processing']=={'sand_bed':'raw_unique'}
    assert 'thermal_curve_processing' not in binned.physical_options
    mask=raw.ground_materials['sand_bed']
    assert np.any(raw.th.k[mask]!=binned.th.k[mask])
    diag=raw.step(400.,.125)
    assert diag['mass_residual']<1e-6
    assert diag['energy_residual_rel']<1e-9
    path=tmp_path/'raw.npz';save_checkpoint(raw,path)
    old=binned.th.T.copy()
    with pytest.raises(ValueError,match='configuration/material'):restore_checkpoint(binned,path)
    np.testing.assert_array_equal(binned.th.T,old)
    again=build('raw_unique');restore_checkpoint(again,path)
    raw.step(400.,.125);again.step(400.,.125)
    np.testing.assert_array_equal(raw.th.T,again.th.T)
    np.testing.assert_array_equal(raw.hy.theta,again.hy.theta)


def test_default_builder_identity_unknown_methods_and_profile_conflict():
    env=environment();args=dict(backfill_material='silt_bed',initial_time_h=-.5,horizon_h=.5)
    cfg,hmap=S.build_case(env,**args)
    explicit,hmap2=S.build_case(env,thermal_curve_processing='binned_0p005',**args)
    assert cfg==explicit and hmap==hmap2
    assert all('processing' not in m.get('conductivity',{}) for m in cfg['materials'].values())
    raw,_=S.build_case(env,thermal_curve_processing='raw_unique',**args)
    assert raw['materials']['silt_bed']['conductivity']['processing']=='raw_unique'
    I.R.validate_config(raw)
    with pytest.raises(I.R.ConfigError,match='Unknown'):S.build_case(env,thermal_curve_processing='bad',**args)
    with pytest.raises(I.R.ConfigError,match='Unknown'):I.R.measured_curve('DARM_SAND','bad')
    raw['materials']['silt_bed']['conductivity']['processing']='bad'
    with pytest.raises(Exception):I.R.validate_config(raw)
    with pytest.raises(ValueError,match='Profile conflict'):resolve_physics_profile(PROFILE_NAME,dict(thermal_curve_processing='raw_unique'))


def test_assessment_executes_declared_raw_processing():
    result=S.assess_coupled('test','2020-01-01','persistence',env_override=environment(),search=False,save=False,
        prior_A=200.,proposed_A=400.,pre_h=.5,horizon_h=.5,dt_h=.125,arrangement='single_direct',
        backfill_material='sand_bed',h_fine_m=.004,balanced=False,angular_sectors=8,
        thermal_curve_processing='raw_unique')
    assert result['status']=='ok',result
    assert result['active_physical_options']['thermal_curve_processing']=={'sand_bed':'raw_unique'}
    assert result['measured_property_policy']['sand_bed']['processing']=='raw_unique'
