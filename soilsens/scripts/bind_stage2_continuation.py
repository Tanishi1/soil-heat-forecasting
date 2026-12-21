"""Bind continuation evidence to unchanged frozen inputs and current sources."""
from pathlib import Path
import hashlib,importlib.metadata,json,platform,subprocess
ROOT=Path(__file__).resolve().parents[2];stage=ROOT/'soilsens/results/corrective_research/stage2'
out=stage/'continuation_checkpoint';out.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
frozen=stage/'endpoint_correction/SOURCE_BINDINGS.json';binding=json.loads(frozen.read_text());inputs=binding['immutable_inputs_verified']
for item in inputs:assert sha(ROOT/item['path'])==item['sha256'],item['path']
request=stage/'constitutive_resolution/full_v1/REQUESTED_CAMPAIGN.json'
before=json.loads((stage/'material_support_consistency/source_accounting/BEFORE_NUMERICAL_SOURCE.json').read_text())
assert before['hydro_sha256']==json.loads(request.read_text())['source_sha256']['soilsens/src/physics/hydro.py']
assert json.loads((stage/'material_support_consistency/source_accounting/NUMERICAL_IDENTITY.json').read_text())['all_bitwise_identical']
paths=set((ROOT/'soilsens/src/physics').glob('*.py'))|set((ROOT/'soilsens/src/assessment').glob('*.py'))
names=['capacity_campaign','capacity_api_replay','consolidate_capacity','table_resolution_campaign','table_api_replay',
    'consolidate_table_resolution','source_accounting_revalidation','material_support_consistency','material_accounting_api_replay',
    'integrated_reference_replay','hydraulic_fallback_revalidation','constitutive_resolution_probe','bind_stage2_continuation']
paths.update(ROOT/f'soilsens/scripts/{name}.py' for name in names)
paths.update([ROOT/'proposal/code/07_local_ground_model/radial_thermal_solver.py',ROOT/'proposal/code/07_local_ground_model/cross_section_thermal_solver.py',
    ROOT/'proposal/code/07_local_ground_model/local_moisture_transport.py',ROOT/'proposal/code/07_local_ground_model/make_examples.py'])
sources={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(paths)}
for rel in sources:
    target=out/'executed_sources'/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((ROOT/rel).read_bytes())
requests=['enthalpy_capacity/full_v1/REQUESTED_CAMPAIGN.json','constitutive_resolution/full_v1/REQUESTED_CAMPAIGN.json','integrated_reference_v1/REQUEST.json']
record=dict(inputs=inputs,input_count=len(inputs),all_match_prior_freeze=True,prior_binding_sha256=sha(frozen),
    scope='Post-run input-identity reconciliation against the pre-existing97-input freeze. Original C029/C014 requests captured sources/environment, not every material input hash; this separate sidecar transparently supplies verified unchanged-input bindings without rewriting requests.',
    current_source_sha256=sources,campaign_requests={rel:sha(stage/rel) for rel in requests},
    versions={name:importlib.metadata.version(name) for name in ['numpy','scipy','pandas','scikit-learn','torch','openpyxl','pytest']},
    python=platform.python_version(),parent_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
    numerical_invalidation='No earlier default result invalidated: C029 is explicit; C016 inactive on measured materials; table default unchanged; additive accounting preserves80 arrays. Alternatives keep separate provenance; no old result is relabelled.')
(out/'CONTINUATION_PROVENANCE.json').write_text(json.dumps(record,indent=2)+'\n')
print('BOUND',len(inputs),'unchanged inputs and',len(sources),'current sources')
