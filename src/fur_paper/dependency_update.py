"""Fixed-candidate dependency invalidation with actual geometry/BEM reassembly.

Evidence recomputation can be local; canonical engineering assembly remains
whole-building. This distinction is explicit in every event record.
"""
import copy,time
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
from fur_v3.candidates import storeys,line,coverage
from fur_v5_1.candidates import features
from fur_v5_1.cell_view import build,partition,spaces
from fur_v5_1.engineering import assemble,digest
from fur_v2.common.geometry import add_walls
from fur_v6.evidence_semantics import EvidenceContext
from fur_v6.evidence_graph import EvidenceGraph,key,aggregate
from .paper_pipeline import probabilities,select,attach_dependencies
from .information_intervention import FAMILIES

def fixed_geometry_context(prepared,newfaces):
    """Re-evaluate existing candidates after geometry edits; no new pool claim."""
    p=copy.deepcopy(prepared);p['faces']=p['normalized_faces']=p['evidence_faces']=copy.deepcopy(newfaces);levels=storeys(newfaces)
    assert len(levels)==len(p['levels']),'Fixed-pool event changed storey inventory'
    for li,(l,raw) in enumerate(zip(p['levels'],levels)):
        assert shape(l['footprint']).symmetric_difference(raw['footprint']).area<1e-6,'Fixed-domain event changed available coverage'
        l['observed_lines']=[mapping(w) for w in raw['lines']];l['initial_spaces']=[];l['initial_reliability']={}
        empty={**l,'candidate_ids':[]};a=build(empty,[]);ss=spaces(a,partition(a,[])['labels'],f'initial_{li}');l['initial_spaces']=ss;obs=unary_union(raw['lines']);l['initial_reliability']={s['id']:coverage(shape(s['polygon']).boundary,obs) for s in ss}
    for i,c in enumerate(p['candidates']):
        li=next(i for i,l in enumerate(p['levels']) if abs(l['z0']-c['z0'])<.025)
        p['candidates'][i]={**features(line(c),p['levels'][li],newfaces,p['levels'],c['sources'],c.get('proofs',[])),'id':i}
    return p

def floor_of(p,c):return next(i for i,l in enumerate(p['levels']) if abs(l['z0']-c['z0'])<.025)

def record_view(p,ctx,i,event=None,initial=False):
    c=p['candidates'][i];li=floor_of(p,c);active=set(FAMILIES);invalid=set()
    if event and li==event['target_floor']:
        if initial and event['kind']=='Add Horizontal Evidence':active.remove('horizontal')
        if initial and event['kind']=='Add Cross-storey Evidence':active.remove('cross')
        if not initial and event['kind']=='Invalidate Evidence Condition':invalid.add('cross')
    rows=ctx.evidence(c,sorted(active|{'conflict'}))
    for r in rows:
        if r['family'] in invalid:r['applicable']=False;r['conditions']={**r['conditions'],'experimental_condition_valid':False}
    if event and not initial and event['kind']=='Duplicate Evidence':rows=rows+copy.deepcopy(rows)
    # Content identity eliminates duplicate submissions before aggregation.
    unique={(r['family'],r['origin']):r for r in rows}
    return list(unique.values()),active

def compute(p,model,event=None,initial=False):
    start=time.perf_counter();ctx=EvidenceContext(p['evidence_faces'],p['levels']);records=[];vectors=[];ps=[];query_seconds=0.
    for i,c in enumerate(p['candidates']):
        t=time.perf_counter();rows,active=record_view(p,ctx,i,event,initial);query_seconds+=time.perf_counter()-t
        n,_=ctx.graph.merge(c,rows);v=ctx.graph.vector([n],c['length']);records.append(rows);vectors.append(v);ps+=probabilities(p,model,active,[v],[i])
    return {'ids':list(range(len(ps))),'probabilities':ps,'vectors':vectors,'records':records,'graph':ctx.graph,'seconds':time.perf_counter()-start,'query_seconds':query_seconds,'recomputed_candidates':len(ps)}

def replace_records(graph,c,records,event_id):
    wall='wall:'+key(c);wanted={(r['family'],r['origin']):r for r in records};invalidated=[]
    for group in graph.targets(wall,'dependsOn'):
        for eid in graph.targets(group,'consistsOf'):
            old=graph.get(eid,'record');new=wanted.get((old['family'],old['origin'])) if old else None
            if old and (new is None or digest(old)!=digest(new)):
                invalidated+=graph.invalidate(eid,event_id)
                if new is None:graph.unlink(wall,'dependsOn',group);graph.link(wall,'previouslyDependedOn',group)
    graph.merge(c,records)
    for group in graph.targets(wall,'dependsOn'):
        for eid in graph.targets(group,'consistsOf'):
            r=graph.get(eid,'record');present=r and (r['family'],r['origin']) in wanted
            if present:
                graph.state(eid,'Supported' if r['applicable'] else 'Invalidated',event_id)
                for condition in graph.targets(eid,'applicableWhen'):graph.state(condition,'Verified' if r['applicable'] else 'Unresolved',event_id)
                graph.state(group,'Supported' if r['applicable'] else 'Unresolved',event_id)
    graph.state(wall,'Unresolved',event_id);return sorted(set(invalidated))

def incremental(oldp,newp,model,before,event,affected_floors):
    start=time.perf_counter();graph=copy.deepcopy(before['graph']);ctx=EvidenceContext(newp['evidence_faces'],newp['levels'],graph);ps=copy.deepcopy(before['probabilities']);vectors=copy.deepcopy(before['vectors']);records=copy.deepcopy(before['records']);affected=[i for i,c in enumerate(newp['candidates']) if floor_of(newp,c) in affected_floors];invalidated=[];query_seconds=kg_seconds=0.
    # Withdraw the actual source node, not only its dependent feature value.
    fresh_observations=set(EvidenceContext(newp['evidence_faces'],newp['levels']).graph.names('Observation'))
    for name in set(before['graph'].names('Observation'))-fresh_observations:
        t=time.perf_counter();invalidated+=graph.invalidate(name,'event:'+digest(event)[:16]);kg_seconds+=time.perf_counter()-t
    for i in affected:
        c=newp['candidates'][i];t=time.perf_counter();rows,active=record_view(newp,ctx,i,event,False);query_seconds+=time.perf_counter()-t;t=time.perf_counter();invalidated+=replace_records(graph,c,rows,'event:'+digest(event)[:16]);v=graph.vector(['wall:'+key(c)],c['length']);kg_seconds+=time.perf_counter()-t;vectors[i]=v;records[i]=rows;ps[i]=probabilities(newp,model,active,[v],[i])[0]
    return {'ids':list(range(len(ps))),'probabilities':ps,'vectors':vectors,'records':records,'graph':graph,'seconds':time.perf_counter()-start,'query_seconds':query_seconds,'kg_management_seconds':kg_seconds,'affected_ids':affected,'invalidated_nodes':sorted(set(invalidated)),'recomputed_candidates':len(affected),'spatial_guard':'candidate-origin dependencies plus conservative same/adjacent floor invalidation for observation edits; absence/condition dependencies included'}

def materialize(p,model,scored,out):
    start=time.perf_counter();ids,ss,goals,_=select(p,scored,model);faces=add_walls(p['normalized_faces'],[p['candidates'][i] for i in ids if coverage(line(p['candidates'][i]),unary_union([shape(g) for g in p['levels'][floor_of(p,p['candidates'][i])]['observed_lines']]))<.98])
    live_faces={'face:'+f['id'] for f in faces};live_spaces={'architectural:'+s['id'] for s in ss}
    for name in scored['graph'].names('Entity'):
        if name.startswith('face:') and name not in live_faces or name.startswith('architectural:') and name not in live_spaces:scored['graph'].state(name,'Invalidated','actual_geometry_withdrawal')
    state,audit,g=assemble(ss,faces,scored['graph']);attach_dependencies(g,p,goals,ids,state)
    from fur.io import dump
    out.mkdir(parents=True,exist_ok=True);dump(out/'state.json',state);dump(out/'audit.json',audit);g.save(out/'graph')
    return {'state':state,'engineering':audit,'selected':ids,'goals':goals,'graph':g,'assembly_seconds':time.perf_counter()-start,'assembly_scope':'whole building canonical geometry and RDF engineering entities'}

def canonical_signature(state):
    ss=sorted((round(s['z0'],5),round(s['z1'],5),shape(s['polygon']).normalize().wkb_hex) for s in state['architectural_spaces'])
    boundaries=sorted((b['type'],b['outside'],tuple(sorted(tuple(round(v,5) for v in p) for p in b['vertices']))) for b in state['boundaries'])
    physical=sorted(digest([f['category'],sorted([list(map(lambda x:round(float(x),5),p)) for p in f['vertices']]),f.get('holes',{})]) for f in state['faces'])
    return digest({'spaces':ss,'boundaries':boundaries,'physical_faces':physical})
