"""Paired boundary-only intervention: frozen V5 R3 spaces and walls are inputs."""
import sys,argparse,subprocess,concurrent.futures,time,traceback,os,fcntl
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo,sha256
from fur_v5_1.canonical import finish,VERSION
from fur_v5_1.simulation import export,simulate,failure_links
from fur_v2.evaluation.energy import compare

def jobs():
    return [j for j in load(ROOT/'configs/v5/energy_jobs.json') if j['method'] in ['Reference','RAEK-V5','Full-V4','Local-Routing']]

def run(job):
    out=ROOT/'experiments/v5_1/foundation_energy'/job['id'];out.mkdir(parents=True,exist_ok=True);start=time.perf_counter();j=job['input_job']
    result={k:v for k,v in job.items() if k!='input_job'}
    try:
        if job['method']=='Reference':
            ss=load(ROOT/j['reference'])['spaces'];faces=read_geo(ROOT/j['clean']);source=ROOT/j['reference']
        else:
            source=ROOT/'experiments/v5_r3/matrix'/j['id']/job['method']/'inference.json';old=load(source)['state'];ss=old['spaces'];faces=old['faces']
        pre=ROOT/'experiments/v5_1/boundary_preflight'/('uniform__'+job['id'].split('__',1)[1])
        if (pre/'audit.json').exists() and load(pre/'audit.json')['builder']==VERSION and load(pre/'result.json')['source_sha256']==sha256(source):
            state=load(pre/'state.json');audit=load(pre/'audit.json')
        else:state,audit=finish(ss,faces)
        dump(out/'canonical_audit.json',audit);dump(out/'state.json',state)
        if not audit['geometry']['valid'] or not audit['semantic']['conforms']:raise ValueError('Canonical semantic/geometric/computational preflight failed')
        result.update(source=str(source.relative_to(ROOT)),source_sha256=sha256(source),canonical_audit=audit,spaces=state['spaces'])
        idf,ea=export(state,read_geo(ROOT/(j['clean'] if job['method']=='Reference' else j['path'])),out,job['regime'])
        performance=simulate(idf);dump(out/'solver_entity_links.json',failure_links(performance,state))
        result.update(status=performance['status'],export_audit=ea,performance={k:v for k,v in performance.items() if k!='zone_annual'})
        if job['method']!='Reference' and performance['status']=='ok':
            rp=ROOT/'experiments/v5_1/foundation_energy'/(job['regime']+'__'+job['case_id']+'__reference')/'result.json'
            if rp.exists() and load(rp)['status']=='ok':
                ref=load(rp);cmp=compare(state['spaces'],ref['spaces'],performance['source_directory'],ref['performance']['source_directory']);dump(out/'comparison.json',cmp);result['energy_comparison']=cmp['building_and_zone']
    except Exception as exc:result.update(status='failed',error=repr(exc),traceback=traceback.format_exc())
    result['seconds']=time.perf_counter()-start;dump(out/'result.json',result);print(job['id'],result['status'],result.get('error',''),flush=True)

def launch(j):
    out=ROOT/'experiments/v5_1/foundation_energy'/j['id'];out.mkdir(parents=True,exist_ok=True)
    with (out/'launch.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        # A coordinator can be resumed while its already-running annual jobs
        # finish. Never launch a duplicate of such an adopted child process.
        while True:
            if (out/'result.json').exists():return load(out/'result.json')['status']
            processes=subprocess.check_output(['ps','-eo','args'],text=True)
            if not any('foundation_energy.py --one '+j['id']==r.strip().split('scripts/v5_1/')[-1] for r in processes.splitlines()):break
            time.sleep(5)
        with (out/'process.log').open('w') as log:subprocess.run([sys.executable,__file__,'--one',j['id']],stdout=log,stderr=subprocess.STDOUT,timeout=1500)
    return load(out/'result.json')['status'] if (out/'result.json').exists() else 'process_failed'

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--workers',type=int,default=12);a=p.parse_args();js=jobs()
    if a.one:run(next(j for j in js if j['id']==a.one))
    else:
        for phase in [[j for j in js if j['method']=='Reference'],[j for j in js if j['method']!='Reference']]:
            with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
                for j,status in zip(phase,pool.map(launch,phase)):print(j['id'],status,flush=True)
        rows=[load(ROOT/'experiments/v5_1/foundation_energy'/j['id']/'result.json') for j in js]
        compact=[]
        for r in rows:
            c={k:v for k,v in r.items() if k not in ['spaces','canonical_audit','traceback']};a=r.get('canonical_audit',{});changes=a.get('space_changes',[])
            c['canonical_summary']={'builder':a.get('builder'),'geometry_valid':a.get('geometry',{}).get('valid'),
                'semantic_valid':a.get('semantic',{}).get('conforms'),'min_edge_m':a.get('geometry',{}).get('min_edge_m'),
                'area_delta_m2':sum(x['area_delta_m2'] for x in changes),'absolute_area_delta_m2':sum(abs(x['area_delta_m2']) for x in changes),
                'architectural_area_m2':sum(x['architectural_area_m2'] for x in changes),'volume_delta_m3':sum(x['volume_delta_m3'] for x in changes),
                'collapsed_numerical_hole_area_m2':sum(x['collapsed_numerical_hole_area_m2'] for x in changes)}
            compact.append(c)
        dump(ROOT/'results/v5_1/foundation_energy.json',compact)
