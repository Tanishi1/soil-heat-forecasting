"""Record missing-K refusal and the separate fixed-data table probe."""
from pathlib import Path
import csv,hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[2]
out=ROOT/'soilsens/results/corrective_research/stage2/hydraulic_characterization'
identity=json.loads((out/'ACTIVE_MATERIAL_IDENTITY.json').read_text());assert identity['all_bitwise_identical']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
report='''# C016: no generic conductivity for an uncharacterized material

The active HydraulicMaterial constructor now refuses a dataset without measured hydraulic conductivity unless the caller provides finite positive K_s[m/s] and nonempty K_s_source provenance. The previous hidden fallback1e-6m/s is removed. Explicit missing-data conductivity remains a retention-derived Mualem-van Genuchten assumption and is labelled as such; a source string does not establish independent validation. The measured-K branch is unchanged.

All four active Darmstadt materials already have measured K.40 retention, conductivity and derivative arrays are bitwise identical before/after, across the baseline and Cass/dry-tail mathematical controls. Fit parameters/ranges are also identical. The non-sand Cass controls use the same descriptor only to check code invariance; they are not recommended material profiles.

13 targeted tests pass: missing/zero/negative/nonfinite K_s refuses, missing provenance refuses, explicit scale has its expected proportional effect above the existing floor, and all four measured datasets require no new inputs. The complete suite passes291 tests. No conservation, convergence or observation guard was changed. C029 outputs and older active-material predictions are unaffected by this missing-data branch correction. Existing unsupported station characterization, including Pierre, is not rescued.

Before/after sources, exact table arrays, tests and identity report are preserved here. Reproduce the posterior check with:

```
python -X utf8 -B soilsens/scripts/hydraulic_fallback_revalidation.py --out soilsens/results/corrective_research/stage2/hydraulic_characterization
python -X utf8 -B -m pytest soilsens/tests/test_hydraulic_characterization.py -q -p no:cacheprovider
```

## Separate C013/C014 probe

The fixed-data300/600/1200/2400-node probe in `../constitutive_resolution/probe_v2` covers sand, silt, loam and FBF. All VG fits retain the same parameters and none is at a fit bound. Inverse errors are at most4.313e-13m3/m3 in the sampled states. Smoothing departures are small, but K and prescribed-head integral fluxes are not uniformly insensitive to resolution. For sand,600→1200 changes K by up to0.2104log10 and synthetic horizontal flux by0.3385log10.1200→2400 changes these by0.1009/0.1131log10. These are pointwise constitutive differences, not measured errors or whole-system temperature changes.

Keep C014 open. Expose table resolution explicitly and run controlled complete trajectories before choosing a numerical reference. The initial synthetic probe failed because its nominal dry head lay infinitesimally outside the constructed endpoint; the original support guard was retained, the failure/source preserved in probe_v1, and probe_v2 uses the actual common interval. No physical parameter was tuned.
'''
(out/'CHARACTERIZATION_RESULTS.md').write_text(report)
for rel in ['soilsens/tests/test_hydraulic_characterization.py','soilsens/scripts/hydraulic_fallback_revalidation.py']:
    dest=out/'verification_sources'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/rel,dest)
probe=ROOT/'soilsens/results/corrective_research/stage2/constitutive_resolution/probe_v2'
shutil.copyfile(ROOT/'soilsens/scripts/constitutive_resolution_probe.py',probe/'EXECUTED_SOURCE.py')
path=ROOT/'CONSTANTS_RESOLUTION_REGISTER.csv';rows=list(csv.DictReader(path.open(encoding='utf8',newline='')));fields=list(rows[0])
for row in rows:
    if row['id']=='C016':row.update(implementation_status='Hidden fallback removed; positive explicit K_s and provenance required without measured K',
        revalidation_status='13 targeted checks;291 complete-suite tests;40 exact active-material array identities',disposition='Corrected missing-data behavior; inactive for all four measured materials',
        scientific_interpretation='No generic conductivity is silently assigned. Explicit replacement remains a sourced assumption; measured predictions unchanged.',
        remaining_uncertainty='Independent material characterization is still required; source text is not verification.',commit='C016 checkpoint after 26f84b0a; see Git history',artifacts='soilsens/results/corrective_research/stage2/hydraulic_characterization/CHARACTERIZATION_RESULTS.md')
    if row['id']=='C014':row.update(revalidation_status='Four-material300/600/1200/2400-node constitutive/inverse/flux probe complete; full trajectory effects pending',
        demonstrated_consequence='Sand600→1200: max0.2104log10K and0.3385log10synthetic flux difference; no fit-bound activation in four materials.',
        artifacts='soilsens/results/corrective_research/stage2/constitutive_resolution/probe_v2',disposition='Unresolved; complete coupled refinement required')
with path.open('w',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows)
for rel,text in {
 'SCIENTIFIC_DECISIONS.md':'## CR-D011 — Refuse missing conductivity; distinguish table resolution\n\nRemove only the hidden C0161e-6m/s fallback. Require explicit positive K_s and provenance when measured K is absent.40 active-material tables remain exact and291 tests pass. C014 probing finds material-dependent constitutive resolution effects; do not confuse pointwise synthetic flux changes with experimental or complete cable errors. Continue controlled full trajectories before changing numerical defaults.',
 'RESEARCH_PROGRESS.md':'## C016 verified continuation checkpoint\n\nMissing measured K now requires explicit finite positive K_s and provenance or refusal.13 targeted tests,291 full-suite tests and40 exact table identities pass. No existing four-material prediction changes. See `stage2/hydraulic_characterization/CHARACTERIZATION_RESULTS.md`. The new four-material C014 constitutive probe finds non-negligible pointwise table-resolution effects; complete trajectory refinements are next. All computational workers are terminal at this checkpoint. Stage2 remains open.',
 'CORRECTIVE_RESEARCH_PLAN.md':'## Stage2 characterization continuation\n\nC016 missing-data fallback is corrected and verified; existing measured-material results are unchanged. C014 four-material constitutive screening is complete; exposed table resolution and complete trajectory refinements are the next bounded campaign. C004/native characterization, conductivity convention, dry laws and cable properties remain open.'}.items():
    p=ROOT/rel;s=p.read_text();p.write_text(s+'\n\n'+text+'\n')
p=ROOT/'EVIDENCE_MANIFEST.json';obj=json.loads(p.read_text());obj['stages']['2']['status']='C029_six_runs_C016_refusal_verified_C014_probe_material_stage_open'
obj['stages']['2']['hydraulic_characterization']=dict(report='soilsens/results/corrective_research/stage2/hydraulic_characterization/CHARACTERIZATION_RESULTS.md',report_sha256=sha(out/'CHARACTERIZATION_RESULTS.md'),tests=291,exact_arrays=40)
obj['stages']['2']['constitutive_probe']='soilsens/results/corrective_research/stage2/constitutive_resolution/probe_v2'
p.write_text(json.dumps(obj,indent=2)+'\n')
p=ROOT/'soilsens/results/corrective_research/stage2/CURRENT_IMPLEMENTED_CONFIGURATION.json';obj=json.loads(p.read_text());obj['adopted_corrections'].append('C016 explicit conductivity/provenance or refusal for missing-K materials');obj['verification']='291-test complete suite;40 exact measured-material array identities;C029 six full matched runs preserved';p.write_text(json.dumps(obj,indent=2)+'\n')
p=ROOT/'.gitattributes';p.write_text(p.read_text()+'soilsens/scripts/constitutive_resolution_probe.py -text whitespace=cr-at-eol\nsoilsens/scripts/record_hydraulic_checkpoint.py -text whitespace=cr-at-eol\n')
files=[dict(path=p.relative_to(out).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='ARTIFACT_MANIFEST.json']
(out/'ARTIFACT_MANIFEST.json').write_text(json.dumps(dict(files=files),indent=2))
print('RECORDED C016 and C014 probe')
