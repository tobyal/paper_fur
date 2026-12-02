"""Same-storey, geometry-linked RDF view; selection changes display only."""
from data import *
from knowledge_rendering import subgraph,physical
from space_identity import attach

def linked_entities():
    j=job();folder=gs(j);g=load(folder/'knowledge.json');reg=load(folder/'geometry_registry.json')
    interface='engineering:Interface_1c384eef414995138f54'
    names={'I1':interface,'B1':'engineering:Boundary_0cf73175836dd58dc79a',
        'B2':'engineering:Boundary_a554d29934945b7dc144','W1':'engineering:Window_5299d7bf62a2a62345c4',
        'F1':'face:v3_candidate_42','T1':'engineering:v3_3_0_0','T2':'engineering:v3_3_2_0',
        'A1':'architectural:v3_3_0_0','A2':'architectural:v3_3_2_0'}
    ids=set(names.values());relations={'hostedBy','bounds','derivedFrom','pairedWith','boundedByPhysical'}
    ee=[e for e in g['edges'] if e['source'] in ids and e['target'] in ids and
        (e['relation'] in relations or (e['relation']=='dependsOn' and e['source'].startswith('engineering:v3_')))]
    gg=subgraph(folder,explicit_edges=ee,limit=9)
    gg['edges']=ee;gg['edge_scope']='Selected actual ownership, shared-interface and physical-boundary predicates; redundant dependency and connects edges omitted.'
    positions={'W1':(.02,.98),'B1':(.22,.70),'B2':(.88,.70),'I1':(.56,1.02),
        'T1':(.22,.33),'T2':(.88,.33),'A1':(.22,-.08),'A2':(.88,-.08),'F1':(.56,-.08)}
    reverse={v:k for k,v in names.items()}
    face_ids=[names[k] for k in ['B1','B2','W1','F1']];faces=physical(folder,face_ids)
    ns={n['id']:n for n in gg['nodes']}
    faces.append(dict(id=interface,display_index=5,category=0,vertices=reg[ns[interface]['geometryRef']]['canonical_geometry'],normal=[0,-1,0],holes={}))
    for f in faces:
        f['display_label']=reverse[f['id']]
        assert all(13.5-1e-6<=v[2]<=18+1e-6 for v in f['vertices'])
    for n in gg['nodes']:
        n['display_id']=reverse[n['id']]
        match=next((f for f in faces if f['id']==n['id']),None)
        if match:n['display_color']=PALETTE[(match['display_index']-1)%6]
    graph=panel('graph','Same-storey geometry-linked entities',graph=gg,positions={names[k]:v for k,v in positions.items()},node_wrap=12)
    component=panel('component_grid','Actual components / separate scales',faces=faces,columns=3,
        display_translation='Separate object views at independent scales; original coordinates and geometry unchanged.')
    locator=panel('geom3d','Building context / z = 13.5–18 m',path=rel(core(j)),z=13.5,storey_only=True,mode='cutaway',case_id=j['case_id'])
    arch=panel('geom2d','Architectural spaces / A1, A2',path=rel(core(j)),z=13.5,labels=True,highlight_segment=[[26.352,43.2],[36,43.2]])
    therm=panel('geom2d','Canonical thermal zones / T1, T2',path=rel(core(j)),z=13.5,labels=True,thermal=True,highlight_segment=[[26.352,43.2],[36,43.2]])
    for p,prefix in [(arch,'A'),(therm,'T')]:
        attach(p,j['reference']);p['display_ids']['v3_3_0_0']=prefix+'1';p['display_ids']['v3_3_2_0']=prefix+'2'
        p['graph_identity_overrides']={names[prefix+'1']:prefix+'1',names[prefix+'2']:prefix+'2'}
    mapping=[dict(display_id=n['display_id'],actual_id=n['id'],uri=n['full_uri'],geometry_ref=n.get('geometryRef'),geometry_version=n.get('geometryVersion'),storey_z0=13.5,storey_z1=18) for n in gg['nodes']]
    dump(OUT/'extracted/Fig_17_geometry_identity.json',dict(case_id=j['case_id'],condition='H3',mapping=mapping,graph=gg,display_faces=faces,display_only_translation=component['display_translation']))
    return [locator,component,graph,arch,therm]
