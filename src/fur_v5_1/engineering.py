"""Common Phase B engineering assembly, with stable IDs and RDF readback."""
import hashlib,json,copy
from .canonical import finish as canonical_finish
from fur_v5_r3.knowledge_graph import KnowledgeGraph,import_engineering,engineering_view

def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def assemble(spaces,faces,graph=None):
    from fur_v3.knowledge_reasoning import enrich
    state,audit=canonical_finish(spaces,faces);canonical_kg=state['knowledge'];kg,ka=enrich(state,faces,None)
    kg['nodes'] += [n for n in canonical_kg['nodes'] if n['type']=='SharedInterface']
    kg['edges'] += [e for e in canonical_kg['edges'] if e['relation'] in ['connects','derivedFrom']]
    state['knowledge']=kg;audit['knowledge']=ka;names={}
    for n in kg['nodes']:
        if n['type']=='SharedInterface':names[n['id']]='Interface_'+digest([sorted(n['connects']),sorted(n['canonical_geometry'])])[:20]
    for n in kg['nodes']:
        if n['type']=='Boundary':names[n['id']]='Boundary_'+digest([n['zone'],names[n['derived_from']]])[:20]
        elif n['type']=='Window':names[n['id']]='Window_'+digest([names[n['surface']],sorted(n['vertices'])])[:20]
    for n in kg['nodes']:
        for key in ['id','name','outside_object','surface','derived_from']:
            if key in n and n[key] in names:n[key]=names[n[key]]
    for e in kg['edges']:
        e['source']=names.get(e['source'],e['source']);e['target']=names.get(e['target'],e['target'])
    for link in ka['boundary_element_links']:link['boundary']=names.get(link['boundary'],link['boundary'])
    # Boundaries in the state are also KG node objects only after readback below.
    g=graph or KnowledgeGraph(digest(faces)[:16])
    current={'engineering:'+n['id'] for n in kg['nodes']}
    for name in g.names('Entity'):
        if name.startswith('engineering:') and name not in current:g.state(name,'Invalidated','committed_entity_replacement')
    import_engineering(g,state)
    for name in current:g.state(name,'Inferred','committed_engineering_assembly')
    for s in spaces:
        name='architectural:'+s['id'];g.node(name,'Entity','Inferred',entityType='ArchitecturalSpace');g.attach(name,s)
    for it in [n for n in kg['nodes'] if n['type']=='SharedInterface']:
        name='engineering:'+it['id'];g.set(name,'acquisitionState','Computed');g.set(name,'engineeringState','GeometricallyValidated');g.set(name,'decisionState','Committed')
    view=engineering_view(g);view['architectural_spaces']=[g.geom('architectural:'+s['id']) for s in spaces]
    # kg_geometry deliberately has a minimal schema. Restore traceable interface
    # IDs in the computational boundary view through authoritative RDF relations.
    for b in view['boundaries']:
        targets=g.targets('engineering:'+b['name'],'derivedFrom')
        if targets:b['derived_from']=g.get(targets[0],'originalId')
    return view,audit,g
