"""Record verified implementation and explicitly incomplete coupled controls."""
from pathlib import Path
import csv,hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[2]
base=ROOT/'soilsens/results/corrective_research/stage2/thermal_curve_processing'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert '348 passed' in (base/'verification_v1/full_suite.txt').read_text()
identity=json.loads((base/'verification_v1/DEFAULT_IDENTITY.json').read_text());assert identity['all_bitwise_equal'] and identity['arrays_and_metadata_compared']==74
for item in (base/'pilot_v2').glob('*/COMPLETED.json'):assert json.loads(item.read_text())['status']=='ok'
assert len(list((base/'pilot_v2').glob('*/COMPLETED.json')))==6
out=base/'checkpoint_001';out.mkdir(exist_ok=False)
for folder in ['verification_v1','pilot_v2','full_v1']:
    for p in (base/folder).rglob('*'):
        if p.is_file() and p.name!='worker.lock':
            q=out/folder/p.relative_to(base/folder);q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
for name in ['full_stdout.txt','pilot_v2_stdout.txt']:
    shutil.copyfile(base/name,out/name)
request=base/'full_v2/REQUESTED_CAMPAIGN.json';obj=json.loads(request.read_text())
for rel,digest in obj['source_sha256'].items():assert sha(ROOT/rel)==digest
for rel,digest in obj['input_sha256'].items():assert sha(ROOT/rel)==digest
shutil.copyfile(request,out/'ACTIVE_REQUESTED_CAMPAIGN.json')
status='''348 live numerical/integration tests pass. Thermal source processing is now explicit in the radial/cross-section/coupled solver and assessment service: historical binned_0p005 remains default; raw_unique is a source-point interpolation alternative with median exact duplicates and the existing endpoint conventions. Ground-cell application, support/gap classification, schema validation, API execution and cross-method restart refusal are verified. All74 default arrays/metadata match the frozen implementation bit for bit. Six short material/processing pilots pass. Six full96h+72h electrical controls across sand,silt,loam are ACTIVE,not yet completed results. Original physical settings and conservation guards are fixed; no processing choice is selected from cable error.

The first six full-control launches were refused before model construction because a copied older runner template routed new profile cable-construction keys to make_model rather than build_case. Their sources,requests and refusals are preserved in full_v1;the corrected pilot_v2 and full_v2 use new directories. This does not invalidate older completed table campaigns,whose executed sources/profile definitions remain archived. An initial new test used a nonexistent last_diag attribute;it was corrected to the actual step return contract without changing numerical code or criteria.

The source-isolated fine840h run remains ACTIVE;checkpoint_002 preserves complete96h warm-up and accepted192.25h assessment. Live pointers may be newer. The three coarse840h controls remain complete atdc212ce1. Never compare the fine prefix with complete840h metrics. Follow drying_reference/REFERENCE_RUN_AND_RESUME.md to restore immutable generations and run its frozen worker,not current-tree physics.

Stage2 remains OPEN. Silt/loam source pairing,Pierre incompatibility,conductivity measurement convention,prehistory and rainfall/front limitations remain. No raw-curve default promotion,forecast retraining,UI change,main merge or final research freeze.'''
report='''# Thermal source-processing implementation and controlled evaluation

The historical0.005m3/m3 median bins are a processing assumption;their width has not been established from laboratory measurement uncertainty. Removing them is therefore an explicit sensitivity alternative,not an automatically accepted physical correction. The prior pointwise probe remains in probe_v1. Both methods preserve the actual source range and the original first-dry/median-wet endpoint policy. Raw unique theta takes median exact duplicates,without imposing monotonicity or fitting cable observations. Strict unsupported-range and configured gap refusals remain;changing knot spacing also changes which intervals satisfy the declared0.02 gap rule,which is tested and reported through the actual configured relation.

'''+status+'''

## Reproduce

From the repository root with Python3.12 and one OpenMP/OpenBLAS/MKL thread:

```powershell
python -X utf8 -B -m pytest soilsens/tests proposal/code/07_local_ground_model -q
python -X utf8 -B soilsens/scripts/thermal_processing_campaign.py --out soilsens/results/corrective_research/stage2/thermal_curve_processing/full_v2
```

The second command resumes identical-source accepted journals and skips completed jobs. Check whether its worker is active first;an OS lock refuses duplicate workers. Its manifest binds source,input hashes,96h initialization,72h horizon,250A prior,750A future,.25h steps,2400 hydraulic nodes,4mm/8sector screening geometry and material-specific constitutive options. Environment is the same predeclared Fairhope observed-future case used by earlier numerical controls. Native thermal/hydraulic materials remain the declared generic library/proxy assumptions. No forecast or measured cable target is supplied. These are conditional engineering sensitivities,not Darmstadt material validation or added matched-rating samples. Full-window differences must wait for all relevant runs to finish.

Historical/default results retain their original provenance;the new optional source-processing path does not relabel them. The fine840h reference uses a frozen source tree and is unaffected. Rerun only experiments for an option actually adopted after evidence review.
'''
(base/'THERMAL_PROCESSING_RESULTS.md').write_text(report,encoding='utf8')
p=ROOT/'RESEARCH_PROGRESS.md';s=p.read_text();title='# Corrective research progress';assert s.startswith(title);p.write_text(title+'\n\n## Explicit thermal processing;348-test checkpoint\n\n'+status+'\n\n'+s[len(title):].lstrip(),encoding='utf8')
for rel,title in [('CORRECTIVE_RESEARCH_PLAN.md','## Thermal source-processing controlled implementation'),('SCIENTIFIC_DECISIONS.md','## CR-D020 — Expose thermal source processing;retain historical default pending evidence'),('soilsens/PROGRESS.md','## Stage2 thermal-processing checkpoint'),('soilsens/V4_TRACEABILITY.md','## Stage2 thermal-processing checkpoint')]:
    p=ROOT/rel;p.write_text(p.read_text()+'\n\n'+title+'\n\n'+status+'\n',encoding='utf8')
p=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv'
with p.open(newline='',encoding='utf8') as f:reader=csv.DictReader(f);rows=list(reader);fields=reader.fieldnames
assert len(rows)==86 and len({r['id'] for r in rows})==86
for row in rows:
    if row['id']=='C055':
        row['implementation_status']='Endpoint correction retained;explicit historical/raw source processing integrated;default unchanged'
        row['revalidation_status']='348 live tests;74 frozen-default arrays/metadata bitwise equal;6 material pilots;full6 controls active;initial test and runner refusals retained'
        row['disposition']='Source-processing sensitivity implemented,not promoted;bin width lacks measurement-error justification'
        row['artifacts']+=';soilsens/results/corrective_research/stage2/thermal_curve_processing/THERMAL_PROCESSING_RESULTS.md'
    if row['id']=='C057':row['revalidation_status']+=';348-test selector-aware support/gap checks and cross-method restart refusal'
with p.open('w',encoding='utf8',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
p=ROOT/'EVIDENCE_MANIFEST.json';obj=json.loads(p.read_text());stage=obj['stages']['2'];stage['status']='348_tests_coarse840h_complete_fine_reference_and_three_material_processing_controls_active_stage2_open'
stage['thermal_processing']=dict(status='implemented_verified_optional_full_controls_active',report='soilsens/results/corrective_research/stage2/thermal_curve_processing/THERMAL_PROCESSING_RESULTS.md',request='soilsens/results/corrective_research/stage2/thermal_curve_processing/full_v2/REQUESTED_CAMPAIGN.json',request_sha256=sha(request),verification='soilsens/results/corrective_research/stage2/thermal_curve_processing/verification_v1/DEFAULT_IDENTITY.json',tests=348,short_pilots_ok=6,default_promoted=False)
stage['fine_reference']['checkpoint']='soilsens/results/corrective_research/stage2/drying_reference/checkpoint_002/CHECKPOINT.json'
stage['fine_reference']['accepted']=json.loads((ROOT/stage['fine_reference']['checkpoint']).read_text())['accepted']
p.write_text(json.dumps(obj,indent=2)+'\n',encoding='utf8')
p=ROOT/'soilsens/results/corrective_research/stage2/MECHANISM_HYPOTHESIS_REGISTER.csv'
with p.open(newline='',encoding='utf8') as f:reader=csv.DictReader(f);rows=list(reader);fields=reader.fieldnames
assert not any(r['id']=='H-C055-COUPLED' for r in rows)
rows.append(dict(id='H-C055-COUPLED',hypothesis='Thermal source binning materially affects coupled electrical temperature and moisture',status='Optional implementation verified;three-material full controls active',evidence='348 tests;74 default identities;6 short pilots;no physical score selects processing',path='thermal_curve_processing/THERMAL_PROCESSING_RESULTS.md'))
with p.open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
p=ROOT/'soilsens/results/corrective_research/stage2/CURRENT_IMPLEMENTED_CONFIGURATION.json';obj=json.loads(p.read_text());obj['thermal_curve_processing']=dict(default='binned_0p005',alternative='raw_unique',status='optional verified source-processing sensitivity;not selected by cable MAE',integration='measured conductivity schema;installation/case builder;radial and coupled properties;assessment service;study profiles pin historical processing',full_controls='thermal_curve_processing/full_v2',tests=348);p.write_text(json.dumps(obj,indent=2)+'\n')
sources=['soilsens/scripts/capture_reference_checkpoint.py','soilsens/scripts/default_processing_identity.py','soilsens/scripts/thermal_processing_campaign.py','soilsens/tests/test_thermal_curve_processing.py']
for rel in sources:
    target=out/'verified_sources'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/rel,target)
p=ROOT/'.gitattributes';s=p.read_text();lines=[rel+' -text whitespace=cr-at-eol' for rel in sources]+['proposal/code/07_local_ground_model/installation_schema.json -text whitespace=cr-at-eol','soilsens/results/corrective_research/stage2/thermal_curve_processing/** -text whitespace=cr-at-eol']
for line in lines:
    if line not in s.splitlines():s+=line+'\n'
p.write_text(s)
p=ROOT/'.gitignore';s=p.read_text();line='soilsens/results/corrective_research/stage2/thermal_curve_processing/**/worker.lock'
if line not in s.splitlines():s+='\n'+line+'\n'
p.write_text(s)
files=[dict(path=p.relative_to(out).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(out.rglob('*')) if p.is_file()]
(out/'ARTIFACT_MANIFEST.json').write_text(json.dumps(dict(files=files,file_count=len(files)),indent=2)+'\n')
print('RECORDED348-test implementation checkpoint;full controls remain active.')
