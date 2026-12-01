import argparse,time,traceback,fcntl
from common import *
from core import save
from fur.io import read_geo
from fur_v5_r3.knowledge_graph import engineering_view
from fur_v2.evaluation.energy import compare
from fur_paper.task_sufficiency import assess
from fur_final.compatibility import adapters
from simulation import export,simulate

def plan():
    tasks=[];config=load(CONFIG/'protocol.json')['C3'];jobs=load(CONFIG/'core_inputs.json')
    for case in config['buildings']:
        job=next(j for j in jobs if j['case_id']==case and j['condition']=='H0')
        out=BASE/'reference'/case
        if not (out/'state.json').exists():save(out,load(ROOT/job['reference'])['spaces'],read_geo(ROOT/job['clean']),{'role':'evaluation-only complete reference','reference':job['reference'],'clean_sha256':sha256(ROOT/job['clean'])})
        for regime in config['regimes']:
            tasks.append({'id':case+'__Reference__'+regime,'case_id':case,'role':'Reference','condition':'Reference','regime':regime,'study':'C3','directory':str(out.relative_to(ROOT)),'observation_path':job['path'],'reference_id':case+'__Reference__'+regime})
        for j in jobs:
            if j['case_id']!=case or j['variant']!=config['variant']:continue
            for role in config['roles'][1:]:
                for regime in config['regimes']:
                    tasks.append({'id':j['id']+'__'+role+'__'+regime,'case_id':case,'role':role,'condition':j['condition'],'regime':regime,'study':'C3','directory':str((BASE/'core'/j['id']/role).relative_to(ROOT)),'observation_path':j['path'],'reference_id':case+'__Reference__'+regime})
    assert len(tasks)==54;dump(CONFIG/'energy_plan_C3.json',tasks);return tasks

def plan_public():
    cfg=load(CONFIG/'protocol.json')['C5'];tasks=[]
    for case in cfg['cases']:
        for condition in cfg['conditions']:
            for pipeline in cfg['pipelines']:
                key='__'.join([case,condition,pipeline])
                for regime in ['uniform','differential']:tasks.append({'id':key+'__'+regime,'case_id':case,'condition':condition,'role':pipeline,'regime':regime,'study':'C5','directory':str((BASE/'public'/key/'model').relative_to(ROOT)),'observation_path':f'experiments/paper_validation/public/{case}/{condition}/observed.geo'})
    assert len(tasks)==32;dump(CONFIG/'energy_plan_C5.json',tasks);return tasks

def one(t):
    out=BASE/'energy'/t['id'];out.mkdir(parents=True,exist_ok=True)
    if t['study']=='C5':
        while not (ROOT/t['directory']).parent.joinpath('result.json').exists():time.sleep(2)
    with (out/'task.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if (out/'result.json').exists():return load(out/'result.json')
        start=time.perf_counter();r={**t,'status':'not_run','cache_hit':False,'idf_exported':False,'solver_status':'not_run','raw_directory':str(out.relative_to(ROOT))}
        try:
            folder=ROOT/t['directory']
            if t['study']=='C5':
                upstream=load(folder.parent/'result.json')
                if upstream['status']!='ok':raise ValueError('Upstream C5 model conversion failed: '+upstream.get('error','unknown'))
            audit=load(folder/'audit.json');g=graph_from(folder/'graph');state=engineering_view(g)
            for b in state['boundaries']:
                targets=g.targets('engineering:'+b['name'],'derivedFrom')
                if targets:b['derived_from']=g.get(targets[0],'originalId')
            r.update(geometry_valid=audit['geometry']['valid'],semantic_valid=audit['semantic']['conforms'])
            if not r['geometry_valid'] or not r['semantic_valid']:raise ValueError('Common geometry/semantic validation failed')
            dump(out/'state.json',state)
            with adapters(empty_intersections=False) as fixes:idf,ea=export(state,read_geo(ROOT/t['observation_path']),out,t['regime'])
            dump(out/'compatibility.json',fixes);r.update(idf_exported=True,idf_sha256=sha256(idf),window_fixes=len(fixes))
            performance=simulate(idf);r.update(status='ok' if performance['status']=='ok' else 'solver_failed',solver_status=performance['status'],cache_hit=performance['cache_hit'],performance={k:v for k,v in performance.items() if k!='zone_annual'})
        except Exception as exc:r.update(status='conversion_failed',error=repr(exc),traceback=traceback.format_exc())
        r['seconds']=time.perf_counter()-start;dump(out/'result.json',r);return r

def finish(tasks,study):
    results={t['id']:load(BASE/'energy'/t['id']/'result.json') for t in tasks};rows=[]
    for t in tasks:
        if not t.get('reference_id'):continue
        r=results[t['id']];refpath=BASE/'energy'/t['reference_id']/'result.json';ref=load(refpath) if refpath.exists() else {'status':'missing'}
        row={**t,'status':'unavailable_failed_pair'}
        if r['status']=='ok' and ref['status']=='ok':
            try:
                c=compare(load(ROOT/r['raw_directory']/'state.json')['spaces'],load(ROOT/ref['raw_directory']/'state.json')['spaces'],r['performance']['source_directory'],ref['performance']['source_directory']);dump(ROOT/r['raw_directory']/'comparison.json',c);row.update(status='ok',metrics=c['building_and_zone'],sufficiency=assess(c),zone_metrics=c['zone_metrics'])
            except Exception as exc:row.update(status='comparison_failed',error=repr(exc),traceback=traceback.format_exc())
        rows.append(row)
    dump(RESULTS/(study+'_energy_execution.json'),list(results.values()));dump(RESULTS/(study+'_comparisons.json'),rows);print(study,len(results),'ok',sum(r['status']=='ok' for r in results.values()),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--one');ap.add_argument('--plan',action='store_true');ap.add_argument('--study',default='C3');ap.add_argument('--finish',action='store_true');ap.add_argument('--workers',type=int,default=16);a=ap.parse_args()
    tasks=(plan_public() if a.study=='C5' else plan()) if a.plan else load(CONFIG/('energy_plan_'+a.study+'.json'))
    if a.one:print(one(next(t for t in tasks if t['id']==a.one))['status'],flush=True)
    elif not a.plan:
        if not a.finish:workers(__file__,[t['id'] for t in tasks],a.workers,extra=('--study',a.study))
        finish(tasks,a.study)
