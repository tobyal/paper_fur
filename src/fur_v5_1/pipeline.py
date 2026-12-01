"""Goal-conditioned inference; its arguments contain observed geometry only."""
import copy,time
from pathlib import Path
from collections import defaultdict
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
from fur.io import dump,vertical,wall_line
from fur_v2.common.geometry import add_walls,parts
from fur_v3.candidates import line,coverage
from fur_v5_r3.geometry import domain_check
from fur_v5_r3.knowledge_graph import KnowledgeGraph
from .cell_view import build,partition,spaces,complete_segments
from .candidates import node_pool,query_raw
from .evidence import predict
from .engineering import assemble,digest
from .canonical import finish as canonical_finish
from .knowledge_goals import diagnose_goals,register,make
from .dependency_reasoner import Reasoner
from .hypotheses import search
from .knowledge_transaction import decide,goal_validation

DEFAULT={'operation_budget':48,'hypothesis_budget':192,'max_dependency_depth':12,'max_goals_per_floor':12,
    'structural_seed_probability':.5,'topology_seed_support':.5,'cut_budget':12,'gap_distance':8.,
    'evidence_threshold':.6,'minimum_piece_probability':.15,'minimum_target_overlap':.25,
    'minimum_space_area':.1,'acceptance_margin':.25,'competition_margin':.15,'preservation_weight':.5,
    'modification_weight':.04,'search_rounds':2,'beam_width':4,'recomputation_cost':1.,'seed':5151}

def wallkey(c):return digest([round(c['z0'],5),round(c['z1'],5),sorted([c['a'],c['b']])])

def run(prepared,model,config,out,method='RAEK-V5.1',intervention=None):
    start=time.perf_counter();config={**DEFAULT,**config,'evidence_threshold':model['threshold']};out=Path(out);out.mkdir(parents=True,exist_ok=True)
    faces=copy.deepcopy(prepared['normalized_faces']);levels=copy.deepcopy(prepared['levels']);graph=KnowledgeGraph(digest(faces)[:16]);formal={};selected=defaultdict(list);pools={};history=[];transactions=[];routes=[];goals=[];used_hypotheses=defaultdict(int);seen_geometry={}
    mode={'Without-Need':'Always-Recovery','Without-Goal':'Without-Goal','Fixed-Workflow':'Fixed-Workflow','Flat-Goal-aware':'Flat-Goal-aware',
        'Forward-Dependency':'Forward-Dependency','Backward-Dependency':'Backward-Dependency','Always-Recovery':'Always-Recovery',
        'Availability-aware':'Availability-aware','Need-aware':'Without-Goal'}.get(method,'Goal-conditioned')
    policy={'Without-Transaction':'Unconditional','Unconditional-Update':'Unconditional','Validation-only':'Validation-only',
        'Topology-guided-Acquisition':'TopologyGeometric','Evidence-constrained-Acquisition':'EvidenceOnly'}.get(method,'Transactional')
    if method=='Topology-guided-Acquisition':config={**config,'topology_seed_source':'probability'}
    selection_mode=method if method in ['Without-Topology','Independent-Selection','Fixed-pool-Joint','Topology-guided-Acquisition'] else 'Full'
    for li,l in enumerate(levels):
        initial=copy.deepcopy(l['initial_spaces']);domain=shape(l['footprint']);covered=unary_union([shape(s['polygon']) for s in initial]);ratio=covered.intersection(domain).area/max(domain.area,1e-9)
        if ratio>=.98 and initial:formal[li]=initial;route='preserve_initial_CCR'
        else:
            empty={**l,'candidate_ids':[]};a=build(empty,[]);formal[li]=spaces(a,partition(a,[])['labels'],f'initial_cell_{li}');route='storey_Cell_for_incomplete_CCR_domain'
        routes.append({'floor':li,'route':route,'scope':'storey','initial_CCR_coverage':ratio,'physical_walls_added':0})
        pools[li]=[copy.deepcopy(prepared['candidates'][i]) for i in l['candidate_ids']]
        for c in pools[li]:seen_geometry[wallkey(c)]=c
        for name,geometry in [('walls',[]),('spaces',formal[li]),('domain',l['footprint']),('boundaries',[]),('hosts',[]),('bem',{})]:
            n=f'formal:L{li}:{name}';graph.node(n,'KnowledgeAssertion','Inferred',decisionState='Committed');graph.attach(n,geometry)
        for a,b in [('spaces','walls'),('boundaries','spaces'),('hosts','boundaries'),('bem','boundaries'),('bem','hosts')]:graph.link(f'formal:L{li}:{a}','dependsOn',f'formal:L{li}:{b}')
        if li:
            graph.link(f'formal:L{li}:boundaries','dependsOn',f'formal:L{li-1}:spaces');graph.link(f'formal:L{li-1}:boundaries','dependsOn',f'formal:L{li}:spaces')
        graph.node(f'L{li}:unobserved_structure','KnowledgeAssertion','Unresolved',evidenceState='Unknown',decisionState='PreserveCurrent',
            statement='No observed defect does not establish that all interior partitions are observable.')
    def all_spaces():return [s for li in sorted(formal) for s in formal[li]]
    def physical_faces(extra=()):
        values={wallkey(c):c for li in selected for c in selected[li]}
        values.update({wallkey(c):c for c in extra});result=copy.deepcopy(faces)
        for key,c in values.items():
            wall=add_walls([],[c])
            if wall:wall[0]['id']='v3_v51_'+key[:20];result+=wall
        return result
    observed_hash=digest(faces)
    try:
        initial_state,initial_audit,graph=assemble(all_spaces(),physical_faces(),graph);graph.save(out/'initial_graph')
        dump(out/'initial_state.json',initial_state);dump(out/'initial_engineering.json',initial_audit)
    except Exception as exc:
        initial_state={'spaces':all_spaces(),'faces':physical_faces()};initial_audit={'error':repr(exc)};dump(out/'initial_failure.json',initial_audit)
    goal_input=copy.deepcopy(prepared);goal_input['initial_spaces']=copy.deepcopy(all_spaces())
    for li,l in enumerate(goal_input['levels']):
        l['initial_spaces']=copy.deepcopy(formal[li]);obs=unary_union([shape(w) for w in l['observed_lines']]);l['initial_reliability']={s['id']:coverage(shape(s['polygon']).boundary,obs) for s in formal[li]}
    pp=predict(prepared['candidates'],model);goals,diagnoses=diagnose_goals(goal_input,pp,config,mode)
    for goal in goals:
        register(graph,goal);goal['residual']=1.
    # Preserve all diagnosed goals in RDF; a finite budget may leave some unrun.
    active=[]
    for li in range(len(levels)):
        local=[g for g in goals if g['floor']==li];active+=sorted(local,key=lambda g:(-g['importance'],g['id']))[:config['max_goals_per_floor']]
        for g in local:
            if g not in active:g['status']='DeferredByGoalBudget';graph.set(g['id'],'decisionState','Deferred')
        if not local:
            history.append({'goal':None,'floor':li,'route':'preserve_CCR_or_observed_Cell','hypotheses':[{'id':'H0','selected':[],'score':0.,'space_count':len(formal[li])}],
                'chosen':'H0','evaluated_hypotheses':1,'reason':'no observable recovery need; unknown structure assertion retained'})
    def scope(goal):
        li=goal['floor'];l=copy.deepcopy(levels[li]);current=formal[li];region=shape(goal['scope'].get('polygon',l['footprint']));kind=goal['scope']['kind']
        if kind=='initial_space' and any(shape(s['polygon']).intersection(region).area>.001 and shape(s['polygon']).difference(region).area>.001 for s in current):
            region=shape(l['footprint']);kind='storey';goal['actual_scope']={'kind':'storey','reason':'bounded initial-space interface no longer matches formal partition'}
        else:goal['actual_scope']=goal['scope']
        # A storey transaction replaces the complete storey, even when its
        # observed domain has holes or an old space's representative point lies
        # outside that domain. Retaining such a space caused B0 overlaps.
        before=list(current) if kind=='storey' else [s for s in current if region.buffer(.001).covers(shape(s['polygon']).representative_point())]
        outside=[s for s in current if s not in before]
        l['footprint']=mapping(region);lines=[shape(g) for g in l['observed_lines']]+[line(c) for c in selected[li]]
        if kind=='initial_space':lines.append(region.boundary)
        l['observed_lines']=[mapping(g) for w in lines for g in complete_segments(w.intersection(region))]
        l['initial_spaces']=before;obs=unary_union([shape(g) for g in levels[li]['observed_lines']]);l['initial_reliability']={s['id']:coverage(shape(s['polygon']).boundary,obs) for s in before}
        l['constraint_provenance']='observed walls + committed walls + protected scope interface; protected interfaces are not new observed wall evidence'
        return l,before,outside
    def frame(goal):
        l,before,outside=scope(goal);target=shape(goal['region'])
        cs=node_pool(l,pools[goal['floor']],faces,levels,target=goal)
        if not goal.get('broad_control') and mode not in ['Without-Goal','Always-Recovery','Availability-aware'] and method!='Topology-guided-Acquisition':
            cs=[c for c in cs if coverage(line(c),target,.04)>=config['minimum_target_overlap']]
        for i,c in enumerate(cs):c['id']=i;seen_geometry[wallkey(c)]=copy.deepcopy(c)
        l['candidate_ids']=list(range(len(cs)));return l,before,outside,cs
    def version(goal):return digest([levels[goal['floor']]['footprint'],[wallkey(c) for c in pools[goal['floor']]],formal[goal['floor']],selected[goal['floor']]])
    def evaluate_goal(goal,execution,initial=False):
        li=goal['floor']
        if used_hypotheses[li]>=config['hypothesis_budget'] or (goal['type']=='DomainCompatibility' and used_hypotheses[li]+2>config['hypothesis_budget']):
            goal['status']='UnresolvedHypothesisBudget';graph.set(goal['id'],'budgetExhausted',True)
            if goal['type']=='DomainCompatibility':levels[li]['footprint']=graph.geom(f'formal:L{li}:domain');levels[li]['domain_revision']=0
            if holder.get('reasoner'):holder['reasoner'].completed[goal['id']]='hypothesis budget exhausted; goal remains unresolved'
            return
        l,before,outside,cs=frame(goal);goal.setdefault('initial_space_count',len(before));probs=predict(cs,model);prefix=goal['id']+':view:'+str(len(history))+':'
        for c,p in zip(cs,probs):
            name=prefix+'candidate:'+str(c['id']);eid=name+':evidence';graph.node(name,'Entity','Inferred',entityType='CandidateWall',evidenceState='Supported' if p>=model['threshold'] else 'Ambiguous',probability=p,decisionState='Uncommitted');graph.attach(name,c)
            graph.node(eid,'Evidence','Observed',features=c['features'],families=c['evidence_families'],correlationPolicy=c['correlation_policy'],proofs=c.get('proofs',[]));graph.link(name,'supportedBy',eid);graph.link(eid,'generatedBy',execution);graph.link(name,'targets',goal['id'])
        remaining=max(1,config['hypothesis_budget']-used_hypotheses[li]);budget=min(remaining,config.get('hypotheses_per_assessment',32))
        if goal['type']=='DomainCompatibility':
            if goal.get('domain_changes') and not levels[li].get('domain_revision'):
                goal['status']='RequiresDomainEvidence';history.append({'goal':goal['id'],'floor':li,'execution':execution,'scope':goal['actual_scope'],
                    'hypotheses':[{'id':'H0','selected':[],'score':0.}],'chosen':'H0','evaluated_hypotheses':1,'reason':'supported domain correction requires its acquisition operation'});return
            a=build({**l,'candidate_ids':[]},[]);proposed=spaces(a,partition(a,[])['labels'],prefix.replace(':','_'));typed=goal_validation(goal,before,proposed,{'selected':[]},[],physical_faces())
            if digest(before)==digest(proposed) or (not goal.get('domain_changes') and typed['completed'] and unary_union([shape(s['polygon']) for s in before]).symmetric_difference(shape(l['footprint'])).area<.001):
                goal.update(completed=True,recovered=False,status='SatisfiedByInitialDomain',residual=typed['residual']);graph.set(goal['id'],'goalValidation',typed);graph.set(goal['id'],'goalCompleted',True);return
            result={'arrangement':a,'topology':{'groups':[],'gaps':[]},'hypotheses':[{'id':'H0','selected':[],'score':0.},{'id':'DomainCompatibility','selected':[],'score':0.}],
                'chosen':{'id':'DomainCompatibility','selected':[],'score':0.},'proposed_spaces':proposed,'evidence_gain_over_H0':0.,'competition_margin':0.,'evaluated_hypotheses':2}
        else:result=search(l,cs,probs,goal,graph,prefix,config,budget,selection_mode)
        used_hypotheses[li]+=result['evaluated_hypotheses'];history.append({'goal':goal['id'],'floor':li,'execution':execution,'scope':goal['actual_scope'],**result,'probabilities':probs,'candidates':cs})
        graph.set(goal['id'],'lastHypothesisView',prefix);graph.set(goal['id'],'topologyState','Evaluated');graph.set(goal['id'],'acquisitionState','Assessed')
        for gap in result['topology'].get('gaps',[]):
            if sum(g['floor']==li for g in active)>=config['max_goals_per_floor']:break
            geometry=shape(gap['geometry']);anchor=shape(gap['evidence']['anchor']);new=make(l,li,'SpatialSeparation',gap['geometry'],[{'family':'connection','anchor':gap['evidence']['anchor']}],list(anchor.coords),scope=goal['scope'],parent_goal=goal['id'],importance=gap['importance'])
            if any(g['id']==new['id'] for g in goals):continue
            goals.append(new);active.append(new);register(graph,new);graph.link(gap['separator'],'dependsOn',new['id']);graph.link(goal['id'],'dependsOn',new['id'])
            if holder.get('reasoner'):holder['reasoner'].register_goal(new)
        chosen=result['chosen'];proposed=result['proposed_spaces']
        if proposed is None:
            goal['status']='Ambiguous';graph.set(goal['id'],'evidenceState','Ambiguous');graph.set(goal['id'],'decisionState','PreserveCurrent')
            current=goal_validation(goal,before,before,{'selected':[]},cs,physical_faces())
            goal['residual']=current['residual'];graph.set(goal['id'],'residual',current['residual'])
            if current['completed']:goal.update(completed=True,recovered=True,status='SatisfiedByCommittedKnowledge')
            elif current['residual']<.98 and goal.get('recovered'):goal['status']='PartiallySatisfied'
            return
        # Keep identity and exact geometry of unaffected spaces within the scope.
        for s in proposed:
            p=shape(s['polygon']);same=next((b for b in before if p.symmetric_difference(shape(b['polygon'])).area<1e-7),None)
            if same:s.update(copy.deepcopy(same))
            else:s['id']='s51_'+digest([s['polygon'],s['z0'],s['z1']])[:20]
        extra=[cs[i] for i in chosen.get('selected',[])];proposed_faces=physical_faces(extra)
        transaction=decide(graph,goal,before,proposed,selected[li],cs,result,probs,proposed_faces,config,len(transactions),policy,outside=outside)
        transaction['full_before_spaces']=copy.deepcopy(all_spaces());transaction['full_proposed_spaces']=[copy.deepcopy(s) for k in formal for s in (outside+proposed if k==li else formal[k])]
        transaction['formal_walls_before']=[copy.deepcopy(c) for k in selected for c in selected[k]];transaction['formal_walls_proposed']=transaction['formal_walls_before']+copy.deepcopy(extra)
        transaction['affected_scope']=copy.deepcopy(goal['actual_scope'])
        graph.link(transaction['id']+':hypothesis','generatedBy',execution)
        for c in extra:graph.link(transaction['id']+':hypothesis','supportedBy',prefix+'candidate:'+str(c['id'])+':evidence')
        unaffected={s['id']:copy.deepcopy(s) for k in formal for s in formal[k] if k!=li or s in outside}
        if transaction['decision']=='Commit':
            formal[li]=outside+proposed;merged={wallkey(c):c for c in selected[li]+extra};selected[li]=list(merged.values())
            reason=transaction['id']+':committed_change';invalidated=graph.invalidate(f'formal:L{li}:walls',reason);graph.state(reason,'Verified','accepted_structural_change')
            for name,geom in [('walls',selected[li]),('spaces',formal[li]),('domain',levels[li]['footprint'])]:graph.attach(f'formal:L{li}:{name}',geom);graph.state(f'formal:L{li}:{name}','Inferred',transaction['id'])
            typed=transaction['validation']['typed_goal_validation'];goal.update(completed=typed['completed'],recovered=True,residual=typed['residual'],status='Satisfied' if typed['completed'] else 'PartiallySatisfied');transaction['invalidated']=invalidated
        else:
            transaction['invalidated']=[];goal['status']='PartiallySatisfied' if goal.get('recovered') and goal.get('residual',1)<.98 else 'Ambiguous' if transaction['decision']=='RetainAlternative' else 'Unresolved'
            if goal['type']=='DomainCompatibility':
                levels[li]['footprint']=graph.geom(f'formal:L{li}:domain');levels[li]['domain_revision']=0
        after=formal[li] if goal['actual_scope']['kind']=='storey' else [s for s in formal[li] if s not in outside]
        transaction['formal_after_hash']=digest({'spaces':after,'selected_walls':selected[li]})
        transaction['rollback_exact']=transaction['decision']=='Commit' or transaction['formal_after_hash']==transaction['formal_before_hash']
        transaction['unaffected_spaces_unchanged']=all(any(s==old for s in all_spaces()) for old in unaffected.values())
        transaction['observed_faces_unchanged']=digest(faces)==observed_hash
        assert transaction['rollback_exact'] and transaction['unaffected_spaces_unchanged'] and transaction['observed_faces_unchanged']
        transactions.append(transaction);graph.set(goal['id'],'residual',goal['residual']);graph.set(goal['id'],'goalCompleted',goal['completed']);graph.set(goal['id'],'decisionState',transaction['decision'])
        graph.set(goal['id'],'evidenceState','Supported' if transaction['decision']=='Commit' else 'Ambiguous')
        graph.state(goal['id'],'Verified' if goal['completed'] else 'Supported' if goal.get('recovered') else 'Unresolved','typed_goal_validation')
    def execute(goal,kind):
        li=goal['floor'];l=levels[li];broad=mode in ['Always-Recovery','Availability-aware','Without-Goal'] or method=='Topology-guided-Acquisition';target={**goal,'region':l['footprint']} if broad else goal
        if kind.startswith('validate_'):
            op=kind.removeprefix('validate_');ready=goal['id']+':ready:'+op
            if op=='domain':
                updated,changes=domain_check(l,diagnoses[li]);graph.attach(ready,{'level':updated,'changes':changes});valid=True
            elif op=='canonical':graph.attach(ready,{'scope':goal['scope']});valid=True
            else:
                raw=query_raw(l,faces,levels,op,target,all_anchors=mode in ['Always-Recovery','Availability-aware']);graph.attach(ready,[{'geometry':mapping(g),'source':s,'proof':p} for g,s,p in raw]);valid=bool(raw)
            return {'execution_succeeded':True,'valid':valid,'evidence_acquired':False,'kind':op,'scope':goal['scope'],'fact':'observed query applicability verified; no wall committed'}
        ready=goal['id']+':ready:'+kind
        if not graph.get(ready,'geometryRef'):return {'execution_succeeded':False,'reason':'required derived knowledge was not acquired','new_candidates':0}
        data=graph.geom(ready)
        if kind=='canonical':
            # Broad controls intentionally allow this otherwise inapplicable
            # operation. Execute its real check rather than treating the scope
            # dictionary as a list of candidate geometries (B0 adapter error).
            _,check=canonical_finish(all_spaces(),physical_faces())
            valid=check['geometry']['valid'] and check['semantic']['conforms']
            return {'execution_succeeded':True,'evidence_acquired':bool(valid),'new_candidates':0,
                'computational_precheck':check['geometry'],'semantic_precheck':check['semantic'],
                'actual_solver_executed':False,'formal_invalidation_on_acquisition':False}
        if kind=='domain':
            levels[li]=data['level'];levels[li]['domain_revision']=levels[li].get('domain_revision',0)+1;levels[li]['domain_version']=levels[li]['domain_revision'];goal['domain_changes']=data['changes'];goal['region']=levels[li]['footprint'];pools[li]=node_pool(levels[li],pools[li],faces,levels,target=goal)
            return {'execution_succeeded':True,'evidence_acquired':bool(data['changes']),'new_candidates':0,'domain_changes':data['changes'],'temporary_domain_only':True}
        raw=[(shape(r['geometry']),r['source'],r['proof']) for r in data];old=unary_union([line(c) for c in pools[li]]);fresh=node_pool(l,pools[li],faces,levels,raw,target)
        novel=[c for c in fresh if coverage(line(c),old,.001)<.98];pools[li]=fresh
        for c in fresh:seen_geometry[wallkey(c)]=copy.deepcopy(c)
        return {'execution_succeeded':True,'evidence_acquired':bool(raw),'new_candidates':len(novel),'new_candidate_length_m':sum(c['length'] for c in novel),
            'pool_size':len(fresh),'scope':goal['scope'],'queried_geometries':len(raw),'formal_invalidation_on_acquisition':False}
    def after(goal,result,execution):
        evaluate_goal(goal,execution)
        if holder.get('reasoner'):holder['reasoner'].spent+=config['recomputation_cost']
    def exhausted(goal):
        if not goal['completed']:
            if goal['type']=='StructuralHypothesis':goal['status']='Ambiguous'
            graph.set(goal['id'],'goalCompleted',False);graph.set(goal['id'],'knowledgeOutcome',goal['status']);graph.set(goal['id'],'decisionState','UnresolvedOrAlternative')
    holder={}
    for goal in list(active):
        execution=goal['id']+':initial_assessment';graph.node(execution,'OperationExecution','Verified',executionState='Executed',operationKind='AssessInitialEvidence')
        evaluate_goal(goal,execution,True)
    reasoner=Reasoner(graph,active,diagnoses,{**config,'operation_budget':config['operation_budget']*max(1,len(levels))},
        {'version':version,'execute':execute,'after':after,'exhausted':exhausted},mode,intervention);holder['reasoner']=reasoner
    dynamic=method not in ['Independent-Selection','Fixed-pool-Joint','Separator-set-Reasoning','Without-Revision']
    reasoning=reasoner.run() if dynamic else {'records':[],'spent':0,'budget':reasoner.config['operation_budget'],'scheduler':'fixed pool','failures':[]}
    # Final typed computational goal is fulfilled by actual common engineering
    # checks. It does not claim that an annual solver run has already succeeded.
    final_spaces=all_spaces();final_faces=physical_faces();state,audit,graph=assemble(final_spaces,final_faces,graph)
    for li in formal:
        zone_ids={s['id'] for s in formal[li]};boundaries=[b for b in state['boundaries'] if b['zone'] in zone_ids];boundary_names={b['name'] for b in boundaries}
        for name,geometry in [('boundaries',boundaries),('hosts',[w for w in state['windows'] if w['surface'] in boundary_names]),('bem',{'ready_for_IDF_export':audit['geometry']['valid'],'actual_annual_engine':'not_yet_executed'})]:
            graph.attach(f'formal:L{li}:{name}',geometry);graph.state(f'formal:L{li}:{name}',('Inferred' if name=='bem' else 'Verified') if audit['geometry']['valid'] else 'Conflicting','final_common_engineering_rebuild')
    cg=make(levels[0],0,'ComputationalAdmissibility',mapping(unary_union([shape(l['footprint']) for l in levels])),[{'family':'engineering','reason':'final BEM requires canonical interfaces'}],scope={'kind':'whole_building_engineering'})
    register(graph,cg);check=goal_validation(cg,final_spaces,final_spaces,{'selected':[]},[],final_faces,audit);cg.update(completed=False,recovered=False,residual=check['residual'],status='PrechecksPassedAwaitingSolver' if check['prechecks_passed'] else 'Unresolved');goals.append(cg)
    op='final_canonical_assembly';graph.node(op,'RecoveryOperation','Verified',operationKind='CanonicalSharedInterfaces',executionState='Succeeded');graph.link(op,'targets',cg['id']);graph.node(op+':validation','ValidationResult','Verified' if check['prechecks_passed'] else 'Conflicting',semantic=audit['semantic'],geometry=audit['geometry'],annualEngineState='NotYetExecuted');graph.link(cg['id'],'verifiedBy',op+':validation');graph.link(op+':validation','satisfiesWhen',cg['id'])
    graph.set(cg['id'],'engineeringState','PrechecksPassedAwaitingSolver' if check['prechecks_passed'] else 'Invalid');graph.set(cg['id'],'goalCompleted',False)
    graph.save(out/'final_graph');all_candidates=list(seen_geometry.values());lookup={wallkey(c):i for i,c in enumerate(all_candidates)}
    for i,c in enumerate(all_candidates):c['id']=i
    ids=[lookup[wallkey(c)] for li in selected for c in selected[li]]
    record={'method':method,'state':state,'engineering':audit,'initial_engineering':initial_audit,'initial_routes':routes,'selected':ids,'candidates':all_candidates,
        'goals':goals,'transactions':transactions,'inference':{'assessments':history,'reasoning':reasoning,'hypotheses_used_per_storey':dict(used_hypotheses)},
        'operation_count':len(reasoning['records'])+len(history)+2,'hypothesis_count':sum(h['evaluated_hypotheses'] for h in history),
        'new_candidates':len(set(seen_geometry)-{wallkey(c) for c in prepared['candidates']}),'seconds':time.perf_counter()-start,
        'intervention':intervention,'geometry_authority':'final_graph RDF; architecture and numerical thermal spaces separately versioned',
        'locality_contract':'physical partitions updated at declared storey or initial-space scope; final canonical interfaces rebuilt for the building'}
    dump(out/'inference.json',record);return record
