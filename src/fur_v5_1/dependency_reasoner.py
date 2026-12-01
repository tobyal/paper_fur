"""Executable RDF AND-OR dependency plans with explicit completion callbacks."""
import time
from .knowledge_goals import applicability

class Reasoner:
    def __init__(self,graph,goals,diagnoses,config,callbacks,mode='Goal-conditioned',intervention=None):
        self.graph=graph;self.goals=goals;self.diagnoses=diagnoses;self.config=config;self.callbacks=callbacks;self.mode=mode;self.intervention=intervention
        self.records=[];self.attempted=set();self.spent=0;self.completed={};self.callbacks_by_operation={};self.kinds={};self.failures=[]
        for goal in goals:self.register_goal(goal)
    def register_goal(self,goal):
        g=self.graph;gid=goal['id'];d=self.diagnoses[goal['floor']];g.node(gid+':observed','Evidence','Observed',acquisitionState='Observed')
        for kind in ['horizontal','cross','continuity','opening','domain','canonical']:
            state=applicability(goal,kind,d,self.mode);op=gid+':op:'+kind;source=gid+':source:'+kind;derived=gid+':ready:'+kind;prep=gid+':prepare:'+kind;output=gid+':acquired:'+kind
            g.node(source,'Evidence','Observed' if state['Availability'] else 'Unresolved',availability=state['Availability'])
            g.node(derived,'KnowledgeAssertion','Unresolved',acquisitionState='NotAcquired');g.node(output,'Evidence','Unresolved',acquisitionState='NotAcquired')
            g.node(prep,'RecoveryOperation','Unresolved',operationKind='validate_'+kind,applicable=state['Availability'],cost=1.,target=gid)
            g.link(prep,'requires',source);g.link(prep,'requires',gid+':observed');g.link(prep,'produces',derived);g.link(derived,'dependsOn',source)
            g.node(op,'RecoveryOperation','Unresolved',operationKind=kind,applicable=state['enabled'],informationState=state,cost=1.,target=gid,
                expectedProgress=state['Reliability'],affectedDependencies=['CandidateEvidence','HypothesisValidation'])
            g.link(op,'requires',derived);g.link(op,'requires',gid+':observed');g.link(op,'produces',output);g.link(op,'targets',gid);g.link(op,'applicableWhen',derived)
            g.link(gid,'canBeAddressedBy',op);g.link(gid,'dependsOn',output);g.set(gid,'dependencyLogic','OR acquisition alternatives; each operation has AND prerequisites')
            self.callbacks_by_operation[prep]=(goal,'validate_'+kind);self.callbacks_by_operation[op]=(goal,kind);self.kinds[op]=kind
            if self.intervention=='mask_alternative' and kind=='cross':g.unlink(gid,'canBeAddressedBy',op)
            if self.intervention=='remove_dependency' and kind=='cross':g.unlink(op,'requires',derived)
    def ready(self,node,stack=()):
        g=self.graph
        if g.available(node):return True
        if node in stack or len(stack)>self.config.get('max_dependency_depth',12):return False
        # Producers are OR alternatives. The callback creates the actual derived
        # fact, rather than marking every dependency available by declaration.
        for op in g.sources(node,'produces'):
            if self.execute(op,stack+(node,),prerequisite=True):
                if g.available(node):return True
        return False
    def execute(self,op,stack=(),prerequisite=False):
        g=self.graph;goal,kind=self.callbacks_by_operation[op];version=self.callbacks['version'](goal);key=(op,version)
        required=g.get(op,'cost',1)+(0 if prerequisite else self.config.get('recomputation_cost',1.))
        if key in self.attempted:return False
        if self.spent+required>self.config['operation_budget']:
            self.attempted.add(key);return False
        if not g.get(op,'applicable',False):return False
        self.attempted.add(key)
        if not all(self.ready(n,stack+(op,)) for n in g.targets(op,'requires')):
            self.failures.append({'operation':op,'reason':'AND prerequisite unresolved','version':version});return False
        if self.spent+required>self.config['operation_budget']:
            self.failures.append({'operation':op,'reason':'budget exhausted after prerequisites','version':version});return False
        before=time.perf_counter();self.spent+=g.get(op,'cost',1)
        try:result=self.callbacks['execute'](goal,kind);success=result.get('execution_succeeded',True)
        except Exception as exc:result={'error':repr(exc),'execution_succeeded':False};success=False
        execution=op+':execution:'+str(len(self.records));g.node(execution,'OperationExecution','Verified' if success else 'Conflicting',
            executionState='Succeeded' if success else 'Failed',operationResult=result,geometryVersion=version,seconds=time.perf_counter()-before)
        g.link(execution,'executes',op);g.link(execution,'targets',goal['id'])
        for output in g.targets(op,'produces'):
            # Availability of acquisition evidence is not goal satisfaction.
            acquired=success and (kind.startswith('validate_') and result.get('valid',False) or not kind.startswith('validate_') and result.get('evidence_acquired',False))
            g.state(output,'Supported' if acquired else 'Unresolved',execution);g.set(output,'acquisitionState','Acquired' if acquired else 'Attempted');g.link(output,'generatedBy',execution)
        r={'operation':op,'goal':goal['id'],'kind':kind,'prerequisite':prerequisite,'result':result,'seconds':time.perf_counter()-before,'cost':g.get(op,'cost',1),'version':version}
        self.records.append(r);g.set(op,'executionState','Succeeded' if success else 'Failed')
        if not prerequisite:
            goal['attempts'].append(r);self.callbacks['after'](goal,result,execution)
            if self.intervention=='completion_ablation' or self.mode in ['Backward-Dependency','Without-Goal']:
                if result.get('new_candidates',0)>0:goal['completed']=True;goal['status']='AcquiredOnly';g.set(goal['id'],'prematureCompletion',True)
            elif self.mode=='Flat-Goal-aware':self.completed[goal['id']]='one flat choice'
        return success
    def next_operation(self):
        g=self.graph;choices=[]
        for order,goal in enumerate(self.goals):
            if goal['completed'] or goal['id'] in self.completed:continue
            version=self.callbacks['version'](goal)
            for op in g.targets(goal['id'],'canBeAddressedBy'):
                if not g.get(op,'applicable') or (op,version) in self.attempted:continue
                residual=g.get(goal['id'],'residual',1.);progress=g.get(op,'expectedProgress',.5);cost=g.get(op,'cost',1)+1+self.config.get('recomputation_cost',1.)
                priority=max(.01,residual)*progress*goal['importance']/cost
                if self.mode=='Fixed-Workflow':priority=-order*10-['horizontal','cross','continuity','opening','domain','canonical'].index(self.kinds[op])
                if self.mode in ['Forward-Dependency','Backward-Dependency']:priority=-order+progress*.1
                choices.append((priority,op))
        return max(choices,key=lambda x:(x[0],x[1]))[1] if choices else None
    def run(self):
        if self.mode=='Forward-Dependency':
            for op,(goal,kind) in list(self.callbacks_by_operation.items()):
                if kind.startswith('validate_') and self.spent<self.config['operation_budget']:self.execute(op,prerequisite=True)
        while self.spent<self.config['operation_budget']:
            op=self.next_operation()
            if op is None:break
            self.execute(op)
        for goal in self.goals:
            if not goal['completed']:self.callbacks['exhausted'](goal)
        return {'records':self.records,'spent':self.spent,'budget':self.config['operation_budget'],'failures':self.failures,'intervention':self.intervention,'scheduler':self.mode}
