"""Table controls cannot silently reuse an incompatible material."""
import numpy as np
import pytest
from test_coupled import small_cfg,HMAP
from soilsens.src.physics import hydro as H,environment as E
from soilsens.src.assessment import coupled_service as S
from soilsens.src.assessment.physics_profiles import resolve_physics_profile
from soilsens.experiments.darmstadt.checkpoint_io import save_checkpoint,restore_checkpoint

def model(nodes=None):
    env=E.Environment(np.array([-96.,72.]),np.full((5,2),15.),np.full((5,2),.2),np.zeros(2),'fixed_reference')
    options={} if nodes is None else dict(hydraulic_table_nodes=nodes)
    m,_,_=S.make_model(env,small_cfg(),HMAP,native_init='scenario',backfill_init='scenario',balanced=False,**options)
    m.initialise(0.);return m

def test_default_and_explicit600_keep_identical_coupled_states():
    a=model();b=model(600)
    for _ in range(2):a.step(300.,.01);b.step(300.,.01)
    np.testing.assert_array_equal(a.th.T,b.th.T);np.testing.assert_array_equal(a.hy.theta,b.hy.theta)
    assert a.hmat['sand'].table_nodes==600

def test_resolution_reaches_material_cache_and_checkpoint(tmp_path):
    a=model(600);b=model(1200)
    assert len(a.hmat['sand'].th_tab)==660 and len(b.hmat['sand'].th_tab)==1260
    path=tmp_path/'state.npz';save_checkpoint(a,path)
    with pytest.raises(ValueError,match='configuration/material'):restore_checkpoint(b,path)

@pytest.mark.parametrize('value',[True,1,0,-1,600.,np.nan])
def test_invalid_table_controls_refuse_before_construction(value):
    with pytest.raises(ValueError,match='hydraulic_table_nodes'):model(value)
    with pytest.raises(ValueError,match='integer n_tab'):H.HydraulicMaterial('sand','DARM_SAND',.391,n_tab=value)

def test_profile_refinement_is_explicit_and_coarsening_refuses():
    options,_=resolve_physics_profile('sand_closed_screening_v2',{'hydraulic_table_nodes':1200})
    assert options['hydraulic_table_nodes']==1200
    with pytest.raises(ValueError,match='only be refined'):
        resolve_physics_profile('sand_closed_screening_v2',{'hydraulic_table_nodes':300})
