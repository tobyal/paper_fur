"""Failure-triggered alternative acquisition and real invalidation/recomputation."""
import copy
from shapely.geometry import shape

def execute(context):
    c=context;g=c.graph;r=c.reasoner;seen={c.state_signature()};records=[]
    if c.method in ['Without-Refinement','Dependency-Reasoning','Adaptive-Operations','Separator-set','Independent-Selection','Fixed-pool-GEKR']:return records
    for iteration in range(c.config['refinement_rounds']):
        if r.budget-r.spent<16:break
        gaps=c.topology['gaps'];v=c.validation
        if not gaps and not v['unhosted_openings'] and v['dangling_length']<.05 and not v['empty'] and v['space_overlap_m2']<1e-5:break
        before={'selected':list(c.selected),'spaces':copy.deepcopy(c.spaces),'validation':copy.deepcopy(v),'candidates':len(c.level['candidate_ids'])}
        gap=gaps[iteration%len(gaps)] if gaps else None
        kinds=['topology','continuity','cross'] if gap else ['opening','continuity','cross'] if v['unhosted_openings'] else ['continuity','cross','horizontal']
        c.target_geometries=[shape(g.geom(gap['goal']))] if gap else None
        goal=c.recovery_goal('refinement:'+str(iteration),kinds,gap['importance'] if gap else 1)
        if gap:
            for operation in g.sources(goal,'produces'):g.link(operation,'produces',gap['goal'])
            goal=gap['goal']
        if c.method=='Repeated-Recovery':
            c.target_geometries=None
            for name in g.sources(goal,'produces'):
                if r.spent+g.get(name,'cost',1)+12>r.budget:break
                r.execute(name,('repeat_without_failure_target',))
        elif c.method=='Fixed-pool-Refinement':
            g.invalidate(c.key('spaces'),c.key('fixed_pool_repeat:'+str(iteration)))
            r.attempted={x for x in r.attempted if x[0] not in [c.key('partition'),c.key('boundaries'),c.key('hosts'),c.key('validate')]}
        elif c.method=='Without-Dependency':
            operations=sorted(g.sources(goal,'produces'),key=lambda n:(-g.get(n,'priority',0),n))
            if operations:r.execute(operations[0],('flat_failure_operation',))
        else:r.resolve(goal)
        c.target_geometries=None
        r.resolve(c.key('validity'))
        after={'selected':list(c.selected),'spaces':copy.deepcopy(c.spaces),'validation':copy.deepcopy(c.validation),'candidates':len(c.level['candidate_ids'])}
        signature=c.state_signature();records.append({'iteration':iteration,'trigger':v,'target':goal,'separator_gap':gap,'before':before,'after':after,'new_candidates':after['candidates']-before['candidates'],'repeated_state':signature in seen})
        if signature in seen:break
        seen.add(signature)
    return records
