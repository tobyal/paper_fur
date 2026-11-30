"""Bindings are code pointers only; I/O, priorities and execution states live in RDF."""
class OperationRegistry:
    def __init__(self,graph):self.graph=graph;self.callbacks={}
    def register(self,name,requires,produces,callback,cost=1,availability=1,reliability=1,importance=1,blueprint=''):
        g=self.graph;logical_name=name
        # An operation and the knowledge it produces are distinct RDF nodes.
        if name in produces or name in requires:name='operation:'+name
        assert name not in requires and name not in produces
        g.node(name,'RecoveryOperation',logicalName=logical_name,cost=cost,availability=availability,reliability=reliability,importance=importance,
               priority=availability*reliability*importance/(cost+1e-6),entrypoint=callback.__module__+'.'+callback.__qualname__,blueprint=blueprint)
        self.callbacks[name]=callback
        for key in requires:g.node(key);g.link(name,'requires',key)
        for key in produces:g.node(key);g.link(name,'produces',key)
    def refresh_priority(self,name,availability,reliability,importance):
        g=self.graph
        for key,value in [('availability',availability),('reliability',reliability),('importance',importance),('priority',availability*reliability*importance/(g.get(name,'cost',1)+1e-6))]:g.set(name,key,value)
