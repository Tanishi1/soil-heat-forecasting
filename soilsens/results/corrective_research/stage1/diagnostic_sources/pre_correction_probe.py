from pathlib import Path
import copy,hashlib,json,sys
import numpy as np
root=Path(sys.argv[1]);sys.path.insert(0,str(root))
from soilsens.src.physics import coupled as C,installation as I
out=root/'soilsens/results/corrective_research/stage1';out.mkdir(exist_ok=True,parents=True)
ct=I.MX.pge_example()['cable_types']['SW350'];a=I.R.val(ct['conductor']['alpha_per_K'])
rows=[]
for dataset in ['DARM_SAND','DARM_SILT','DARM_LOAM','DARM_FBF']:
    mat=copy.deepcopy(I.MX.pge_example()['materials']['backfill_FBF']);mat['conductivity']['dataset_material_id']=dataset
    xs,_=I.R.measured_curve(dataset)
    for n in [150,1500,3000]:
        t=C.PropertyTables({'bed':mat},n=n);theta=xs[[0,-1]]
        rows.append(dict(dataset=dataset,n=n,raw_endpoints=theta.tolist(),raw_supported=[np.isfinite(I.R.conductivity(mat,float(x))) for x in theta],table_bad=t.evaluate('bed',theta)[2].tolist()))
record=dict(copper=dict(alpha_applied_at25=a,expected_alpha_at25=.00393/(1+.00393*5),factor_at90=1+a*65,expected_factor_at90=(1+.00393*70)/(1+.00393*5)),lookup=rows,
 sources={str(Path(m.__file__).relative_to(root)):hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest() for m in [C,I,I.MX]},
 scope='Reproduced confirmed defects before changing scientific code; raw support endpoints are valid and table masks falsely refuse them.')
assert abs(record['copper']['factor_at90']-record['copper']['expected_factor_at90'])>1e-3
assert all(all(row['raw_supported']) and any(row['table_bad']) for row in rows)
(out/'PRE_CORRECTION_FAILURES.json').write_text(json.dumps(record,indent=2,default=bool)+'\n',encoding='utf8')
print('Confirmed copper reference mismatch and false support refusal in all 12 material/resolution probes')
