"""Record corrected0.5 laboratory evidence and a second accepted-state backup."""
from pathlib import Path
import csv,hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
stage=ROOT/'soilsens/results/corrective_research/stage2';base=stage/'pdi_laboratory';dry=stage/'drying_exposure';cp=dry/'checkpoint_002'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def copy(p,q):q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
assert '337 passed' in (base/'full_suite_v2.txt').read_text()
guard=json.loads((base/'corrected_results/DOWNSTREAM_VERIFIED.json').read_text());assert guard['current_capillary_connectivity']==.5 and len(guard['recomputed_conductivity_models'])==8
assert not cp.exists(),'Preserve this checkpoint;choose another numbered recorder'
from soilsens.scripts.drying_exposure_campaign import VARIANTS,sources
accepted=[]
for variant in VARIANTS:
    folder=dry/'full_v1'/variant;request=json.loads((folder/'REQUEST.json').read_text());assert request['source_sha256']==sources()
    receipt=json.loads((folder/'journal/latest.json').read_text())
    for key,digest in [('state','state_sha256'),('records','records_sha256'),('issue','issue_sha256')]:
        source=folder/'journal'/receipt[key];assert sha(source)==receipt[digest];copy(source,cp/variant/'journal'/receipt[key])
    (cp/variant/'journal/latest.json').write_text(json.dumps(receipt,indent=2)+'\n')
    copy(folder/'REQUEST.json',cp/variant/'REQUEST.json')
    accepted.append(dict(variant=variant,accepted_h=receipt['t_h'],attempt=receipt['attempt'],state_sha256=receipt['state_sha256'],scope='Accepted prefix,not a full840h result'))
frozen=stage/'endpoint_correction/SOURCE_BINDINGS.json';inputs=json.loads(frozen.read_text())['immutable_inputs_verified']
for row in inputs:assert sha(ROOT/row['path'])==row['sha256'],row['path']
readme='''# Laboratory-only dry-range constitutive alternatives:corrected comparison

The current downstream evidence is exclusively in corrected_results,derived from fits_v3 and bound_sensitivity_v2 with **liquid capillary connectivity0.5**. All16 retained fits and8 recomputed conductivity curves are checked by DOWNSTREAM_VERIFIED.json. Earlier0.66 diagnostic comparisons are preserved with superseded markers;0.66 was mistakenly described as the current liquid setting. It is the distinct production gas-tortuosity assumption. Production liquid conductivity already used0.5;no historical production cable,ampacity or running840h result was affected. Sixteen retention fits were reused with exactly identical water functions because connectivity enters conductivity only. Conductivity predictions,metrics,figures and bound sensitivity were recomputed at0.5.

This is an implemented and analytically verified **diagnostic**,not a production correction or a validated PDI cable model. The [primary formulation](https://doi.org/10.5194/hess-27-1565-2023),AppendixA,supports a measured-retention capillary/noncapillary comparison and a published film coefficient. We implement constrained vanGenuchten m=1-1/n,finite-dry scaling,quantile0.75 for ha,smoothed adsorptive storage and the published noncapillary law. Constants are explicit in PROTOCOL.json. The finite-oven-dry convention leaves a tiny nonzero film conductivity at zero modeled water;this limitation is preserved and tested,not hidden. No cable temperature,field drying score or forecast evaluation target enters parameter estimation.

Published bulk porosity is read from the frozen propertyCSV. The original retention phi-1e-4 filter remains explicit:95 silt and45 loam curve points are outside this retained support. Conductivity comparison also declares the phi-margin support,excluding9 silt points(8 above porosity and1 extra margin point). All original points remain saved/visible;no porosity is fitted or observation clipped. Curves may contain processed/digitized values;point counts are not independent specimens. Sample-packing/volume consistency remains unresolved.

Both model families fit the same retained laboratory retention data. One wettest admissibleK point alone anchors each capillary scale. RemainingK points are excluded from scaling;identical common-support masks are used for comparison. Four sand points lie below the fittedVG finite-head/residual support and are retained as unsupported;PDI covers them. The common sand score uses30 nonanchor points. This is a material-curve approximation/prediction diagnostic,not independent field validation. A separate20C isothermal-vapour diagnostic uses the existing SoilSens gas closure and is not claimed as the established laboratory measurement temperature or an exact universal PDI model.

|Material|VG retention RMSE|PDI retention RMSE|VG log10K RMSE|PDI log10K RMSE|CommonK points|
|---|---:|---:|---:|---:|---:|
|Sand|0.022092|0.019475|0.620687|0.260589|30|
|Silt|0.004464|0.004278|0.314771|0.335496|104|
|Loam|0.010626|0.003744|0.213562|0.244396|97|
|FBF|0.006192|0.006058|0.361572|0.349761|9|

PDI improves sand conductivity representation in this diagnostic,but has worse silt/loam conductivity scores despite better retention approximation. The blocked dry-retention checks withhold only2 sand,2 silt,1 loam and4FBF points;they cannot establish robust independent generalization. No model is chosen from these evaluation scores or transferred indiscriminately across materials.

Loam reaches the exploratoryn lower bound. Changing only that numerical bound from1.001 to1.00001 to1.0000001 changes the inferred saturated capillary scale from0.042521 to423.375 to4,233,570m/s,while measured-rangeK predictions change by at most0.003501log10 units and retentionRMSE stays about0.003744. The scale changes by approximately1e8. These are **unidentified extrapolated fit scales**,not measured plausible saturated conductivities. They must not be inserted into a rainfall/near-saturation solver. This rejects a uniquely identified parameter interpretation,not every possible use of film transport. The productionVG continuation is a different fit:its loamn=1.207476 is not at that exploratory bound;do not misattribute this finding to production.

An algebraic expm1/log1p reformulation removes near-n=1 subtraction cancellation. Ordinary saved water functions change by at most2.5e-15m3/m3. Seven independent tests cover saturation/dry endpoints,monotone storage,inversion,the0.75 quantile,analytic conductivity versus independent Mualem quadrature,and the film slope/finite-end limitation. The final live suite passes337 tests. No production numerical source or97 frozen inputs changed. The original0.66 outputs,source archives,initial six-test gate and earlier full-test log remain separately preserved.

Adoption:implemented,constitutively verified,laboratory-evaluated,**not integrated and not enabled**. The source mismatch,uncertain dry transport,scaling identifiability and wet-range extrapolation require further material evidence. Retain the verified production solver and its ongoing C029/C014 full-exposure controls. Stage2 stays open.

Reproduction:run pytest on both live test directories;run fit_pdi_laboratory.py with a NEW --out directory,then use consolidate_pdi_corrected.py for the saved corrected comparison. Exact source/input hashes,per-fit parameters,optimizer bounds,multistart costs,excluded source points,allK predictions and PNG/SVG figures are preserved. Fresh fitting uses0.5 by default. Do not overwrite earlier outputs or silently resume a different source version. The fixed corrected consolidator refuses any non-0.5 fit before producing downstream figures/tables.
'''
(base/'LABORATORY_RESULTS.md').write_text(readme,encoding='utf8')
decisions=[
    dict(id='PDI-D01',change='Source-based capillary+film formulation',diagnosed=True,implemented=True,verified=True,integrated=False,enabled=False,disposition='Laboratory diagnostic only;no production promotion'),
    dict(id='PDI-D02',change='Liquid connectivity0.5 correction',diagnosed=True,implemented=True,verified=True,integrated=True,enabled=True,disposition='Enabled in diagnostic downstream pipeline;production already0.5'),
    dict(id='PDI-D03',change='Treat loam fitted saturated capillary scale as measured physical parameter',diagnosed=True,implemented=False,verified=False,integrated=False,enabled=False,disposition='Rejected:about1e8 bound sensitivity with nearly identical data-range curves'),
    dict(id='PDI-D04',change='Transfer one PDI formulation to all materials',diagnosed=True,implemented=False,verified=False,integrated=False,enabled=False,disposition='Unresolved/not adopted:mixedK evidence,source pairing and wet extrapolation'),
]
with (base/'DESIGN_ADOPTION_REGISTER.csv').open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,decisions[0]);w.writeheader();w.writerows(decisions)
hypotheses=[
    dict(id='H-C033',hypothesis='Omitted catalogue tape supplies missing thermal resistance',status='Ruled out within testedSouthwire template',evidence='Source-based tape lowers peak about0.91C at1mm64;not a Darmstadt transfer',path='cable_inventory/CABLE_INVENTORY_RESULTS.md'),
    dict(id='H-C034',hypothesis='Nominal-metal capacity accounts for large sustained thermal bias',status='Not supported within tested template',evidence='Fast transient effect up to0.494C;72h peaks only0.009-0.015C',path='cable_inventory/CABLE_INVENTORY_RESULTS.md'),
    dict(id='H-C029',hypothesis='Integrated sensible enthalpy materially changes full840h drying/rainfall',status='Active controlled exposure',evidence='72h effects small;no full840h conclusion yet',path='drying_exposure/PROTOCOL_AND_RESUME.md'),
    dict(id='H-C014',hypothesis='Hydraulic table refinement changes severe drying/rainfall',status='Active controlled exposure',evidence='600/2400-node pair in progress;do not score prefix against full history',path='drying_exposure/PROTOCOL_AND_RESUME.md'),
    dict(id='H-PDI',hypothesis='Film transport gives a uniformly better independently parameterized material model',status='Mixed conditional laboratory evidence;not adopted',evidence='Sand improves;K silt/loam worsen;source pairing and extrapolation unresolved',path='pdi_laboratory/LABORATORY_RESULTS.md'),
    dict(id='H-PDI-LOAM',hypothesis='Exploratory loam parameters are uniquely identified by current curves',status='Rejected as a unique parameter interpretation',evidence='About1e8 capillary-scale change from numerical bound;K curves nearly invariant',path='pdi_laboratory/corrected_results/LOAM_BOUND_SENSITIVITY.csv')]
with (stage/'MECHANISM_HYPOTHESIS_REGISTER.csv').open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,hypotheses[0]);w.writeheader();w.writerows(hypotheses)
for rel in ['soilsens/experiments/soil/pdi_constitutive_probe.py','soilsens/scripts/fit_pdi_laboratory.py','soilsens/scripts/pdi_bound_sensitivity.py','soilsens/scripts/consolidate_pdi_corrected.py','soilsens/scripts/record_pdi_checkpoint.py','soilsens/tests/test_pdi_constitutive_probe.py']:
    copy(ROOT/rel,base/'final_verified_sources'/rel)
proof=dict(tests=337,capillary_connectivity=.5,all_downstream_outputs_verified=True,inputs_verified_unchanged=len(inputs),
    physical_solver_changed=False,model_adopted=False,active_accepted_prefixes=accepted,
    corrected_results='pdi_laboratory/corrected_results',lab_report_sha256=sha(base/'LABORATORY_RESULTS.md'),
    active_scope='840h requests remain active;checkpoint_002 is an immutable accepted-prefix backup,not full validation.')
(cp/'CHECKPOINT.json').write_text(json.dumps(proof,indent=2)+'\n')
summary='''337 live tests pass. The exploratory laboratory pipeline now uses capillary connectivity0.5 throughout every current fit,K prediction,score,figure and bound calculation;the downstream consolidator rejects any other value. Earlier0.66 comparisons are preserved and superseded. Production always used0.5;its temperature/ampacity results and the running840h cases were unaffected. Read stage2/pdi_laboratory/LABORATORY_RESULTS.md and corrected_results/DOWNSTREAM_VERIFIED.json.

PDI remains a diagnostic,not an adopted production correction. SandK representation improves in the conditional laboratory comparison;loam/siltK does not. Loam's extrapolated capillary scale varies by about1e8 under numerical-bound changes while measured-range predictions barely change. Do not insert that unidentifiable scale into the solver. The separate productionVG loam fit is not at the exploratory bound.

Three840h C029/C014 runs remain ACTIVE with source-bound24h journals and immutable checkpoint_002 backups. Read their actual latest pointers before resuming;do not restart accepted computation or compare prefixes against complete history. All97 frozen inputs remain unchanged. Stage2 is OPEN;no UI work,GRU retraining,main merge or final freeze.'''
p=ROOT/'RESEARCH_PROGRESS.md';s=p.read_text();title='# Corrective research progress';assert s.startswith(title);p.write_text(title+'\n\n## Verified0.5 diagnostics;active full-exposure controls\n\n'+summary+'\n\n'+s[len(title):].lstrip(),encoding='utf8')
def append(rel,title,text):p=ROOT/rel;p.write_text(p.read_text()+'\n\n'+title+'\n\n'+text+'\n',encoding='utf8')
append('SCIENTIFIC_DECISIONS.md','## CR-D017 — Correct diagnostic connectivity;do not promote unidentified loam scales',summary)
append('CORRECTIVE_RESEARCH_PLAN.md','## Corrected laboratory alternative and ongoing exposure',summary)
for rel in ['soilsens/PROGRESS.md','soilsens/V4_TRACEABILITY.md']:append(rel,'## Corrective Stage2:337 tests and corrected0.5 laboratory evidence',summary)
p=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv';rows=list(csv.DictReader(p.open(encoding='utf8',newline='')));fields=list(rows[0]);assert len(rows)==86
for row in rows:
    if row['id'] in ['C009','C010']:
        row.update(implementation_status='Production retained;separate source-basedPDI laboratory diagnostic implemented,not integrated/enabled',
            revalidation_status='337 live tests;16retention fits reused exactly;8corrected0.5K models;7independent constitutive checks;blocked source-curve and one-anchorK diagnostics',
            disposition='Production assumptions remain explicit;no universalPDI adoption or unique loam parameter inference',
            scientific_interpretation='ConditionalPDI evidence is mixed across materials. Exploratory loam scale is bound-unidentified;productionVG is a different fit. Adsorbed capacity is not the same parameter as production residual theta.',
            remaining_uncertainty='Sample pairing,dry-rangeK support,finite dry endpoint,wet extrapolation and material-specific film applicability remain open.',
            commit='Verified continuation aftera58736da;see Git path history',artifacts='soilsens/results/corrective_research/stage2/pdi_laboratory/LABORATORY_RESULTS.md')
with p.open('w',encoding='utf8',newline='') as f:w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows)
p=stage/'CURRENT_IMPLEMENTED_CONFIGURATION.json';obj=json.loads(p.read_text());obj['verification']='337 complete live tests;corrected0.5 diagnostic downstream verified;97 frozen inputs unchanged;840h controls active'
obj['production_capillary_mualem_exponent']=.5;obj['laboratory_only_alternatives']=dict(PDI='Implemented and constitutively verified;not integrated/enabled.Only corrected_results0.5 is current diagnostic evidence;see pdi_laboratory/LABORATORY_RESULTS.md')
p.write_text(json.dumps(obj,indent=2)+'\n')
p=ROOT/'.gitattributes';s=p.read_text();lines=['soilsens/results/corrective_research/stage2/pdi_laboratory/** -text whitespace=cr-at-eol','soilsens/results/corrective_research/stage2/MECHANISM_HYPOTHESIS_REGISTER.csv -text whitespace=cr-at-eol']
lines += [rel+' -text whitespace=cr-at-eol' for rel in ['soilsens/experiments/soil/pdi_constitutive_probe.py','soilsens/scripts/fit_pdi_laboratory.py','soilsens/scripts/pdi_bound_sensitivity.py','soilsens/scripts/consolidate_pdi_corrected.py','soilsens/scripts/record_pdi_checkpoint.py','soilsens/tests/test_pdi_constitutive_probe.py']]
for line in lines:
    if line not in s.splitlines():s+=line+'\n'
p.write_text(s)
for folder in [base,cp]:
    files=[dict(path=p.relative_to(folder).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(folder.rglob('*')) if p.is_file() and p.name!='ARTIFACT_MANIFEST.json']
    (folder/'ARTIFACT_MANIFEST.json').write_text(json.dumps(dict(files=files,file_count=len(files)),indent=2)+'\n')
p=ROOT/'EVIDENCE_MANIFEST.json';obj=json.loads(p.read_text());item=obj['stages']['2'];item['status']='337_tests_corrected0.5_laboratory_diagnostic_verified_840h_active_stage2_open'
item['PDI_laboratory']=dict(report='soilsens/results/corrective_research/stage2/pdi_laboratory/LABORATORY_RESULTS.md',capillary_connectivity=.5,production_adopted=False,artifact_manifest_sha256=sha(base/'ARTIFACT_MANIFEST.json'))
item['drying_exposure']['latest_immutable_checkpoint']='soilsens/results/corrective_research/stage2/drying_exposure/checkpoint_002/CHECKPOINT.json'
item['drying_exposure']['latest_accepted_prefixes']=accepted;p.write_text(json.dumps(obj,indent=2)+'\n')
print('RECORDED337-test corrected0.5 checkpoint;',[(x['variant'],x['accepted_h']) for x in accepted])
