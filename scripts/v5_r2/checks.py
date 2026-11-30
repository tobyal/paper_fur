"""Regression checks for the actual typed blueprint and globally unique executions."""
import sys,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
from fur_v5_r2.pipeline import run
from fur_v5_r2.knowledge_graph import KnowledgeGraph,K,engineering_view
from fur_v5_r2.simulation import read_final_graph
from fur_v5_r2.adaptive_recovery import StoreyContext
from fur_v5_r2.operation_registry import OperationRegistry
from fur_v5_r2.dependency_reasoner import DependencyReasoner
from rdflib import RDF
from run_matrix import jobs

def one(item):
    job,method=item;out=ROOT/'experiments/v5_r2/revision_checks_final_isolated'/job['id']/method;prep=load(ROOT/job['preparation']);cfg=load(ROOT/'configs/v5/protocol.json');model=load(ROOT/'configs/v4/models/Horizontal-Robust.json')
    run(prep,model,cfg,out,method);r=load(out/'inference.json');g=KnowledgeGraph(load(out/'final_graph/knowledge.json')['scope']);g.rdf.parse(out/'final_graph/knowledge.ttl',format='turtle');g.geometry=load(out/'final_graph/geometry_registry.json')
    operations=set(g.rdf.subjects(RDF.type,K.RecoveryOperation));targets={t for op in operations for t in g.rdf.objects(op,K.produces)};assert not operations&targets
    executions=set(g.rdf.subjects(RDF.type,K.OperationExecution));assert len(executions)==r['operation_count']
    assert all(len(list(g.rdf.objects(e,K.operation)))==1 and len(list(g.rdf.objects(e,K.result)))==1 for e in executions)
    assert all(g.targets(op,'produces') and g.get(op,'entrypoint') for op in g.names('RecoveryOperation'))
    actual=read_final_graph(out/'final_graph');assert all(actual[k]==r['state'][k] for k in ['spaces','boundaries','windows'])
    old=ROOT/'experiments/v5/matrix'/job['id']/method/'inference.json';same=None
    if old.exists():
        before=load(old);same=all(before['state'][k]==r['state'][k] for k in ['spaces','boundaries','windows'])
    return {'id':job['id'],'method':method,'operation_artifact_disjoint':True,'execution_count':len(executions),'executions_unique':True,'rdf_bem_roundtrip':True,'r0_geometry_identical':same,'operations':r['operation_count']}

if __name__=='__main__':
    js=jobs();dev=next(j for j in js if j['cohort']=='development' and j['variant']!='clean' and j['condition']=='I4');failed=next(j for j in js if j['id']=='independent_bsp_02__missing_interior_L3_S51__H0');selected=[(dev,m) for m in ['RAEK-V5','Scheduler-Forward','Without-Topology']]+[(failed,m) for m in ['RAEK-V5','Repeated-Recovery']]
    g=KnowledgeGraph('unit');registry=OperationRegistry(g);g.node('input','Evidence','Observed');registry.register('artifact',['input'],['artifact'],lambda:{'value':1});r=DependencyReasoner(g,registry);assert r.resolve('artifact');assert g.state('artifact')=='Inferred' and g.state('operation:artifact')=='Verified';assert g.names('RecoveryOperation')==['operation:artifact'];assert not r.execute('missing_callback')
    with concurrent.futures.ProcessPoolExecutor(max_workers=3) as pool:rows=list(pool.map(one,selected))
    from fur_v5_r2.simulation import simulate
    old=ROOT/'experiments/v5/energy_cache/05e6ba02fef4eab7cb81fc5464fa96f4edb04cd96fcf833d4cb8ba0e0739b52b';before={p.name:sha256(p) for p in old.iterdir() if p.is_file()};failure=simulate(old/'in.idf');assert failure['status']=='failed' and '/experiments/v5_r2/energy_cache/' in failure['source_directory'];assert before=={p.name:sha256(p) for p in old.iterdir() if p.is_file()}
    dump(ROOT/'results/v5/revision_checks_r2.json',{'status':'passed','checks':rows,'old_failed_energy_cache_preserved':True,'actual_failed_energy_rerun_in_new_cache':failure['source_directory'],'implementation_files':{str(p.relative_to(ROOT)):sha256(p) for p in (ROOT/'src/fur_v5_r2').glob('*.py')}});print(rows)
