#!/usr/bin/env python3
"""Actual annual simulation on the fixed V2 cohort and coordinate-programme cases."""
import sys,argparse,traceback,time,subprocess,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo,sha256
from fur_v3.knowledge_reasoning import finish
from fur_v3.simulation import export,simulate
from fur_v2.evaluation.energy import compare
from fur_v2.common.geometry import canonical_spaces

METHODS=['CCR-Full','Geometry','Ours-V1','V2-C','V2-E','V2-F','GEKR']
DIFF_CASES=['2193_19_54_128_409','1196_26_63_131_358','5914_33_53_142_380']

def plan():
    inputs={j['id']:j for j in load(ROOT/'configs/v3/inputs.json')};conditions={}
    for j in load(ROOT/'configs/v2/full_pipeline.json'):
        key=j['case_id']+'__'+j['variant'];conditions[key]=inputs[key]
    output=[];cases=load(ROOT/'configs/v2/energy_cohort.json')['case_ids']
    for regime in ['uniform','differential']:
        cohort=cases if regime=='uniform' else DIFF_CASES
        for case in cohort:
            job=inputs[case+'__clean'];output.append({'id':regime+'__'+case+'__reference','regime':regime,'method':'Reference','input_job':job})
        jobs=list(conditions.values()) if regime=='uniform' else [inputs[c+'__'+v] for c in cohort for v in ['clean','missing_interior_L3_S31']]
        for job in jobs:
            for method in METHODS:output.append({'id':regime+'__'+job['id']+'__'+method,'regime':regime,'method':method,'input_job':job})
    dump(ROOT/'configs/v3/energy_jobs.json',output);return output

def run(job):
    t=time.perf_counter();r={'id':job['id'],'regime':job['regime'],'method':job['method'],'case_id':job['input_job']['case_id'],'variant':job['input_job']['variant']}
    out=ROOT/'experiments/v3/energy'/job['id'];out.mkdir(parents=True,exist_ok=True);j=job['input_job']
    try:
        observed=read_geo(ROOT/j['path'])
        if job['method']=='Reference':
            if job['regime']=='uniform':
                old=load(ROOT/'experiments/v2/reference_energy'/j['case_id']/'result.json');assert old['status']=='ok'
                state=old['state'];performance=state['performance'];r['reuse']='immutable V2 reference simulation and same thermal policy'
            else:
                truth=load(ROOT/j['reference']);state,engineering=finish(truth['spaces'],read_geo(ROOT/j['clean']),out)
                idf,audit=export(state,observed,out,job['regime']);performance=simulate(idf)
                r['export_audit']=audit
        else:
            method='V2-C' if job['method']=='V2-E' else job['method']
            source=ROOT/'experiments/v3/matrix'/j['id']/method/'inference.json'
            if not source.exists():raise FileNotFoundError('Geometry prerequisite: '+str(source))
            state=load(source)['state'];r['geometry_source']=str(source);r['geometry_sha256']=sha256(source)
            if job['method']=='V2-E':
                # V2 E changes graph validation; C/E geometry equivalence was measured in V2.
                from fur_v2.m5_knowledge import run as knowledge
                graph,audit=knowledge(state,'shacl_repair',{},out);state.update(graph);r['v2_e_repair']=audit
            idf,audit=export(state,observed,out,job['regime']);performance=simulate(idf);r['export_audit']=audit
        r['performance']={k:v for k,v in performance.items() if k!='zone_annual'};r['status']=performance['status'];r['spaces']=state['spaces']
        if job['method']!='Reference' and performance['status']=='ok':
            refout=ROOT/'experiments/v3/energy'/(job['regime']+'__'+j['case_id']+'__reference')/'result.json'
            reference=load(refout)
            if reference['status']!='ok':raise ValueError('Reference simulation failed')
            comparison=compare(state['spaces'],reference['spaces'],performance['source_directory'],reference['performance']['source_directory'])
            dump(out/'comparison.json',comparison);r['energy_comparison']=comparison['building_and_zone'];r['crosswalk']={k:v for k,v in comparison['crosswalk'].items() if k not in ['weights','overlap_volumes_m3','prediction_ids','reference_ids']}
    except Exception as e:r.update(status='failed',error=str(e),traceback=traceback.format_exc())
    r['seconds']=time.perf_counter()-t;dump(out/'result.json',r);print({k:r[k] for k in ['id','status','seconds']},flush=True)
    return r

def launch(job,timeout=1200):
    folder=ROOT/'experiments/v3/energy'/job['id'];folder.mkdir(parents=True,exist_ok=True)
    if (folder/'result.json').exists() and load(folder/'result.json')['status']=='ok':return job['id'],'cached'
    if job['method']!='Reference':
        method='V2-C' if job['method']=='V2-E' else job['method']
        ready=ROOT/'experiments/v3/matrix'/job['input_job']['id']/method/'result.json';deadline=time.monotonic()+1800
        while not ready.exists() and time.monotonic()<deadline:time.sleep(2)
        if not ready.exists():return job['id'],'geometry_not_ready'
    with (folder/'process.log').open('w') as log:
        try:
            p=subprocess.run([sys.executable,__file__,'--one',job['id']],stdout=log,stderr=subprocess.STDOUT,timeout=timeout,cwd=ROOT)
            return job['id'],load(folder/'result.json')['status'] if (folder/'result.json').exists() else 'process_failed'
        except subprocess.TimeoutExpired:
            dump(folder/'result.json',{'id':job['id'],'status':'timeout','regime':job['regime'],'method':job['method'],'case_id':job['input_job']['case_id'],'variant':job['input_job']['variant']});return job['id'],'timeout'

def main():
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--plan',action='store_true');p.add_argument('--references-only',action='store_true');p.add_argument('--workers',type=int,default=10);a=p.parse_args()
    jobs=plan() if a.plan else load(ROOT/'configs/v3/energy_jobs.json')
    if a.one:run(next(j for j in jobs if j['id']==a.one));return
    phases=[[j for j in jobs if j['method']=='Reference']]
    if not a.references_only:phases.append(sorted([j for j in jobs if j['method']!='Reference'],key=lambda j:(j['input_job']['case_id'],j['input_job']['variant'],j['regime'],j['method'])))
    for phase in phases:
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
            for i,result in enumerate(pool.map(launch,phase),1):print(i,len(phase),result,flush=True)
    results=[load(ROOT/'experiments/v3/energy'/j['id']/'result.json') for j in jobs if (ROOT/'experiments/v3/energy'/j['id']/'result.json').exists()]
    dump(ROOT/'results/v3/energy_cases.json',[{k:v for k,v in r.items() if k!='spaces'} for r in results])

if __name__=='__main__':main()
