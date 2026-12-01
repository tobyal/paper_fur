"""Minimal integration of existing evidence models, Cell and RDF assembly.

The source policy applies BEFORE generation/noding, to all evidence features,
to goal acceptance and to recovery queries. No clean/label/reference arguments.
"""
import copy,time
import numpy as np
from shapely.geometry import shape,mapping,Point
from shapely.ops import unary_union
from fur.io import dump
from fur_v3.candidates import normalize,storeys,line,coverage
from fur_v5_1.candidates import node_pool,query_raw,features
from fur_v5_1.cell_view import build,partition,spaces
from fur_v5_1.evidence import predict
from fur_v5_1.engineering import assemble,digest
from fur_v2.common.geometry import add_walls,line_segments
from fur_v6.evidence_semantics import EvidenceContext
from fur_v6.evidence_graph import EvidenceGraph,key,aggregate
from fur_v6.constrained_reasoning import predict as semantic_predict
from .information_intervention import FAMILIES,access_view

MASKS={'horizontal':['floor_seam','ceiling_seam','dual_seam','source_horizontal'],
       'cross':['repetition','layout_similarity','cross_reliable','source_cross'],
       'connection':['endpoint_support','continuation','anchor_connection','actual_continuity','source_connection'],
       'opening':['opening_support','source_opening']}

def masked(c,allowed):
    c=copy.deepcopy(c)
    for family,keys in MASKS.items():
        if family not in allowed:
            for k in keys:c['features'][k]=0.
            if 'evidence_families' in c:c['evidence_families'][family]=0.
    c['features']['independent_support_families']=sum(v>.8 for v in c.get('evidence_families',{}).values())
    c['dual_support']=c['features']['dual_seam'];c['window_support']=c['features']['opening_support']
    c['continuation_support']=c['features']['continuation'];c['repetition_support']=c['features']['repetition']
    return c

def prepare(faces,allowed=FAMILIES,normalized=False):
    start=time.perf_counter();allowed=set(allowed)
    norm,na=(copy.deepcopy(faces),{'pre_normalized':True}) if normalized else normalize(faces)
    view=access_view(norm,allowed);rawlevels=storeys(view);levels=[];cs=[];queries=[]
    for li,l in enumerate(rawlevels):
        lev={'z0':l['z0'],'z1':l['z1'],'footprint':mapping(l['footprint']),'observed_lines':[mapping(w) for w in l['lines']],'candidate_ids':[],'initial_spaces':[],'initial_reliability':{}}
        arr=build(lev,[]);ss=spaces(arr,partition(arr,[])['labels'],f'initial_{li}');lev['initial_spaces']=ss
        obs=unary_union(l['lines']);lev['initial_reliability']={s['id']:coverage(shape(s['polygon']).boundary,obs) for s in ss};levels.append(lev)
    ctx=EvidenceContext(view,levels)
    for li,l in enumerate(levels):
        raw=[];target={'type':'StructuralHypothesis','region':l['footprint'],'anchors':[]}
        for family in FAMILIES:
            if family not in allowed:continue
            t=time.perf_counter()
            if family=='cross':
                rr=[]
                for other in levels:
                    if min(abs(other['z1']-l['z0']),abs(other['z0']-l['z1']))>.025:continue
                    rr += [(shape(g),'cross',{'source_floor_z0':other['z0']}) for g in other['observed_lines']]
            else:rr=query_raw(l,view,levels if 'cross' in allowed else [l],'continuity' if family=='connection' else family,target,True)
            raw+=rr;queries.append({'floor':li,'family':family,'raw_geometries':len(rr),'seconds':time.perf_counter()-t})
        new=node_pool(l,[],view,levels if 'cross' in allowed else [l],raw)
        new=[masked(c,allowed) for c in new];l['candidate_ids']=list(range(len(cs),len(cs)+len(new)));cs+=new
    for i,c in enumerate(cs):c['id']=i
    return {'normalized_faces':norm,'faces':norm,'evidence_faces':view,'initial_spaces':[s for l in levels for s in l['initial_spaces']],'levels':levels,'candidates':cs,'access':sorted(allowed),'queries':queries,'normalization':na,'seconds':time.perf_counter()-start,'preparation_version':'Paper controlled raw-source union; V5.1 noding and Cell; observed-wall-only initial spaces; no CCR candidate leakage'}

def probabilities(prepared,model,allowed,vectors,ids):
    cs=[masked(prepared['candidates'][i],allowed) for i in ids]
    if model.get('paper_kind')=='semantic':
        from fur_v6.evidence_semantics import scale_context,conditional_channels
        converted=[]
        for c,v in zip(cs,vectors):
            context={**{k:c['features'][k] for k in ['log_length','relative_length','axis_alignment']},**scale_context(c,prepared['levels'])}
            converted.append({'features':{**context,**conditional_channels(v,context)}})
        return predict(converted,model)
    return predict(cs,model)

def rescore(prepared,model,allowed=None,flat=False,condition_invalid=(),candidate_indices=None):
    allowed=set(prepared['access'] if allowed is None else allowed)
    graph=EvidenceGraph(digest(prepared['normalized_faces'])[:16]);ctx=EvidenceContext(prepared['evidence_faces'],prepared['levels'],graph)
    ids=list(range(len(prepared['candidates']))) if candidate_indices is None else list(candidate_indices)
    cs=[masked(prepared['candidates'][i],allowed) for i in ids]
    vectors=[];records=[]
    for c in cs:
        rr=ctx.evidence(c,list(allowed)+(['conflict'] if 'opening' in allowed else [])) if allowed else []
        for r in rr:
            if r['family'] in condition_invalid:r['applicable']=False;r['conditions']={**r['conditions'],'experimental_condition_valid':False}
        n,_=graph.merge(c,rr);records.append(rr)
        vectors.append(aggregate([r for r in rr if r['applicable']],c['length']) if flat else graph.vector([n],c['length']))
    ps=probabilities(prepared,model,allowed,vectors,ids)
    return {'ids':ids,'probabilities':ps,'vectors':vectors,'records':records,'graph':graph,'context':ctx}

def select(prepared,scored,model,guard=True,arrangements=None):
    cs=prepared['candidates'];threshold=model['threshold'];selected=[];goals=[]
    for idx,p,v in zip(scored['ids'],scored['probabilities'],scored['vectors']):
        support=max(v.get(f,0.) for f in FAMILIES);conflict=v.get('conflict',0.)
        if p>=threshold and (not guard or support>=.5 and conflict<=.02):selected.append(idx)
    arrays=arrangements or [build(l,cs) for l in prepared['levels']];ss=[]
    for li,(l,a) in enumerate(zip(prepared['levels'],arrays)):
        part=partition(a,selected);floor=spaces(a,part['labels'],f'paper_{li}');ss+=floor
        for group in a['closure_groups']:
            ids=sorted(set(group['candidate_ids']));goal='goal:'+digest([li,[key(cs[i]) for i in ids]])[:20]
            obs=unary_union([shape(g) for g in l['observed_lines']]);direct={i for i in ids if coverage(line(cs[i]),obs)>=.98}
            accepted=all(i in selected or i in direct for i in ids)
            actual=accepted and all(i in direct or part['realized'].get(i,0)>=.98*cs[i]['length'] for i in ids)
            goals.append({'id':goal,'floor':li,'candidate_ids':ids,'region':mapping(unary_union([line(cs[i]) for i in ids]).buffer(.04)),'type':'SpatialSeparation','requires':'AND of candidate support and realized separating boundaries','alternative_sources':'OR acquisition paths, not logical existence proof','accepted':actual,'source':'observed candidate Cell closure; no reference target','candidate_support_accepted':accepted})
    return selected,ss,goals,arrays

def attach_dependencies(graph,prepared,goals,selected,state=None):
    cs=prepared['candidates']
    active_goals={g['id'] for g in goals}
    for name in graph.names('KnowledgeGoal'):
        if name.startswith('goal:') and name not in active_goals:graph.state(name,'Invalidated','recomputed_goal_inventory')
    for li,l in enumerate(prepared['levels']):
        observed=unary_union([shape(g) for g in l['observed_lines']])
        for i in l['candidate_ids']:
            name='wall:'+key(cs[i]);direct=coverage(line(cs[i]),observed)>=.98
            graph.state(name,'Observed' if direct else 'Supported' if i in selected else 'Unresolved','actual_structure_selection')
            graph.set(name,'existenceState','Observed' if direct else 'AcceptedForThisModel' if i in selected else 'Unresolved')
            graph.set(name,'selectedInCurrentModel',i in selected or direct)
    for goal in goals:
        n=goal['id'];graph.node(n,'KnowledgeGoal','Verified' if goal['accepted'] else 'Unresolved',goalType=goal['type'],goalCompleted=goal['accepted'],geometricRegion=goal['region'],floor=goal['floor']);graph.attach(n,goal)
        graph.state(n,'Verified' if goal['accepted'] else 'Unresolved','actual_goal_validation');graph.clear_links(n,'requires');graph.clear_links(n,'dependsOn')
        h='hypothesis:'+n;graph.node(h,'StructuralHypothesis','Inferred',floor=goal['floor']);graph.state(h,'Inferred','actual_hypothesis_recomputation');graph.link(h,'dependsOn',n)
        for i in goal['candidate_ids']:
            w='wall:'+key(cs[i]);graph.link(n,'requires',w);graph.link(n,'dependsOn',w)
    if state:
        for li,l in enumerate(prepared['levels']):
            h='floor_hypothesis:'+str(li);graph.node(h,'StructuralHypothesis','Inferred',selected=[key(cs[i]) for i in selected if i in l['candidate_ids']])
            graph.state(h,'Inferred','actual_floor_reconstruction');graph.clear_links(h,'dependsOn')
            for observation in graph.names('Observation'):
                if not graph.available(observation):continue
                geometry=graph.geom(observation);zs=[v[2] for v in geometry.get('vertices',[])]
                if zs and min(zs)<=l['z1']+.025 and max(zs)>=l['z0']-.025:graph.link(h,'dependsOn',observation)
            # Absence decisions also depend on rejected candidates.
            for i in l['candidate_ids']:graph.link(h,'dependsOn','wall:'+key(cs[i]))
            for s in state['architectural_spaces']:
                if abs(s['z0']-l['z0'])<.025:
                    arch='architectural:'+s['id'];graph.state(arch,'Inferred','actual_architectural_reconstruction');graph.clear_links(arch,'dependsOn');graph.link(arch,'dependsOn',h)
                    eng='engineering:'+s['id']
                    if graph.state(eng):graph.link(eng,'dependsOn',arch)
            for b in state['boundaries']:
                zone='engineering:'+b['zone'];bn='engineering:'+b['name'];graph.link(bn,'dependsOn',zone)
                interface='engineering:'+b.get('derived_from','')
                if graph.state(interface):graph.link(interface,'dependsOn',zone);graph.link(bn,'dependsOn',interface)
        graph.node('engineering_model','KnowledgeAssertion','Inferred',engineeringType='ModelTrace')
        graph.state('engineering_model','Inferred','actual_engineering_assembly');graph.clear_links('engineering_model','dependsOn')
        for b in state['boundaries']:graph.link('engineering_model','dependsOn','engineering:'+b['name'])
    return graph

def run(prepared,model,out=None,method='Paper-RAEK',assemble_model=True,allowed=None,flat=False,condition_invalid=()):
    start=time.perf_counter();scored=rescore(prepared,model,allowed,flat,condition_invalid);selected,ss,goals,arr=select(prepared,scored,model,guard=method=='Paper-RAEK');faces=add_walls(prepared['normalized_faces'],[prepared['candidates'][i] for i in selected]);g=scored['graph']
    audit=None;state={'architectural_spaces':ss,'spaces':ss,'faces':faces}
    if assemble_model:state,audit,g=assemble(ss,faces,g)
    attach_dependencies(g,prepared,goals,selected,state if assemble_model else None)
    record={'method':method,'state':state,'engineering':audit,'candidates':prepared['candidates'],'selected':selected,'probabilities':scored['probabilities'],'vectors':scored['vectors'],'goals':goals,'operation_count':len(prepared['queries']),'seconds':time.perf_counter()-start,'source_access':sorted(prepared['access'] if allowed is None else allowed),'whole_building_engineering_assembly':bool(assemble_model)}
    if out is not None:
        out.mkdir(parents=True,exist_ok=True);dump(out/'inference.json',record);g.save(out/'final_graph')
    return record,g
