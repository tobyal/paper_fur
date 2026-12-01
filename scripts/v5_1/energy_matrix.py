"""E8: RDF export, actual annual solver, distinct validation and paired errors."""
import sys,argparse,subprocess,concurrent.futures,time,traceback,collections,fcntl
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load,dump,read_geo,sha256
from fur_v5_r3.knowledge_graph import KnowledgeGraph,engineering_view
from fur_v5_1.engineering import assemble
from fur_v5_1.simulation import export,simulate,failure_links
from fur_v2.evaluation.energy import compare
from experiment import identity
from run_matrix import inputs,REPRESENTATIVE

PRIMARY=['Repaired-Full-V4','Adaptive-Routing','Repaired-RAEK-V5','RAEK-V5.1']
ENERGY_ROOT=ROOT/'experiments/v5_1/energy_r1'
ABLATIONS=['Without-Need','Without-Topology','Without-Transaction']
SPEC={'primary_buildings':'all 12 fresh test buildings and six preselected historical/known diagnostic buildings',
    'primary_inputs':['clean H0','missing H0','missing I4'],'primary_methods':PRIMARY,
    'ablation_buildings':'fresh test 00,01,02 and known BSP 01,03,06','ablation_inputs':['missing H0','missing I4'],
    'ablation_methods':ABLATIONS,'regimes':['uniform','differential'],'inference_frozen_before_new_test_generation':True,
    'failure_denominator':'all planned conversion/solver conditions; successful paired errors reported separately'}

def plan():
    js=list(inputs().values());buildings=REPRESENTATIVE+[f'v51_test_r1_{i:02}' for i in range(12)];ab=REPRESENTATIVE[:3]+[f'v51_test_r1_{i:02}' for i in range(3)];tasks=[]
    for case in buildings:
        clean=next(j for j in js if j['case_id']==case and j['variant']=='clean' and j['condition']=='H0')
        for regime in SPEC['regimes']:
            tasks.append({'id':case+'__Reference__'+regime,'case_id':case,'cohort':clean['cohort'],'input_id':clean['id'],'method':'Reference','regime':regime})
        for j in js:
            if j['case_id']!=case or not ((j['variant']=='clean' and j['condition']=='H0') or (j['variant']!='clean' and j['condition'] in ['H0','I4'])):continue
            methods=PRIMARY+(ABLATIONS if case in ab and j['variant']!='clean' else [])
            for m in methods:
                for regime in SPEC['regimes']:tasks.append({'id':j['id']+'__'+m+'__'+regime,'case_id':case,'cohort':j['cohort'],'input_id':j['id'],'method':m,'regime':regime})
    dump(ROOT/'configs/v5_1/energy_plan.json',{'specification':SPEC,'tasks':tasks});return tasks

def load_graph(folder):
    meta=load(folder/'knowledge.json');g=KnowledgeGraph(meta['scope']);g.rdf.parse(folder/'knowledge.ttl',format='turtle');g.geometry=load(folder/'geometry_registry.json');g.updates=meta['updates'];return g

def run(task):
    out=ENERGY_ROOT/task['id'];out.mkdir(parents=True,exist_ok=True);j=inputs()[task['input_id']];r={**task,'revision':'R1','raw_directory':str(out.relative_to(ROOT)),'inference_status':'not_checked','semantic_valid':False,'geometry_valid':False,'idf_exported':False,'solver_status':'not_run','comparison_status':'not_applicable','cache_hit':False};start=time.perf_counter();g=None;state=None
    try:
        if task['method']=='Reference':
            state,audit,g=assemble(load(ROOT/j['reference'])['spaces'],read_geo(ROOT/j['clean']));r['inference_status']='reference';g.save(out/'input_graph');r['source_sha256']=sha256(ROOT/j['reference'])
        else:
            _,source=identity(j,task['method'],load(ROOT/'configs/v5_1/protocol.json'),ROOT/'experiments/v5_1/matrix');inference_result=load(source/'result.json');r['inference_status']=inference_result['status']
            if inference_result['status']!='ok':raise ValueError('Inference failed: '+inference_result.get('error',''))
            inference=load(source/'inference.json');g=load_graph(source/'final_graph');state=engineering_view(g);audit=inference['engineering'];r['inference_directory']=str(source.relative_to(ROOT));r['source_sha256']=sha256(source/'final_graph/knowledge.ttl')
            for b in state['boundaries']:
                names=g.targets('engineering:'+b['name'],'derivedFrom')
                if names:b['derived_from']=g.get(names[0],'originalId')
        dump(out/'state.json',state);dump(out/'engineering_audit.json',audit);r.update(semantic_valid=audit['semantic']['conforms'],geometry_valid=audit['geometry']['valid'])
        if not r['semantic_valid'] or not r['geometry_valid']:raise ValueError('Semantic/geometric preflight did not pass')
        idf,ea=export(state,read_geo(ROOT/(j['clean'] if task['method']=='Reference' else j['path'])),out,task['regime']);r.update(idf_exported=True,idf_sha256=sha256(idf),export_audit=ea)
        performance=simulate(idf);r.update(solver_status=performance['status'],cache_hit=performance['cache_hit'],performance={k:v for k,v in performance.items() if k!='zone_annual'})
        links=failure_links(performance,state);dump(out/'solver_entity_links.json',links);r['solver_entity_links']=len(links)
        validation='solver:'+task['regime'];g.node(validation,'ValidationResult','Verified' if performance['status']=='ok' else 'Conflicting',solver='EnergyPlus 23.1',regime=task['regime'],idf_sha256=r['idf_sha256'],actualSolverResult=r['performance'])
        goal_names=[n for n in g.names('KnowledgeGoal') if g.get(n,'goalType')=='ComputationalAdmissibility']
        if not goal_names:
            name='solver_admissibility';g.node(name,'KnowledgeGoal','Unresolved',goalType='ComputationalAdmissibility');goal_names=[name]
        for name in goal_names:
            g.link(name,'verifiedBy',validation);g.set(name,'goalCompleted',performance['status']=='ok');g.set(name,'engineeringState','SolverAccepted' if performance['status']=='ok' else 'SolverRejected');g.set(name,'residual',0. if performance['status']=='ok' else 1.);g.state(name,'Verified' if performance['status']=='ok' else 'Conflicting',validation)
        for index,link in enumerate(links):
            failure=validation+':surface:'+str(index);g.node(failure,'ValidationResult','Conflicting' if performance['status']!='ok' else 'Verified',logLines=link['log_lines']);g.link(validation,'contains',failure)
            for key in ['idf_surface','shared_interface','space']:g.link(failure,'affects','engineering:'+link[key])
        g.save(out/'solver_graph');r['solver_goal_count']=len(goal_names);r['status']='ok' if performance['status']=='ok' else 'solver_failed'
        if task['method']!='Reference':
            refout=ENERGY_ROOT/(task['case_id']+'__Reference__'+task['regime']);ref=load(refout/'result.json')
            if performance['status']=='ok' and ref['solver_status']=='ok':
                r['comparison_status']='running'
                comparison=compare(state['spaces'],load(refout/'state.json')['spaces'],performance['source_directory'],ref['performance']['source_directory']);dump(out/'comparison.json',comparison);r['energy_comparison']=comparison['building_and_zone'];r['comparison_status']='ok'
            else:r['comparison_status']='unavailable_failed_pair'
    except Exception as exc:
        r.update(status='comparison_failed' if r['comparison_status']=='running' else 'conversion_failed',error=repr(exc),traceback=traceback.format_exc())
        if r['comparison_status']=='running':r['comparison_status']='failed'
    r['seconds']=time.perf_counter()-start;dump(out/'result.json',r);return r

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--workers',type=int,default=24);p.add_argument('--references-only',action='store_true');a=p.parse_args();tasks=load(ROOT/'configs/v5_1/energy_plan.json')['tasks'] if a.one else plan()
    if a.one:print(run(next(t for t in tasks if t['id']==a.one))['status'],flush=True)
    else:
        def launch(t):
            out=ENERGY_ROOT/t['id'];out.mkdir(parents=True,exist_ok=True)
            with (out/'launch.lock').open('w') as lock:
                fcntl.flock(lock,fcntl.LOCK_EX)
                if not (out/'result.json').exists():
                    with (out/'process.log').open('w') as log:subprocess.run([sys.executable,__file__,'--one',t['id']],stdout=log,stderr=subprocess.STDOUT)
            return load(out/'result.json')
        rows=[];counts=collections.Counter()
        for phase in [[t for t in tasks if t['method']=='Reference'],[t for t in tasks if t['method']!='Reference' and not a.references_only]]:
            with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
                for f in concurrent.futures.as_completed([pool.submit(launch,t) for t in phase]):
                    r=f.result();rows.append(r);counts[r['status']]+=1
                    if len(rows)%10==0:print(len(rows),len(tasks),dict(counts),flush=True)
        dump(ROOT/('results/v5_1/energy_references.json' if a.references_only else 'results/v5_1/energy_matrix.json'),sorted(rows,key=lambda r:r['id']));print('COMPLETE',len(rows),dict(counts),flush=True)
