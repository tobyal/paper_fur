"""R3 regression on an actually invalid R2 float cut and complete RDF outputs."""
import sys,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
from fur_v5_r3.pipeline import run
from fur_v5_r3.knowledge_graph import KnowledgeGraph,K,engineering_view
from rdflib import RDF
from run_matrix import jobs

def one(item):
    identifier,method,intervention=item;job=next(j for j in jobs() if j['id']==identifier)
    out=ROOT/'experiments/v5_r3/revision_checks'/identifier/method
    run(load(ROOT/job['preparation']),load(ROOT/'configs/v4/models/Horizontal-Robust.json'),load(ROOT/'configs/v5/protocol.json'),out,'RAEK-V5' if intervention else method,intervention)
    r=load(out/'inference.json');g=KnowledgeGraph(load(out/'final_graph/knowledge.json')['scope']);g.rdf.parse(out/'final_graph/knowledge.ttl',format='turtle');g.geometry=load(out/'final_graph/geometry_registry.json')
    ops=set(g.rdf.subjects(RDF.type,K.RecoveryOperation));products={t for op in ops for t in g.rdf.objects(op,K.produces)};assert not ops&products
    assert len(set(g.rdf.subjects(RDF.type,K.OperationExecution)))==r['operation_count']
    view=engineering_view(g);assert all(view[k]==r['state'][k] for k in ['spaces','boundaries','windows'])
    groups=0;gaps=0
    for t in r['inference']['levels']:
        assert t['spent']<=t['budget']+1e-9
        for group in t['topology']['groups']:
            assert group['cut_capacity_units']==group['reconstructed_cut_capacity_units'];groups+=1
        for gap in t['topology']['gaps']:
            assert gap['evidence'] and gap['evidence']['kind']=='supported_geometric_query_only';gaps+=1
    before=load(ROOT/'experiments/v5_r2/matrix'/identifier/method/'inference.json')
    return {'id':identifier,'method':method,'accepted_cuts_checked':groups,'supported_gap_goals':gaps,'typed_nodes_and_executions':True,'rdf_bem_roundtrip':True,'r2_geometry_identical':all(before['state'][k]==r['state'][k] for k in ['spaces','boundaries','windows'])}

if __name__=='__main__':
    bad_id='independent_bsp_02__missing_interior_L3_S51__H3';old=ROOT/'experiments/v5_r2/matrix'/bad_id/'Intervention-Remove-Cross/inference.json';r=load(old)
    invalid=[{'storey':t['storey'],'gap':gap,'group':next(g for g in t['topology']['groups'] if g['id']==gap['separator'])} for t in r['inference']['levels'] for gap in t['topology']['gaps'] if gap['evidence'] is None];assert invalid
    selected=[(bad_id,'Intervention-Remove-Cross','remove_cross'),(bad_id,'RAEK-V5',None),('independent_bsp_02__missing_interior_L3_S51__H0','Repeated-Recovery',None),('7321_21_71_118_391__missing_interior_L3_S31__I4','Scheduler-Forward',None)]
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,selected))
    from fur_v5_r3.simulation import simulate
    cache=ROOT/'experiments/v5_r2/energy_cache/05e6ba02fef4eab7cb81fc5464fa96f4edb04cd96fcf833d4cb8ba0e0739b52b';hashes={p.name:sha256(p) for p in cache.iterdir() if p.is_file()};failure=simulate(cache/'in.idf');assert failure['status']=='failed' and failure['cache_hit'];assert hashes=={p.name:sha256(p) for p in cache.iterdir() if p.is_file()}
    record={'status':'passed','revision':'R3','correction':'fixed 1e-6 integer capacity resolution and exact cut-value/partition validation; no parameter or model reselection','r2_failure_source':str(old.relative_to(ROOT)),'r2_failure_source_sha256':sha256(old),'r2_invalid_cut_examples':invalid,'checks':rows,'exact_hash_fatal_failure_reuse_preserves_raw_cache':True,'implementation_files':{str(p.relative_to(ROOT)):sha256(p) for p in (ROOT/'src/fur_v5_r3').glob('*.py')}}
    dump(ROOT/'results/v5/revision_checks_r3.json',record);print(record)
