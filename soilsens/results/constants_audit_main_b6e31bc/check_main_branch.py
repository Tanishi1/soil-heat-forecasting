"""Branch-specific inventory and isolated replay of original forecast verification."""
import argparse,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--main-ref',default='origin/main');p.add_argument('--replay',action='store_true');a=p.parse_args();repo=a.repo.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo)
mainsha=git('rev-parse',a.main_ref).decode().strip();correction=git('rev-parse','HEAD').decode().strip()
paths=git('ls-tree','-r','--name-only',a.main_ref).decode().splitlines();headpaths=set(git('ls-tree','-r','--name-only','HEAD').decode().splitlines())
groups={
'original_forecast_and_inverse':['src/heatsolver.py','src/layeredsolver.py','src/pilotA_estimator.py','src/forecastlib.py','src/config.py'],
'original_forecast_runners':[x for x in paths if x.startswith('scripts/08_forecast_benchmark/') and x.endswith('.py')],
'original_event_and_inverse_runners':[x for x in paths if x.startswith(('scripts/06_phase3_events_and_pilotA/','scripts/07_layered_and_identifiability/')) and x.endswith('.py')],
'forecast_data_training':[x for x in ['soilsens/src/data/loader.py','soilsens/src/forecasting/data.py','soilsens/src/forecasting/train.py','soilsens/scripts/train_purged.py','soilsens/scripts/train_multiseed.py'] if x in paths],
'historical_model_weights':[x for x in paths if x.startswith('soilsens/models/') and x.endswith(('.pt','.pkl')) and '/cache' not in x]}
rows=[]
for group,files in groups.items():
    for path in files:
        m=git('rev-parse',mainsha+':'+path).decode().strip();c=git('rev-parse','HEAD:'+path).decode().strip() if path in headpaths else None
        rows.append(dict(group=group,path=path,main_blob=m,correction_blob=c,identical=m==c))
newverified=[x for x in headpaths if x.startswith('soilsens/results/framework_20261217/training/') and x.endswith('/model.pt')]
summary=dict(main_commit=mainsha,correction_commit=correction,comparison=rows,group_counts={k:dict(files=sum(x['group']==k for x in rows),different=sum(x['group']==k and not x['identical'] for x in rows)) for k in groups},
    historical_flat_grus=[x for x in paths if x.startswith('soilsens/models/gru_') and x.endswith('.pt')],
    historical_multiseed_grus=[x for x in paths if x.startswith('soilsens/models/multiseed/') and x.endswith('.pt')],
    purged_grus=[x for x in paths if x.startswith('soilsens/models/purged/') and x.endswith('.pt')],
    main_has_registered_replicated_registry='soilsens/models/verified/registry.json' in paths,
    corrected_verified_checkpoints=len(newverified),verified_training_present_on_main='soilsens/scripts/verified_training.py' in paths)
(out/'MAIN_BRANCH_COMPARISON.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in summary.items() if k!='comparison'},indent=2),flush=True)
if a.replay:
    # Materialize exact main source blobs, avoiding both worktrees' Python caches
    # and avoiding changes to any original result. Only required tiny CSVs copy.
    frozen=out/'main_source';frozen.mkdir(exist_ok=True)
    for path in groups['original_forecast_and_inverse']+groups['original_forecast_runners']:
        target=frozen/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(git('show',mainsha+':'+path))
    workspace=out/'isolated_workspace';(workspace/'phase3/forecast').mkdir(parents=True,exist_ok=True);(workspace/'phase3/archive_pre_diag').mkdir(parents=True,exist_ok=True)
    for source,target in [('results/06_forecast_benchmark/issue_inventory.csv','phase3/forecast/issue_inventory.csv'),('results/03_phase3_events_and_pilotA/archive_pre_diag/pilotA_part2_dev.csv','phase3/archive_pre_diag/pilotA_part2_dev.csv')]:
        (workspace/target).write_bytes(git('show',mainsha+':'+source))
    wrapper=out/'replay_main_verification.py'
    wrapper.write_text('import os,sys,runpy\nfrom pathlib import Path\n'+f'root=Path({str(frozen)!r});workspace=Path({str(workspace)!r})\n'+
        'os.environ["SOIL_WS_ROOT"]=str(workspace)\nos.environ["NUMBA_CACHE_DIR"]=str(workspace/"numba_cache")\nsys.path.insert(0,str(root/"src"))\nimport forecastlib as F\n'+
        f'F.DATA={str(repo/"data/phase3_processed_hourly")!r}\n'+
        'runpy.run_path(str(root/"scripts/08_forecast_benchmark/55_forecast_verification.py"),run_name="__main__")\n',encoding='utf8')
    run=subprocess.run([sys.executable,'-B',str(wrapper)],cwd=out,capture_output=True,text=True,encoding='utf8')
    (out/'MAIN_VERIFICATION_STDOUT.txt').write_text(run.stdout,encoding='utf8');(out/'MAIN_VERIFICATION_STDERR.txt').write_text(run.stderr,encoding='utf8')
    print('REPLAY_EXIT',run.returncode,flush=True);print(run.stdout,flush=True);print(run.stderr,flush=True)
    if run.returncode:raise SystemExit(run.returncode)
