"""Controlled inference adapters and observable boundary/preservation rescoring."""
import copy,time
import numpy as np
from fur.io import dump
from fur.topology import relations
from fur_v3.pipeline import run as run_v3,add_selected
from fur_v3.spatial_hypotheses import partition,spaces
from fur_v3.knowledge_reasoning import finish
from .evidence import predict

def choose_near(rows,candidates,score='score',epsilon=.15):
    best=min(r[score] for r in rows);near=[r for r in rows if r[score]<=best+epsilon]
    return min(near,key=lambda r:(sum(candidates[i]['length'] for i in r['selected']),r[score],r['selected']))

def rescore_terms(arr,candidates,probabilities,hypothesis):
    p=partition(arr,hypothesis['selected']);redundant=sum(max(0.,candidates[i]['length']-p['realized'].get(i,0.)) for i in hypothesis['selected'])
    # Area-weighted change to initially well-supported spaces, scaled by actual uncertainty.
    groups={}
    for parent,label,area in zip(arr['parents'],p['labels'],arr['areas']):
        if parent is not None:groups.setdefault(parent,{}).setdefault(label,0.);groups[parent][label]+=area
    displacement=sum((sum(g.values())-max(g.values()))/max(sum(g.values()),1e-9)*arr['initial_reliability'].get(parent,0.) for parent,g in groups.items())
    uncertain=np.mean([1-probabilities[i] for i in hypothesis['selected']]) if hypothesis['selected'] else 0.
    return {'nonseparating_wall_length':redundant,'reliable_space_area_change':displacement*float(uncertain),
            'auxiliary_cut_length':p['auxiliary_cut_length'],'preservation_splits':p['preservation_splits']}

def rescore(trace,arr,candidates,probabilities,config):
    hypotheses={tuple(h['selected']):h for h in trace['hypotheses']};pool=[]
    for f in trace['feedback']:
        h=hypotheses[tuple(f['selected'])];terms=rescore_terms(arr,candidates,probabilities,h)
        pool.append({**h,'v4_terms':terms,'base_feedback_score':f['updated_score'],
                     'v4_score':f['updated_score']+config['nonseparating_weight']*terms['nonseparating_wall_length']+config['preservation_weight']*terms['reliable_space_area_change']})
    if not pool:
        pool=[{**h,'v4_score':h['score'],'v4_terms':rescore_terms(arr,candidates,probabilities,h)} for h in trace['hypotheses']]
    chosen=choose_near(pool,candidates,'v4_score',config.get('near_tie_energy',.15))
    return chosen,{'mode':'V4 fixed shared feedback pool rescoring','original_selected':trace['selected'],'selected':chosen['selected'],
                   'pool':pool,'changed':chosen['selected']!=trace['selected'],'config':config}

def direct(prepared,model,arrangements,out,cell=True,threshold=None,selected=None,engineering=True):
    out.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter();p=predict(prepared['candidates'],model);t=model['threshold'] if threshold is None else threshold
    if selected is None:selected=[i for i,prob in enumerate(p) if prob>=t]
    faces=add_selected(prepared['faces'],prepared['candidates'],selected)
    if cell:
        ss=[]
        for li,arr in enumerate(arrangements):ss+=spaces(arr,partition(arr,selected)['labels'],f'v3_{li}')
    else:
        from fur_v2.m3_space.native import reconstruct
        ss,_=reconstruct(faces,'ccr',{},out)
    state,audit=finish(ss,faces,out,candidates=prepared['candidates'],probabilities=p) if engineering else ({'faces':faces,'spaces':ss,'adjacency':relations(ss)},None)
    record={'state':state,'engineering':audit,'selected':selected,'probabilities':p,'seconds':time.perf_counter()-start,
            'inference':{'method':'threshold + same atomic cells' if cell else 'threshold + CCR','threshold':t}}
    dump(out/'inference.json',record);return record

def improved(prepared,model,protocol,arrangements,out,config,base=None,engineering=True):
    out.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter();base=base or run_v3(prepared,model,protocol,out/'base',mode='GEKR',arrangements=arrangements);cs=prepared['candidates'];p=base['probabilities'];selected=[];ss=[];traces=[]
    for li,(arr,trace) in enumerate(zip(arrangements,base['inference']['levels'])):
        chosen,record=rescore(trace,arr,cs,p,config);selected+=chosen['selected'];ss+=spaces(arr,chosen['labels'],f'v3_{li}');traces.append(record)
    if sorted(selected)==sorted(base['selected']):state,audit=base['state'],base['engineering']
    else:
        faces=add_selected(prepared['faces'],cs,selected)
        state,audit=finish(ss,faces,out,candidates=cs,probabilities=p) if engineering else ({'faces':faces,'spaces':ss,'adjacency':relations(ss)},None)
    record={'state':state,'engineering':audit,'selected':selected,'probabilities':p,'inference':{'levels':traces,'base_hypotheses':'shared with adapted GEKR-V3'},
            'seconds':time.perf_counter()-start,'v4_changed_levels':sum(t['changed'] for t in traces)}
    dump(out/'inference.json',record);return record
