"""Geometry identity is stable even when observed-source evidence is refreshed."""
import copy
from collections import Counter
from shapely.geometry import shape
from fur_v3.candidates import line,coverage
from fur_v5_1.candidates import node_pool as inherited_node_pool
from fur_v5_1.engineering import digest
from .evidence_graph import key

def merge_query_pool(level,candidates,faces,levels,raw=(),target=None,**kwargs):
    cs=copy.deepcopy(candidates)
    for c in cs:
        if abs(c['z0']-level['z0'])>.025 or abs(c['z1']-level['z1'])>.025:continue
        for g,source,proof in raw:
            if line(c).intersection(g.buffer(.001,cap_style=2)).length<=.04:continue
            c['sources']=sorted(set(c['sources']+[source]));known={digest(p):p for p in c.get('proofs',[])};known[digest(proof)]=proof;c['proofs']=list(known.values())
    result=inherited_node_pool(level,cs,faces,levels,raw,target,**kwargs)
    for c in result:c['stable_candidate_id']='wall:'+key(c)
    return result

def update_evidence(context,candidates,goal,kind,active):
    family={'continuity':'connection','topology':'connection'}.get(kind,kind)
    if family not in ['horizontal','connection','cross','opening']:return {'changes':[],'affected':[]}
    affected=[];changes=[];region=shape(goal['region']);li=goal['floor'];active.setdefault(li,{'horizontal','connection'}).add(family)
    for c in candidates:
        if abs(c['z0']-goal['z0'])>.025 or abs(c['z1']-goal['z1'])>.025 or not line(c).intersects(region.buffer(.04)):continue
        old=len(context.events);n,_=context.register(c,active[li]);fresh=[change for event in context.events[old:] for change in event['changes']];changes+=fresh
        for change in fresh:
            dependents=context.graph.invalidate(change['node'],'evidence_update:'+digest([change,len(context.events)])[:16]);affected+=dependents
            context.graph.state(change['node'],'Supported')
            for dep in dependents:
                if context.graph.get(dep,'evidenceType')=='EvidenceGroup':context.graph.state(dep,'Supported','evidence_group_recalculation')
    return {'changes':changes,'affected':sorted(set(affected)),'counts':dict(Counter(x['type'] for x in changes)),'external_information_added':False,'formal_structure_changed':False}
