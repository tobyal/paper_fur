"""Frozen finite E5/E6 simulation plan, all conversion failures in denominator."""
import argparse,time,traceback,fcntl
from common import ROOT,load,dump,sha256,workers
from fur.io import read_geo
from fur_v5_r3.knowledge_graph import KnowledgeGraph,engineering_view
from fur_v2.evaluation.energy import compare
from fur_paper.task_sufficiency import assess
from simulation import export,simulate,design_option
from engineering_models import FRESH_CASES,AMBIGUITY_CASES

OPTIONS=['Base','A_WallInsulation','B_RoofInsulation']

def plan():
    tasks=[]
    for case in FRESH_CASES+AMBIGUITY_CASES:
        roles=['Reference','Observed-Partial','Reconstructed','Alternative'] if case in FRESH_CASES else ['Reference-Open','Reference-Partitioned','Reconstructed']
        for role in roles:
            for regime in ['uniform','differential']:
                for option in OPTIONS:
                    tasks.append({'id':'__'.join([case,role,regime,option]),'case_id':case,'role':role,'regime':regime,'option':option,'study':'E5A' if case in FRESH_CASES else 'E5B','directory':f'experiments/paper_validation/engineering_models/{case}/{role}'})
    for case in load(ROOT/'configs/paper_validation/public_case_selection.json')['selected']:
        for role in ['original','controlled_missing']:
            for regime in ['uniform','differential']:
                tasks.append({'id':'__'.join([case,role,regime,'Base']),'case_id':case,'role':role,'regime':regime,'option':'Base','study':'E6','directory':f'experiments/paper_validation/engineering_models/{case}/{role}'})
    dump(ROOT/'configs/paper_validation/energy_plan.json',{'tasks':tasks,'parameters':{'Base':'unchanged V5.1 thermal, weather, engine, schedules, canonical boundaries','A':'exterior wall total resistance 2.0 -> 4.0 m2K/W','B':'roof total resistance 3.3 -> 6.6 m2K/W','design_objective':'annual heating plus cooling ideal-load thermal demand; no equipment electricity or economic-optimality claim','operating_regions':'same observed-coordinate quadrants; area/density weighting for merged zones; no truth-based zone splitting'}})
    return tasks

def graph_from(folder):
    m=load(folder/'knowledge.json');g=KnowledgeGraph(m['scope']);g.rdf.parse(folder/'knowledge.ttl',format='turtle');g.geometry=load(folder/'geometry_registry.json');g.updates=m['updates'];return g

def one(t):
    out=ROOT/'experiments/paper_validation/energy'/t['id'];out.mkdir(parents=True,exist_ok=True)
    with (out/'task.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if (out/'result.json').exists():return load(out/'result.json')
        start=time.perf_counter();r={**t,'status':'not_run','cache_hit':False,'idf_exported':False,'solver_status':'not_run','raw_directory':str(out.relative_to(ROOT))}
        try:
            folder=ROOT/t['directory'];audit=load(folder/'audit.json');g=graph_from(folder/'graph');state=engineering_view(g)
            for b in state['boundaries']:
                refs=g.targets('engineering:'+b['name'],'derivedFrom')
                if refs:b['derived_from']=g.get(refs[0],'originalId')
            manifests=ROOT/('results/paper_validation/public_models.json' if t['study']=='E6' else 'results/paper_validation/task_models.json');m=next(x for x in load(manifests) if x['case_id']==t['case_id'] and x.get('role')==t['role'] and x['status']=='ok');observed=read_geo(ROOT/m['observation_path']);r.update(semantic_valid=audit['semantic']['conforms'],geometry_valid=audit['geometry']['valid'])
            if not r['semantic_valid'] or not r['geometry_valid']:raise ValueError('Actual model failed common semantic/geometry preflight')
            dump(out/'state.json',state);idf,ea=export(state,observed,out,t['regime']);oa=design_option(idf,t['option']);dump(out/'option.json',oa);r.update(idf_exported=True,idf_sha256=sha256(idf),option_audit=oa)
            performance=simulate(idf);r.update(status='ok' if performance['status']=='ok' else 'solver_failed',solver_status=performance['status'],cache_hit=performance['cache_hit'],performance={k:v for k,v in performance.items() if k!='zone_annual'})
            g.node('task_solver_validation','ValidationResult','Verified' if performance['status']=='ok' else 'Conflicting',actualSolver=performance['status'],idf_sha256=r['idf_sha256']);g.save(out/'solver_graph')
        except Exception as exc:r.update(status='conversion_failed',error=repr(exc),traceback=traceback.format_exc())
        r['seconds']=time.perf_counter()-start;dump(out/'result.json',r);return r

def comparisons(tasks):
    results={t['id']:load(ROOT/'experiments/paper_validation/energy'/t['id']/'result.json') for t in tasks};rows=[]
    for t in tasks:
        r=results[t['id']]
        if t['study']=='E6':continue
        references=['Reference'] if t['case_id'] in FRESH_CASES else ['Reference-Open','Reference-Partitioned']
        for role in references:
            rid='__'.join([t['case_id'],role,t['regime'],t['option']]);ref=results[rid];row={**{k:t[k] for k in ['id','case_id','role','regime','option','study']},'reference_role':role,'status':'unavailable_failed_pair'}
            if r['status']=='ok' and ref['status']=='ok':
                try:
                    folder=ROOT/r['raw_directory'];rfolder=ROOT/ref['raw_directory'];c=compare(load(folder/'state.json')['spaces'],load(rfolder/'state.json')['spaces'],r['performance']['source_directory'],ref['performance']['source_directory']);dump(folder/f'comparison_{role}.json',c);row.update(status='ok',metrics=c['building_and_zone'],sufficiency=assess(c),zone_metrics=c['zone_metrics'],crosswalk={k:v for k,v in c['crosswalk'].items() if k not in ['weights','overlap_volumes_m3']})
                except Exception as exc:row.update(status='comparison_failed',error=repr(exc),traceback=traceback.format_exc())
            rows.append(row)
    dump(ROOT/'results/paper_validation/energy_execution.json',list(results.values()));dump(ROOT/'results/paper_validation/task_comparisons.json',rows)
    print('ENERGY COMPLETE',len(results),'success',sum(r['status']=='ok' for r in results.values()),'new',sum(r['solver_status']!='not_run' and not r['cache_hit'] for r in results.values()),'exact reuse',sum(r['cache_hit'] for r in results.values()),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--one');ap.add_argument('--plan',action='store_true');ap.add_argument('--finish',action='store_true');ap.add_argument('--workers',type=int,default=20);a=ap.parse_args()
    if a.plan:plan()
    else:
        tasks=load(ROOT/'configs/paper_validation/energy_plan.json')['tasks']
        if a.one:print(one(next(t for t in tasks if t['id']==a.one))['status'],flush=True)
        else:
            if not a.finish:workers(__file__,[t['id'] for t in tasks],a.workers)
            comparisons(tasks)
