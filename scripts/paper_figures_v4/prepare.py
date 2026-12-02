"""Extract saved geometry, RDF identities and measured outputs for V4 figures.

Only observation, stored model and result readers are used. This module has no
training, structural inference, export, or EnergyPlus execution entry point.
"""
from data import *
from geometry_rendering import lines
from knowledge_rendering import subgraph,physical,dtype
from space_identity import attach
from copy import deepcopy
from shapely.ops import unary_union
from shapely.geometry import LineString
from fur_v2.evaluation.energy import zone_arrays
from urllib.parse import quote
import subprocess

def graph_view(folder,ids,relations=None):
    g=load(folder/'knowledge.json');ids=set(ids)
    ee=[e for e in g['edges'] if e['source'] in ids and e['target'] in ids and (relations is None or e['relation'] in relations)]
    view=subgraph(folder,explicit_edges=ee,limit=max(len(ids),1));view['edges']=ee
    return view

def assertion(case,cid):
    inventory=load(OUT/'case_selection/recovered_assertion_inventory.json')
    r=deepcopy(next(r for r in inventory if r['case_id']==case and r['geometry']['id']==cid))
    j=job(case);folder=gs(j);g=load(folder/'knowledge.json');ns={n['id']:n for n in g['nodes']};reg=load(folder/'geometry_registry.json');ee=g['edges']
    r['bnodes']=list({n['id']:n for n in r['bnodes']}.values())
    r.update(job=j,graph_directory=rel(folder),state_path=rel(core(j)))
    r['face_id']='face:v3_candidate_'+str(cid)
    arch=[n['id'] for n in r['spatial']]
    therm=[e['source'] for e in ee if e['target'] in arch and e['source'].startswith('engineering:') and e['relation']=='dependsOn']
    task=next(n['id'] for n in g['nodes'] if n['id'].startswith('task:') and 'cool' in n['id'].lower())
    r['C_graph']=graph_view(folder,[r['node_id'],r['face_id'],*arch,*therm,task],['dependsOn','boundedByPhysical'])
    b=next(n for n in sorted(r['bnodes'],key=lambda n:n['id']) if n['family']=='cross' and n['record']['applicable'])
    rid=b['id'];groups=[e['source'] for e in ee if e['target']==rid and e['relation']=='consistsOf']
    others=[e['target'] for e in ee if e['source']==rid and e['relation'] in ['derivedFrom','sharesOriginWith','applicableWhen','verifiedBy']]
    origin=[n for n in others if dtype(ns[n])=='EvidenceOrigin']
    r['B_graph']=graph_view(folder,[r['node_id'],rid,*groups,*others],['validatedBy','consistsOf','supports','applicableWhen','verifiedBy','sharesOriginWith','derivedFrom'])
    r['B_record']=b
    r['B_observations']=[dict(node=ns[n],geometry=reg.get(ns[n].get('geometryRef'))) for n in b['record']['observations']]
    r['B_origin']=[dict(node=ns[n],geometry=reg.get(ns[n].get('geometryRef'))) for n in origin]
    for key in ['C_graph','B_graph']:
        for n in r[key]['nodes']:n['display_id']=('c'+str(cid)) if n['id']==r['node_id'] else 'F'+str(cid) if n['id']==r['face_id'] else n['id'].split(':')[-1]
    r['original_case_kept']='results/paper_figures_v3/plot_data/Fig_18.json' if case==C3CASES[0] else 'results/paper_figures_v3/plot_data/Fig_25.json'
    return r

def energy_map(case,regime='differential'):
    roles=['Reference','Observed-Partial','CCR-Full','Integrated-EGKR'];runs=load(FINAL/'C3_energy_execution.json')
    ts={role:next(r for r in runs if r['case_id']==case and r['role']==role and r['regime']==regime and (r['condition']=='H3' or role=='Reference')) for role in roles}
    states={role:state(t['directory']+'/state.json') for role,t in ts.items()};refs=spaces(states['Reference'],True);annual={}
    for role,t in ts.items():
        source=Path(t['performance']['source_directory']);SOURCES.add(rel(source/'zone_hourly.csv.gz'))
        annual[role]=zone_arrays(source,spaces(states[role],True))['cooling'].sum(1)/1000
    rows=[]
    for role,t in ts.items():
        pred=spaces(states[role],True)
        overlap=np.array([[shape(a['polygon']).intersection(shape(b['polygon'])).area*max(0,min(a['z1'],b['z1'])-max(a['z0'],b['z0'])) for b in refs] for a in pred])
        weights=overlap/np.array([a['volume'] for a in pred])[:,None];mapped=weights.T@annual[role]
        coverage=overlap.sum(0)/np.array([r['volume'] for r in refs]);unmapped=annual[role]*(1-weights.sum(1))
        assert weights.sum(1).max()<=1.00001
        assert abs(annual[role].sum()-mapped.sum()-unmapped.sum())<1e-6
        rows.append(dict(role=role,state_path=t['directory']+'/state.json',source_directory=t['performance']['source_directory'],
            native_ids=[a['id'] for a in pred],reference_ids=[a['id'] for a in refs],native_MWh=annual[role].tolist(),mapped_MWh=mapped.tolist(),
            reference_MWh=annual['Reference'].tolist(),signed_error_MWh=(mapped-annual['Reference']).tolist(),weights=weights.tolist(),intersection_m3=overlap.tolist(),coverage=coverage.tolist(),
            native_sum_MWh=annual[role].sum(),mapped_sum_MWh=mapped.sum(),unmapped_sum_MWh=unmapped.sum()))
    return dict(case_id=case,condition='H3',regime=regime,channel='cooling',records=rows)

def prepare():
    # Immutable source guard, created before any V4 drawing.
    guard=ROOT/'configs/paper_figures_v4/parent_asset_hashes.json'
    if not guard.exists():
        names=subprocess.check_output(['git','ls-files','src','configs','scripts/final_consolidation','scripts/v4','reports/final_consolidation'],text=True).splitlines()
        dump(guard,dict(parent_commit=PARENT,files={p:sha(p) for p in names if path(p).is_file()}))
    for tag,cid in [('Fig_18',44),('Fig_25',79)]:
        case=C3CASES[0] if tag=='Fig_18' else C3CASES[1]
        r=assertion(case,cid);dump(OUT/'extracted'/(tag+'_assertion.json'),r)
        print(tag,'c'+str(cid),r['length'],'m','B records',len(r['bnodes']),flush=True)
    # Complete eligible C1 conditions / floor inventories; qualitative scope only.
    choices=[]
    for j in JOBS:
        s=state(core(j));ss=spaces(s);zvals=sorted(set(a['z0'] for a in ss))
        choices.append(dict(input_id=j['id'],case_id=j['case_id'],condition=j['condition'],variant=j['variant'],
            saved_state=rel(core(j)),floor_space_counts={str(z):sum(abs(a['z0']-z)<.01 for a in ss) for z in zvals},
            physical_faces=len(s['faces']),architecture_count=len(ss),evidence_available=['observed','reference','CCR','GeometryEvidence','Integrated state','RDF']))
    dump(OUT/'case_selection/C1_eligible_inputs.json',choices)
    csvfile(OUT/'case_selection/X2_eligible_cases.csv',x2rows().to_dict('records'))
    f=frame(OUT/'extracted/geometry_cases.csv');a=f[(f.method=='GEKR-Adapted')&(f.split=='test')];b=f[(f.method=='V4-Classifier-Cell')&(f.split=='test')]
    pairs=a.merge(b,on='id',suffixes=('_joint','_direct'));pairs['space_delta']=pairs.space_f1_joint-pairs.space_f1_direct
    csvfile(OUT/'case_selection/V4_joint_eligible_pairs.csv',pairs.to_dict('records'))
    # Same common pool and actual changed candidate, with no new selection.
    ex=deepcopy(load(OUT/'extracted/Fig_16_actual_example.json'));prepared=load(ex['prepared_path']);di=load(ex['direct_path']);ji=load(ex['joint_path'])
    assert di['probabilities']==ji['probabilities'] and ex['changed_candidates']==[50]
    ex['changed_geometry']=[c for c in prepared['candidates'] if c['id'] in ex['changed_candidates']]
    ex['changed_scores']={str(c):ji['probabilities'][c] for c in ex['changed_candidates']}
    ex['shared_edges']=[e for e in ex['atomic_arrangement']['edges'] if set(e.get('candidate_ids',[]))&set(ex['changed_candidates'])]
    dump(OUT/'extracted/Fig_16_mechanism.json',ex)
    # Actual same-storey paired interface and a visible recovered face c44.
    old=deepcopy(load('results/paper_figures_v3/extracted/Fig_17_geometry_identity.json'))
    folder=gs(job());old['mapping']=[m for m in old['mapping'] if m['display_id']!='F1'];g=load(folder/'knowledge.json');ns={n['id']:n for n in g['nodes']};reg=load(folder/'geometry_registry.json')
    node=ns['face:v3_candidate_44'];old['mapping'].append(dict(display_id='F1',actual_id=node['id'],uri='urn:paper-fur:v5:'+quote(g['scope']+'|'+node['id'],safe=''),geometry_ref=node['geometryRef'],geometry_version=node['geometryVersion'],storey_z0=13.5,storey_z1=18))
    ids=[m['actual_id'] for m in old['mapping']];view=graph_view(folder,ids,['hostedBy','bounds','derivedFrom','pairedWith','boundedByPhysical','dependsOn'])
    labels={m['actual_id']:m['display_id'] for m in old['mapping']}
    for n in view['nodes']:n['display_id']=labels[n['id']]
    old['graph']=view;old['geometries']={labels[n]:reg[ns[n]['geometryRef']] for n in ids};old['state_path']=rel(core(job()))
    old['display_translation']='All physical objects use common coordinates. Only paired-boundary arrows are displaced by 0.35 m in plan, explicitly labelled.'
    b1=old['geometries']['B1']['vertices'];b2=old['geometries']['B2']['vertices'];assert np.allclose(np.array(b1)[::-1],b2)
    dump(OUT/'extracted/Fig_17_common_geometry.json',old)
    # The exact recorded intervention object, not the example window in Fig. 17.
    check=next(r for r in load(FINAL/'C2_knowledge_checks.json') if r['id']==job()['id'])
    for rec in check['interventions']:
        a,relation,b=rec['deleted'];rec['graph']=graph_view(folder,[a,b]);rec['faces']=physical(folder,[a,b]);rec['geometries']={n:reg.get(ns[n].get('geometryRef')) for n in [a,b]}
    dump(OUT/'extracted/Fig_19_actual_operations.json',check)
    for case in C3CASES:
        record=energy_map(case);dump(OUT/'extracted'/('C3_'+case+'_cooling_crosswalk.json'),record)
    print('C3 saved annual arrays and conservative correspondence verified',flush=True)
    # Original Fig.25 region values must remain exact after replacing the display wall.
    trace=next(r for r in load(FINAL/'C3_local_knowledge_performance_traces.json') if r['case_id']==C3CASES[1])
    new=load(OUT/'extracted/Fig_25_assertion.json')
    assert set(n['id'] for n in new['spatial']).issubset(set(trace['current_graph_dependents']))
    dump(OUT/'extracted/Fig_25_original_trace.json',trace)
    dump(OUT/'extracted/provenance_v4.json',[dict(path=p,sha256=sha(p)) for p in sorted(SOURCES) if path(p).is_file()])
    print('PREPARED saved evidence only',flush=True)

if __name__=='__main__':prepare()
