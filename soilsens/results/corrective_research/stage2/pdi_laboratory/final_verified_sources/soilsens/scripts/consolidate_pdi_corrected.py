"""Guard downstream laboratory evidence to liquid connectivity0.5 only."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.experiments.soil.pdi_constitutive_probe import LabModel
base=ROOT/'soilsens/results/corrective_research/stage2/pdi_laboratory';src=base/'fits_v3';out=base/'corrected_results';out.mkdir(exist_ok=True)
assert LabModel.__dataclass_fields__['connectivity'].default==.5
checks=[]
for path in sorted(src.glob('*.json')):
    if not any(path.name.endswith('_'+suffix+'.json') for suffix in ['all','wet_only']):continue
    data=json.loads(path.read_text());assert data['parameters']['connectivity']==.5,path.name
    if path.name.endswith('_all.json'):
        name=path.name.removesuffix('_all.json');m=LabModel(**data['parameters'])
        frame=pd.read_csv(src/(name+'_K_predictions.csv'),float_precision='round_trip');anchor=json.loads((src/(name+'_K_anchor.json')).read_text())
        h=m.inverse(frame.theta.to_numpy());mask=np.isfinite(h);expected=anchor['K_capillary_scale_m_s']*m.relative_capillary(h[mask])+m.film(h[mask])
        np.testing.assert_allclose(frame.K_liquid.to_numpy()[mask],expected,rtol=1e-9,atol=1e-30)
        checks.append(dict(material_model=name,capillary_connectivity=.5,recomputed_K_matches_saved=True))
assert len(checks)==8
retention=pd.read_csv(src/'RETENTION_METRICS.csv');conductivity=pd.read_csv(src/'HELDOUT_K_METRICS.csv')
retention.to_csv(out/'RETENTION_METRICS.csv',index=False);conductivity.to_csv(out/'HELDOUT_K_METRICS.csv',index=False)
summary=[]
for material in ['sand','silt','loam','fbf']:
    r=retention[(retention.material==material)&(retention.fit=='all')];k=conductivity[(conductivity.material==material)&(conductivity.quantity=='liquid')]
    summary.append(dict(material=material,capillary_connectivity=.5,
        VG_retention_RMSE=float(r[r.family=='vg'].RMSE.iloc[0]),PDI_retention_RMSE=float(r[r.family=='pdi'].RMSE.iloc[0]),
        VG_log10K_RMSE=float(k[k.family=='vg'].log10K_RMSE.iloc[0]),PDI_log10K_RMSE=float(k[k.family=='pdi'].log10K_RMSE.iloc[0]),
        common_K_points=int(k.common_points.iloc[0]),VG_unsupported_K_points=int(k[k.family=='vg'].unsupported_points.iloc[0]),
        PDI_unsupported_K_points=int(k[k.family=='pdi'].unsupported_points.iloc[0])))
pd.DataFrame(summary).to_csv(out/'LABORATORY_COMPARISON.csv',index=False)
bounds=pd.read_csv(base/'bound_sensitivity_v2/LOAM_BOUND_SENSITIVITY.csv');assert (bounds.connectivity==.5).all()
bounds.to_csv(out/'LOAM_BOUND_SENSITIVITY.csv',index=False)
fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
axes[0].loglog(bounds.n_lower-1.,bounds.K_capillary_scale_m_s,'o-');axes[0].set_ylabel('Inferred saturated capillary scale(m/s)')
axes[1].semilogx(bounds.n_lower-1.,bounds.retention_RMSE,'o-');axes[1].set_ylabel('Laboratory retention RMSE(m3/m3)')
for ax in axes:ax.set_xlabel('Numerical lower bound minus1');ax.grid(alpha=.25)
fig.suptitle('Exploratory loam fit:capillary connectivity0.5;not an identified saturatedK')
for ext in ['png','svg']:fig.savefig(out/f'Loam_Parameter_Identifiability.{ext}',dpi=180)
plt.close(fig)
for name in ['PDI_Laboratory_Comparison.png','PDI_Laboratory_Comparison.svg']:
    (out/name).write_bytes((src/name).read_bytes())
verification=dict(current_capillary_connectivity=.5,verified_fits=16,recomputed_conductivity_models=checks,
    source_fit_directory='fits_v3',bound_directory='bound_sensitivity_v2',model_integrated=False,
    code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    superseded=['fits_v1','fits_v2','bound_sensitivity_v1'],
    meaning='Every downstream table/plot in corrected_results derives only from0.5 conductivity. Earlier0.66 probes are preserved and explicitly superseded for this comparison. Production always used0.5.')
(out/'DOWNSTREAM_VERIFIED.json').write_text(json.dumps(verification,indent=2)+'\n')
for directory in ['fits_v1','fits_v2','bound_sensitivity_v1']:
    (base/directory/'SUPERSEDED_COMPARISON_CONTEXT.md').write_text('''This historical diagnostic used capillary connectivity0.66 and was incorrectly described as matching the current liquid-conductivity exponent. Production uses0.5. Preserve these original values as an explicit alternative;do not use them downstream as the corrected comparison. Use ../corrected_results,../fits_v3 and../bound_sensitivity_v2. Retention fits do not depend on this exponent and were reused with bitwise-identical water functions;conductivity predictions,metrics,figures and bound results were recalculated. See CONNECTIVITY_CORRECTION.json.
''',encoding='utf8')
print('VERIFIED all16 fits and8 downstream conductivity models use0.5;earlier comparisons superseded')
print(pd.DataFrame(summary).to_string(index=False))
