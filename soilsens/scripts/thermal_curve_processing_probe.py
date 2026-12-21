"""Bound raw-curve/binning effects without changing or rerunning the solver."""
from pathlib import Path
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(key,'1')
import argparse,hashlib,json,sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.physics import coupled as C,hydro as H
from soilsens.experiments.darmstadt.checkpoint_io import signatures
from soilsens.scripts.drying_exposure_campaign import CASE

def processed(x,y,width):
    key=x if width==0. else np.round(x*(1./width))/(1./width)
    group=pd.DataFrame(dict(x=key,y=y)).groupby('x').y.median()
    lo,hi=float(x.min()),float(x.max());inside=(group.index.values>lo)&(group.index.values<hi)
    return np.r_[lo,group.index.values[inside],hi],np.r_[y[np.argmin(x)],group.values[inside],np.median(y[x==hi])]
def compare(a,b):
    knots=np.unique(np.r_[a[0],b[0]]);old=np.interp(knots,*a);new=np.interp(knots,*b);delta=new-old
    integral=np.sum(np.diff(knots)*(delta[:-1]**2+delta[:-1]*delta[1:]+delta[1:]**2)/3.)
    return dict(max_abs_lambda_difference_W_mK=float(abs(delta).max()),
        max_abs_relative_lambda_difference=float(abs(delta/old).max()),
        uniform_theta_RMS_lambda_difference_W_mK=float(np.sqrt(integral/(knots[-1]-knots[0]))),
        evaluation='Exact extrema and squared integral of piecewise-linear differences on union of knots;no arbitrary sampling resolution.')
def main(a):
    out=a.out;out.mkdir(parents=True,exist_ok=False);source=ROOT/'SoilSens_Ampacity_Dataset/03_Installation_and_Materials/Material_Curves.csv';data=pd.read_csv(source)
    widths=[0.,.0025,.005,.01];rows=[];curves={};raws={};checks=[]
    for name in ['sand','silt','loam','fbf']:
        raw=data[(data.material_id=='DARM_'+name.upper())&(data.curve_type=='thermal_conductivity_dryout')];assert (raw.x_unit=='%').all()
        x=raw.x_value.to_numpy()/100.;y=raw.y_value.to_numpy();raws[name]=(x,y)
        for width in widths:curves[(name,width)]=processed(x,y,width)
        expected=C.R.measured_curve('DARM_'+name.upper());actual=curves[(name,.005)]
        for old,new in zip(expected,actual):np.testing.assert_array_equal(old,new)
        checks.append(dict(material=name,current0p005_curve_bitwise_identical=True,source_points=len(x),source_support=[float(x.min()),float(x.max())]))
        for width in widths:
            candidate=curves[(name,width)];assert candidate[0][0]==x.min() and candidate[0][-1]==x.max()
            rows.append(dict(material=name,bin_width_theta=width,processed_points=len(candidate[0]),**compare(actual,candidate)))
    pd.DataFrame(rows).to_csv(out/'THERMAL_BINNING_DIFFERENCES.csv',index=False)
    folder=ROOT/'soilsens/results/corrective_research/stage2/drying_exposure/full_v1/fixed600';receipt=json.loads((folder/'COMPLETED.json').read_text());assert receipt['status']=='ok'
    result=folder/receipt['result'];assert hashlib.sha256(result.read_bytes()).hexdigest()==receipt['result_sha256']
    request=json.loads((folder/'REQUEST.json').read_text())
    for name,digest in request['input_sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    applied=json.loads((result.parent/(CASE+'_applied_configuration.json')).read_text())
    material=H.CassSaitoMaterial('sand','DARM_SAND',.391,clay_fraction=.01,n_tab=600,dry_endpoint_head_m=-1e5)
    model=C.CoupledModel(applied['config'],{'sand':'sand'},{'sand':material},transport=True,vapour=True,vapour_storage=True,
        thermal_liquid=False,thermal_liquid_gain=7.,liquid_face='integral',angular_sectors=8,balanced=False,gravity=True,
        backfill_init='scenario',footprint_correction=True,conductivity_convention='conductive_reference',property_reference_C=20.,heat_storage='fixed_reference')
    signature=signatures(model);paths=sorted((folder/'journal').glob('t_*h_*/state.npz'));paths=[paths[0].with_name('issue.npz')]+paths
    records=[];bindings=[]
    for path in paths:
        with np.load(path) as z:
            theta=z['theta'];t=float(z['t_h']);meta=json.loads(str(z['metadata_json'].item()))
            for key in ['config','grid','materials','water_options']:assert signature[key]==meta['signatures'][key]
        assert np.isfinite(theta).all()
        base=np.interp(theta,*curves[('sand',.005)])
        regions=dict(domain=model.hy.active,moisture_probe=(np.hypot(model.g.X,model.g.Y-.723)<=.03)&model.ground)
        for region,mask in regions.items():
            assert mask.any();weights=model.hy.V[mask];values=theta[mask]
            assert values.min()>=curves[('sand',.005)][0][0] and values.max()<=curves[('sand',.005)][0][-1]
            for width in widths:
                candidate=np.interp(values,*curves[('sand',width)]);difference=candidate-base[mask]
                records.append(dict(t_h=t,region=region,bin_width_theta=width,theta_min=float(values.min()),theta_max=float(values.max()),
                    max_abs_lambda_difference_W_mK=float(abs(difference).max()),max_abs_relative_lambda_difference=float(abs(difference/base[mask]).max()),
                    volume_weighted_RMS_lambda_difference_W_mK=float(np.sqrt(np.sum(weights*difference**2)/weights.sum())),
                    volume_weighted_mean_lambda_difference_W_mK=float(np.sum(weights*difference)/weights.sum())))
        bindings.append(dict(path=path.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),t_h=t))
    pd.DataFrame(records).to_csv(out/'ACCEPTED_SAND_STATE_LAMBDA_DIFFERENCES.csv',index=False)
    fig,axes=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    for ax,name in zip(axes.flat,['sand','silt','loam','fbf']):
        ax.plot(*raws[name],'k.',ms=2,label='Source points')
        for width in widths:
            ax.plot(*curves[(name,width)],label='Raw unique theta' if width==0. else f'Bin width{width:g}')
        ax.set_title(name.capitalize());ax.set_xlabel('Volumetric moisture');ax.set_ylabel('Measured-relation conductivity(W/mK)');ax.grid(alpha=.2);ax.legend(fontsize=7)
    fig.suptitle('Thermal-curve processing controls;all source endpoints preserved')
    for ext in ['png','svg']:fig.savefig(out/f'Thermal_Curve_Processing.{ext}',dpi=180)
    plt.close(fig)
    record=dict(checks=checks,source_states=bindings,source_csv_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        source_code_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),Path(C.R.__file__),Path(C.__file__),Path(H.__file__)]},
        physical_model_changed=False,solver_rerun=False,interpretation='Curve-processing sensitivity on complete-run accepted states;not a temperature prediction or physical confidence interval. Raw means exact-theta duplicates use existing endpoint/median conventions;no cable score or reference temperature selects bin width. Direct relation differences are not a re-evaluation of the coupled lookup or vapour subtraction.')
    (out/'VERIFIED.json').write_text(json.dumps(record,indent=2)+'\n')
    print(pd.DataFrame(rows)[['material','bin_width_theta','max_abs_lambda_difference_W_mK','max_abs_relative_lambda_difference']].to_string(index=False))
    print(pd.DataFrame(records).groupby(['region','bin_width_theta'])[['max_abs_lambda_difference_W_mK','max_abs_relative_lambda_difference']].max().to_string())
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);main(p.parse_args())
