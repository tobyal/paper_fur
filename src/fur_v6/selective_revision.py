"""H0/Hbase/Hnew/Halternative compete on one observed-only evidence scale."""
import copy,time,math
import numpy as np
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
from fur.io import dump,vertical,wall_line
from fur_v3.candidates import line,coverage
from fur_v2.common.geometry import add_walls
from fur_v5_1.engineering import assemble,digest
from fur_v5_1.cell_view import build,partition,spaces
from fur_v5_1.candidates import features
from .evidence_semantics import EvidenceContext
from .evidence_graph import key
from .constrained_reasoning import predict
from .hypothesis_reasoning import score_structure

def geometry_id(ss,walls):
    return digest([sorted((s['z0'],s['z1'],shape(s['polygon']).normalize().wkt) for s in ss),sorted(key(c) for c in walls)])

def floor_result(result,level):
    if result is None:return None
    ss=[s for s in result['state']['architectural_spaces'] if abs(s['z0']-level['z0'])<.025 and abs(s['z1']-level['z1'])<.025]
    cs=[result['candidates'][i] for i in result['selected'] if abs(result['candidates'][i]['z0']-level['z0'])<.025 and abs(result['candidates'][i]['z1']-level['z1'])<.025]
    return {'spaces':copy.deepcopy(ss),'walls':copy.deepcopy(cs)}

def run(prepared,baseline,new,alternative,model,config,out):
    start=time.perf_counter();context=EvidenceContext(prepared['normalized_faces'],prepared['levels']);graph=context.graph;formal={i:floor_result(baseline,l) for i,l in enumerate(prepared['levels'])};records=[];hypotheses=[]
    def all_spaces(state):return [s for i in sorted(state) for s in state[i]['spaces']]
    def all_walls(state):return [c for i in sorted(state) for c in state[i]['walls']]
    def face_view(state):return add_walls(prepared['normalized_faces'],all_walls(state))
    observed_hash=digest(prepared['normalized_faces'])
    def formal_nodes(li,state,revision):
        root=f'L{li}:formal:{revision}';graph.node(root,'KnowledgeAssertion','Verified',knowledgeType='FormalStructure',revision=revision);graph.attach(root,state)
        for kind in ['spaces','boundaries','hosts','bem']:
            n=root+':'+kind;graph.node(n,'KnowledgeAssertion','Supported',knowledgeType=kind,derivedStructureRevision=revision);graph.link(n,'dependsOn',root if kind=='spaces' else root+':spaces');graph.attach(n,state['spaces'] if kind=='spaces' else {'requires_engineering_reassembly':True})
        return root
    roots={i:formal_nodes(i,s,'base') for i,s in formal.items()}
    for li,l in enumerate(prepared['levels']):
        base=formal[li];initial=copy.deepcopy(l['initial_spaces']);domain=shape(l['footprint']);union=unary_union([shape(s['polygon']) for s in initial])
        if not initial or union.intersection(domain).area/max(domain.area,1e-9)<.98:
            arr=build({**l,'candidate_ids':[]},[]);initial=spaces(arr,partition(arr,[])['labels'],f'v6_initial_{li}')
        proposals={'H0':{'spaces':initial,'walls':[]},'Hbase':base,'Hnew':floor_result(new,l),'Halternative':floor_result(alternative,l)};unique={}
        goal=f'L{li}:evidence_review';graph.node(goal,'KnowledgeGoal','Unresolved',goalType='EvidenceReviewOfInferredStructure',knowledgeTarget='verify or retract existing inferred partitions',targetRegion=l['footprint'],evidenceSearchRegion=mapping(domain.buffer(max(3,math.sqrt(domain.area)*.3))),modificationRegion=l['footprint'])
        for name,p in proposals.items():
            if p is None:continue
            ident=geometry_id(p['spaces'],p['walls'])
            if ident in unique:unique[ident]['aliases'].append(name);continue
            n=f'L{li}:hypothesis:'+name;sc=score_structure(p['walls'],l,context,model,max(1,math.sqrt(domain.area)),graph_name=n);r={**copy.deepcopy(p),'name':name,'aliases':[name],'geometry_sha256':ident,'score':sc,'graph_node':n};unique[ident]=r;graph.link(n,'targets',goal);graph.attach(n,{'spaces':p['spaces'],'walls':p['walls']})
        options=list(unique.values());base_option=next(r for r in options if 'Hbase' in r['aliases']);base_score=base_option['score']['score'];before=copy.deepcopy(formal);before_hash=digest(before);normal={key(c):c for c in base['walls']}
        evaluated=[]
        for r in options:
            if 'Hbase' in r['aliases']:r.update(valid=True,checks={'BaseRetained':True},gain_over_base=0.,decision='RetainBase');evaluated.append(r);continue
            trial=copy.deepcopy(formal);trial[li]={'spaces':r['spaces'],'walls':r['walls']};after={key(c):c for c in r['walls']};added=[c for k,c in after.items() if k not in normal];removed=[c for k,c in normal.items() if k not in after]
            def scores(cs):
                enriched=[features(line(c),l,context.faces,context.levels,c.get('sources',['structure_review'])) for c in cs];return predict(enriched,model,context) if enriched else []
            addp=scores(added);remp=scores(removed);raw=unary_union([wall_line(f) for f in prepared['normalized_faces'] if f['category']==0 and vertical(f) and min(v[2] for v in f['vertices'])>=l['z0']-.025 and max(v[2] for v in f['vertices'])<=l['z1']+.025]);oldbounds=unary_union([shape(s['polygon']).boundary for s in base['spaces']]);newbounds=unary_union([shape(s['polygon']).boundary for s in r['spaces']]);delta=unary_union([line(c) for c in added+removed]);relevant=not delta.is_empty and coverage(delta,domain,.04)>=.98
            checks={'TargetRelevance':relevant,'ObservationPreservation':coverage(raw,newbounds)>=coverage(raw,oldbounds)-.002,'EvidenceValidity':(not addp or min(addp)>=config.get('revision_min_piece',.15) and np.average(addp,weights=[c['length'] for c in added])>=model['threshold']) and (not remp or np.average(remp,weights=[c['length'] for c in removed])<=config.get('removal_confidence_limit',.35)),'ArchitecturalDomainPreservation':unary_union([shape(s['polygon']) for s in base['spaces']]).symmetric_difference(unary_union([shape(s['polygon']) for s in r['spaces']])).area/max(domain.area,1e-9)<.005}
            try:
                _,audit,_=assemble(all_spaces(trial),face_view(trial));checks.update(SpatialConsistency=audit['geometry']['valid'],EngineeringConsistency=audit['semantic']['conforms'],ComputationalAdmissibility=audit['geometry']['valid']);error=None
            except Exception as exc:checks.update(SpatialConsistency=False,EngineeringConsistency=False,ComputationalAdmissibility=False);error=repr(exc)
            checks={k:bool(v) for k,v in checks.items()}
            r.update(checks=checks,valid=all(checks.values()),gain_over_base=r['score']['score']-base_score,added_walls=added,removed_walls=removed,added_confidences=addp,removed_confidences=remp,canonical_error=error)
            r['decision']='Rollback' if not r['valid'] else 'RetainAlternative';evaluated.append(r);v=r['graph_node']+':validation';graph.node(v,'ValidationResult','Verified' if r['valid'] else 'Conflicting',checks=checks);graph.link(r['graph_node'],'verifiedBy',v)
        eligible=[r for r in evaluated if r['valid'] and 'Hbase' not in r['aliases'] and r['gain_over_base']>config.get('revision_margin',.1)];chosen=max(eligible,key=lambda r:(r['gain_over_base'],-len(r['walls']),r['name'])) if eligible else base_option
        decision='Commit' if chosen is not base_option else 'RetainAlternative' if any(r['valid'] and 'Hbase' not in r['aliases'] for r in evaluated) else 'RetainBase'
        if decision=='Commit':
            invalidated=graph.invalidate(roots[li],'revision:'+goal);formal[li]={'spaces':chosen['spaces'],'walls':chosen['walls']};chosen['decision']='Commit';roots[li]=formal_nodes(li,formal[li],'committed');graph.link(roots[li],'derivedFrom',chosen['graph_node']);graph.link(roots[li],'dependsOn',chosen['graph_node']);graph.state(goal,'Verified','selective commit')
        else:invalidated=[];assert digest(formal)==before_hash
        tx={'floor':li,'goal':goal,'decision':decision,'chosen':chosen['name'],'aliases':chosen['aliases'],'gain_over_base':chosen.get('gain_over_base',0.),'formal_before_sha256':before_hash,'formal_after_sha256':digest(formal),'rollback_exact':decision=='Commit' or digest(formal)==before_hash,'observed_geometry_unchanged':digest(prepared['normalized_faces'])==observed_hash,'unaffected_storeys_unchanged':all(formal[i]==before[i] for i in formal if i!=li),'full_before_spaces':all_spaces(before),'full_after_spaces':all_spaces(formal),'walls_before':all_walls(before),'walls_after':all_walls(formal),'alternatives':evaluated,'invalidated':invalidated,'external_truth_access':False};records.append(tx);hypotheses+=evaluated
        graph.set(goal,'decisionState',decision);graph.set(goal,'comparisonMargin',config.get('revision_margin',.1))
        for option in evaluated:graph.set(option['graph_node'],'decisionState','Committed' if option is chosen else option['decision'])
        assert tx['rollback_exact'] and tx['observed_geometry_unchanged'] and tx['unaffected_storeys_unchanged']
    state,audit,graph=assemble(all_spaces(formal),face_view(formal),graph);cs=all_walls(formal)
    for i,c in enumerate(cs):c['id']=i
    graph.save(out/'final_graph');record={'method':'V6-Selective','state':state,'engineering':audit,'candidates':cs,'selected':list(range(len(cs))),'transactions':records,'hypotheses':hypotheses,'evidence_queries':context.queries,'evidence_events':context.events,'operation_count':len(records)+context.queries,'hypothesis_count':len(hypotheses),'seconds':time.perf_counter()-start,'direct_proposal_available':new is not None,'mixed_alternative_available':alternative is not None,'comparison':'same V6 observed-only context/evidence scale for every competitor, including H0 and actual Frozen-V5.1 Hbase'};dump(out/'inference.json',record);return record
