"""Bounded AND-OR reverse search; all decisions query the current RDF graph."""
import time

class DependencyReasoner:
    def __init__(self,graph,registry,budget=32,max_depth=18):
        self.graph=graph;self.registry=registry;self.budget=budget;self.max_depth=max_depth;self.spent=0;self.trace=[];self.records=[];self.attempted=set()
    def execute(self,name,path=()):
        g=self.graph;missing=[k for k in g.targets(name,'requires') if not g.available(k)];cost=g.get(name,'cost',1)
        if name not in self.registry.callbacks:
            self.trace.append({'action':'unbound_operation','operation':name,'path':list(path)});return False
        if missing or self.spent+cost>self.budget:
            self.trace.append({'action':'blocked','operation':name,'missing':missing,'remaining':self.budget-self.spent,'path':list(path)});return False
        self.spent+=cost;start=time.perf_counter();execution='execution:'+name+':'+str(len(g.names('OperationExecution')))
        g.node(execution,'OperationExecution','Inferred',operation=name,path=list(path),inputs=g.targets(name,'requires'))
        try:result=self.registry.callbacks[name]() or {};status=result.pop('_state','Inferred')
        except Exception as e:
            g.state(execution,'Conflicting',name);g.set(execution,'error',repr(e));raise
        g.set(execution,'result',result);g.set(execution,'seconds',time.perf_counter()-start);g.state(execution,'Verified' if status in ['Inferred','Supported','Verified'] else status,name)
        for target in g.targets(name,'produces'):g.state(target,status,execution);g.link(target,'generatedBy',execution)
        g.state(name,'Verified',execution)
        self.records.append({'operation':name,'status':status,'preconditions_satisfied':True,'seconds':time.perf_counter()-start,'path':list(path),'result':result})
        return all(g.available(k) for k in g.targets(name,'produces'))
    def resolve(self,target,path=()):
        g=self.graph;self.trace.append({'action':'backward','target':target,'state':g.state(target),'path':list(path)})
        if g.available(target):return True
        if target in path or len(path)>self.max_depth:
            self.trace.append({'action':'cycle_or_depth_stop','target':target,'path':list(path)});return False
        producers=sorted(g.sources(target,'produces'),key=lambda n:(-g.get(n,'priority',0),n))
        for op in producers:
            if all(self.resolve(k,path+(target,op)) for k in g.targets(op,'requires')):
                signature=(op,tuple((k,g.state(k),g.get(k,'geometryVersion')) for k in g.targets(op,'requires')))
                if signature in self.attempted:continue
                if self.execute(op,path+(target,op)):return True
                self.attempted.add(signature)
        return False
    def forward(self,target):
        visited=set();g=self.graph
        while not g.available(target):
            ready=sorted([n for n in g.names('RecoveryOperation') if n not in visited and all(g.available(k) for k in g.targets(n,'requires'))],key=lambda n:g.get(n,'logicalName',n))
            if not ready:break
            for name in ready:
                visited.add(name)
                if self.spent+g.get(name,'cost',1)>self.budget:return False
                self.execute(name,('forward',))
                if g.available(target):return True
        return g.available(target)
