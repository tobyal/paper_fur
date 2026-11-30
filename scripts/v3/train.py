#!/usr/bin/env python3
"""Building-disjoint logistic calibration; reference geometry is label-only."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss,roc_auc_score
from shapely.ops import unary_union
from fur.io import load,dump,read_geo
from fur_v2.evaluation.geometry import wall_groups
from fur_v3.candidates import FEATURES,line,coverage

def labels(candidates,clean):
    groups={z:unary_union(ls) for z,ls in wall_groups(clean).items()}
    return [coverage(line(c),groups.get((round(c['z0'],3),round(c['z1'],3)),unary_union([])),.03) for c in candidates]

def collect():
    rows=[]
    for job in load(ROOT/'configs/v3/inputs.json'):
        if not job['training']:continue
        assert job['split']!='test'
        folder=ROOT/'experiments/v3/prepared'/job['id']
        if not (folder/'prepared.json').exists():raise RuntimeError('Missing training condition: '+job['id'])
        cs=load(folder/'prepared.json')['candidates'];y=labels(cs,read_geo(ROOT/job['clean']))
        dump(folder/'evaluation_labels.json',{'scope':'reference used only here, never passed to inference','coverage':y})
        for c,v in zip(cs,y):
            rows.append({'case_id':job['case_id'],'variant':job['variant'],'split':job['split'],'candidate_id':c['id'],
                         'features':[c['features'][f] for f in FEATURES],'coverage':v,'label':int(v>=.9) if v>=.9 or v<=.1 else None,
                         'area':c['length']*(c['z1']-c['z0'])})
    dump(ROOT/'experiments/v3/training_samples.json',rows);return rows

def scores(y,p,w,t):
    selected=p>=t;tp=w[(y==1)&selected].sum();fp=w[(y==0)&selected].sum();fn=w[(y==1)&~selected].sum()
    return {'precision':float(tp/max(tp+fp,1e-12)),'recall':float(tp/max(tp+fn,1e-12)),
            'f1':float(2*tp/max(2*tp+fp+fn,1e-12)),'brier':float(np.average((p-y)**2,weights=w))}

def main():
    all_rows=collect();rows=[r for r in all_rows if r['label'] is not None]
    totals={c:sum(r['area'] for r in rows if r['case_id']==c) for c in {r['case_id'] for r in rows}}
    x=np.asarray([r['features'] for r in rows]);y=np.array([r['label'] for r in rows]);w=np.array([r['area']/totals[r['case_id']] for r in rows]);w*=len(w)/w.sum()
    train=np.array([r['split']=='development' for r in rows]);valid=~train
    scaler=StandardScaler().fit(x[train],sample_weight=w[train]);z=scaler.transform(x)
    protocol=load(ROOT/'configs/v3/protocol.json');trials=[];models={}
    for c in protocol['classifier_C']:
        model=LogisticRegression(C=c,max_iter=2000,random_state=31).fit(z[train],y[train],sample_weight=w[train]);models[c]=model
        p=model.predict_proba(z[valid])[:,1]
        for threshold in protocol['classifier_thresholds']:trials.append({'C':c,'threshold':threshold,**scores(y[valid],p,w[valid],threshold)})
    best=sorted(trials,key=lambda r:(-r['f1'],r['brier'],r['C'],-r['threshold']))[0];model=models[best['C']]
    portable={'features':FEATURES,'mean':scaler.mean_.tolist(),'scale':scaler.scale_.tolist(),'coef':model.coef_[0].tolist(),
              'intercept':float(model.intercept_[0]),'threshold':best['threshold'],'selected_C':best['C'],
              'training_buildings':sorted({r['case_id'] for r in rows if r['split']=='development'}),
              'validation_buildings':sorted({r['case_id'] for r in rows if r['split']=='validation'}),
              'training_rows':int(train.sum()),'validation_rows':int(valid.sum()),'excluded_partial_labels':len(all_rows)-len(rows),
              'label':'>=90% clean opaque wall coverage positive; <=10% negative; intermediate excluded',
              'weighting':'wall area normalized equally per building, no class rebalance','validation_trials':trials,'selected_validation':best}
    dump(ROOT/'configs/v3/evidence_model.json',portable)
    dump(ROOT/'results/v3/training_summary.json',{k:v for k,v in portable.items() if k not in ['coef','mean','scale','intercept']})
    print({k:portable[k] for k in ['training_rows','validation_rows','excluded_partial_labels','selected_validation']})

if __name__=='__main__':main()
