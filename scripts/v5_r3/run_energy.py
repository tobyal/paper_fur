"""Real annual EnergyPlus, authoritative final RDF for V5, and paired zone crosswalks."""
import sys,time,traceback,argparse,subprocess,concurrent.futures,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo,sha256
from fur_v3.simulation import export
from fur_v5_r3.simulation import simulate,read_final_graph
from fur_v3.knowledge_reasoning import finish
from fur_v2.evaluation.energy import compare
METHODS=['Full-V4','Local-Routing','Without-Dependency','Without-Topology','Without-Refinement','RAEK-V5']
CASES=['2193_19_54_128_409','1196_26_63_131_358','5914_33_53_142_380']

def plan():
    inputs=load(ROOT/'configs/v5/existing_inputs.json')+load(ROOT/'configs/v5/independent_inputs.json');selected=[j for j in inputs if (j['case_id'] in CASES or j['cohort']=='independent') and ((j['condition'] in ['H0','I4'] and j['variant']!='clean') or (j['condition']=='H0' and j['variant']=='clean'))]
    jobs={}
    for j in selected:
        for regime in ['uniform','differential']:
            rid=regime+'__'+j['case_id']+'__reference'
            jobs.setdefault(rid,{'id':rid,'method':'Reference','regime':regime,'case_id':j['case_id'],'condition':'reference','variant':'clean','input_job':j})
            for m in METHODS+(['SameWalls-CCR'] if j['case_id'] in CASES and j['variant']!='clean' else []):
                identifier=regime+'__'+j['id']+'__'+m;jobs[identifier]={'id':identifier,'method':m,'regime':regime,'case_id':j['case_id'],'condition':j['condition'],'variant':j['variant'],'input_job':j}
    dump(ROOT/'configs/v5/energy_jobs.json',list(jobs.values()));return list(jobs.values())
def run(job):
    out=ROOT/'experiments/v5_r3/energy'/job['id'];out.mkdir(parents=True,exist_ok=True);start=time.perf_counter();result={k:v for k,v in job.items() if k!='input_job'};j=job['input_job']
    try:
        if job['method']=='Reference':
            old=ROOT/'experiments/v4/energy'/job['id']/'result.json'
            if old.exists():
                prior=load(old);assert prior['status']=='ok';result.update(status='ok',performance=prior['performance'],spaces=prior['spaces'],reuse={'path':str(old.relative_to(ROOT)),'sha256':sha256(old)});dump(out/'result.json',result);return
            truth=load(ROOT/j['reference']);faces=read_geo(ROOT/j['clean']);state,audit=finish(truth['spaces'],faces,out);observed=faces;authority='independent reference geometry, evaluation only'
        else:
            geo=ROOT/('experiments/v5_r3/shared_pool' if job['method']=='SameWalls-CCR' else 'experiments/v5_r3/matrix')/j['id']/job['method'];inference=load(geo/'inference.json');graph=geo/'final_graph'
            state=read_final_graph(graph) if graph.exists() else inference['state'];observed=read_geo(ROOT/j['path']);authority='RDF + versioned geometry registry' if graph.exists() else 'immutable baseline engineering KG';result.update(geometry_source=str(geo.relative_to(ROOT)),geometry_sha256=sha256(geo/'inference.json'))
        idf,audit=export(state,observed,out,job['regime']);performance=simulate(idf);result.update(status=performance['status'],export_audit=audit,authority=authority,performance={k:v for k,v in performance.items() if k!='zone_annual'},spaces=state['spaces'])
        if performance['status']=='ok' and job['method']!='Reference':
            ref=load(ROOT/'experiments/v5_r3/energy'/(job['regime']+'__'+j['case_id']+'__reference')/'result.json');assert ref['status']=='ok'
            comparison=compare(state['spaces'],ref['spaces'],performance['source_directory'],ref['performance']['source_directory']);dump(out/'comparison.json',comparison);result['energy_comparison']=comparison['building_and_zone'];result['crosswalk']={k:v for k,v in comparison['crosswalk'].items() if k not in ['weights','overlap_volumes_m3','prediction_ids','reference_ids']}
    except Exception as e:result.update(status='failed',error=repr(e),traceback=traceback.format_exc())
    result['seconds']=time.perf_counter()-start;dump(out/'result.json',result);print(job['id'],result['status'],flush=True)
def launch(job):
    out=ROOT/'experiments/v5_r3/energy'/job['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'result.json').exists():return load(out/'result.json')['status']
    with (out/'process.log').open('w') as f:
        try:subprocess.run([sys.executable,__file__,'--one',job['id']],stdout=f,stderr=subprocess.STDOUT,timeout=1500)
        except subprocess.TimeoutExpired:return 'timeout'
    return load(out/'result.json')['status'] if (out/'result.json').exists() else 'process_failed'
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--plan',action='store_true');p.add_argument('--one');p.add_argument('--workers',type=int,default=8);a=p.parse_args();js=plan() if a.plan else load(ROOT/'configs/v5/energy_jobs.json')
    if a.one:run(next(j for j in js if j['id']==a.one))
    else:
        counts=collections.Counter();t=time.perf_counter()
        for phase in [[j for j in js if j['method']=='Reference'],[j for j in js if j['method']!='Reference']]:
            with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
                for i,f in enumerate(concurrent.futures.as_completed([pool.submit(launch,j) for j in phase]),1):counts[f.result()]+=1;print(i,len(phase),dict(counts),time.perf_counter()-t,flush=True)
        dump(ROOT/'results/v5/energy_execution.json',{'conditions':len(js),'counts':dict(counts),'seconds':time.perf_counter()-t})
