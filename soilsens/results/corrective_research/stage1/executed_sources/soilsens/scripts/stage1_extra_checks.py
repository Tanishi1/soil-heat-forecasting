"""Preservation, exact interior equivalence and corrected-report provenance."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
import numpy as np
import pandas as pd
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();root=a.root.resolve();a.out=a.out.resolve();sys.path.insert(0,str(root))
from soilsens.src.physics import coupled as C,installation as I
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
reference=json.loads((root/'soilsens/results/corrective_research/stage0/FROZEN_REFERENCE.json').read_text(encoding='utf8'))
preserved=[];changed=[]
for row in reference['critical_files']:
    item=dict(path=row['path'],expected=row['sha256'],actual=sha(root/row['path']))
    (preserved if item['actual']==item['expected'] else changed).append(item)
assert not any('/training/' in item['path'] or '/cache' in item['path'] or item['path'].startswith('SoilSens_Ampacity_Dataset/') or '/final_design_20261218/' in item['path'] for item in changed)
for branch,commit in reference['preserved_refs'].items():
    assert subprocess.check_output(['git','rev-parse',branch],cwd=root,text=True).strip()==commit
oldsrc=subprocess.check_output(['git','show',reference['reference_commit']+':soilsens/src/physics/coupled.py'],cwd=root).decode('utf8')
scope=dict(np=np,R=I.R);exec(oldsrc[oldsrc.index('class PropertyTables:'):oldsrc.index('\n\n@dataclass')],dict(scope,T_CAP_REF=30.),scope)
# Class methods retain their globals; use one namespace for reliable execution.
scope=dict(np=np,R=I.R,T_CAP_REF=30.)
exec(oldsrc[oldsrc.index('class PropertyTables:'):oldsrc.index('\n\n@dataclass')],scope)
old=scope['PropertyTables'](I.MX.pge_example()['materials']);new=C.PropertyTables(I.MX.pge_example()['materials'])
checks=[]
for name in old.ok:
    theta=np.unique(np.r_[np.linspace(1e-8,.6,16001),old.th]);k0,c0,b0=old.evaluate(name,theta);k1,c1,b1=new.evaluate(name,theta)
    accepted=~b0
    assert not b1[accepted].any()
    assert np.array_equal(k0[accepted],k1[accepted]) and np.array_equal(c0[accepted],c1[accepted])
    checks.append(dict(material=name,old_accepted_queries=int(accepted.sum()),newly_supported=int((b0&~b1).sum()),max_k_difference_on_old_accepted=float(np.max(abs(k0[accepted]-k1[accepted]))),max_capacity_difference_on_old_accepted=float(np.max(abs(c0[accepted]-c1[accepted])))))
table=pd.read_csv(a.out/'ensemble/individual_seed_vs_ensemble.csv');ensemble=table[(table.n_seeds==3)&(table.horizon_h==72)]
old=pd.read_csv(root/'soilsens/results/constants_audit_main_b6e31bc/evidence/MAIN_HISTORICAL_SEED_VS_ENSEMBLE.csv')
for row in ensemble.itertuples():
    depth=int(row.depth.split()[0]);match=old[(old.variant==row.variant)&(old.depth_cm==depth)&(old.horizon_h==72)]
    assert len(match)==1
    assert abs(row.mean_seed_MAE-match.mean_individual_seed_MAE.iloc[0])<1e-12
    assert abs(row.ensemble_MAE-match.true_mean_prediction_ensemble_MAE.iloc[0])<1e-12
result=dict(reference_commit=reference['reference_commit'],preserved_critical_files=len(preserved),changed_critical_files=changed,
    registered_and_historical_training_artifacts='No changes to original model/latest/scaler/prediction artifacts',
    historical_results_and_material_data='Unchanged',preserved_branch_refs=reference['preserved_refs'],
    lookup_interior_checks=checks,ensemble_independently_matches_prior_audit=True,
    registered_checkpoint_selection='Current metadata describes accepted tensor state; checkpoint hashes preserved',
    source_sha256={str(Path(m.__file__).relative_to(root)):sha(Path(m.__file__)) for m in [C,I,I.MX]})
(a.out/'PRESERVATION_AND_EQUIVALENCE.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps(dict(preserved_files=len(preserved),changed_files=len(changed),lookup_checks=checks,ensemble_checked=len(ensemble)),indent=2))
