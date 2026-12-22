"""Freeze the source-exact numerical correction for a separate840h paired replay."""
from pathlib import Path
import hashlib,importlib.metadata,json,platform,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
base=ROOT/'soilsens/results/corrective_research/stage2/drying_reference'
out=base/'exact_lookup_v2';project=out/'execution_tree';project.mkdir(parents=True,exist_ok=False)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
original=json.loads((base/'FROZEN_PROJECT_MANIFEST.json').read_text());files=[]
for item in original['files']:
    source=ROOT/item['path'];target=project/item['path'];target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
    assert sha(source)==sha(target);files.append(dict(path=item['path'],sha256=sha(target),bytes=target.stat().st_size))
assert 'PROPERTY_LOOKUP_VERSION = "measured_source_relation_exact_v4"' in (project/'soilsens/src/physics/coupled.py').read_text()
manifest=dict(files=files,file_count=len(files),parent_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
    python=platform.python_version(),versions={name:importlib.metadata.version(name) for name in ['numpy','scipy','pandas']},
    controlled_change='Exact evaluation of the same measured piecewise-linear conductivity;historical0.005-bin source processing unchanged. Source-relation numerical correction only;no electrical,hydraulic,initial,boundary or conservation-guard changes.',
    baseline='drying_reference/full_v1,executed by execution_tree_v1;retain its complete840h results separately',
    configuration=dict(h_fine_m=.002,h_max_y_m=.01,angular_sectors=32,dt_h=.25,pre_h=96.,horizon_h=840.,heat_storage='integrated_capacity',hydraulic_table_nodes=2400),
    cost=dict(CPU_h=[2.,6.],workers=1,storage_GB_upper=2.),
    decision='Required paired full-duration numerical revalidation of adopted source-exact lookup. No incomplete-prefix score or independent experimental validation claim.')
(out/'FROZEN_PROJECT_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
command=[sys.executable,'-X','utf8','-B',str(project/'soilsens/scripts/darmstadt_reference_worker.py'),'--out',str(out/'full_v1'),'--inspect','--accept-cost']
check=subprocess.run(command,cwd=project,text=True,capture_output=True)
(out/'FROZEN_IMPORT_INSPECTION.txt').write_text(check.stdout+check.stderr);assert check.returncode==0,check.stdout+check.stderr
readme='''# Source-exact measured conductivity:paired840h revalidation

This run uses the same2mm/32sector/10mm-vertical sand scenario as the original fine reference. Only the numerical evaluation of the configured measured conductivity changes:direct piecewise-linear source interpolation replaces the additional uniform1500-node interpolation. Hydraulic capillary exponent0.5,measured data,0.005-moisture binning,original initialization,96h thermal-only prehistory,840h electrical loading,20C reference andRa25 demand scenarios remain. Physical assumptions and strict numerical acceptance guards remain exposed.

The copied execution_tree and FROZEN_PROJECT_MANIFEST make the new correction independent of future checkout edits. It does not share state/journals with the earlier fine reference. A full warm-up and future replay are necessary to keep temperature/moisture feedback self-consistent. Estimate2–6CPUh and up to2GB disk for one worker. Do not terminate or restart another active reference. Both runs preserve accepted24h recovery generations and phase endpoints. Scores require both complete840h trajectories and identical observation masks.

From the repository root,with one OpenMP/OpenBLAS/MKL thread:

```powershell
python -X utf8 -B soilsens/results/corrective_research/stage2/drying_reference/exact_lookup_v2/execution_tree/soilsens/scripts/darmstadt_reference_worker.py --out soilsens/results/corrective_research/stage2/drying_reference/exact_lookup_v2/full_v1 --accept-cost
```

Use this same command to resume only if the worker is no longer active. The OS lock refuses duplicates. Never restore an earlier-lookup state into this source tree;its source/config/physical-option identities differ. Preserve any FAILED.json for diagnosis. This revalidation is conditional on the declared original material and initial/boundary assumptions;it cannot establish independent field accuracy or resolve loam/silt.
'''
(out/'RUN_AND_RESUME.md').write_text(readme)
print('FROZEN_EXACT_REFERENCE',len(files),'source/input files;import origins verified.')
