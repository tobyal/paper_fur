"""GEKR inference facade; input is an observed-only prepared artifact."""
import copy,time
from fur.io import dump
from fur_v2.common.geometry import add_walls
from fur_v2.m3_space.native import reconstruct
from .evidence import predict
from .spatial_hypotheses import build,spaces,partition
from .joint_reconstruction import optimize,common_pool_select
from .knowledge_reasoning import finish

def add_selected(faces,candidates,ids):
    out=copy.deepcopy(faces)
    for i in ids:
        f=add_walls([], [candidates[i]])[0];f['id']='v3_candidate_'+str(i);out.append(f)
    return out

def run(prepared,model,protocol,out,mode='GEKR',arrangements=None):
    out.mkdir(parents=True,exist_ok=True);start=time.perf_counter();cs=prepared['candidates'];p=predict(cs,model)
    arrangements=arrangements or [build(level,cs) for level in prepared['levels']]
    selected=[];traces=[];ss=[];before=[]
    if mode=='GeometryEvidence':
        selected,audit=common_pool_select(cs,arrangements,'Classifier',p,model['threshold'])
        faces=add_selected(prepared['faces'],cs,selected);ss,ca=reconstruct(faces,'ccr',{},out)
        audit['ccr']=ca
    else:
        for li,arr in enumerate(arrangements):
            chosen,trace=optimize(arr,cs,p,protocol,mode,prepared['faces']);traces.append(trace);selected+=chosen['selected']
            ss+=spaces(arr,chosen['labels'],f'v3_{li}')
            before+=spaces(arr,partition(arr,trace['provisional_selected'])['labels'],f'v3_{li}')
        faces=add_selected(prepared['faces'],cs,selected);audit={'levels':traces}
    state,engineering=finish(ss,faces,out,candidates=cs,arrangements=arrangements if traces else (),traces=traces,probabilities=p)
    if traces:
        ids=sorted({i for tr in traces for i in tr['provisional_selected']})
        before_dir=out/'before_feedback';before_dir.mkdir(exist_ok=True)
        if ids==sorted(selected):
            before_state,before_audit=state,dict(engineering,unchanged_geometry_reused=True)
        else:before_state,before_audit=finish(before,add_selected(prepared['faces'],cs,ids),before_dir)
        dump(before_dir/'state.json',before_state);dump(before_dir/'audit.json',before_audit)
    record={'state':state,'selected':selected,'probabilities':p,'inference':audit,'engineering':engineering,
            'seconds':time.perf_counter()-start,'candidate_count':len(cs),'cell_count':sum(len(a['cells']) for a in arrangements),
            'hypothesis_count':sum(t['evaluated_hypotheses'] for t in traces),
            'feedback_changed_levels':sum(t['feedback_changed'] for t in traces)}
    dump(out/'inference.json',record);return record
