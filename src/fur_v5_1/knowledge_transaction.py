"""Temporary structural proposals, typed validators, and reversible decisions."""
import copy
import numpy as np
from shapely.geometry import shape
from shapely.ops import unary_union
from fur_v3.candidates import line,coverage
from fur.io import vertical,wall_line
from .canonical import finish
from .engineering import digest

def goal_validation(goal,before,after,chosen,candidates,faces,engineering=None):
    typ=goal['type'];target=shape(goal['region']);selected=[candidates[i] for i in chosen.get('selected',[])];new=unary_union([line(c) for c in selected]);bounds=unary_union([shape(s['polygon']).boundary for s in after])
    physical=unary_union([wall_line(f) for f in faces if f['category']==0 and vertical(f) and min(v[2] for v in f['vertices'])>=goal['z0']-.025 and max(v[2] for v in f['vertices'])<=goal['z1']+.025])
    if typ=='GeometricConnection':
        residual=1-coverage(target,physical,.025) if target.length else 1.
        return {'validator':'GeometricConnectionValidator','completed':residual<=.02,'residual':max(0.,residual),'criterion':'specified gap has supported geometric coverage >= .98'}
    if typ=='StructuralHypothesis':
        success=(bool(selected) or coverage(target,physical)>.9) and len(after)>goal.get('initial_space_count',len(before))
        return {'validator':'StructuralHypothesisValidator','completed':success,'residual':0. if success else 1.,'criterion':'evidence-supported competing structure survives validation; otherwise uncertainty retained'}
    if typ=='SpatialSeparation':
        realized=sum(chosen.get('realized',{}).values());length=sum(c['length'] for c in selected);success=len(after)>len(before) and realized>=.98*length and length>0
        return {'validator':'SpatialSeparationValidator','completed':success,'residual':max(0.,1-realized/max(length,1e-9)),'criterion':'supported selected separator is realized in the actual space partition'}
    if typ=='EngineeringRelation':
        values=[min(coverage(wall_line(f),physical),coverage(wall_line(f),bounds)) for f in faces if f['id'] in goal.get('opening_ids',[])]
        residual=1-min(values,default=0.)
        return {'validator':'EngineeringRelationValidator','completed':bool(values) and residual<=.1,'residual':residual,'criterion':'each specified opening has a geometric physical host and compatible space boundary'}
    if typ=='DomainCompatibility':
        union=unary_union([shape(s['polygon']) for s in after]);residual=target.symmetric_difference(union).area/max(target.area,1e-9)
        return {'validator':'DomainCompatibilityValidator','completed':residual<.005,'residual':residual,'criterion':'space domain agrees with observed supported domain; no wall-existence conclusion'}
    if typ=='ComputationalAdmissibility':
        ok=bool(engineering and engineering['geometry']['valid'] and engineering['semantic']['conforms'])
        accepted=bool(engineering and engineering.get('solver_accepted'))
        return {'validator':'ComputationalAdmissibilityValidator','completed':ok and accepted,'prechecks_passed':ok,'residual':0. if ok and accepted else .5 if ok else 1.,'criterion':'prechecks plus actual acceptance by the specified solver; prechecks alone remain partial'}
    raise KeyError(typ)

def validate(goal,before,proposed,candidates,chosen,probabilities,faces,config,outside=()):
    # Validate the proposed partition together with preserved spaces in the
    # affected storey. Typed goal completion still uses its own local scope.
    combined_before=list(outside)+before;combined_proposed=list(outside)+proposed
    oldbounds=unary_union([shape(s['polygon']).boundary for s in combined_before]);newbounds=unary_union([shape(s['polygon']).boundary for s in combined_proposed]);selected=chosen.get('selected',[])
    observed=unary_union([wall_line(f) for f in faces if f['category']==0 and vertical(f) and min(v[2] for v in f['vertices'])>=min((s['z0'] for s in proposed),default=0)-.025 and max(v[2] for v in f['vertices'])<=max((s['z1'] for s in proposed),default=0)+.025])
    preservation=coverage(observed,newbounds)>=coverage(observed,oldbounds)-.002
    overlap=sum(shape(a['polygon']).intersection(shape(b['polygon'])).area for i,a in enumerate(combined_proposed) for b in combined_proposed[i+1:] if min(a['z1'],b['z1'])>max(a['z0'],b['z0'])+.001)
    spatial=bool(proposed) and overlap<1e-6 and all(shape(s['polygon']).is_valid and s['area']>=config['minimum_space_area'] for s in proposed)
    relevance=not selected or all(coverage(line(candidates[i]),shape(goal['region']),.04)>=config['minimum_target_overlap'] for i in selected)
    evidence=not selected or (min(probabilities[i] for i in selected)>=config['minimum_piece_probability'] and
        np.average([probabilities[i] for i in selected],weights=[candidates[i]['length'] for i in selected])>=config['evidence_threshold'])
    engineering=None;error=None
    try:_,engineering=finish(combined_proposed,faces)
    except Exception as exc:error=repr(exc)
    semantic=bool(engineering and engineering['semantic']['conforms']);computational=bool(engineering and engineering['geometry']['valid'])
    typed=goal_validation(goal,before,proposed,chosen,candidates,faces,engineering)
    return {'TargetRelevance':relevance,'EvidenceConsistency':bool(evidence),'ObservationPreservation':bool(preservation),
        'SpatialConsistency':spatial,'EngineeringConsistency':semantic,'ComputationalAdmissibility':computational,
        'typed_goal_validation':typed,'overlap_m2':overlap,'canonical_error':error,'preserved_spaces_in_validation':len(outside),
        'geometry_checks':engineering['geometry'] if engineering else None,'semantic_checks':engineering['semantic'] if engineering else None}

def decide(graph,goal,before,proposed,selected_before,candidates,search,probabilities,faces,config,index,policy='Transactional',outside=()):
    prefix=goal['id']+':transaction:'+str(index);snapshot={'spaces':before,'selected_walls':selected_before};before_hash=digest(snapshot)
    formal_names=[n for n in graph.names('KnowledgeAssertion') if n.startswith('formal:')]
    formal_state={n:{'state':graph.state(n),'geometryRef':graph.get(n,'geometryRef'),'geometryVersion':graph.get(n,'geometryVersion')} for n in formal_names}
    chosen=search['chosen'];checks=validate(goal,before,proposed,candidates,chosen,probabilities,faces,config,outside)
    hard=all(checks[k] for k in ['TargetRelevance','ObservationPreservation','SpatialConsistency','EngineeringConsistency','ComputationalAdmissibility'])
    supported=checks['EvidenceConsistency'] and search['evidence_gain_over_H0']>=config['acceptance_margin'] and search['competition_margin']>=config['competition_margin']
    domain=goal['type']=='DomainCompatibility' and checks['typed_goal_validation']['completed'] and bool(goal.get('domain_changes') or len(proposed)>len(before))
    if policy in ['Unconditional','Validation-only']:decision='Commit'
    elif policy=='TopologyGeometric':decision='Commit' if all(checks[k] for k in ['ObservationPreservation','SpatialConsistency','EngineeringConsistency','ComputationalAdmissibility']) and search['evidence_gain_over_H0']>0 else 'Rollback'
    elif policy=='EvidenceOnly':decision='Commit' if hard and checks['EvidenceConsistency'] and search['evidence_gain_over_H0']>0 else 'Rollback'
    elif policy=='Without-Revision':decision='RetainAlternative'
    elif not hard or not checks['EvidenceConsistency']:decision='Rollback'
    elif domain or (supported and (checks['typed_goal_validation']['completed'] or (goal['type']=='GeometricConnection' and checks['typed_goal_validation']['residual']<goal.get('residual',1.)-.02))):decision='Commit'
    else:decision='RetainAlternative'
    graph.node(prefix,'KnowledgeAssertion','Inferred',decisionState=decision,formalBeforeHash=before_hash,policy=policy)
    graph.node(prefix+':validation','ValidationResult','Verified' if hard and checks['EvidenceConsistency'] else 'Conflicting',checks=checks)
    graph.node(prefix+':hypothesis','KnowledgeAssertion','Inferred',evidenceState='Supported' if supported else 'Ambiguous',topologyState='PotentialPartition',hypothesis=chosen)
    graph.attach(prefix+':hypothesis',{'spaces':proposed,'selected_candidates':[candidates[i] for i in chosen.get('selected',[])]})
    graph.link(prefix+':hypothesis','targets',goal['id']);graph.link(prefix+':hypothesis','verifiedBy',prefix+':validation');graph.link(prefix,'decides',prefix+':hypothesis');graph.link(goal['id'],'verifiedBy',prefix+':validation')
    graph.link(prefix+':validation','satisfiesWhen',goal['id']);graph.link(prefix,'dependsOn',prefix+':validation')
    unchanged={n:{'state':graph.state(n),'geometryRef':graph.get(n,'geometryRef'),'geometryVersion':graph.get(n,'geometryVersion')} for n in formal_names}==formal_state
    # No proposed state is installed before validation. A rejected transaction
    # therefore restores all formal entities/versions by retaining this snapshot.
    assert unchanged,'Temporary validation modified formal dependency state'
    return {'id':prefix,'goal':goal['id'],'decision':decision,'policy':policy,'validation':checks,'formal_before_hash':before_hash,
        'formal_dependencies_unchanged_during_validation':unchanged,'before_spaces':copy.deepcopy(before),'proposed_spaces':copy.deepcopy(proposed),
        'selected_before':copy.deepcopy(selected_before),'proposed_walls':[copy.deepcopy(candidates[i]) for i in chosen.get('selected',[])],
        'evidence_gain_over_H0':search['evidence_gain_over_H0'],'competition_margin':search['competition_margin'],
        'formal_after_hash':None,'affected_scope':goal['scope'],'formal_dependency_snapshot':formal_state}
