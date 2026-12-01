"""Balanced training on geometric evidence; independent calibration is reported."""
import argparse,copy,collections,traceback
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from common import ROOT,load,dump,sha256,digest,run_workers,write_csv
from learn import calibration,balancing,metrics_by_domain
from fur.io import read_geo
from fur_v4.recoverability import labels
from fur_v3.candidates import FEATURES as RAW
from fur_v5_1.evidence import predict as raw_predict
from fur_v6.evidence_semantics import EvidenceContext,CONTEXT
from fur_v6.constrained_reasoning import FEATURES,probabilities

def one(j):
    out=ROOT/'experiments/v6/semantic_learning'/j['id'];out.mkdir(parents=True,exist_ok=True);rows=[]
    for pool,p in [('initial',load(ROOT/j['preparation'])),('acquired',load(ROOT/'experiments/v6/learning'/j['id']/'acquired.json'))]:
        context=EvidenceContext(p['normalized_faces'],p['levels']);ys=labels(p['candidates'],read_geo(ROOT/j['clean']))
        for c,y in zip(p['candidates'],ys):
            f=context.candidate_features(c);flat=context.candidate_features(c,flat=True);assert max(abs(f[k]-flat[k]) for k in FEATURES)<1e-8,'Flat/KG equal-information mismatch'
            rows.append({'case_id':j['case_id'],'domain':j['domain'],'input':j['id'],'split':j['split'],'pool':pool,'features':f,'raw_features':c['features'],'candidate':c,'label':int(y>=.9),'support':y,'area':c['length']*(c['z1']-c['z0'])})
        context.graph.save(out/(pool+'_graph'));dump(out/(pool+'_events.json'),context.events)
    dump(out/'rows.json',rows)

def fit_constrained(rows,keys,C,positive=(),negative=()):
    x=np.array([[r['features'][k] for k in keys] for r in rows]);y=np.array([r['label'] for r in rows]);w=balancing(rows);w=w/w.sum();mean=np.average(x,axis=0,weights=w);scale=np.sqrt(np.average((x-mean)**2,axis=0,weights=w));constant=scale<1e-4;scale[constant]=1.;x=(x-mean)/scale
    bounds=[(0,0) if constant[i] else (0,None) if k in positive else (None,0) if k in negative else (None,None) for i,k in enumerate(keys)]+[(None,None)]
    def fun(beta):
        z=x@beta[:-1]+beta[-1];penalty=1/(C*len(y));loss=np.sum(w*(np.logaddexp(0,z)-y*z))+.5*penalty*np.dot(beta[:-1],beta[:-1]);res=w*(expit(z)-y);grad=np.r_[x.T@res+penalty*beta[:-1],res.sum()];return loss,grad
    init=np.zeros(len(keys)+1);init[-1]=np.log(max(np.average(y,weights=w),1e-5)/max(1-np.average(y,weights=w),1e-5))
    fit=minimize(fun,init,method='L-BFGS-B',jac=True,bounds=bounds,options={'maxiter':1000,'ftol':1e-11,'gtol':1e-7})
    assert fit.success,(fit.message,fit.fun)
    return {'features':keys,'mean':mean.tolist(),'scale':scale.tolist(),'coef':fit.x[:-1].tolist(),'intercept':float(fit.x[-1]),'threshold':.6,'C':C,'positive_constraints':list(positive),'negative_constraints':list(negative),'converged':bool(fit.success),'loss':float(fit.fun),'training_buildings':sorted({r['case_id'] for r in rows}),'weighting':'equal domains/buildings, then candidate rows'}

def fit(js):
    rows=[r for j in js for r in load(ROOT/'experiments/v6/semantic_learning'/j['id']/'rows.json')];tr=[r for r in rows if r['split']=='development'];va=[r for r in rows if r['split']=='validation'];records=[];models={}
    for name,keys,pos,neg in [('KG-conditioned',FEATURES,[k for k in FEATURES if any(k.startswith(f+'_') for f in ['horizontal','connection','cross','opening'])],[k for k in FEATURES if k.startswith('conflict_')]),('Without-Polarity',FEATURES,[],[]),('Monotonic',RAW,['floor_seam','ceiling_seam','dual_seam','endpoint_support','continuation','repetition','opening_support'],[])]:
        tt=[{**r,'features':r['raw_features']} for r in tr] if name=='Monotonic' else tr;vv=[{**r,'features':r['raw_features']} for r in va] if name=='Monotonic' else va;options=[]
        for C in [0.1,1.,10.]:
            m=fit_constrained(tt,keys,C,pos,neg);m['name']=name+'-C'+str(C);p=probabilities([r['features'] for r in vv],m);met=metrics_by_domain(vv,p);r={'family':name,'model':m['name'],'domains':met,'max_domain_brier':max(v['brier'] for v in met.values()),'mean_brier':float(np.mean([v['brier'] for v in met.values()]))};options.append((r,m));records.append(r);dump(ROOT/'configs/v6/semantic_models'/ (m['name']+'.json'),m)
        r,m=min(options,key=lambda t:(t[0]['max_domain_brier'],t[0]['mean_brier'],t[1]['C']));models[name]=m;dump(ROOT/'configs/v6/semantic_families'/(name+'.json'),m)
    weights={'horizontal':3.5,'connection':2.,'cross':2.5,'opening':3.,'conflict':-8.};rule={'name':'Rule-based','features':FEATURES,'mean':[0.]*len(FEATURES),'scale':[1.]*len(FEATURES),'coef':[(-.1 if k=='relative_length' else weights.get(k.rsplit('_',1)[0],0.)) for k in FEATURES],'intercept':-3.,'threshold':.6,'interpretation':'prespecified engineering score, not a calibrated probability'};dump(ROOT/'configs/v6/semantic_families/Rule-based.json',rule);models['Rule-based']=rule
    best=models['KG-conditioned'];dump(ROOT/'configs/v6/kg_evidence_model.json',best)
    output={'selection':'minimum worst-domain building-balanced validation Brier, tie mean Brier then lower C; downstream threshold selected later on validation only','search':records,'selected':{k:v['name'] for k,v in models.items()},'flat_vs_KG_features_identical':True,'calibration_is_measured_not_assumed':True}
    dump(ROOT/'results/v6/semantic_models.json',output);print('SEMANTIC MODELS',output,flush=True)

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--one');a.add_argument('--phase',choices=['prepare','fit','all'],default='all');a.add_argument('--workers',type=int,default=32);args=a.parse_args();js=load(ROOT/'configs/v6/learning_inputs.json')
    if args.one:one(next(j for j in js if j['id']==args.one))
    else:
        if args.phase in ['prepare','all']:run_workers(__file__,[j['id'] for j in js],args.workers)
        if args.phase in ['fit','all']:fit(js)
