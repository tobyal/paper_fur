"""Evidence objective with bounded separator-set moves; topology is never truth reward."""
import math,itertools
from fur_v3.spatial_hypotheses import partition

def optimize(arr,candidates,p,groups,config,mode='topology'):
    ids=arr['candidate_ids'];budget=config['hypothesis_budget'];rows={};threshold=config['threshold']
    def evaluate(selected):
        key=tuple(sorted(selected))
        if key in rows:return rows[key]
        if len(rows)>=budget:return None
        part=partition(arr,key);cost=sum(math.log(max(1-p[i],1e-9)/max(p[i],1e-9))*min(3,math.sqrt(candidates[i]['length'])) for i in key)
        sliver=sum(max(0,1-a) for a in part['areas'].values());slender=.01*sum(max(0,part['perimeters'][i]**2/(4*math.pi*max(a,1e-6))-12) for i,a in part['areas'].items())
        terms={'evidence':cost,'partition':2*(sliver+slender),'engineering':.3*part['dangling_length'],'preservation':.5*part['preservation_splits'],'modification':.04*sum(candidates[i]['length'] for i in key)}
        row={'selected':list(key),'labels':part['labels'],'terms':terms,'score':sum(terms.values()),'space_count':len(part['areas']),'dangling_length':part['dangling_length']};rows[key]=row;return row
    initial={i for i in ids if p[i]>=threshold}
    if mode=='independent':chosen=evaluate(initial);return chosen,{'hypotheses':list(rows.values()),'evaluated_hypotheses':len(rows),'mode':mode}
    for chosen in [set(),initial,set(ids)]+[{i for i in ids if p[i]>=t} for t in [.35,.65,.8]]:evaluate(chosen)
    moves=[set(g['candidate_ids']) for g in groups if not g.get('missing_edges') and g.get('separates_without_missing',True)] if mode=='topology' else []
    moves += [set(g['candidate_ids']) for g in arr['closure_groups']]
    if len(ids)<=7:
        for bits in itertools.product([0,1],repeat=len(ids)):evaluate({i for i,b in zip(ids,bits) if b})
    else:
        for _ in range(config['search_rounds']):
            beam=sorted(rows.values(),key=lambda r:(r['score'],r['selected']))[:config['beam_width']]
            for row in beam:
                selection=set(row['selected'])
                for group in moves:evaluate(selection|group);evaluate(selection-group)
                for i in sorted(ids,key=lambda i:(abs(p[i]-.5),i)):evaluate(selection^{i})
                if len(rows)>=budget:break
            if len(rows)>=budget:break
    best=min(r['score'] for r in rows.values());near=[r for r in rows.values() if r['score']<=best+config['near_tie']]
    chosen=min(near,key=lambda r:(sum(candidates[i]['length'] for i in r['selected']),r['score'],r['selected']))
    return chosen,{'hypotheses':list(rows.values()),'evaluated_hypotheses':len(rows),'mode':mode,'group_moves':len(moves),'budget':budget,'open_space_hypothesis_evaluated':() in rows,'auxiliary_cut_term':'removed: identically zero in V4'}
