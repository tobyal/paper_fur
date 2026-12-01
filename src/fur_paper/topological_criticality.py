"""Small fixed-budget ordering diagnostic; no new optimization algorithm."""
import numpy as np
from fur_v3.candidates import line
from fur_v5_1.cell_view import build,partition,spaces
from .paper_pipeline import rescore

def recover(prepared,model,strategy,budget_fraction=.25):
    scored=rescore(prepared,model);cs=prepared['candidates'];ps=scored['probabilities'];selected=[];trace=[];allspaces=[]
    for li,l in enumerate(prepared['levels']):
        a=build(l,cs);ids=l['candidate_ids'];budget=max(1,int(np.ceil(len(ids)*budget_fraction))) if ids else 0
        eligible=[i for i in ids if ps[i]>=model['threshold'] and max(scored['vectors'][i].get(f,0) for f in ['horizontal','cross','connection','opening'])>=.5 and scored['vectors'][i].get('conflict',0)<=.02]
        if strategy=='Confidence-first':chosen=sorted(eligible,key=lambda i:(-ps[i],i))[:budget]
        elif strategy=='Geometry-first':chosen=sorted(eligible,key=lambda i:(-max(cs[i]['features']['dual_seam'],cs[i]['features']['cross_reliable'],cs[i]['features']['actual_continuity']),i))[:budget]
        else:
            chosen=[];remaining=set(eligible)
            for step in range(budget):
                before=partition(a,chosen);n0=len(before['areas']);options=[]
                # Existing Cell closure groups supply candidate bundles. The
                # score is a PRIORITY only; evidence support remains necessary.
                groups=[sorted(set(g['candidate_ids'])-set(chosen)) for g in a['closure_groups']]+[[i] for i in sorted(remaining)]
                for group in groups:
                    if not group or len(group)>budget-len(chosen) or any(i not in remaining for i in group):continue
                    if any(ps[i]<model['threshold'] or max(scored['vectors'][i].get(f,0) for f in ['horizontal','cross','connection','opening'])<.5 for i in group):continue
                    after=partition(a,chosen+group);gain=len(after['areas'])-n0
                    score=float(np.mean([ps[i] for i in group])) if strategy=='Joint-Reconstruction' else gain/max(len(group),1)
                    options.append((score,gain,-len(group),tuple(-i for i in group),group))
                if not options:break
                best=max(options);chosen+=best[-1];remaining-=set(best[-1])
                if len(chosen)>=budget:break
        selected+=chosen;part=partition(a,chosen);allspaces+=spaces(a,part['labels'],f'topology_{li}');trace.append({'floor':li,'budget_candidates':budget,'selected':chosen,'spaces':len(part['areas'])})
    return selected,allspaces,trace
