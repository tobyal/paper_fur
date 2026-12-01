"""Observation-only fixed-envelope recovery paths; no energy/truth inputs."""
import math,copy
from shapely.geometry import shape
from fur_v3.candidates import generate,line,coverage
from fur_v3.spatial_hypotheses import build
from fur_v3.pipeline import add_selected
from .structural import architectural
from fur_v5_1.engineering import digest

def groups(p,r,aa):
    # Connected components of selected internal walls that co-occur in frozen
    # closure hypotheses. A component need not close a region in isolation.
    ids={i for i in r['selected'] if coverage(line(p['candidates'][i]),shape(next(l for l in p['levels'] if i in l['candidate_ids'])['footprint']).boundary)<.95}
    parent={i:i for i in ids}
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    for a in aa:
        for group in a['closure_groups']:
            members=sorted(set(group['candidate_ids'])&ids)
            for i in members[1:]:parent[root(i)]=root(members[0])
    result={}
    for i in sorted(ids):result.setdefault(root(i),[]).append(i)
    return sorted(result.values(),key=lambda g:(-sum(r['probabilities'][i] for i in g)/len(g),digest([p['candidates'][i] for i in g])))

def fixed_context(p):
    _,levels=generate(p['normalized_faces'],[])
    for l in levels:l['candidate_ids']=[i for i,c in enumerate(p['candidates']) if abs(c['z0']-l['z0'])<.025 and abs(c['z1']-l['z1'])<.025]
    q={**p,'faces':p['normalized_faces'],'levels':levels};aa=[build(l,q['candidates']) for l in levels];return q,aa

def model(q,aa,selected):return architectural(q,aa,selected),add_selected(q['faces'],q['candidates'],selected)

def path(group_list):
    n=len(group_list)
    return {'K0':[],'K1':sorted({i for g in group_list[:math.ceil(n/3)] for i in g}),'K2':sorted({i for g in group_list[:math.ceil(2*n/3)] for i in g}),'K3':sorted({i for g in group_list for i in g})}

def acquire(p,r,group_list,side,fraction,strategy,relevant_ids=None):
    total=sum(p['candidates'][i]['length'] for g in group_list for i in g);budget=total*fraction
    foot=shape(p['levels'][0]['footprint']);mid=(foot.bounds[0]+foot.bounds[2])/2
    def values(g):
        confidence=sum(r['probabilities'][i] for i in g)/len(g)
        geometry=sum(p['candidates'][i]['features']['endpoint_support']+p['candidates'][i]['features']['potential_split'] for i in g)/len(g)
        relevant=sum(p['candidates'][i]['length']*float(i in relevant_ids if relevant_ids is not None else (sum([p['candidates'][i]['a'][0],p['candidates'][i]['b'][0]])/2<=mid)==(side=='west')) for i in g)/sum(p['candidates'][i]['length'] for i in g)
        score=confidence if strategy=='Confidence' else geometry if strategy=='Geometry-Topology' else relevant*2+geometry*.5+confidence*.25
        return -score,digest([p['candidates'][i] for i in g])
    ordered=sorted(group_list,key=values);selected=[];cost=0.;chosen=[]
    for g in ordered:
        length=sum(p['candidates'][i]['length'] for i in g)
        if cost+length<=budget+1e-8:selected+=g;cost+=length;chosen.append(g)
    return sorted(selected),{'length_budget_m':budget,'actual_length_m':cost,'selected_candidates':len(selected),'actual_new_evidence_queries':0,'cached_candidates_checked':sum(len(g) for g in group_list),'closure_groups':len(chosen),'task_side':side,'observed_x_mid':mid,'target_definition':'observed footprint midpoint; no hidden truth or performance ranking','cached_preprocessing_excluded_from_cost':True}
