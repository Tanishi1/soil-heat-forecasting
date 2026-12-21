"""Analytical regressions for the confirmed C030/C057/C067 defects."""
import copy
import numpy as np
import pytest
from soilsens.src.physics import coupled as C, installation as I
from soilsens.src.forecasting.selection import accepted_checkpoint


@pytest.mark.parametrize('temperature', [-10., 0., 20., 25., 70., 90., 105.])
def test_copper_resistance_same_line_at_every_reference(temperature):
    ct=I.MX.pge_example()['cable_types']['SW350']
    conductor=ct['conductor']; a25=I.R.val(conductor['alpha_per_K'])
    r25=I.R.val(conductor['R_dc_ref_ohm_per_m'])
    expected=(1+.00393*(temperature-20.))/(1+.00393*5.)
    assert (1+a25*(temperature-25.)) == pytest.approx(expected,rel=1e-14)
    loss=I.R.conductor_loss_per_m(ct,300.,temperature)
    # The source function also applies the separately declared loss factors.
    assert loss == pytest.approx(300.**2*r25*expected*(1+.0074),rel=1e-13)


def test_catalogue_reference_conversion_and_aluminium_unchanged(monkeypatch):
    base=I.MX.pge_example()['cable_types']['SW350']
    cable=I.supported_cables()[0]; table=I.catalogue(); old=table.copy()
    table.loc[table.cable_id==cable,'dc_resistance_ref_temp_C']=40.
    monkeypatch.setattr(I,'catalogue',lambda:table.copy())
    updated=I.cable_type_from_catalogue(cable,base)
    assert I.R.val(updated['conductor']['alpha_per_K'])==pytest.approx(.00393/(1+.00393*20.))
    assert I.R.val(base['conductor']['T_ref_C'])==25.
    aluminium=I.MX.darmstadt_trefoil()['cable_types']
    for ct in aluminium.values():
        assert I.R.val(ct['conductor']['alpha_per_K'])==.00403
        assert I.R.val(ct['conductor']['T_ref_C'])==20.


@pytest.mark.parametrize('dataset',['DARM_SAND','DARM_SILT','DARM_LOAM','DARM_FBF'])
@pytest.mark.parametrize('n',[150,1500,3000])
def test_measured_exact_endpoints_knots_and_real_gaps(dataset,n):
    mat=copy.deepcopy(I.MX.pge_example()['materials']['backfill_FBF'])
    mat['conductivity']['dataset_material_id']=dataset
    xs,_=I.R.measured_curve(dataset)
    tables=C.PropertyTables({'bed':mat},n=n)
    k,capacity,bad=tables.evaluate('bed',xs)
    assert not bad.any(), (dataset,n,xs[bad])
    assert np.all(np.isfinite(k)) and np.all(capacity>0.)
    assert k[0]==pytest.approx(I.R.conductivity(mat,float(xs[0])),rel=1e-14)
    assert k[-1]==pytest.approx(I.R.conductivity(mat,float(xs[-1])),rel=1e-14)
    outside=np.array([np.nextafter(xs[0],-np.inf),np.nextafter(xs[-1],np.inf),np.nan])
    assert tables.evaluate('bed',outside)[2].all()
    assert tables.support_reasons('bed',outside).tolist()==['dry_range','wet_range','numerical']
    for j in np.where(np.diff(xs)>I.R.GAP_PTS)[0]:
        assert tables.evaluate('bed',np.array([(xs[j]+xs[j+1])/2]))[2][0]
        assert tables.support_reasons('bed',np.array([(xs[j]+xs[j+1])/2]))[0]=='gap'


def test_dry_extension_and_johansen_exact_limits():
    mats=copy.deepcopy(I.MX.pge_example()['materials'])
    mats['backfill_FBF']['conductivity'].update(dry_extension='constant_to_zero',gap_policy='interpolate_labelled')
    tables=C.PropertyTables(mats)
    assert not tables.evaluate('backfill_FBF',np.array([0.,1e-12]))[2].any()
    phi=I.R.val(mats['native_sand']['conductivity']['porosity'])
    assert not tables.evaluate('native_sand',np.array([phi]))[2].any()
    assert tables.evaluate('native_sand',np.array([0.,np.nextafter(phi,np.inf)]))[2].all()
    sand=copy.deepcopy(mats['backfill_FBF']);sand['conductivity']['dataset_material_id']='DARM_SAND'
    assert C.PropertyTables({'sand':sand}).evaluate('sand',np.array([.3832,.3680]))[2].all()


def test_actual_threshold_selected_epoch_not_raw_minimum():
    history=[dict(epoch=j+1,val_loss=v) for j,v in enumerate([1.,.8,.79995,.79991])]
    selected=accepted_checkpoint(history)
    assert selected['best_epoch']==selected['best_state_epoch']==2
    assert selected['best_val_loss']==.8
    assert selected['raw_min_epoch']==4
    assert accepted_checkpoint(history[:2])['best_epoch']==2
    for bad in [[],[dict(epoch=1,val_loss=np.nan)]]:
        with pytest.raises(ValueError):accepted_checkpoint(bad)


def test_refusal_classification_is_compatible_and_directional():
    mat=copy.deepcopy(I.MX.pge_example()['materials']['backfill_FBF'])
    tables=C.PropertyTables({'bed':mat})
    xs,_=I.R.measured_curve('DARM_FBF')
    for value,status in [(xs[-1]+.01,'wet_range_unsupported'),(xs[0]-.01,'dry_range_unsupported'),(np.nan,'property_evaluation_failure')]:
        theta=np.array([value]);bad=tables.evaluate('bed',theta)[2]
        error=tables.support_error('bed',theta,bad)
        assert isinstance(error,C.DryRangeUnsupported) and error.status==status


def test_ensemble_scores_predictions_before_error():
    from soilsens.src.forecasting.aggregation import mean_prediction
    members=[np.array([1.,-2.]),np.array([-1.,2.])]
    assert np.mean(np.abs(mean_prediction(members)))==0.
    assert np.mean([np.mean(np.abs(p)) for p in members])==1.5
    with pytest.raises(ValueError):mean_prediction([np.ones(2),np.ones(3)])


def test_cluster_sum_bootstrap_matches_original_event_concatenation():
    from soilsens.src.forecasting.aggregation import cluster_bootstrap_mean
    diff=np.array([1.,2.,-3.,4.,8.,-2.]);clusters=np.array([0,0,1,2,2,2])
    rng=np.random.RandomState(42);labels=np.unique(clusters);draws=[]
    for _ in range(200):
        ids=np.concatenate([np.where(clusters==k)[0] for k in rng.choice(labels,len(labels))])
        draws.append(diff[ids].mean())
    np.testing.assert_allclose(cluster_bootstrap_mean(diff,clusters,n=200),np.percentile(draws,[2.5,97.5]),rtol=1e-14,atol=1e-14)
