"""Independent state-function, manufactured heating and coupled conservation tests."""
import numpy as np
import pytest
import scipy.sparse as sp
from test_coupled import small_cfg,HMAP,SAND
from make_examples import sn
from soilsens.src.physics import coupled as C,enthalpy_storage as ES
from soilsens.experiments.darmstadt.checkpoint_io import save_checkpoint,restore_checkpoint


def build(mode='integrated_capacity',*,transport=True,constant=False,angular=None):
    cfg=small_cfg(h_fine=.004 if angular else .008)
    for name in ['soil','soil2']:
        cfg['materials'][name]['heat_capacity']=dict(type='bulk_porous',dry_bulk_density_kg_per_m3=sn(1600.,"kg/m3","assumed","manufactured verification"),
            solid_specific_heat_20C_J_per_kgK=sn(700. if not constant else 800.,"J/kgK","assumed","manufactured verification"),
            solid_specific_heat_70C_J_per_kgK=sn(900. if not constant else 800.,"J/kgK","assumed","manufactured verification"))
    for side in ['top','bottom','left','right']:cfg['domain']['cross_section'][side]='adiabatic'
    m=C.CoupledModel(cfg,HMAP,{'sand':SAND},heat_storage=mode,transport=transport,balanced=False,gravity=False,
        vapour=True,vapour_storage=True,angular_sectors=angular)
    m.initialise(0.);return m


def total_energy(m):
    sensible=ES.energy_and_capacity(m,m.th.T)[0]
    return float(sensible[m.th.free].sum()+(m.hy.vapour_enthalpy(m.hy.theta,m.th.T_field())*m.hy.V)[m.hy.active].sum())


@pytest.mark.parametrize('target',[10.,20.,45.,70.,80.])
def test_manufactured_isolated_heating_cooling_integrates_capacity(target):
    m=build(transport=False);th=m.th;N=th.Ntot
    th.K=sp.csr_matrix((N,N));th.K_FF=sp.csr_matrix((len(th.free),len(th.free)));th.K_FD=None
    target_field=th.T.copy();target_field[:m.g.N][m.ground.ravel()]=target
    before=ES.energy_and_capacity(m,th.T)[0]
    # Independent analytic integral for the manufactured rho/cs20/cs70,
    # rather than deriving the imposed source through the function under test.
    def known_H(T):
        return (1600.*700.+m.hy.theta*1000.*4182.)*T+1600.*4.*(.5*np.clip(T-20.,0.,50.)**2+50.*np.maximum(T-70.,0.))
    exact=before.copy();mask=m.ground.ravel()
    exact[:m.g.N][mask]=(known_H(target)*(m.g.DX*m.g.DY)).ravel()[mask]
    dt=3600.;extra=(exact-before)/dt
    ES.thermal_step(m,0.,0.,1.,dt,before,extra)
    np.testing.assert_allclose(th.T[th.free],target_field[th.free],rtol=0.,atol=2e-11)
    after=ES.energy_and_capacity(m,th.T)[0]
    assert abs(float((after-before-dt*extra)[th.free].sum()))<1e-5


@pytest.mark.parametrize('transport',[False,True])
def test_constant_capacity_limit_matches_old_formulation(transport):
    old=build('fixed_reference',constant=True,transport=transport)
    new=build(constant=True,transport=transport)
    for _ in range(3):old.step(300.,.02);new.step(300.,.02)
    np.testing.assert_allclose(new.th.T,old.th.T,rtol=0.,atol=1e-10)
    np.testing.assert_allclose(new.hy.theta,old.hy.theta,rtol=0.,atol=1e-12)


@pytest.mark.parametrize('angular',[None,8])
def test_closed_coupled_variable_capacity_conserves_phase_mass_and_enthalpy(angular):
    m=build(angular=angular)
    m.th.T[:m.g.N]=np.where(m.g.X<0.,70.,20.).ravel();m._apply_props(m.hy.theta)
    m.hy.temperature=m.th.T_field().copy();before=total_energy(m);water=m.hy.total_water_m3_per_m()
    for _ in range(4):m.step(0.,15/3600.)
    assert abs(total_energy(m)-before)<1e-4
    assert abs(m.hy.total_water_m3_per_m()-water)<1e-11
    assert m.last_diagnostics['energy_residual_rel']<1e-10
    assert m.last_diagnostics['local_energy_residual_max_J_per_m']<1e-5


def test_resume_and_incompatible_storage_rejection(tmp_path):
    a=build();a.step(300.,.01);path=tmp_path/'state.npz';saved=save_checkpoint(a,path)
    a.step(400.,.01);b=build();restore_checkpoint(b,path,expected_sha=saved['sha256']);b.step(400.,.01)
    np.testing.assert_allclose(a.th.T,b.th.T,rtol=0.,atol=1e-11)
    np.testing.assert_allclose(a.hy.theta,b.hy.theta,rtol=0.,atol=1e-13)
    with pytest.raises(ValueError,match='configuration/material'):restore_checkpoint(build('fixed_reference'),path)


def test_temperature_dependent_capacity_is_derivative_of_stored_energy():
    m=build();T=m.th.T.copy();T[:m.g.N]=45.;eps=1e-3
    plus=ES.energy_and_capacity(m,T+eps)[0];minus=ES.energy_and_capacity(m,T-eps)[0]
    _,dH=ES.energy_and_capacity(m,T)
    np.testing.assert_allclose((plus-minus)[m.th.free]/(2*eps),dH[m.th.free],rtol=1e-10,atol=1e-6)


def test_rejected_variable_storage_step_restores_state(monkeypatch):
    m=build(transport=False);old=m.snapshot();oldC=m.th.C.copy()
    def reject(*args,**kwargs):m.th.T+=20.;raise ValueError('manufactured cancellation')
    monkeypatch.setattr(ES,'thermal_step',reject)
    with pytest.raises(ValueError,match='manufactured'):m.step(300.,.1)
    np.testing.assert_array_equal(m.th.T,old.T);np.testing.assert_array_equal(m.hy.theta,old.theta)
    np.testing.assert_array_equal(m.th.C,oldC)


def test_historical_profiles_explicitly_pin_old_storage():
    from soilsens.src.assessment.physics_profiles import final_profile_options,resolve_physics_profile
    for name,options in final_profile_options().items():
        assert options['heat_storage']=='fixed_reference'
        with pytest.raises(ValueError,match='Profile conflict for heat_storage'):
            resolve_physics_profile(name,{'heat_storage':'integrated_capacity'})


def test_unknown_heat_storage_is_refused():
    with pytest.raises(ValueError,match='heat-storage'):
        build('unregistered_model')
