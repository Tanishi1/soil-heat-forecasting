"""Source-bound C005 scenarios; never selects Tref from experimental error."""
from pathlib import Path
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(key,'1')
import argparse,hashlib,json,subprocess,sys,time
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from soilsens.src.assessment import coupled_service as S
from soilsens.src.assessment.physics_profiles import final_profile_options
from soilsens.src.assessment.search_checkpoint import SearchCheckpointStore,atomic_json
from soilsens.src.physics import environment as E

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def prepare(a):
    population=ROOT/'soilsens/results/framework_20261217/engineering_population'
    baseline='18_AL_Fairhope_3_NE_20201126';inventory=[]
    # Selection uses environmental states and declared model support, never
    # cable scores. The complete original population/exclusions are retained.
    for file in sorted(population.glob('*/observed_future.npz')):
        with np.load(file) as z:
            t=z['t_h'];T=z['T'];theta=z['theta'];j=int(np.argmin(abs(t)))
        reason=[]
        if not np.isfinite(theta).all() or theta.min()<1e-8 or theta.max()>.391:reason.append('hydraulic material/environment support')
        if not np.isfinite(T).all() or T.min()<0. or T.max()>95.:reason.append('unfrozen ground temperature support')
        if np.isfinite(theta).all() and theta.max()>.3525:reason.append('conservative thermal preflight for this hypothetical sand scenario')
        inventory.append(dict(case=file.parent.name,path=file.relative_to(ROOT).as_posix(),sha256=sha(file),
            issue_mean_theta=float(theta[:,j].mean()),initial_mean_theta=float(theta[:,0].mean()),
            minimum_theta=float(theta.min()),maximum_theta=float(theta.max()),admissible=not reason,exclusions=reason))
    assert any(r['case']==baseline and r['admissible'] for r in inventory)
    wettest=max((r for r in inventory if r['admissible'] and r['case']!=baseline),key=lambda r:(r['issue_mean_theta'],r['case']))
    selected=[next(r for r in inventory if r['case']==baseline),wettest]
    jobs=[]
    for fidelity in a.fidelities.split(','):
        for case in selected if fidelity=='screening' else selected[:1]:
            for ref in [10.,20.,30.]:jobs.append(dict(id=f"C{case['case'].split('_')[0]}_{fidelity[0]}_T{int(ref)}",case=case,reference_C=ref,fidelity=fidelity))
    return dict(hypothesis='Measurement reference uncertainty changes coupled electrothermal feedback; quantify without fitting or selecting Tref.',
        population_inventory=inventory,selected_cases=selected,jobs=jobs,current_A=750.,prior_A=250.,pre_h=96.,horizon_h=72.,dt_h=.25,
        information='Subsequently observed environmental profiles; retrospective hypothetical sand installations, not site-characterized cables.',
        source_sha256=dict(runner=sha(__file__),assessment=S._LOADED_ASSESSMENT_SOURCE_SHA256,
            make_examples=sha(S.INS.MX.__file__),local_moisture_transport=sha(S.C.H.LMT.__file__),
            physics_profiles=sha(sys.modules[final_profile_options.__module__].__file__),
            material_curves=sha(S.C.R.PKG/'03_Installation_and_Materials/Material_Curves.csv'),
            cable_catalogue=sha(S.C.R.PKG/'02_Electricity_and_Cables/Cable_Catalogue.csv'),
            configuration_schema=sha(Path(S.C.R.__file__).with_name('installation_schema.json')),
            **S._LOADED_PHYSICS_SOURCE_SHA256),
        cost=dict(screening_full_run_seconds_from_previous=[70,85],screening_cases=sum(j['fidelity']=='screening' for j in jobs),
            reference_cases=sum(j['fidelity']=='reference' for j in jobs),estimated_total_compute_minutes=[10,45],estimated_storage_GB_upper=2.,
            value='Repeat10/20/30C on corrected source, add distinct moisture regime and reference-grid controls; no probabilistic interval or default selection.'))

def summarize(out,manifest):
    rows=[]
    for job in manifest['jobs']:
        path=out/job['id']/'COMPLETED.json'
        if path.exists():rows.append(dict(job_id=job['id'],case=job['case']['case'],fidelity=job['fidelity'],reference_C=job['reference_C'],**json.loads(path.read_text(encoding='utf8'))))
    if rows:pd.DataFrame(rows).to_csv(out/'COMPLETE_CASE_REGISTER.csv',index=False)
    atomic_json(out/'LIVE_STATUS.json',dict(requested=len(manifest['jobs']),terminal=len(rows),successful=sum(r['status']=='ok' for r in rows),
        scope='Only status=ok full-horizon rows carry predictive metrics. Refused/failed prefixes have no full-window score. No Tref chosen from these outcomes.'))

def checkpoint(out,push):
    branch=subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip()
    if branch!='codex/corrective-research':raise ValueError('Corrective branch required')
    relative=out.relative_to(ROOT).as_posix()
    staged=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT,text=True).splitlines()
    if any(not p.startswith(relative+'/') for p in staged):raise ValueError('Unrelated staged work; numerical evidence saved, auto-commit refused')
    subprocess.run(['git','add','--',relative],cwd=ROOT,check=True)
    if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode:
        subprocess.run(['git','-c','gc.auto=0','commit','-q','-m','Checkpoint complete conductivity-reference scenarios'],cwd=ROOT,check=True)
        if push:
            result=subprocess.run(['git','push','origin','HEAD:refs/heads/codex/corrective-research'],cwd=ROOT,capture_output=True,text=True)
            with (out/'checkpoint_push.log').open('a',encoding='utf8') as f:f.write(result.stdout+result.stderr)
            if result.returncode:raise RuntimeError('Push failed; local evidence and commit preserved')

def main(a):
    a.out=a.out.resolve();a.out.mkdir(exist_ok=True,parents=True);manifest=prepare(a);path=a.out/'REQUESTED_CAMPAIGN.json'
    if path.exists() and json.loads(path.read_text(encoding='utf8'))!=manifest:raise ValueError('Source/case/campaign changed; use a new directory')
    if not path.exists():atomic_json(path,manifest)
    summarize(a.out,manifest)
    if a.prepare_only:print(json.dumps(dict(selected=manifest['selected_cases'],cost=manifest['cost']),indent=2));return
    for job in manifest['jobs']:
        folder=a.out/job['id'];folder.mkdir(exist_ok=True)
        if (folder/'COMPLETED.json').exists():print('SKIP',job['id'],flush=True);continue
        assert sha(__file__)==manifest['source_sha256']['runner']
        options=dict(final_profile_options()[f"sand_closed_{job['fidelity']}_v2"]);options['property_reference_C']=job['reference_C']
        with np.load(ROOT/job['case']['path']) as z:env=E.Environment(z['t_h'],z['T'],z['theta'],z['rain'],'observed_future')
        casekeys={'backfill_material','native_proxy','h_fine_m'};case={k:options[k] for k in casekeys};physics={k:v for k,v in options.items() if k not in casekeys};physics['native_proxy']=options['native_proxy']
        request=dict(job=job,options=options,manifest_sha256=sha(path),base_profile=f"sand_closed_{job['fidelity']}_v2",explicit_override=dict(property_reference_C=job['reference_C']),
            prior_A=250.,future_A=750.,pre_h=96.,horizon_h=72.,dt_h=.25)
        req=folder/'request.json'
        if req.exists() and json.loads(req.read_text(encoding='utf8'))!=request:raise ValueError('Job identity changed')
        if not req.exists():atomic_json(req,request)
        started=time.time();cpu=time.process_time();model=None
        try:
            cfg,hmap=S.build_case(env,arrangement='single_direct',prior_A=250.,future_A=750.,initial_time_h=-96.,horizon_h=72.,**case)
            model,flags,surface=S.make_model(env,cfg,hmap,initial_time_h=-96.,**physics)
            store=SearchCheckpointStore(folder/'journal',dict(request_sha256=sha(req)));store.bind(model,request)
            snap,warm=store.warm_up(model,250.,-96.,.25)
            peak,rows=store.peak_for(model,snap,lambda t:750.,72.,.25,record=True)
            trace=pd.DataFrame(rows);assert trace.t_h.iloc[-1]==72. and len(trace)>=289
            pd.DataFrame(warm).to_csv(folder/'warmup.csv',index=False);trace.to_csv(folder/'trajectory.csv',index=False)
            both=pd.concat([pd.DataFrame(warm),trace.iloc[1:]],ignore_index=True)
            result=dict(status='ok',completed_h=model.t_h,peak_C=peak,final_near_theta=float(trace.theta_near_cable_mean.iloc[-1]),
                near_drying_drop=float(trace.theta_near_cable_mean.iloc[0]-trace.theta_near_cable_mean.iloc[-1]),
                max_water_relative=float(both.mass_residual.max()),max_abs_energy_J_m=float(both.energy_residual_J_per_m.abs().max()),
                cpu_s=time.process_time()-cpu,wall_s=time.time()-started,restored_segments=len(store.reused))
        except Exception as error:
            result=dict(status=getattr(error,'status','failed_or_refused'),error=repr(error),completed_h=getattr(locals().get('model'),'t_h',None),
                cpu_s=time.process_time()-cpu,wall_s=time.time()-started,full_horizon_metrics=None)
        atomic_json(folder/'COMPLETED.json',result);summarize(a.out,manifest)
        print('COMPLETED',job['id'],result,flush=True)
        if a.checkpoint:checkpoint(a.out,a.push)
    print('CAMPAIGN_TERMINAL',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--fidelities',default='screening,reference',choices=['screening','screening,reference'])
    p.add_argument('--prepare-only',action='store_true');p.add_argument('--checkpoint',action='store_true');p.add_argument('--push',action='store_true');main(p.parse_args())
