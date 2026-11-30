"""The final RDF must preserve the whole inherited engineering graph, not just BEM geometry."""
import sys,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from rdflib import Graph,Literal
from rdflib.compare import isomorphic
from fur.io import load,dump
from fur_v2.m5_knowledge import to_rdf
from fur_v5.knowledge_graph import KnowledgeGraph,engineering_view

if __name__=='__main__':
    paths=sorted((ROOT/'experiments/v5/confirmation_final_rdf').glob('*/*/inference.json'));assert paths,'No final candidate result yet';rows=[]
    for file in paths[:6]:
        inference=load(file);expected=Graph().parse(file.parent/'engineering/knowledge.ttl',format='turtle');actual=to_rdf(inference['state']['knowledge'])
        structural=lambda graph:{(s,p,o) for s,p,o in graph if not isinstance(o,Literal)}
        same=structural(expected)==structural(actual);assert same,str(file)
        # Legacy Turtle serialization uses shortened double lexical forms.
        numeric=[math.isclose(float(o),float(actual.value(s,p)),rel_tol=5e-6,abs_tol=1e-6) for s,p,o in expected if isinstance(o,Literal)]
        assert all(numeric),str(file)
        folder=file.parent/'final_graph';snapshot=load(folder/'knowledge.json');g=KnowledgeGraph(snapshot['scope']);g.rdf.parse(folder/'knowledge.ttl',format='turtle');g.geometry=load(folder/'geometry_registry.json')
        boundary=next(n for n in g.names('Entity') if g.get(n,'engineeringType')=='Boundary');owner=g.targets(boundary,'bounds')[0];g.unlink(boundary,'bounds',owner)
        blocked=False
        try:engineering_view(g)
        except ValueError:blocked=True
        assert blocked,'RDF owner removal must block the BEM view'
        rows.append({'input':str(file.relative_to(ROOT)),'engineering_relations_exact':same,'legacy_turtle_numeric_roundtrip_within_5e_6':all(numeric),'triples':len(expected),'remove_bounds_blocks_bem':blocked})
    dump(ROOT/'results/v5/rdf_roundtrip_checks.json',rows);print(rows)
