"""Actual nonmonotone subset enumeration and budgeted AND/OR goal queries."""
import time,itertools,copy
from shapely.geometry import shape
from fur_v5_1.cell_view import build,partition
from fur_v6.evidence_graph import aggregate,key,EvidenceGraph
from fur_v6.evidence_semantics import EvidenceContext
from .information_intervention import FAMILIES
from .paper_pipeline import probabilities

def acceptance(prepared,goal,model,records,allowed,arrangement):
    ids=goal['candidate_ids'];vectors=[aggregate([r for r in records.get(i,[]) if r['applicable'] and r['family'] in allowed],prepared['candidates'][i]['length']) for i in ids]
    ps=probabilities(prepared,model,allowed,vectors,ids)
    supported=[i for i,p,v in zip(ids,ps,vectors) if p>=model['threshold'] and max(v.get(f,0.) for f in FAMILIES)>=.5 and v.get('conflict',0)<=.02]
    part=partition(arrangement,supported);realized=all(part['realized'].get(i,0)>=.98*prepared['candidates'][i]['length'] for i in ids)
    accepted=len(supported)==len(ids) and realized and part['auxiliary_cut_length']<1e-6
    return {'accepted':accepted,'supported_candidate_ids':supported,'probabilities':ps,'vectors':vectors,'realized_separator':realized,'hypothesis':'H_split' if accepted else 'H0','fixed_competition':['H0','H_split'],'auxiliary_cut_length':part['auxiliary_cut_length']}

def enumerate_support(prepared,goal,model,context=None):
    ctx=context or EvidenceContext(prepared['evidence_faces'],prepared['levels']);a=build(prepared['levels'][goal['floor']],prepared['candidates']);ids=goal['candidate_ids'];records={i:ctx.evidence(prepared['candidates'][i]) for i in ids};rows=[]
    for n in range(5):
        for subset in itertools.combinations(FAMILIES,n):
            allowed=set(subset)|({'conflict'} if 'opening' in subset else set());rows.append({'sources':list(subset),**acceptance(prepared,goal,model,records,allowed,a)})
    successful=[set(r['sources']) for r in rows if r['accepted']];minimal=[sorted(s) for s in successful if not any(t<s for t in successful)]
    return {'goal':goal,'subsets':rows,'minimal_support_sets':minimal,'all_minimal_sets_retained':True,'nonmonotonic_transitions':[{'smaller':r['sources'],'larger':s['sources']} for r in rows for s in rows if r['accepted'] and not s['accepted'] and set(r['sources'])<set(s['sources'])],'interpretation':'minimal relative to these fixed candidates, H0/H_split competition and validators; not proof of physical truth'}

def acquire(prepared,goal,model,strategy,budget,out=None):
    from fur_v5_1.dependency_reasoner import Reasoner
    from fur_v5_1.engineering import digest
    start=time.perf_counter();ctx=EvidenceContext(prepared['evidence_faces'],prepared['levels']);ids=goal['candidate_ids'];a=build(prepared['levels'][goal['floor']],prepared['candidates']);records={i:[] for i in ids};allowed=set();trace=[];state=acceptance(prepared,goal,model,records,allowed,a)
    # Same free candidate-origin catalogue for every strategy; no paid evidence
    # values or reference correctness are used in query scheduling.
    catalogue={f:{i for i in ids if prepared['candidates'][i]['features'].get('source_'+f,0)>0} for f in FAMILIES}
    fixed=['horizontal','opening','connection','cross'];flat=sorted(FAMILIES,key=lambda f:(-len(catalogue[f]),fixed.index(f)))
    graph=ctx.graph;active_goal={**copy.deepcopy(goal),'completed':False,'attempts':[],'importance':1.};gid=goal['id'];wall_names={i:'wall:'+key(prepared['candidates'][i]) for i in ids}
    class GoalReasoner(Reasoner):
        def register_goal(self,g):
            graph.node(gid,'KnowledgeGoal','Unresolved',goalType='SpatialSeparation',dependencyLogic='AND required walls and realized geometry; OR candidate evidence-acquisition paths')
            graph.attach(gid,g);graph.node(gid+':scope','KnowledgeAssertion','Verified',source='observed Cell closure geometry');graph.node(gid+':observations','Evidence','Observed',source='fixed shared observed input and candidate-origin catalogue')
            graph.node(gid+':geometry','KnowledgeAssertion','Unresolved');graph.link(gid,'requires',gid+':geometry')
            for i in ids:graph.assertion(prepared['candidates'][i]);graph.link(gid,'requires',wall_names[i])
            for family in FAMILIES:
                op=gid+':op:'+family;output=gid+':acquired:'+family
                graph.node(output,'Evidence','Unresolved',family=family);graph.node(op,'RecoveryOperation','Unresolved',operationKind=family,applicable=True,cost=1.,target=gid)
                graph.link(op,'requires',gid+':scope');graph.link(op,'requires',gid+':observations');graph.link(op,'produces',output);graph.link(gid,'canBeAddressedBy',op)
                for i in catalogue[family]:graph.link(wall_names[i],'canBeSupportedBy',output);graph.link(wall_names[i],'dependsOn',output)
                self.callbacks_by_operation[op]=(g,family);self.kinds[op]=family
        def next_operation(self):
            if strategy!='Full-Evidence' and active_goal['completed']:return None
            ops=[op for op in graph.targets(gid,'canBeAddressedBy') if graph.get(op,'executionState')!='Succeeded']
            if not ops:return None
            if strategy=='Dependency-guided':
                unmet=[w for w in graph.targets(gid,'requires') if not graph.available(w)]
                def priority(op):
                    output=set(graph.targets(op,'produces'));covers=sum(bool(output&set(graph.targets(w,'canBeSupportedBy'))) for w in unmet);total=sum(bool(output&set(graph.targets(w,'canBeSupportedBy'))) for w in wall_names.values())
                    return covers,total,-fixed.index(self.kinds[op])
                return max(ops,key=priority)
            order=flat if strategy=='Flat-Goal-aware' else fixed
            return min(ops,key=lambda op:order.index(self.kinds[op]))
    def execute(g,family):
        t=time.perf_counter();queries=[]
        for i in ids:
            rr=ctx.evidence(prepared['candidates'][i],[family]+(['conflict'] if family=='opening' else []));records[i]+=rr;ctx.graph.merge(prepared['candidates'][i],rr);queries+=rr
        elapsed=time.perf_counter()-t;allowed.add(family)
        if family=='opening':allowed.add('conflict')
        return {'execution_succeeded':True,'evidence_acquired':any(r['applicable'] for r in queries),'family':family,'query_seconds':elapsed,'applicable_records':sum(r['applicable'] for r in queries),'useful':any(r['applicable'] and r['geometry'] for r in queries)}
    def after(g,result,execution):
        nonlocal state
        previous=state;authoritative={i:graph.records([wall_names[i]]) for i in ids};state=acceptance(prepared,goal,model,authoritative,allowed,a)
        for i in ids:graph.state(wall_names[i],'Supported' if i in state['supported_candidate_ids'] else 'Unresolved',execution)
        graph.state(gid+':geometry','Verified' if state['realized_separator'] else 'Unresolved',execution);graph.set(gid,'goalCompleted',state['accepted']);graph.state(gid,'Verified' if state['accepted'] else 'Unresolved',execution);g['completed']=state['accepted'] if strategy!='Full-Evidence' else False
        trace.append({'operation':result['family'],'candidate_geometry_queries':len(ids),'query_seconds':result['query_seconds'],'applicable_records':result['applicable_records'],'support_changed':state['supported_candidate_ids']!=previous['supported_candidate_ids'],'useful':result['useful'],'goal_completed':state['accepted'],'unsatisfied_after':sorted(set(ids)-set(state['supported_candidate_ids'])),'execution_node':execution,'required_AND_nodes':graph.targets(gid,'requires')})
    reasoner=GoalReasoner(graph,[active_goal],[],{'operation_budget':budget,'recomputation_cost':0.,'max_dependency_depth':12},{'version':lambda g:digest([prepared['normalized_faces'],ids]),'execute':execute,'after':after,'exhausted':lambda g:None},mode='Goal-conditioned');execution=reasoner.run()
    if out is not None:graph.save(out)
    return {'strategy':strategy,'budget':budget,'executor':'inherited V5.1 Reasoner.ready/execute/run; RDF goal prerequisites and OR producer paths','dependency_graph':str(out) if out else None,'executor_failures':execution['failures'],'full_evidence_completed':len(allowed-{'conflict'})==4,'control_label':'Full-Evidence budget-truncated' if strategy=='Full-Evidence' and budget<4 else strategy,'actual_operations':len(trace),'candidate_geometry_queries':sum(t['candidate_geometry_queries'] for t in trace),'query_seconds':sum(t['query_seconds'] for t in trace),'seconds':time.perf_counter()-start,'trace':trace,'final':state,'sources':sorted(allowed-{'conflict'}),'unnecessary_or_inapplicable':sum(not t['useful'] for t in trace),'premature_stop':state['accepted'] and len(allowed-{'conflict'})<4,'repeated_operations':len(trace)-len({t['operation'] for t in trace})}
