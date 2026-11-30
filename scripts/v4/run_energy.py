#!/usr/bin/env python3
"""Paired V3 energy ablation and V4 information-condition energy experiments."""
import sys,argparse,traceback,time,subprocess,concurrent.futures,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo,sha256
from fur_v3.simulation import export
from fur_v4.simulation import simulate
from fur_v2.evaluation.energy import compare

DIFF_CASES=['2193_19_54_128_409','1196_26_63_131_358','5914_33_53_142_380']
ABL=['V2-C','GeometryEvidence','Classifier-Cell','GeometryRelations','NoFeedback','GEKR-V3']
INFO=['CCR-Full','V2-C','GeometryEvidence','V4-Evidence','GEKR-V3','Full-V4']

def plan():
    assert not (ROOT/'configs/v4/frozen_protocol.json').exists(),'Do not overwrite the frozen primary energy plan'
    inputs={j['id']:j for j in load(ROOT/'configs/v4/inputs.json')};jobs={}
    for old in load(ROOT/'configs/v3/energy_jobs.json'):
        if old['method']!='Reference':continue
        jobs[old['id']]={'id':old['id'],'regime':old['regime'],'method':'Reference','case_id':old['input_job']['case_id'],'condition':'reference','variant':'clean','source_reference':str(ROOT/'experiments/v3/energy'/old['id']/'result.json'),'experiment':'reference'}
    def add(j,regime,method,experiment):
        identifier=regime+'__'+j['id']+'__'+method
        if identifier in jobs:jobs[identifier]['experiment']+=';'+experiment;return
        jobs[identifier]={'id':identifier,'input_job':j,'regime':regime,'method':method,'case_id':j['case_id'],'condition':j['condition'],'variant':j['variant'],'experiment':experiment}
    for regime in ['uniform','differential']:
        conditions=[inputs[j['case_id']+'__'+j['variant']+'__H0'] for j in load(ROOT/'configs/v2/full_pipeline.json')] if regime=='uniform' else [inputs[c+'__'+v+'__H0'] for c in DIFF_CASES for v in ['clean','missing_interior_L3_S31']]
        for j in conditions:
            for m in ABL:add(j,regime,m,'V3 energy ablation')
        for case in DIFF_CASES:
            for variant in ['clean','missing_interior_L3_S31']:
                for info in ['H0','H3','H4','I4']:
                    j=inputs[case+'__'+variant+'__'+info]
                    for m in INFO:add(j,regime,m,'information availability')
    output=list(jobs.values());dump(ROOT/'configs/v4/energy_jobs.json',output);return output

def run(job):
    import fcntl
    out=ROOT/'experiments/v4/energy'/job['id'];out.mkdir(parents=True,exist_ok=True)
    with (out/'execution.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if (out/'result.json').exists():return
        run_locked(job)

def run_locked(job):
    start=time.perf_counter();out=ROOT/'experiments/v4/energy'/job['id'];out.mkdir(parents=True,exist_ok=True);r={k:job[k] for k in ['id','regime','method','case_id','condition','variant','experiment']}
    try:
        if job['method']=='Reference':
            original=load(job['source_reference']);assert original['status']=='ok';r.update(performance=original['performance'],spaces=original['spaces'],status='ok',reuse={'path':job['source_reference'],'sha256':sha256(job['source_reference'])})
        else:
            j=job['input_job'];geometry=Path(job['geometry_source']) if 'geometry_source' in job else ROOT/'experiments/v4/matrix'/j['id']/job['method']/'inference.json'
            state=load(geometry)['state'];observed=read_geo(ROOT/j['path']);idf,audit=export(state,observed,out,job['regime']);performance=simulate(idf)
            r.update(geometry_source=str(geometry),geometry_sha256=sha256(geometry),export_audit=audit,performance={k:v for k,v in performance.items() if k!='zone_annual'},spaces=state['spaces'],status=performance['status'])
            if performance['status']=='ok':
                reference=load(ROOT/'experiments/v4/energy'/(job['regime']+'__'+j['case_id']+'__reference')/'result.json');assert reference['status']=='ok'
                comparison=compare(state['spaces'],reference['spaces'],performance['source_directory'],reference['performance']['source_directory']);dump(out/'comparison.json',comparison)
                r['energy_comparison']=comparison['building_and_zone'];r['crosswalk']={k:v for k,v in comparison['crosswalk'].items() if k not in ['weights','overlap_volumes_m3','prediction_ids','reference_ids']}
    except Exception as e:r.update(status='failed',error=str(e),traceback=traceback.format_exc())
    r['seconds']=time.perf_counter()-start;dump(out/'result.json',r);print(job['id'],r['status'],r['seconds'],flush=True)

def launch(job):
    out=ROOT/'experiments/v4/energy'/job['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'result.json').exists():return job['id'],load(out/'result.json')['status']
    if job['method']!='Reference':
        geometry=Path(job['geometry_source']) if 'geometry_source' in job else ROOT/'experiments/v4/matrix'/job['input_job']['id']/job['method']/'result.json';deadline=time.monotonic()+14400
        while not geometry.exists() and time.monotonic()<deadline:time.sleep(3)
        if not geometry.exists():return job['id'],'geometry_not_ready'
    try:
        with (out/'process.log').open('w') as f:subprocess.run([sys.executable,__file__,'--one',job['id']],stdout=f,stderr=subprocess.STDOUT,cwd=ROOT,timeout=1500)
        return job['id'],load(out/'result.json')['status'] if (out/'result.json').exists() else 'process_failed'
    except subprocess.TimeoutExpired:
        dump(out/'result.json',{**{k:job[k] for k in ['id','regime','method','case_id','condition','variant','experiment']},'status':'timeout'});return job['id'],'timeout'

def main():
    p=argparse.ArgumentParser();p.add_argument('--plan',action='store_true');p.add_argument('--plan-only',action='store_true');p.add_argument('--one');p.add_argument('--workers',type=int,default=8);p.add_argument('--hypotheses',action='store_true');p.add_argument('--reverse',action='store_true');a=p.parse_args()
    js=plan() if a.plan else load(ROOT/'configs/v4/energy_jobs.json')
    if a.plan_only:print('energy conditions',len(js));return
    extra=ROOT/'configs/v4/hypothesis_energy_jobs.json'
    if extra.exists():js+=load(extra)
    if a.one:run(next(j for j in js if j['id']==a.one));return
    if a.hypotheses:js=[j for j in js if j['experiment']=='hypotheses']
    phases=[[j for j in js if j['method']=='Reference'],sorted([j for j in js if j['method']!='Reference'],key=lambda j:(j['condition']!='H0',j['case_id'],j['variant'],j['regime'],j['method']))]
    if a.reverse:phases[1].reverse()
    counts=collections.Counter();start=time.perf_counter()
    for phase in phases:
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
            for i,f in enumerate(concurrent.futures.as_completed([pool.submit(launch,j) for j in phase]),1):
                name,status=f.result();counts[status]+=1;print(i,len(phase),name,status,dict(counts),flush=True)
    target='hypothesis_energy_execution' if a.hypotheses else 'energy_reverse_execution' if a.reverse else 'energy_execution'
    dump(ROOT/f'results/v4/{target}.json',{'conditions':len(js),'status':dict(counts),'seconds':time.perf_counter()-start})
if __name__=='__main__':main()
