"""Evaluation-only classifier summaries, calibration and risk/coverage."""
import numpy as np

def scores(y,p,w,t=.5):
    y=np.asarray(y);p=np.asarray(p);w=np.asarray(w);selected=p>=t
    if not len(y) or not w.sum():return {'precision':None,'recall':None,'f1':None,'brier':None,'accuracy':None}
    tp=w[(y==1)&selected].sum();fp=w[(y==0)&selected].sum();fn=w[(y==1)&~selected].sum()
    return {'precision':float(tp/(tp+fp)) if tp+fp else 1.,'recall':float(tp/(tp+fn)) if tp+fn else 1.,
            'f1':float(2*tp/(2*tp+fp+fn)) if 2*tp+fp+fn else 1.,'brier':float(np.average((p-y)**2,weights=w)),
            'accuracy':float(np.average(selected==y,weights=w))}

def evaluate_candidates(candidates,coverage,p,threshold):
    keep=np.array([v>=.9 or v<=.1 for v in coverage],dtype=bool);y=np.array([int(v>=.9) for v in coverage],dtype=int)[keep];p=np.asarray(p)[keep]
    area=np.array([c['length']*(c['z1']-c['z0']) for c in candidates])[keep]
    metrics={'candidates':len(candidates),'labelled':int(keep.sum()),'excluded_partial':int((~keep).sum()),'labelled_area_m2':float(area.sum()),
             **{'area_'+k:v for k,v in scores(y,p,area,threshold).items()},**{'count_'+k:v for k,v in scores(y,p,np.ones(len(y)),threshold).items()}}
    masks={'high_confidence_error':((p>=.8)&(y==0))|((p<=.2)&(y==1)),'high_confidence_positive_error':(p>=.8)&(y==0),
           'probability_08_09_negative':(p>=.8)&(p<.9)&(y==0),'low_confidence_positive':(p<=.2)&(y==1),'ambiguous':(p>=.35)&(p<=.65)}
    for k,m in masks.items():metrics[k+'_count']=int(m.sum());metrics[k+'_area_m2']=float(area[m].sum())
    calibration=[];risk=[];pr=[]
    for lo in np.arange(0,1,.1):
        m=(p>=lo)&(p<lo+.1 if lo<.9 else p<=1)
        if m.any():calibration.append({'bin_start':float(lo),'count':int(m.sum()),'area_m2':float(area[m].sum()),'mean_probability':float(np.average(p[m],weights=area[m])),'positive_fraction':float(np.average(y[m],weights=area[m]))})
    for margin in [0.,.1,.2,.3,.4,.45]:
        m=np.abs(p-.5)>=margin;sc=scores(y[m],p[m],area[m],threshold)
        risk.append({'margin':margin,'accepted_count':int(m.sum()),'count_coverage':float(m.mean()) if len(m) else None,'area_coverage':float(area[m].sum()/area.sum()) if area.sum() else None,'area_risk':1-sc['accuracy'] if sc['accuracy'] is not None else None})
    for t in np.linspace(0,1,21):pr.append({'threshold':float(t),**scores(y,p,area,t)})
    return {'metrics':metrics,'calibration':calibration,'risk_coverage':risk,'precision_recall':pr}
