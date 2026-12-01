"""Typed observed-only goals, distinct information axes, and explicit scopes."""
import copy
from shapely.geometry import shape,mapping,Point
from shapely.ops import unary_union
from fur_v5_r3.geometry import diagnose,domain_check
from fur_v3.candidates import line,coverage
from .candidates import query_raw
from .engineering import digest

AXES={'acquisitionState':'NotAcquired','evidenceState':'Unknown','topologyState':'NotEvaluated','engineeringState':'NotEvaluated','decisionState':'Pending'}

def register(graph,goal):
    name=goal['id'];graph.node(name,'KnowledgeGoal','Unresolved',**AXES,goalType=goal['type'],
        knowledgeTarget=goal['knowledge'],targetScope=goal['scope'],observedEvidence=goal['evidence'],
        requiredDependencies=goal['dependencies'],validator=goal['validator'],necessity=goal['necessity'],importance=goal['importance'],residual=1.)
    graph.attach(name,goal['region'])
    for i,e in enumerate(goal['evidence']):
        eid=name+':observation:'+str(i);graph.node(eid,'Evidence','Observed',description=e,correlationFamily=e.get('family','geometry'));graph.link(name,'supportedBy',eid)
    return name

def make(level,li,typ,region,evidence,anchors=(),scope=None,knowledge=None,**attrs):
    scope=scope or {'kind':'storey','index':li};identifier=f'L{li}:goal:'+digest([typ,region,scope])[:12]
    return {'id':identifier,'floor':li,'z0':level['z0'],'z1':level['z1'],'type':typ,'region':region,'scope':scope,'anchors':list(anchors),'evidence':evidence,
        'knowledge':knowledge or typ,'dependencies':['ObservedGeometry','CompatibleDomain','TargetEvidence'],
        'validator':typ+'Validator','necessity':True,'importance':1.,'status':'Unresolved','residual':1.,'completed':False,'recovered':False,'attempts':[],**attrs}

def diagnose_goals(prepared,probabilities,config,mode='Goal-conditioned'):
    all_goals=[];diagnoses=[]
    for li,l in enumerate(prepared['levels']):
        d=diagnose(l,prepared['normalized_faces'],prepared['levels'],l['initial_spaces']);info=d['information'];diagnoses.append(d)
        _,changes=domain_check(l,d);anchors=info['wall']['dangling_endpoints']
        generic={'type':'GeometricConnection','region':l['footprint'],'anchors':anchors}
        if mode in ['Always-Recovery','Availability-aware']:
            g=make(l,li,'StructuralHypothesis',l['footprint'],[{'family':'geometry','reason':'experimental broad recovery control'}],anchors,
                broad_control=True,necessity=False);all_goals.append(g);continue
        if changes or info['spatial']['coverage']<.98:
            all_goals.append(make(l,li,'DomainCompatibility',l['footprint'],[{'family':'horizontal','domain_gaps':changes,'CCR_coverage':info['spatial']['coverage']}],anchors,domain_changes=changes))
        if anchors:
            raw=query_raw(l,prepared['normalized_faces'],prepared['levels'],'continuity',generic)
            gap=unary_union([g for g,_,_ in raw]);obs=unary_union([shape(g) for g in l['observed_lines']])
            gap=gap.difference(obs.buffer(.001,cap_style=2))
            if not gap.is_empty and gap.length>.04:
                all_goals.append(make(l,li,'GeometricConnection',mapping(gap),[{'family':'connection','dangling_endpoints':anchors}],anchors,
                    target_length_m=gap.length,importance=min(2.,1+gap.length/max(shape(l['footprint']).length,1))))
        # A fully missing internal wall can still be suggested by slab/cross/host
        # evidence; dangling endpoints are not a necessary condition.
        candidates=[prepared['candidates'][i] for i in l['candidate_ids']]
        credible=[c for c in candidates if probabilities[c['id']]>=config['structural_seed_probability'] and
            max(c['features']['dual_seam'],c['features']['actual_continuity'],c['features']['cross_reliable'],c['features']['opening_support'])>=.5]
        for s in l['initial_spaces']:
            p=shape(s['polygon']);inside=[c for c in credible if p.buffer(.001).covers(line(c).interpolate(.5,normalized=True)) and coverage(line(c),p.boundary)<.5]
            if not inside:continue
            target=unary_union([line(c) for c in inside]);ev=[{'family':family,'candidate_ids':[c['id'] for c in inside if c['evidence_families'].get(family,0)>.2]} for family in ['horizontal','connection','cross','opening']]
            ev=[e for e in ev if e['candidate_ids']]
            all_goals.append(make(l,li,'StructuralHypothesis',mapping(target),ev,anchors,
                scope={'kind':'initial_space','index':li,'space_id':s['id'],'polygon':s['polygon']},seed_candidates=[c['id'] for c in inside],
                initial_space_count=1,
                importance=max(.1,min(1.,p.area/max(shape(l['footprint']).area,1e-9)))))
        if info['opening']['unhosted']:
            from fur.io import wall_line
            openings=[f for f in prepared['normalized_faces'] if f['id'] in info['opening']['unhosted']]
            target=unary_union([wall_line(f) for f in openings])
            all_goals.append(make(l,li,'EngineeringRelation',mapping(target),[{'family':'opening','opening_ids':info['opening']['unhosted']}],anchors,opening_ids=info['opening']['unhosted']))
        # The lack of an observed defect is not proof that a partition is absent.
        d['epistemic_limit']='Unobserved interior partitions remain unknown; absence of a goal is not a proof of unique structure.'
    return all_goals,diagnoses

def applicability(goal,kind,diagnosis,mode='Goal-conditioned'):
    d=diagnosis['information'];available={'horizontal':d['horizontal']['seam_length']>.1,'cross':d['cross_storey']['state']!='Unresolved',
        'continuity':d['wall']['length']>.1,'opening':d['opening']['count']>0,'domain':True,'canonical':True}
    necessary=goal.get('necessity',True)
    applicable={'horizontal':available['horizontal'] and goal['type'] not in ['ComputationalAdmissibility'],
        'cross':available['cross'] and d['cross_storey']['layout_similarity']>=.7 and goal['type'] in ['GeometricConnection','StructuralHypothesis','SpatialSeparation'],
        'continuity':bool(goal.get('anchors')) and goal['type'] in ['GeometricConnection','SpatialSeparation','StructuralHypothesis'],
        'opening':bool(goal.get('opening_ids')),'domain':goal['type']=='DomainCompatibility','canonical':goal['type']=='ComputationalAdmissibility'}
    enabled=True if mode=='Always-Recovery' else available[kind] if mode=='Availability-aware' else applicable[kind] and necessary
    return {'Availability':bool(available[kind]),'Necessity':bool(necessary),'Applicability':bool(applicable[kind]),'enabled':bool(enabled),
        'Reliability':float({'horizontal':min(1,d['horizontal']['seam_length']/10),'cross':d['cross_storey']['layout_similarity'],'continuity':min(1,len(goal.get('anchors',[]))/2),'opening':min(1,len(goal.get('opening_ids',[]))),'domain':1,'canonical':1}[kind]),
        'Validity':'requires post-operation validation'}
