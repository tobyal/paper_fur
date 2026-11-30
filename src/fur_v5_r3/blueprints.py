"""Executable relational templates, instantiated separately for each storey.

Changing a template changes the registered RDF requires/produces relations and
therefore the operations the AND-OR reasoner can execute.
"""
BLUEPRINTS={
 'initial_information':[
    ('diagnose',['observed'],['diagnosis'],'op_diagnose',1)],
 'enclosure':[
    ('domain',['observed','diagnosis'],['domain'],'op_domain',1),
    ('envelope',['domain','diagnosis'],['envelope'],'op_envelope',1)],
 'internal_structure':[
    ('seed',['envelope'],['pool'],'op_seed',1),
    ('classify',['pool'],['probabilities'],'op_classify',1)],
 'spaces':[
    ('cells',['pool','domain','envelope'],['cells'],'op_cells',2),
    ('topology',['cells','probabilities'],['topology'],'op_topology',2),
    ('partition',['cells','probabilities','topology'],['spaces'],'op_partition',2)],
 'shared_boundary':[
    ('boundaries',['spaces','envelope'],['boundaries','ownership','pairing'],'op_boundaries',1)],
 'opening_host':[
    ('hosts',['boundaries','observed'],['hosts'],'op_hosts',1)],
 'boundary_and_host':[
    ('validate',['spaces','boundaries','ownership','pairing','hosts'],['validity'],'op_validate',1)]
}

def instantiate(context):
    for blueprint,operations in BLUEPRINTS.items():
        for name,requires,produces,callback,cost in operations:
            inputs=list(requires)
            if name=='partition' and context.method in ['Without-Topology','Dependency-Reasoning','Adaptive-Operations','Independent-Selection']:inputs.remove('topology')
            context.register(name,inputs,list(produces),getattr(context,callback),cost=cost,blueprint=blueprint)
