"""Freeze verified material scope and immutable copies of active accepted states."""
from pathlib import Path
import ast,csv,hashlib,json,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];stage=ROOT/'soilsens/results/corrective_research/stage2'
sys.path.insert(0,str(ROOT))
base=stage/'drying_exposure';scope=stage/'material_applicability';checkpoint=base/'checkpoint_001'
assert not checkpoint.exists(),'Preserve prior checkpoint;choose a new numbered checkpoint in this recorder'
assert '330 passed' in (scope/'full_suite_v2.txt').read_text()
from soilsens.scripts.drying_exposure_campaign import VARIANTS,verify_pilot,sources
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def copy(src,dest):dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
# Prove the scope addition changes no other executable AST statement.
class RemoveScope(ast.NodeTransformer):
    count=0
    def visit_Assign(self,node):
        if len(node.targets)==1:
            t=node.targets[0]
            if isinstance(t,ast.Subscript) and isinstance(t.value,ast.Name) and t.value.id=='out' and isinstance(t.slice,ast.Constant) and t.slice.value=='material_applicability':
                self.count+=1;return None
        return self.generic_visit(node)
old=ast.parse((scope/'before_coupled_service.py').read_text());new=ast.parse((ROOT/'soilsens/src/assessment/coupled_service.py').read_text());transform=RemoveScope();new=transform.visit(new)
assert transform.count==1 and ast.dump(old)==ast.dump(new)
prior=stage/'cable_inventory/api_final/ASSESSMENT.json';actual=stage/'cable_inventory/api_material_scope/ASSESSMENT.json'
before=json.loads(prior.read_text());after=json.loads(actual.read_text());assert after['status']=='ok'
same=['peak_C_at_proposed','grid','cable_construction_inventory','active_physical_options','hydraulic_tables','hydraulic_characterization']
for key in same:assert before[key]==after[key],key
assert after['material_applicability']['classification']=='hypothetical_installation' and after['material_applicability']['station_specific_soil_characterization_used'] is False
frozen=stage/'endpoint_correction/SOURCE_BINDINGS.json';inputs=json.loads(frozen.read_text())['immutable_inputs_verified']
for item in inputs:assert sha(ROOT/item['path'])==item['sha256'],item['path']
pilot=verify_pilot(base);worker_source=sources();accepted=[]
for variant in VARIANTS:
    folder=base/'full_v1'/variant;request=json.loads((folder/'REQUEST.json').read_text());assert request['source_sha256']==worker_source
    receipt=json.loads((folder/'journal/latest.json').read_text());assert receipt['t_h']>=24.
    for key,digest in [('state','state_sha256'),('records','records_sha256'),('issue','issue_sha256')]:
        source=folder/'journal'/receipt[key];assert sha(source)==receipt[digest];copy(source,checkpoint/variant/'journal'/receipt[key])
    (checkpoint/variant/'journal/latest.json').write_text(json.dumps(receipt,indent=2)+'\n')
    copy(folder/'REQUEST.json',checkpoint/variant/'REQUEST.json')
    accepted.append(dict(variant=variant,accepted_h=receipt['t_h'],attempt=receipt['attempt'],state_sha256=receipt['state_sha256'],status='accepted_prefix_not_full_result'))
proof=dict(tests=330,metadata_only_AST_equivalence=True,matched_API_numerical_fields_exact=same,api_peak_C=after['peak_C_at_proposed'],
    station_specific_soil_characterization_used=False,unchanged_frozen_input_count=len(inputs),inputs=inputs)
(scope/'SCOPE_VERIFICATION.json').write_text(json.dumps(proof,indent=2)+'\n')
(scope/'README.md').write_text('''# Explicit installation-material applicability

All public coupled-assessment outcomes now report material_applicability:current library assignments are hypothetical installations driven by environmental data. A station name or soil-moisture record does not provide station-native texture,porosity,retention or conductivity. The selected native proxy is visible even when assessment refuses. No site-characterized path is claimed by this API.

This C002/C004 correction is reporting only. Removing the single metadata assignment leaves an AST exactly identical to the previous service. An independent API replay retains the identical66.24029155508464C peak,grid,inventory,physical options,tables and raw material characterization. Three targeted refusal tests and330 live backend/original-solver tests pass. All97 frozen inputs remain unchanged. No physical parameter,observation,guard or model weight changed.

Pierre remains unsupported for site-specific assessment:377/845 original readings exceed the assigned sand porosity and387 historical clipped values retain their original provenance. This metadata correction does not establish missing site properties,validate silt/loam or authorize clipping or arbitrary porosity changes. Historical default numerical results remain valid with their exact versions;their material scope must be stated accurately. Use SCOPE_VERIFICATION.json and the before/current source archive for reproduction.
''',encoding='utf8')
protocol='''# Severe-drying exposure:active controlled campaign

The cable-construction substage is terminal at7b7b7014(325 tests,11 full controls,12 short controls). This is a separate C029/C014 numerical/material-state exposure campaign,not another cable-parameter calibration.

Three matched MFIII sand runs:fixed_reference/600,integrated_capacity/600 andintegrated_capacity/2400. All use the identical measured electrical loading,retrospective environmental/rainfall inputs,96h thermal-only assumed prehistory,Ra25 reference-demand scenario,20C conductivity-reference scenario,4mm cable mesh,20mm maximum vertical spacing,8 sectors,.25h timestep and840h target. No future measured cable temperature or moisture is imposed. Existing physical/conservation/convergence guards are unchanged. Original initialization,material closures,surface mesh and radiation assumptions are not certified by this campaign.

The runner now explicitly passes storage mode and table nodes into the existing tested model/material constructors,and records actual applied configuration. Its default complete24h pilot is exactly identical to the unextended current-source runner in the full trajectory and final physical arrays. The pilot's one24h observation score is not a full-duration result or a basis for parameter selection.

Cost/value:estimated.25–2.5CPUh per case,at most3 single-BLAS-thread numerical workers,under.5GB per case. The purpose is to test whether the small72h engineering effects survive the complete severe-drying and rainfall exposure. Accepting or rejecting a physical law must not be based on lower cable error alone.

Each worker has an OS-held Windows lock,strict source/input/request identity,and immutable accepted24h generations with checksummed state,observation-prefix CSV and original issue state. Publication waits for matching state/row time and fsyncs each copied file before publishing the pointer. Two manufactured recovery tests verify that an in-flight newer CSV never replaces the last consistent accepted state. All previous attempts remain preserved;resume creates a new attempt and restores the accepted prefix. Full failed/refused runs remain terminal;they are not silently retried with changed physics. Cross-platform scheduler execution is not independently verified.

An execution interruption left no active numerical processes. Recovery restored fixed600 from120h and both integrated cases from72h after source,physical-state and row checks. No earlier accepted computation was repeated. The interrupted330-test log remains as material_applicability/full_suite_v1.txt;the complete re-execution is full_suite_v2.txt. The earlier327-test complete gate also remains preserved.

Scoring is fixed before full results:primary24–648h,rewetting648–840h,full24–840h,with identical original observation timestamps/masks for each material observable. MFIII measures sheath temperature,not conductor temperature. Drying magnitude uses the initial-to-minimum drop through648h;rewetting uses theta840−theta648. Endpoint net drying across840h is not a substitute for severe drying. These historical windows are inherited from final_design_20261218/control_sources/consolidate_final_design.py. Complete matched model differences use common.25h times over0–840h. No full comparison plot or scored comparison table is published until all3 controls are valid and complete. Failed/incomplete prefixes remain in a separate execution register.

Run status and exact source/input identities are in full_v1/<variant>/REQUEST.json,LIVE_STATUS.json,journal/latest.json and the attempt logs. Checkpoint_001 is an immutable remote-backup snapshot of accepted prefixes,not a completed experiment. Current live journals may advance beyond it. Sources in each request/executed_sources directory remain authoritative. No GRU retraining,UI changes,release promotion or main merge.

Resume only when the previous worker is no longer running:

```powershell
python -X utf8 -B soilsens/scripts/drying_exposure_campaign.py --variant fixed600 --resume
python -X utf8 -B soilsens/scripts/drying_exposure_campaign.py --variant integrated600 --resume
python -X utf8 -B soilsens/scripts/drying_exposure_campaign.py --variant integrated2400 --resume
python -X utf8 -B soilsens/scripts/consolidate_drying_exposure.py
```

If restoring a fresh matching checkout from checkpoint_001,copy each saved journal subtree into full_v1/<variant>/journal and create an empty attempt001 directory before --resume. Never overwrite a newer local journal;verify saved hashes and exact source identity first. Ordinary continuation on this laptop uses existing newer journals directly. Completed cases are skipped;do not restart them.
'''
(base/'PROTOCOL_AND_RESUME.md').write_text(protocol,encoding='utf8')
snapshot=dict(accepted=accepted,pilot_default_identity=pilot,tests=330,phase='Active840h exposure;no full-horizon conclusion yet',
    source_sha256=worker_source,material_scope_verification_sha256=sha(scope/'SCOPE_VERIFICATION.json'),
    interpretation='Immutable accepted prefixes supplement live source-bound journals. Do not compare incomplete prefixes with full840h history or describe them as validation.')
(checkpoint/'CHECKPOINT.json').write_text(json.dumps(snapshot,indent=2)+'\n')
for rel in ['soilsens/experiments/darmstadt/electrical_correction_screen.py','soilsens/scripts/drying_exposure_campaign.py','soilsens/scripts/consolidate_drying_exposure.py',
    'soilsens/scripts/record_drying_checkpoint.py','soilsens/src/assessment/coupled_service.py','soilsens/tests/test_drying_exposure_receipts.py','soilsens/tests/test_material_applicability.py']:
    copy(ROOT/rel,checkpoint/'verified_sources'/rel)
def append(rel,title,text):
    p=ROOT/rel;p.write_text(p.read_text()+'\n\n'+title+'\n\n'+text+'\n',encoding='utf8')
text='''330 live backend/original-solver tests pass. C002/C004 API scope is explicit:hypothetical library-material installations,not station-characterized soils;the metadata-only change preserves AST/numerical controls and97 frozen inputs. C029/C014 are exposed in the Darmstadt runner,whose default24h replay is exact. Three full840h controls are ACTIVE with immutable24h recovery receipts;checkpoint_001 preserves accepted prefixes and source identities. Read stage2/drying_exposure/PROTOCOL_AND_RESUME.md. Interruption recovery reused120h(fixed600) and72h(both integrated) prefixes. No full-horizon result or convergence claim yet;Stage2 stays OPEN.'''
p=ROOT/'RESEARCH_PROGRESS.md';s=p.read_text();title='# Corrective research progress';assert s.startswith(title);p.write_text(title+'\n\n## Active Stage2 drying exposure and verified material scope\n\n'+text+'\n\n'+s[len(title):].lstrip(),encoding='utf8')
append('SCIENTIFIC_DECISIONS.md','## CR-D016 — Station environments do not characterize native materials',
    'Current coupled API labels every outcome as a specified hypothetical installation and exposes the assigned native proxy. No site characterization is inferred from station names or observations. Source-metadata AST identity and independent API replay prove numerics unchanged;330 tests pass. Pierre remains unsupported. Severe-drying storage/table exposure is separate active numerical evidence,not a physical parameter fit.')
append('CORRECTIVE_RESEARCH_PLAN.md','## Active full-exposure continuation',text)
for rel in ['soilsens/PROGRESS.md','soilsens/V4_TRACEABILITY.md']:append(rel,'## Corrective Stage2:material scope and active840h controls',text)
p=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv';rows=list(csv.DictReader(p.open(encoding='utf8',newline='')));fields=list(rows[0]);assert len(rows)==86
for row in rows:
    if row['id'] in ['C002','C004']:
        row.update(implementation_status='API reports hypothetical library-material scope on all outcomes;no station characterization inferred',
            revalidation_status='330 live tests;3 targeted refusal-scope cases;exact AST equivalence and independent API numerical identity;97 inputs unchanged',
            disposition='Scope reporting corrected;site-specific physical characterization remains unresolved',
            artifacts='soilsens/results/corrective_research/stage2/material_applicability/README.md',commit='Continuation after7b7b7014;see Git path history')
    if row['id'] in ['C014','C029']:
        row['revalidation_status']+=';330-test gate;Darmstadt runner propagation/default identity verified;840h matched exposure active'
with p.open('w',encoding='utf8',newline='') as f:w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows)
p=stage/'CURRENT_IMPLEMENTED_CONFIGURATION.json';obj=json.loads(p.read_text());obj['verification']='330 complete live tests;97 unchanged frozen inputs;construction full controls terminal;840h exposure active'
obj['material_applicability']='API applies specified hypothetical library-material installations;station-specific native properties are not supplied/inferred'
obj['available_verified_alternatives']['darmstadt_storage_table_controls']='--heat-storage fixed_reference|integrated_capacity and --hydraulic-table-nodes;default600/fixed unchanged.840h verification active;see drying_exposure/PROTOCOL_AND_RESUME.md'
p.write_text(json.dumps(obj,indent=2)+'\n')
p=ROOT/'.gitattributes';s=p.read_text()
lines=['soilsens/results/corrective_research/stage2/drying_exposure/** -text whitespace=cr-at-eol','soilsens/results/corrective_research/stage2/material_applicability/** -text whitespace=cr-at-eol']
lines += [rel+' -text whitespace=cr-at-eol' for rel in ['soilsens/experiments/darmstadt/electrical_correction_screen.py','soilsens/scripts/drying_exposure_campaign.py',
    'soilsens/scripts/consolidate_drying_exposure.py','soilsens/scripts/record_drying_checkpoint.py','soilsens/scripts/cable_inventory_api_material_scope.py',
    'soilsens/tests/test_drying_exposure_receipts.py','soilsens/tests/test_material_applicability.py']]
for line in lines:
    if line not in s.splitlines():s+=line+'\n'
p.write_text(s)
files=[dict(path=p.relative_to(checkpoint).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(checkpoint.rglob('*')) if p.is_file()]
(checkpoint/'ARTIFACT_MANIFEST.json').write_text(json.dumps(dict(files=files,file_count=len(files)),indent=2)+'\n')
p=ROOT/'EVIDENCE_MANIFEST.json';obj=json.loads(p.read_text());item=obj['stages']['2'];item['status']='330_tests_material_scope_verified_840h_exposure_active_stage2_open'
item['material_applicability']='soilsens/results/corrective_research/stage2/material_applicability/SCOPE_VERIFICATION.json'
item['drying_exposure']=dict(protocol='soilsens/results/corrective_research/stage2/drying_exposure/PROTOCOL_AND_RESUME.md',
    checkpoint='soilsens/results/corrective_research/stage2/drying_exposure/checkpoint_001/CHECKPOINT.json',
    artifact_manifest_sha256=sha(checkpoint/'ARTIFACT_MANIFEST.json'),active_prefixes=accepted)
p.write_text(json.dumps(obj,indent=2)+'\n')
print('RECORDED330-test milestone,metadata-only identity and accepted prefixes:',[(x['variant'],x['accepted_h']) for x in accepted])
