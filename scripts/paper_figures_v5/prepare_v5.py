"""V5 display corrections derived only from already saved artifacts."""
from extraction_helpers import graph_view
from data import *
from copy import deepcopy
import subprocess

def identity_graph(g, mapping):
    for n in g['nodes']:
        if n['id'] in mapping:n['display_id']=mapping[n['id']]
    return g

def run():
    guard=ROOT/'configs/paper_figures_v5/parent_asset_hashes.json'
    if not guard.exists():
        names=subprocess.check_output(['git','ls-files'],text=True).splitlines()
        dump(guard,dict(parent_commit=PARENT,files={p:sha(p) for p in names if path(p).is_file()}))
    a=deepcopy(load(OUT/'extracted/Fig_17_common_geometry.json'));a.pop('display_faces',None)
    a['legacy_field_removal']=dict(field='display_faces',reason='Inherited c42 display list; F1 is c44',original='results/paper_figures_v4/extracted/Fig_17_common_geometry.json')
    assert next(x['actual_id'] for x in a['mapping'] if x['display_id']=='F1')=='face:v3_candidate_44'
    dump(OUT/'extracted/Fig_17_common_geometry.json',a)
    r=deepcopy(load(OUT/'extracted/Fig_18_assertion.json'))
    groups=[n['id'] for n in r['B_graph']['nodes'] if n['kind']=='EvidenceGroup'];assert len(groups)==1
    amap={r['node_id']:'K1',r['face_id']:'F1',r['decision'][0]['id']:'D1',groups[0]:'VG1'}
    for prefix,tag in [('architectural:','A'),('engineering:','T')]:
        for i,n in enumerate(sorted(x['id'] for x in r['C_graph']['nodes'] if x['id'].startswith(prefix))):amap[n]=tag+str(i+1)
    for n in r['C_graph']['nodes']:
        if n['id'].startswith('task:'):amap[n['id']]='Cooling'
    counter=0
    for n in r['B_graph']['nodes']:
        if n.get('evidenceType')=='Observation':counter+=1;amap[n['id']]='O'+str(counter)
        elif n['id'] not in amap:amap[n['id']]={'ApplicabilityCondition':'AP1','EvidenceAssertion':'EV1','EvidenceValidation':'VV1','EvidenceOrigin':'EO1'}[n['kind']]
    r['display_identities']=amap
    r['central_graph']=identity_graph(graph_view(path(r['graph_directory']),[n['id'] for n in r['C_graph']['nodes']]+[groups[0],r['decision'][0]['id']],['usedByDecision','validatedBy','dependsOn','boundedByPhysical']),amap)
    identity_graph(r['B_graph'],amap);identity_graph(r['C_graph'],amap);dump(OUT/'extracted/Fig_18_assertion.json',r)
    ops=deepcopy(load(OUT/'extracted/Fig_19_actual_operations.json'))
    for rec in ops['interventions']:
        counts={};mapping={}
        for nid in rec['deleted'][::2]:
            prefix='W' if 'Window_' in nid else 'B' if 'Boundary_' in nid else 'T'
            counts[prefix]=counts.get(prefix,0)+1;mapping[nid]=prefix+str(counts[prefix])
        rec['display_identities']=mapping;identity_graph(rec['graph'],mapping)
        for face in rec['faces']:face['display_label']=mapping[face['id']]
        rec['removed_edge_style']='Dashed removed-relation hint; not an active RDF triple'
    dump(OUT/'extracted/Fig_19_actual_operations.json',ops)
    pairs=frame(OUT/'case_selection/V4_joint_eligible_pairs.csv');den={}
    for cond in ['all','H0','H3','I4']:
        f=pairs if cond=='all' else pairs[pairs.condition_joint==cond]
        den[cond]=dict(paired_conditions=len(f),independent_buildings=int(f.case_id_joint.nunique()))
    dump(OUT/'extracted/Fig_16_denominators.json',den)
    dump(OUT/'extracted/provenance_v5.json',[dict(path=p,sha256=sha(p)) for p in sorted(SOURCES) if path(p).is_file()])
    print('V5 prepared: c44, object identities, A/B/C graph, denominators',den,flush=True)

if __name__=='__main__':run()
