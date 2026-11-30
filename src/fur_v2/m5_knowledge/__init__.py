"""Typed engineering KG, executable SHACL validation and geometry feedback."""
import copy,json
import numpy as np
from rdflib import Graph,Namespace,RDF,Literal,URIRef
from fur_v2.m4_topology import patch_relations

NS=Namespace('https://example.org/paper-fur/v2#')
SHAPES='''@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix f: <https://example.org/paper-fur/v2#> .
f:SpaceShape a sh:NodeShape; sh:targetClass f:Space;
 sh:property [ sh:path f:inStorey; sh:minCount 1; sh:maxCount 1; sh:class f:Storey ] .
f:BoundaryShape a sh:NodeShape; sh:targetClass f:Boundary;
 sh:property [ sh:path f:bounds; sh:minCount 1; sh:maxCount 1; sh:class f:Space ];
 sh:property [ sh:path f:pairedWith; sh:maxCount 1; sh:class f:Boundary ] .
f:WindowShape a sh:NodeShape; sh:targetClass f:Window;
 sh:property [ sh:path f:hostedBy; sh:minCount 1; sh:maxCount 1; sh:class f:Boundary ] .
f:AdjacencyShape a sh:NodeShape; sh:targetClass f:Space;
 sh:property [ sh:path f:adjacentZone; sh:class f:Space ] .
'''

def build_kg(state):
    nodes=[{'id':'building','type':'Building'}];edges=[]
    levels=sorted({s['z0'] for s in state['spaces']})
    for i,z in enumerate(levels):
        nodes.append({'id':f'storey_{i}','type':'Storey','elevation':z})
        edges.append({'source':f'storey_{i}','relation':'inBuilding','target':'building'})
    for s in state['spaces']:
        nodes.append(dict(s,type='Space'));edges.append({'source':s['id'],'relation':'inStorey','target':f"storey_{levels.index(s['z0'])}"})
    for b in state.get('boundaries',[]):
        nodes.append(dict(b,id=b['name'],type='Boundary',surface_type=b['type']))
        edges.append({'source':b['name'],'relation':'bounds','target':b['zone']})
        if b['outside']=='Surface':edges.append({'source':b['name'],'relation':'pairedWith','target':b['outside_object']})
    for w in state.get('windows',[]):
        nodes.append(dict(w,id=w['name'],type='Window'));edges.append({'source':w['name'],'relation':'hostedBy','target':w['surface']})
    for e in state.get('adjacency',[]):
        for a,b in [(e['source'],e['target']),(e['target'],e['source'])]:
            edges.append({'source':a,'relation':'adjacentZone','target':b,'kind':e['kind'],'area':e['area']})
    return {'schema':'EngineeringKnowledge/2','nodes':nodes,'edges':edges,'provenance':'observed/reconstructed entities; no reference loader'}

def uri(identifier):
    from urllib.parse import quote
    return URIRef(str(NS)+quote(str(identifier),safe=''))

def to_rdf(kg):
    g=Graph();g.bind('fur',NS)
    for n in kg['nodes']:
        g.add((uri(n['id']),RDF.type,NS[n['type']]))
        for key in ['area','volume','elevation','z0','z1']:
            if key in n:g.add((uri(n['id']),NS[key],Literal(n[key])))
    for e in kg['edges']:g.add((uri(e['source']),NS[e['relation']],uri(e['target'])))
    return g

def validate(kg,geometric=True):
    from pyshacl import validate as shacl_validate
    conforms,report,text=shacl_validate(to_rdf(kg),shacl_graph=Graph().parse(data=SHAPES,format='turtle'),inference='none')
    sh=Namespace('http://www.w3.org/ns/shacl#');violations=[]
    for result in report.subjects(RDF.type,sh.ValidationResult):
        violations.append({'focus':str(report.value(result,sh.focusNode)),'path':str(report.value(result,sh.resultPath)),
                           'message':str(report.value(result,sh.resultMessage)),'kind':'SHACL'})
    if geometric:
        lookup={n['id']:n for n in kg['nodes']};triples={(e['source'],e['relation'],e['target']) for e in kg['edges']}
        for e in kg['edges']:
            a,b=lookup.get(e['source'],{}),lookup.get(e['target'],{});reason=None
            if e['relation']=='pairedWith':
                if (e['target'],'pairedWith',e['source']) not in triples:reason='nonreciprocal boundary pairing'
                else:
                    av=np.asarray(sorted(map(tuple,a.get('vertices',[]))));bv=np.asarray(sorted(map(tuple,b.get('vertices',[]))))
                    if av.shape!=bv.shape or not np.allclose(av,bv,rtol=0,atol=1e-5):reason='paired geometry mismatch'
            if e['relation']=='hostedBy' and a.get('surface')!=e['target']:reason='host disagrees with observed geometric assignment'
            if e['relation']=='bounds' and a.get('zone')!=e['target']:reason='boundary ownership mismatch'
            if e['relation']=='inStorey' and a.get('z0')!=b.get('elevation'):reason='storey elevation mismatch'
            if reason:violations.append({'focus':e['source'],'path':e['relation'],'target':e['target'],'message':reason,'kind':'geometry constraint'})
    return {'conforms':bool(conforms and not violations),'violations':violations,'shacl_conforms':bool(conforms)},text

def run(state,method,params,workdir):
    kg=copy.deepcopy(state.get('knowledge') or build_kg(state));audit={}
    if method not in ['passthrough','shacl','shacl_repair']:raise KeyError(method)
    if method!='passthrough':
        audit,text=validate(kg);(workdir/'validation.txt').write_text(text)
    if method=='shacl_repair':
        # Geometry-derived replacement is an explicit feedback operation. Reference
        # graphs and held-out links are never loaded by this function.
        expected=build_kg(dict(state,adjacency=patch_relations(state.get('boundaries',[]))))
        old={(e['source'],e['relation'],e['target']) for e in kg['edges']};new={(e['source'],e['relation'],e['target']) for e in expected['edges']}
        audit['feedback_added']=sorted(new-old);audit['feedback_removed']=sorted(old-new);kg=expected
        audit['after_repair'],_=validate(kg)
    to_rdf(kg).serialize(workdir/'knowledge.ttl',format='turtle');(workdir/'shapes.ttl').write_text(SHAPES)
    return {'knowledge':kg},audit
