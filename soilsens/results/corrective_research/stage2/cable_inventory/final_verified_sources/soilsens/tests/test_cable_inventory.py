"""Independent metal-volume, shell-resistance and conservation contracts."""
import copy,math
import numpy as np
import pytest
import scipy.sparse as sp
from soilsens.src.physics import cable_construction as CC,environment as E
from soilsens.src.assessment import coupled_service as S
from soilsens.src.assessment.physics_profiles import resolve_physics_profile
from soilsens.experiments.darmstadt.checkpoint_io import save_checkpoint,restore_checkpoint
from test_angular_cable import fixed_environment_steady
X=S.C.X2D;R=S.C.R

def case(basis='envelope',layers='legacy_polymer'):
    env=E.Environment(np.array([-96.,72.]),np.full((5,2),20.),np.full((5,2),.12),np.zeros(2),'fixed_reference')
    cfg,hmap=S.build_case(env,arrangement='single_direct',backfill_material='sand_bed',h_fine_m=.004,
        conductor_capacity_basis=basis,cable_layer_model=layers)
    return env,cfg,hmap

def test_default_is_noop_and_alternative_does_not_mutate_input():
    _,cfg,_=case();before=copy.deepcopy(cfg)
    assert CC.configure(cfg) is cfg
    CC.configure(cfg,conductor_capacity_basis='nominal_metal',cable_layer_model='catalogue_copper_tape')
    assert cfg==before

@pytest.mark.parametrize('sectors',[None,1,8,32])
def test_nominal_conductor_inventory_and_identical_steady_operators(sectors):
    _,base,_=case();_,changed,_=case('nominal_metal')
    if sectors==32:
        for cfg in [base,changed]:cfg['domain']['cross_section']['h_fine_m']=.002
    a=X.build_model(base,angular_sectors=sectors);b=X.build_model(changed,angular_sectors=sectors)
    nominal=177.3e-6;Cv=3.45e6
    assert b.chains[0]['C'][b.chains[0]['is_cond']].sum()==pytest.approx(Cv*nominal,rel=2e-15)
    for key in ['data','indices','indptr']:np.testing.assert_array_equal(getattr(a.K,key),getattr(b.K,key))
    sa,qa=X._sources(a,[750.],[60.],0.);sb,qb=X._sources(b,[750.],[60.],0.)
    np.testing.assert_array_equal(sa,sb);assert qa==qb

@pytest.mark.parametrize('sectors',[None,8])
def test_adiabatic_manufactured_heating_uses_nominal_mass(sectors):
    _,cfg,_=case('nominal_metal');cfg['cable_types']['SW350']['conductor']['alpha_per_K']['value']=0.
    for side in ['top','bottom','left','right']:cfg['domain']['cross_section'][side]='adiabatic'
    m=X.build_model(cfg,angular_sectors=sectors);m.initialise(0.)
    m.K=sp.csr_matrix((m.Ntot,m.Ntot));m.K_FF=sp.csr_matrix((len(m.free),len(m.free)));m.K_FD=None
    before=m.T.copy();q=750.**2*.10171e-3*(1.+.0074);dt=60.
    m.thermal_step(750.,0.,dt/3600.,dt,picard=40)
    ch=m.chains[0];ids=ch['idx'][ch['is_cond']]
    expected=20.+q*dt/(3.45e6*177.3e-6)
    np.testing.assert_allclose(m.T[ids],expected,rtol=0.,atol=2e-11)
    assert float((m.C*(m.T-before))[m.free].sum())==pytest.approx(q*dt,abs=1e-7)

@pytest.mark.parametrize('sectors',[1,8])
def test_tape_replaces_pvc_with_the_analytic_shell_resistance(sectors):
    _,base,_=case();_,changed,_=case(layers='catalogue_copper_tape')
    a=X.build_model(base,angular_sectors=sectors);b=X.build_model(changed,angular_sectors=sectors)
    inner=1.162*.0254/2.;outer=inner+5*.001*.0254/(1.-.25)
    delta=math.log(outer/inner)/(2*math.pi)*(1/390.-1/.2)
    assert fixed_environment_steady(b)-fixed_environment_steady(a)==pytest.approx(20.*delta,abs=1e-7)
    ia=CC.inventory(base)['SW350'];ib=CC.inventory(changed)['SW350']
    assert ib['nonconductor_layer_resistance_K_m_per_W']-ia['nonconductor_layer_resistance_K_m_per_W']==pytest.approx(delta,abs=1e-14)
    assert ib['total_cable_capacity_J_per_mK']-ia['total_cable_capacity_J_per_mK']==pytest.approx((3.45e6-2.e6)*math.pi*(outer**2-inner**2),abs=1e-10)

def test_coupled_angular_alternative_conserves_and_rejects_wrong_restart(tmp_path):
    env,cfg,hmap=case('nominal_metal','catalogue_copper_tape')
    m,_,_=S.make_model(env,cfg,hmap,balanced=False,angular_sectors=8,heat_storage='integrated_capacity')
    m.initialise(0.);m.step(500.,.01)
    assert m.last_diagnostics['mass_residual']<1e-8
    assert m.last_diagnostics['local_energy_residual_max_J_per_m']<1e-5
    path=tmp_path/'state.npz';save_checkpoint(m,path)
    env,cfg,hmap=case();old,_,_=S.make_model(env,cfg,hmap,balanced=False,angular_sectors=8,heat_storage='integrated_capacity');old.initialise(0.)
    with pytest.raises(ValueError,match='shape|configuration/material'):restore_checkpoint(old,path)

def test_radial_solver_receives_the_same_nominal_inventory():
    base=R.load_config(S.INS.MX.pge_example());cfg=CC.configure(base,conductor_capacity_basis='nominal_metal',cable_layer_model='catalogue_copper_tape')
    grid=R.build_grid(cfg);sel=grid['rid']==0
    material=cfg['materials'][cfg['cable_types']['SW350']['conductor']['material_ref']]
    assert (R.heat_capacity(material,None)*grid['area'][sel]).sum()==pytest.approx(3.45e6*177.3e-6,rel=2e-15)
    assert any(region['name']=='screen_copper_tape' for region in grid['regions'])

@pytest.mark.parametrize('value',[0.,-1.,np.nan,.001])
def test_impossible_nominal_area_refuses_without_clipping(value):
    _,cfg,_=case();cfg['cable_types']['SW350']['conductor']['area_m2']['value']=value
    with pytest.raises(ValueError,match='Positive finite|exceeds'):CC.configure(cfg,conductor_capacity_basis='nominal_metal')

def test_tape_scope_geometry_and_profile_labels_are_guarded():
    _,cfg,_=case();wrong=copy.deepcopy(cfg)
    wrong['cable_types']['SW350']['conductor']['R_dc_ref_ohm_per_m']['source']='Uncharacterized generic cable'
    with pytest.raises(ValueError,match='restricted'):CC.configure(wrong,cable_layer_model='catalogue_copper_tape')
    tiny=copy.deepcopy(cfg);jacket=tiny['cable_types']['SW350']['layers'][-1]
    jacket['r_outer_m']['value']=jacket['r_inner_m']['value']+1e-4
    with pytest.raises(ValueError,match='no jacket'):CC.configure(tiny,cable_layer_model='catalogue_copper_tape')
    for key,value in [('conductor_capacity_basis','nominal_metal'),('cable_layer_model','catalogue_copper_tape')]:
        with pytest.raises(ValueError,match='Profile conflict'):resolve_physics_profile('sand_closed_screening_v2',{key:value})

def test_unknown_construction_alternatives_refuse():
    _,cfg,_=case()
    with pytest.raises(ValueError,match='conductor_capacity_basis'):CC.configure(cfg,conductor_capacity_basis='fit_to_data')
    with pytest.raises(ValueError,match='cable_layer_model'):CC.configure(cfg,cable_layer_model='fit_to_data')


def test_multicore_inventory_cannot_be_silently_reduced():
    cfg=S.INS.MX.darmstadt_lv()
    with pytest.raises(ValueError,match='never silently reduce'):CC.inventory(cfg)
    with pytest.raises(ValueError,match='single-core'):CC.configure(cfg,conductor_capacity_basis='nominal_metal')


def test_configuration_alternatives_refuse_reapplication():
    _,cfg,_=case()
    for options in [dict(conductor_capacity_basis='nominal_metal'),dict(cable_layer_model='catalogue_copper_tape'),
        dict(conductor_capacity_basis='nominal_metal',cable_layer_model='catalogue_copper_tape')]:
        once=CC.configure(cfg,**options)
        assert CC.configure(once) is once
        with pytest.raises(ValueError,match='already applied'):CC.configure(once,**options)
