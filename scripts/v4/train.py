#!/usr/bin/env python3
"""Building-disjoint adaptation and feature-group learning on observed candidates."""
import sys,time,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from fur.io import load,dump,read_geo,sha256
from fur_v3.candidates import FEATURES
from fur_v4.evidence import GROUPS,rule_scores,predict
from fur_v4.recoverability import labels
from evidence_metrics import scores

def collect(wait):
    jobs=[j for j in load(ROOT/'configs/v4/inputs.json') if j['training']];deadline=time.monotonic()+wait
    while True:
        missing=[j for j in jobs if not (ROOT/'experiments/v4/prepared'/j['id']/'prepared.json').exists()]
        if not missing:break
        if time.monotonic()>deadline:raise RuntimeError('Missing training inputs: '+str(len(missing)))
        print('Waiting for training preparations',len(jobs)-len(missing),'/',len(jobs),flush=True);time.sleep(30)
    rows=[];all_candidates=[]
    for j in jobs:
        assert j['split']!='test';folder=ROOT/'experiments/v4/prepared'/j['id'];cs=load(folder/'prepared.json')['candidates'];ys=labels(cs,read_geo(ROOT/j['clean']))
        dump(folder/'evaluation_labels.json',{'scope':'reference-only labels, excluded from inference','coverage':ys})
        for c,v in zip(cs,ys):
            if .1<v<.9:continue
            rows.append({'id':j['id'],'case_id':j['case_id'],'split':j['split'],'condition':j['condition'],'candidate_id':c['id'],
                         'features':[c['features'][f] for f in FEATURES],'label':int(v>=.9),'area':c['length']*(c['z1']-c['z0'])});all_candidates.append(c)
    dump(ROOT/'experiments/v4/training_samples.json',rows);return rows,all_candidates

def main():
    assert not (ROOT/'configs/v4/frozen_protocol.json').exists(),'V4 is frozen; retrain only in an explicitly separate revision/workspace'
    p=argparse.ArgumentParser();p.add_argument('--wait',type=int,default=3600);a=p.parse_args();rows,candidates=collect(a.wait)
    x=np.asarray([r['features'] for r in rows]);y=np.array([r['label'] for r in rows]);area=np.array([r['area'] for r in rows]);dev=np.array([r['split']=='development' for r in rows]);valid=~dev
    buildings=np.array([r['case_id'] for r in rows]);conditions=np.array([r['condition'] for r in rows]);models={};summaries=[]
    def weights(mask):
        w=np.zeros(len(rows))
        for case in sorted(set(buildings[mask])):
            m=mask&(buildings==case);w[m]=area[m]/area[m].sum()
        w*=mask.sum()/max(w.sum(),1e-12);return w
    vw=weights(valid)
    def validation(prob,t):
        # Equal condition weight, equal building weight within each condition.
        parts=[]
        for condition in sorted(set(conditions[valid])):
            for case in sorted(set(buildings[valid&(conditions==condition)])):
                m=valid&(conditions==condition)&(buildings==case);parts.append((condition,scores(y[m],prob[m],area[m],t)))
        return float(np.mean([np.mean([r['f1'] for c,r in parts if c==cond]) for cond in sorted({c for c,r in parts})]))
    experiments={'Horizontal-Robust':FEATURES,'Multi-Evidence':FEATURES,**GROUPS}
    for name,features in experiments.items():
        train=dev&np.isin(conditions,['H0','H1','H2','H3']) if name=='Horizontal-Robust' else dev
        w=weights(train);indices=[FEATURES.index(f) for f in features];scaler=StandardScaler().fit(x[train][:,indices],sample_weight=w[train]);z=scaler.transform(x[:,indices]);trials=[];fitted={}
        for c in [.1,1.,3.]:
            fit=LogisticRegression(C=c,max_iter=3000,random_state=31).fit(z[train],y[train],sample_weight=w[train]);fitted[c]=fit;prob=fit.predict_proba(z)[:,1]
            for threshold in [.35,.5,.65,.8]:trials.append({'C':c,'threshold':threshold,'condition_building_macro_f1':validation(prob,threshold),**scores(y[valid],prob[valid],vw[valid],threshold)})
        best=sorted(trials,key=lambda r:(-r['condition_building_macro_f1'],r['brier'],r['C'],-r['threshold']))[0];fit=fitted[best['C']]
        mean=np.zeros(len(FEATURES));scale=np.ones(len(FEATURES));coef=np.zeros(len(FEATURES));mean[indices]=scaler.mean_;scale[indices]=scaler.scale_;coef[indices]=fit.coef_[0]
        model={'name':name,'features':FEATURES,'active_features':features,'mean':mean.tolist(),'scale':scale.tolist(),'coef':coef.tolist(),'intercept':float(fit.intercept_[0]),
               'threshold':best['threshold'],'selected_C':best['C'],'training_rows':int(train.sum()),'validation_rows':int(valid.sum()),
               'training_buildings':sorted(set(buildings[train])),'validation_buildings':sorted(set(buildings[valid])),'training_conditions':sorted(set(conditions[train])),
               'selection':'highest condition/building-macro area F1; then Brier, lower C, higher threshold; development fit only',
               'selected_validation':best,'validation_trials':trials}
        dump(ROOT/f'configs/v4/models/{name}.json',model);models[name]=model;summaries.append({k:model[k] for k in ['name','active_features','training_rows','validation_rows','training_conditions','selected_validation']});print(name,best,flush=True)
    for name in ['Rule-Dual','Rule-Wall-Split','Rule-Horizontal-Cross','Rule-Multi']:
        prob=np.asarray(rule_scores(candidates,name));trials=[{'threshold':float(t),'condition_building_macro_f1':validation(prob,t),**scores(y[valid],prob[valid],vw[valid],t)} for t in [.25,.35,.5,.65,.8,.95]]
        best=sorted(trials,key=lambda r:(-r['condition_building_macro_f1'],-r['threshold']))[0];model={'name':name,'rule':name,'threshold':best['threshold'],'selected_validation':best,'validation_trials':trials,'score_semantics':'uncalibrated geometric rule score, not a probability'}
        dump(ROOT/f'configs/v4/models/{name}.json',model);models[name]=model;summaries.append(model);print(name,best,flush=True)
    frozen=load(ROOT/'configs/v3/evidence_model.json');dump(ROOT/'configs/v4/models/V3-Frozen.json',{**frozen,'name':'V3-Frozen','source_sha256':sha256(ROOT/'configs/v3/evidence_model.json')})
    best=min(['Horizontal-Robust','Multi-Evidence'],key=lambda n:(-models[n]['selected_validation']['condition_building_macro_f1'],models[n]['selected_validation']['brier'],n))
    dump(ROOT/'configs/v4/model_selection.json',{'selected_adapted_model':best,'selection_split':'validation only','criterion':'condition/building-macro candidate area F1','candidates':{n:models[n]['selected_validation'] for n in ['Horizontal-Robust','Multi-Evidence']}})
    dump(ROOT/'results/v4/training_summary.json',summaries);print('selected',best,flush=True)

if __name__=='__main__':main()
