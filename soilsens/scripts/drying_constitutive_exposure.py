"""Quantify constitutive support on verified saved states,without rerunning physics."""
from pathlib import Path
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(key,'1')
import argparse,hashlib,json,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.physics import coupled as C,hydro as H
from soilsens.experiments.darmstadt.checkpoint_io import signatures
from soilsens.scripts.drying_exposure_campaign import CASE,VARIANTS

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest_array(value):
    value=np.ascontiguousarray(value)
    return hashlib.sha256(str(value.shape).encode()+value.dtype.str.encode()+value.tobytes()).hexdigest()
def sample_fractions(volume,theta,region,conditions):
    weight=np.where(region,volume,0.);total=float(weight.sum());water=float((weight*theta).sum())
    if total<=0.:raise ValueError('No modeled physical volume in region')
    result=dict(modeled_volume_m3_per_m=total,liquid_storage_m3_per_m=water)
    for name,condition in conditions.items():
        result[name+'_volume_fraction']=float(weight[condition].sum()/total)
        result[name+'_liquid_storage_fraction']=float((weight*theta)[condition].sum()/water) if water>0. else None
    return result

def analyse(folder,out):
    request=json.loads((folder/'REQUEST.json').read_text());receipt=json.loads((folder/'COMPLETED.json').read_text())
    if receipt['status']!='ok':return 'failed_or_refused'
    result=folder/receipt['result'];assert sha(result)==receipt['result_sha256'];done=json.loads(result.read_text());assert done['completed_end_h']==840.
    settings=json.loads((result.parent/(CASE+'_applied_configuration.json')).read_text());nodes=request['hydraulic_table_nodes']
    mat=H.CassSaitoMaterial('sand','DARM_SAND',.391,n_tab=nodes,clay_fraction=.01,dry_endpoint_head_m=-1e5)
    cfg=settings['config'];model=C.CoupledModel(cfg,{'sand':'sand'},{'sand':mat},transport=True,vapour=True,vapour_storage=True,
        thermal_liquid=False,thermal_liquid_gain=7.,liquid_face='integral',angular_sectors=8,balanced=False,gravity=True,
        backfill_init='scenario',footprint_correction=True,conductivity_convention='conductive_reference',property_reference_C=20.,heat_storage=request['storage'])
    sig=signatures(model);raw=H.LMT._load_curves('DARM_SAND')
    without_tail=H.CassSaitoMaterial('sand','DARM_SAND',.391,n_tab=nodes,clay_fraction=.01)
    thermal,values=C.R.measured_curve('DARM_SAND')
    raw_frame=pd.read_csv(ROOT/'SoilSens_Ampacity_Dataset/03_Installation_and_Materials/Material_Curves.csv')
    raw_thermal=np.unique(raw_frame[(raw_frame.material_id=='DARM_SAND')&(raw_frame.curve_type=='thermal_conductivity_dryout')].x_value.to_numpy()/100.)
    limits=dict(measured_K_theta_min=float(raw['K_theta'].min()),measured_K_theta_max=float(raw['K_theta'].max()),
        raw_retention_theta_min=float(raw['retention_theta'].min()),raw_retention_theta_max=float(raw['retention_theta'].max()),
        raw_retention_head_min_m=float(raw['retention_psi_m'].min()),raw_retention_head_max_m=float(raw['retention_psi_m'].max()),
        thermal_theta_min=float(thermal.min()),thermal_theta_max=float(thermal.max()),
        dry_tail_theta_cutoff=float(without_tail.th_tab[0]),gap_threshold_theta=C.R.GAP_PTS,capacity_anchor_low_C=20.,capacity_anchor_high_C=70.)
    archive={}
    paths=sorted((folder/'journal').glob('t_*h_*/state.npz'))
    assert paths,'No immutable accepted-state generations'
    issue=paths[0].with_name('issue.npz');paths=[issue]+paths
    bindings=[]
    for path in paths:
        with np.load(path,allow_pickle=False) as z:
            t=float(z['t_h']);metadata=json.loads(str(z['metadata_json'].item()))
            for key in ['config','grid','materials','water_options']:assert metadata['signatures'][key]==sig[key],(folder.name,t,key)
            for key,value in sig['physical_options'].items():assert metadata['signatures']['physical_options'][key]==value,(t,key)
            state={key:z[key].copy() for key in ['T','theta','u','water_in']}
        assert all(np.isfinite(a).all() for a in state.values())
        assert state['theta'].shape==model.hy.active.shape and state['T'].shape==(model.th.Ntot,)
        np.testing.assert_allclose(model.hy.theta_of_psi(state['u'])[model.hy.active],state['theta'][model.hy.active],rtol=0.,atol=2e-10)
        if t in archive:
            for key in state:np.testing.assert_array_equal(state[key],archive[t][key])
        else:archive[t]=state
        bindings.append(dict(path=path.relative_to(ROOT).as_posix(),sha256=sha(path),t_h=t))
    times=sorted(archive);assert times[0]==0. and times[-1]==840. and len(times)==36 and np.array_equal(np.diff(times),np.full(35,24.))
    regions=dict(domain=model.hy.active,backfill=model.ground&(model.kinds=='backfill'),native=model.ground&(model.kinds=='native'),
        moisture_probe=(np.hypot(model.g.X,model.g.Y-.723)<=.03)&model.ground)
    rows=[]
    for t in times:
        state=archive[t];theta=state['theta'];temperature=state['T'][:model.g.N].reshape(model.g.Ny,model.g.Nx);head=state['u']
        j=np.clip(np.searchsorted(thermal,theta),1,len(thermal)-1)
        gap=(theta>thermal[j-1])&(theta<thermal[j])&((thermal[j]-thermal[j-1])>C.R.GAP_PTS)
        rj=np.clip(np.searchsorted(raw_thermal,theta),1,len(raw_thermal)-1)
        rawgap=(theta>raw_thermal[rj-1])&(theta<raw_thermal[rj])&((raw_thermal[rj]-raw_thermal[rj-1])>C.R.GAP_PTS)
        K=model.hmat['sand'].K_of(theta)
        conditions=dict(below_measured_K=theta<limits['measured_K_theta_min'],above_measured_K=theta>limits['measured_K_theta_max'],
            below_raw_retention=theta<limits['raw_retention_theta_min'],above_raw_retention=theta>limits['raw_retention_theta_max'],
            drier_than_raw_head=head<limits['raw_retention_head_min_m'],positive_head=head>0.,
            assumed_dry_tail=theta<limits['dry_tail_theta_cutoff'],at_K_floor=np.log10(K)<=-22.,
            thermal_dry_extension=theta<limits['thermal_theta_min'],thermal_wet_unsupported=theta>limits['thermal_theta_max'],
            configured_thermal_gap=gap,raw_thermal_gap=rawgap,capacity_below20=temperature<20.,capacity_above70=temperature>70.)
        for name,region in regions.items():
            if not region.any():continue
            rows.append(dict(variant=folder.name,t_h=t,region=name,cells=int(region.sum()),theta_min=float(theta[region].min()),
                theta_max=float(theta[region].max()),temperature_min_C=float(temperature[region].min()),temperature_max_C=float(temperature[region].max()),
                **sample_fractions(model.hy.V,theta,region,conditions)))
    out.mkdir(parents=True,exist_ok=False);frame=pd.DataFrame(rows);frame.to_csv(out/'SAVED_STATE_EXPOSURE.csv',index=False)
    summaries=[]
    for region,part in frame.groupby('region'):
        for key in [c for c in frame if c.endswith('_volume_fraction')]:
            summaries.append(dict(variant=folder.name,region=region,condition=key.removesuffix('_volume_fraction'),
                maximum_saved_volume_fraction=float(part[key].max()),fraction_at648=float(part.loc[part.t_h==648.,key].iloc[0]),fraction_at840=float(part.loc[part.t_h==840.,key].iloc[0]),
                sampled_integral_fraction_hours=float(np.trapz(part[key],part.t_h)),
                interpretation='24h-sampled modeled-volume exposure;not a flux/heat contribution or a bound on unsaved intermediate states.'))
    pd.DataFrame(summaries).to_csv(out/'EXPOSURE_SUMMARY.csv',index=False)
    (out/'VERIFIED.json').write_text(json.dumps(dict(state_count=len(times),start_h=times[0],end_h=times[-1],interval_h=24.,
        verified_signatures=['config','grid','materials','water_options','all reconstructed physical_options;stored surface option is not used for analysis'],
        theta_head_consistency_tolerance=2e-10,limits=limits,source_states=bindings,
        analysis_source_sha256=sha(Path(__file__)),source_result_sha256=sha(result),
        no_physics_rerun=True,scope='Exact modeled geometry/hydraulic tables reconstructed only for support classification and weights. No thermal/hydraulic step or boundary forcing is recomputed. All state arrays are read from accepted full-run journals.'),indent=2)+'\n')
    if folder.name=='integrated2400':
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig,axes=plt.subplots(2,2,figsize=(11,7),layout='constrained')
        for col,t in enumerate([648.,840.]):
            state=archive[t];T=state['T'][:model.g.N].reshape(model.g.Ny,model.g.Nx)
            for row,(field,lo,hi,label) in enumerate([(T,0.,95.,'Temperature(C)'),(state['theta'],0.,mat.phi,'Volumetric water content')]):
                ax=axes[row,col];plot=ax.pcolormesh(model.g.xe,model.g.ye,np.ma.masked_where(~model.hy.active,field),shading='flat',vmin=lo,vmax=hi,cmap='inferno' if row==0 else 'viridis')
                ax.invert_yaxis();ax.set_title(f'{t:g}h');ax.set_xlabel('Horizontal position(m)');ax.set_ylabel('Depth(m)');fig.colorbar(plot,ax=ax,label=label)
        fig.suptitle('Accepted integrated2400 states;full modeled domain;assumed original initialization')
        for ext in ['png','svg']:fig.savefig(out/f'Accepted_Physical_Fields.{ext}',dpi=180)
        plt.close(fig)
    return 'complete'

def main(a):
    base=ROOT/'soilsens/results/corrective_research/stage2/drying_exposure/full_v1';out=a.out;out.mkdir(parents=True,exist_ok=True)
    for variant in VARIANTS:
        folder=base/variant;destination=out/variant
        if (destination/'VERIFIED.json').exists():print('SKIP_COMPLETE',variant);continue
        if not (folder/'COMPLETED.json').exists():print('SKIP_INCOMPLETE',variant);continue
        print('EXPOSURE',variant,analyse(folder,destination),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);main(p.parse_args())
