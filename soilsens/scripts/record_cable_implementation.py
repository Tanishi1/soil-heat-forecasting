"""Checkpoint verified construction alternatives while full runs continue."""
from pathlib import Path
import csv,hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[2];base=ROOT/'soilsens/results/corrective_research/stage2/cable_inventory'
assert '323 passed' in (base/'full_suite_v1.txt').read_text()
assert json.loads((base/'pilot_v1/LIVE_STATUS.json').read_text())['successful']==4
text='''# C033/C034 implementation checkpoint

New configuration alternatives propagate through installation/case builders and the assessment API: conductor_capacity_basis=nominal_metal and cable_layer_model=catalogue_copper_tape. Historical profiles/defaults explicitly retain envelope and legacy_polymer. There is no change to electrical resistance/loss laws or numerical/conservation guards. Derived material/configuration values are checkpoint-bound; incompatible restarts refuse.

Frozen350 reference: conductorC663.342517→611.685J/(m K), total cableC2300.682203→2271.922009 with both alternatives, shellR0.468134→0.459059K m/W. Conductor area and envelope differ; nominal capacity neglects void heat/strand-lay extra length. Tape uses5mil with25% overlap as a continuous annulus, leaving unmeasured semiconducting regions represented by the existing polymer properties. These are explicit source-supported approximations, not a uniquely characterized product or universal cable profile.

323 full-suite tests pass, including17 analytical/inventory/conservation/source/refusal tests. Initial test setup errors(unresolved32-sector4mm geometry and nonadiabatic boundary forcing) are preserved; the tests were corrected without changing solver guards. Four6h+6h pilots and four complete2h one-minute transients passed. Nominal-metal transient effect reaches+0.484143C and decays to+0.052410C at2h. Tape effect at2h is-0.689625C. These short diagnostics are not compared as full72h results. The six-hour API replay exactly matches its low-level control and exposes applied inventory.

The first full baseline reproduces all four archived temperature/moisture aggregates exactly. Eight full96h+72h constant/cyclic comparisons are active under source-bound12h journals. Cyclic currents are recorded by interval and agree with the saved configuration. Completed short pilots precede that added loading-accounting field and use constant load only. Wall and CPU times are both preserved; no runtime claim is inferred from host pauses.

The manufacturer source is locally frozen and visually checked; facts/hashes are committed, not a redistribution of its copyrighted PDF. Online copies carrying the same revision text have different dimensions/weights; they do not overwrite frozen inputs. Weight comparisons are consistency diagnostics, not mass calibration. Source applicability is Southwire compact Cu; do not transfer its tape profile to Darmstadt Al cables. Polymer properties, strand-lay and detailed screen homogenization remain unresolved. Stage2 is OPEN.
'''
(base/'IMPLEMENTATION_CHECKPOINT.md').write_text(text)
p=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv';rows=list(csv.DictReader(p.open(encoding='utf8',newline='')));fields=list(rows[0])
for row in rows:
    if row['id'] in ['C033','C034']:
        row.update(implementation_status='Explicit configuration alternatives and API inventories implemented;historical defaults pinned',
            revalidation_status='323 full-suite tests;4 short pilots;4 one-minute transients;API;full loading comparisons active',
            disposition='Verified source-supported alternatives;exact cable properties not established',
            artifacts='soilsens/results/corrective_research/stage2/cable_inventory/IMPLEMENTATION_CHECKPOINT.md',
            commit='Construction checkpoint after7ecb6837;see Git history')
    if row['id']=='C033':row['scientific_interpretation']='Frozen catalogue explicitly contains copper tape omitted by the polymer template;annular alternative derived from nominal thickness/overlap. Semiconducting/polymer properties and screen homogenization remain approximate.'
    if row['id']=='C034':row['demonstrated_consequence']='Core capacity663.342517→611.685J/mK;short load-step temperature difference up to0.484143C. Exact strand-lay/void heat remains unidentified.'
with p.open('w',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows)
for rel,entry in {
 'RESEARCH_PROGRESS.md':'## Active C033/C034 continuation\n\n323 tests pass. Explicit nominal-metal storage and catalogue-tape alternatives are implemented and API-verified;defaults remain unchanged. Four pilots and four one-minute transients are terminal. Full constant/cyclic comparisons are active;read stage2/cable_inventory/IMPLEMENTATION_CHECKPOINT.md and full_screening_v1/LIVE_STATUS.json. Preserve accepted12h journals and completed cases. No physical fitting or broader validation claim.',
 'SCIENTIFIC_DECISIONS.md':'## CR-D014 — Separate core inventory from source-supported screen construction\n\nUse explicit nominal-metal and continuous-annulus copper-tape alternatives,not a heat-generation multiplier. Keep existing electrical law and all guards. Frozen source provenance takes precedence over differing online dimensions. Source-weight consistency does not identify conductor-only mass.323 tests and short/API controls pass;full loading transfer is active. No automatic application to Darmstadt or silent redefinition of legacy profiles.',
 'CORRECTIVE_RESEARCH_PLAN.md':'## Active cable-inventory substage\n\nC033/C034 configuration alternatives are verified by323 tests and short/API controls. Complete constant/cyclic and numerical-fidelity comparisons before reference adoption. Exact polymer/semiconducting and strand-lay properties remain open.'}.items():
    p=ROOT/rel;p.write_text(p.read_text()+'\n\n'+entry+'\n')
p=ROOT/'EVIDENCE_MANIFEST.json';obj=json.loads(p.read_text());obj['stages']['2']['status']='C033_C034_implemented_323_tests_full_loading_controls_active';obj['stages']['2']['cable_inventory']='soilsens/results/corrective_research/stage2/cable_inventory/IMPLEMENTATION_CHECKPOINT.md';p.write_text(json.dumps(obj,indent=2)+'\n')
p=ROOT/'soilsens/results/corrective_research/stage2/CURRENT_IMPLEMENTED_CONFIGURATION.json';obj=json.loads(p.read_text())
for options in obj['profiles'].values():options.update(conductor_capacity_basis='envelope',cable_layer_model='legacy_polymer')
obj['available_verified_alternatives']['cable_inventory']='Explicit nominal_metal and catalogue_copper_tape options;full loading transfer active,not a promoted release'
obj['verification']='323 complete-suite tests plus short and API controls;construction full-window comparisons active';p.write_text(json.dumps(obj,indent=2)+'\n')
p=ROOT/'.gitattributes';s=p.read_text()
for rel in ['soilsens/scripts/cable_inventory_api_replay.py','soilsens/scripts/record_cable_implementation.py']:s+=rel+' -text whitespace=cr-at-eol\n'
p.write_text(s)
for rel in ['soilsens/tests/test_cable_inventory.py','soilsens/scripts/record_cable_implementation.py']:
    dest=base/'verification_sources'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/rel,dest)
print('RECORDED verified implementation;full comparisons remain active')
