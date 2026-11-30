"""Bounded discrete search jointly selects wall hypotheses and cell equivalences.

Cells are never independent oracle labels: membership is induced by selected
separating walls. Engineering penalties are evaluated during search and a second
geometry/host validation pass can replace the provisional winning hypothesis.
"""
from collections import defaultdict
import itertools, math
import numpy as np
from shapely.geometry import shape
from shapely.ops import unary_union
from fur.io import wall_line,vertical
from .candidates import line,coverage
from .spatial_hypotheses import partition,spaces

MODES={
 'GeometryCell':{'partition':True,'engineering':False,'preservation':False,'feedback':False},
 'GeometryRelations':{'partition':True,'engineering':True,'preservation':False,'feedback':False},
 'NoPreservation':{'partition':True,'engineering':True,'preservation':False,'feedback':True},
 'NoFeedback':{'partition':True,'engineering':True,'preservation':True,'feedback':False},
 'GEKR':{'partition':True,'engineering':True,'preservation':True,'feedback':True},
}

def optimize(arr,candidates,probabilities,protocol,mode='GEKR',faces=()):
    settings=MODES[mode];ids=arr['candidate_ids'];weights=protocol['weights'];budget=protocol['hypothesis_budget_per_storey']
    costs={i:math.log(max(1-probabilities[i],1e-9)/max(probabilities[i],1e-9))*min(3.,math.sqrt(candidates[i]['length'])) for i in ids}
    results={}
    def evaluate(selection):
        key=tuple(sorted(selection))
        if key in results:return results[key]
        if len(results)>=budget:return None
        p=partition(arr,key)
        evidence=sum(costs[i] for i in key)
        slivers=sum(max(0.,1-a) for a in p['areas'].values())
        slender=sum(max(0.,p['perimeters'][i]**2/(4*math.pi*max(a,1e-6))-12) for i,a in p['areas'].items())*.01
        partition_cost=weights['partition']*(slivers+slender) if settings['partition'] else 0.
        engineering=weights['engineering']*(p['dangling_length']*.15+p['auxiliary_cut_length']*10) if settings['engineering'] else 0.
        preservation=weights['preservation']*p['preservation_splits'] if settings['preservation'] else 0.
        modification=weights['modification']*sum(candidates[i]['length'] for i in key)
        r={'selected':list(key),'score':float(evidence+partition_cost+engineering+preservation+modification),
           'terms':{'evidence':evidence,'partition':partition_cost,'engineering':engineering,'preservation':preservation,'modification':modification},
           'space_count':len(p['areas']),'dangling_length':p['dangling_length'],'labels':p['labels']}
        results[key]=r;return r
    seeds=[set(),set(ids)]+[{i for i in ids if probabilities[i]>=t} for t in [.35,.5,.65,.8]]
    for s in seeds:evaluate(s)
    groups=[set(g['candidate_ids']) for g in arr['closure_groups']]
    # Exact enumeration for small ambiguous floors; otherwise bounded beam moves.
    if len(ids)<=7:
        for bits in itertools.product([0,1],repeat=len(ids)):evaluate({i for i,b in zip(ids,bits) if b})
    else:
        order=sorted(ids,key=lambda i:(abs(probabilities[i]-.5),i))
        for iteration in range(protocol['search_rounds']):
            beam=sorted(results.values(),key=lambda r:(r['score'],len(r['selected']),r['selected']))[:protocol['beam_width']]
            for r in beam:
                s=set(r['selected'])
                for group in groups:
                    evaluate(s|group);evaluate(s-group)
                for i in order:evaluate(s^{i})
                if len(results)>=budget:break
            if len(results)>=budget:break
    ranked=sorted(results.values(),key=lambda r:(r['score'],len(r['selected']),r['selected']))
    provisional=ranked[0];feedback=[]
    if settings['feedback']:
        # Geometric queries use the same final space boundaries as the BEM route.
        glazing=[wall_line(f) for f in faces if f['category']==1 and vertical(f) and arr['z0']<np.mean(np.array(f['vertices'])[:,2])<arr['z1']]
        for r in ranked[:min(6,len(ranked))]:
            ss=spaces(arr,r['labels'],'feedback');bounds=unary_union([shape(s['polygon']).boundary for s in ss])
            unhosted=sum(coverage(g,bounds)<.9 for g in glazing)
            tiny=sum(shape(s['polygon']).area<1. for s in ss)
            redundant=sum(max(0.,candidates[i]['length']-partition(arr,r['selected'])['realized'].get(i,0.)) for i in r['selected'])
            penalty=weights['feedback']*(unhosted+tiny+.1*redundant)
            feedback.append({'selected':r['selected'],'base_score':r['score'],'unhosted_openings':unhosted,'tiny_spaces':tiny,
                             'nonseparating_wall_length':redundant,'penalty':penalty,'updated_score':r['score']+penalty})
        scored={tuple(f['selected']):f['updated_score'] for f in feedback}
        ranked=sorted(ranked[:len(feedback)],key=lambda r:(scored[tuple(r['selected'])],len(r['selected']),r['selected']))
        for r in ranked:r['feedback_score']=scored[tuple(r['selected'])]
    best_score=ranked[0].get('feedback_score',ranked[0]['score'])
    near=[r for r in ranked if r.get('feedback_score',r['score'])<=best_score+protocol['near_tie_energy']]
    chosen=min(near,key=lambda r:(sum(candidates[i]['length'] for i in r['selected']),r.get('feedback_score',r['score']),r['selected']))
    second=ranked[1].get('feedback_score',ranked[1]['score']) if len(ranked)>1 else None
    return chosen,{'mode':mode,'settings':settings,'hypotheses':list(results.values()),'evaluated_hypotheses':len(results),
                   'provisional_selected':provisional['selected'],'selected':chosen['selected'],'feedback':feedback,
                   'feedback_changed':provisional['selected']!=chosen['selected'],'near_ties':len(near),
                   'energy_gap':second-best_score if second is not None else None,
                   'uncertain_candidates':[i for i in ids if protocol['uncertainty_interval'][0]<=probabilities[i]<=protocol['uncertainty_interval'][1]],
                   'budget':budget,'rounds':protocol['search_rounds'],'interpretation':'bounded search; no global optimality claim'}

def common_pool_select(candidates,arrangements,mode,probabilities=None,threshold=.5):
    """Mechanism-controlled comparisons on exactly the same candidate IDs."""
    groups=[g for a in arrangements for g in a['closure_groups']]
    if mode=='Classifier':return [c['id'] for c,p in zip(candidates,probabilities) if p>=threshold],{'mechanism':'trained probability threshold'}
    if mode=='Static':return [c['id'] for c in candidates if c['dual_support']>=.95 and (c['continuation_support']>.15 or c['repetition_support']>.5 or c['window_support']>.1)],{'mechanism':'V1 eligibility + dual support on V3 common pool'}
    if mode=='FactorGraph':
        from fur_v2.m2_recovery import belief_propagation
        return belief_propagation(candidates,groups)
    if mode=='MILP':
        from scipy.optimize import milp, Bounds, LinearConstraint
        from scipy.sparse import lil_matrix
        n=len(candidates);ng=len(groups)
        if not n:return [],{'status':'empty'}
        costs=np.array([.12*c['length']+2*(1-c['dual_support'])-.8*c['window_support'] for c in candidates]+[-1.4*np.sqrt(g['area'])*g['dual_support'] for g in groups])
        pairs=[(j,i) for j,g in enumerate(groups) for i in g['candidate_ids']];matrix=lil_matrix((len(pairs),n+ng))
        for row,(j,i) in enumerate(pairs):matrix[row,n+j]=1;matrix[row,i]=-1
        result=milp(costs,integrality=np.ones(n+ng),bounds=Bounds(np.zeros(n+ng),np.ones(n+ng)),
                    constraints=LinearConstraint(matrix.tocsr(),np.full(len(pairs),-np.inf),np.zeros(len(pairs))),options={'time_limit':15.,'mip_rel_gap':.001})
        return np.flatnonzero(result.x[:n]>.5).tolist() if result.x is not None else [],{'status':int(result.status),'message':result.message,'objective':float(result.fun) if result.fun is not None else None,'mechanism':'V1 closure-reward MILP on V3 common pool'}
    raise KeyError(mode)
