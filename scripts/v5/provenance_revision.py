"""V5 export revision R1: disambiguate operation execution IDs after storey union.

The frozen reasoner uses local execution:0, execution:1, ... IDs. Each local
graph is correct, but union of storeys with the same building scope collapses
these records. Rebuild execution provenance from preserved local RDF graphs.
Neither inference, geometry, selections, metrics nor original RDF is changed.
The versioned corrected export must be used for whole-building trace queries.
"""
import sys,json,argparse,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from rdflib import Graph,RDF,Literal
from fur.io import load,dump,sha256
from fur_v5.knowledge_graph import KnowledgeGraph,K,engineering_view
from fur_v5.simulation import read_final_graph

def revise(path):
    file=Path(path);folder=file.parent;source=folder/'final_graph';out=folder/'final_graph_provenance_r1';receipt=out/'revision.json'
    if receipt.exists():
        r=load(receipt);assert r['original_rdf_sha256']==sha256(source/'knowledge.ttl');return r
    r=load(file);snapshot=load(source/'knowledge.json');g=KnowledgeGraph(snapshot['scope']);g.rdf.parse(source/'knowledge.ttl',format='turtle');g.geometry=load(source/'geometry_registry.json')
    before=engineering_view(g);old=set(g.rdf.subjects(RDF.type,K.OperationExecution));assembly=list(g.rdf.predicate_objects(g.uri('execution:0')))
    unchanged={t for t in g.rdf if t[0] not in old and t[2] not in old}
    for uri in old:g.rdf.remove((uri,None,None));g.rdf.remove((None,None,uri))
    expected=0;local_sources=[]
    for level in r['inference']['levels']:
        li=level['storey'];local_file=folder/f'level_{li}/final/knowledge.ttl';local=Graph().parse(local_file,format='turtle')
        executions=set(local.subjects(RDF.type,K.OperationExecution));mapping={uri:g.uri(f'L{li}:'+str(local.value(uri,K.identifier))) for uri in executions}
        assert len(executions)==len(level['operations'])
        for s,p,o in local:
            if s not in executions and o not in executions:continue
            if p==K.identifier and s in executions:o=Literal(f'L{li}:'+str(o))
            g.rdf.add((mapping.get(s,s),p,mapping.get(o,o)))
        expected+=len(executions);local_sources.append({'storey':li,'rdf_sha256':sha256(local_file),'operations':len(executions)})
    # Whole-building assembly runs once after the local graph union. Its
    # attributes were set by the actual assembler and are retained verbatim.
    assert len(r['assembly_operations'])==1
    name='building:execution:0';target=g.uri(name)
    for p,o in assembly:g.rdf.add((target,p,Literal(name) if p==K.identifier else o))
    g.rdf.add((g.uri('final_engineering'),K.generatedBy,target));expected+=1
    actual=set(g.rdf.subjects(RDF.type,K.OperationExecution));assert len(actual)==expected
    for uri in actual:
        assert len(list(g.rdf.objects(uri,K.operation)))==1
        assert len(list(g.rdf.objects(uri,K.result)))==1
    assert unchanged=={t for t in g.rdf if t[0] not in actual and t[2] not in actual}
    after=engineering_view(g);assert before==after,'Provenance-only revision changed engineering view'
    g.save(out);serialized=read_final_graph(out);assert all(serialized[k]==before[k] for k in ['spaces','boundaries','windows','faces'])
    receipt_data={'path':str(out.relative_to(ROOT)),'revision':'R1 execution identifier disambiguation after storey graph union','original_rdf_sha256':sha256(source/'knowledge.ttl'),'revised_rdf_sha256':sha256(out/'knowledge.ttl'),'geometry_registry_sha256':sha256(source/'geometry_registry.json'),'local_sources':local_sources,'collapsed_execution_nodes_before':len(old),'execution_nodes_after':expected,'bem_geometry_unchanged':True,'non_execution_triples_unchanged':True,'frozen_inference_unchanged':True}
    dump(receipt,receipt_data);return receipt_data

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=12);p.add_argument('--limit',type=int);a=p.parse_args()
    files=sorted(f.parent/'inference.json' for f in (ROOT/'experiments/v5/matrix').glob('*/*/result.json') if (f.parent/'final_graph/knowledge.ttl').exists() and (f.parent.parent/'status.json').exists())
    if a.limit:files=files[:a.limit]
    rows=[]
    with concurrent.futures.ProcessPoolExecutor(max_workers=a.workers) as pool:
        for i,row in enumerate(pool.map(revise,files),1):
            rows.append(row)
            if i%50==0:print(i,len(files),flush=True)
    result={'revision':'R1','status':'passed','graphs':len(rows),'execution_nodes_before':sum(r['collapsed_execution_nodes_before'] for r in rows),'execution_nodes_after':sum(r['execution_nodes_after'] for r in rows),'all_bem_geometry_unchanged':all(r['bem_geometry_unchanged'] for r in rows),'raw_originals_preserved':True,'freeze_sha256':sha256(ROOT/'configs/v5/frozen_protocol.json'),'scope':'matrix graphs' if not a.limit else 'limited smoke check','records':rows}
    dump(ROOT/('results/v5/provenance_revision_smoke.json' if a.limit else 'results/v5/provenance_revision.json'),result);print({k:v for k,v in result.items() if k!='records'})
