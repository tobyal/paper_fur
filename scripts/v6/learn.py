"""Phase A building-balanced, cross-domain learning and same-pool evaluation."""
import sys,argparse,copy,collections,time,traceback
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score,precision_recall_fscore_support
from common import ROOT,load,dump,sha256,digest,run_workers,write_csv,macro
from fur.io import read_geo
from fur_v3.candidates import FEATURES,generate
from fur_v4.recoverability import labels
from fur_v5_1.candidates import EXTRA
from fur_v5_1.evidence import predict
from fur_v5_1.cell_view import build,partition,spaces
from fur_v3.evaluation import measure
from fur_v2.common.geometry import add_walls
from fur.topology import relations

def calibration(y,p,w=None):
    y=np.asarray(y,float);p=np.asarray(p,float);w=np.ones(len(y)) if w is None else np.asarray(w,float);w=w/max(w.sum(),1e-12)
    ece=0.
    for low in np.linspace(0,1,11)[:-1]:
        mask=(p>=low)&(p<low+.1+1e-12)
        if mask.any():ece+=w[mask].sum()*abs(np.average(y[mask],weights=w[mask])-np.average(p[mask],weights=w[mask]))
    pr,re,f,_=precision_recall_fscore_support(y,p>=.6,average='binary',zero_division=0)
    return {'brier':float(np.sum(w*(y-p)**2)),'ECE':float(ece),'AP':float(average_precision_score(y,p,sample_weight=w)) if y.sum() else None,'precision':float(pr),'recall':float(re),'f1':float(f),'high_confidence_false':int(np.sum((p>=.9)&(y==0))),'rows':len(y)}

def sample_rows(j):
    path=ROOT/'experiments/v6/learning'/j['id']/'labels.json'
    if path.exists():return load(path)
    rows=[];clean=read_geo(ROOT/j['clean'])
    for pool,p in [('initial',load(ROOT/j['preparation'])),('acquired',load(path.parent/'acquired.json'))]:
        for c,y in zip(p['candidates'],labels(p['candidates'],clean)):
            rows.append({'case_id':j['case_id'],'domain':j['domain'],'input':j['id'],'split':j['split'],'pool':pool,'features':c['features'],'label':int(y>=.9),'support':y,'area':c['length']*(c['z1']-c['z0'])})
    dump(path,rows);return rows

def balancing(rows):
    b=collections.Counter(r['case_id'] for r in rows);domains={d:len({r['case_id'] for r in rows if r['domain']==d}) for d in {r['domain'] for r in rows}}
    w=np.array([1/domains[r['domain']]/b[r['case_id']] for r in rows]);return w*len(w)/max(w.sum(),1e-12)

def metrics_by_domain(rows,ps):
    out={}
    for domain in ['original','bsp']:
        idx=[i for i,r in enumerate(rows) if r['domain']==domain];rr=[rows[i] for i in idx];p=np.asarray(ps)[idx];y=[r['label'] for r in rr];m=calibration(y,p,balancing(rr));m['area_brier']=calibration(y,p,[r['area'] for r in rr])['brier'];m['buildings']=len({r['case_id'] for r in rr});out[domain]=m
    return out

def fit(js):
    protocol=load(ROOT/'configs/v6/development_protocol.json');allrows=[r for j in js for r in sample_rows(j)];tr=[r for r in allrows if r['split']=='development'];va=[r for r in allrows if r['split']=='validation'];models={};selection=[]
    for name,domain,balanced,keys in [('Original-domain','original',True,FEATURES),('BSP-domain','bsp',True,FEATURES),('Mixed-domain',None,False,FEATURES),('Balanced-Mixed',None,True,FEATURES),('Source-conditioned',None,True,FEATURES+EXTRA)]:
        rows=[r for r in tr if domain is None or r['domain']==domain];x=np.array([[r['features'].get(k,0) for k in keys] for r in rows]);y=np.array([r['label'] for r in rows]);w=balancing(rows) if balanced else np.ones(len(rows));mean=np.average(x,axis=0,weights=w);scale=np.sqrt(np.average((x-mean)**2,axis=0,weights=w));scale[scale<1e-8]=1.;records=[]
        for C in protocol['regularization_C']:
            fitted=LogisticRegression(C=C,max_iter=2000,random_state=6151).fit((x-mean)/scale,y,sample_weight=w)
            m={'name':name+'-C'+str(C),'features':keys,'mean':mean.tolist(),'scale':scale.tolist(),'coef':fitted.coef_[0].tolist(),'intercept':float(fitted.intercept_[0]),'threshold':.6,'C':C,'training_buildings':sorted({r['case_id'] for r in rows}),'training_domains':sorted({r['domain'] for r in rows}),'weighting':'equal domains, equal buildings, equal rows within building' if balanced else 'equal candidate rows','protocol_sha256':sha256(ROOT/'configs/v6/development_protocol.json')}
            met=metrics_by_domain(va,predict(va,m));r={'family':name,'model':m['name'],'domains':met,'worst_domain_brier':max(v['brier'] for v in met.values()),'mean_brier':np.mean([v['brier'] for v in met.values()]),'C':C};records.append((r,m));selection.append(r);dump(ROOT/'configs/v6/models'/ (m['name']+'.json'),m)
        r,m=min(records,key=lambda p:(p[0]['worst_domain_brier'],p[0]['mean_brier'],p[0]['C']));models[name]=m
    models['Frozen-V5.1']=load(ROOT/'configs/v5_1/evidence_model.json');models['Frozen-V4-AdaptedFeatures']=load(ROOT/'configs/v4/models/Horizontal-Robust.json')
    for name,m in models.items():dump(ROOT/'configs/v6/model_families'/ (name+'.json'),m)
    frozen=[{'family':name,'domains':metrics_by_domain(va,predict(va,m))} for name,m in models.items()]
    dump(ROOT/'results/v6/model_learning.json',{'protocol_sha256':sha256(ROOT/'configs/v6/development_protocol.json'),'training_inputs':sum(j['split']=='development' for j in js),'validation_inputs':sum(j['split']=='validation' for j in js),'training_rows':len(tr),'validation_rows':len(va),'regularization_search':selection,'selected_families':frozen,'note':'Frozen-V4 here is explicitly an adapted-feature control; original feature protocol is measured separately.'})
    print('MODELS FITTED',len(tr),len(va),list(models),flush=True)

def downstream(j):
    folder=ROOT/'experiments/v6/model_downstream'/j['id'];folder.mkdir(parents=True,exist_ok=True);truth=load(ROOT/j['reference']);clean=read_geo(ROOT/j['clean']);observed=read_geo(ROOT/j['path']);rows=[]
    for pool,p in [('initial',load(ROOT/j['preparation'])),('acquired',load(ROOT/'experiments/v6/learning'/j['id']/'acquired.json'))]:
        arrangements=[build(l,p['candidates']) for l in p['levels']]
        for mp in sorted((ROOT/'configs/v6/model_families').glob('*.json')):
            m=load(mp);prob=predict(p['candidates'],m)
            thresholds=[m['threshold']] if mp.stem.startswith('Frozen') else load(ROOT/'configs/v6/development_protocol.json')['candidate_thresholds']
            for t in thresholds:
                r={'case_id':j['case_id'],'domain':j['domain'],'id':j['id'],'variant':j['variant'],'condition':j['condition'],'pool':pool,'model':mp.stem,'threshold':t,'candidate_sha256':digest(p['candidates']),'model_sha256':sha256(mp)}
                try:
                    ids=[i for i,v in enumerate(prob) if v>=t];ss=[s for li,a in enumerate(arrangements) for s in spaces(a,partition(a,ids)['labels'],f'v6d_{li}')]
                    metrics=measure({'spaces':ss,'adjacency':relations(ss),'faces':add_walls(p['normalized_faces'],[p['candidates'][i] for i in ids])},observed,clean,truth);metrics.pop('matching',None);r.update(status='ok',**metrics)
                except Exception as e:r.update(status='failed',space_f1=0.,error=repr(e))
                rows.append(r)
    dump(folder/'results.json',rows)

def summarize(js):
    rows=[r for j in js if j['split']=='validation' for r in load(ROOT/'experiments/v6/model_downstream'/j['id']/'results.json')];summary=[]
    for model,t in sorted({(r['model'],r['threshold']) for r in rows}):
        rr=[r for r in rows if r['model']==model and r['threshold']==t];entry={'model':model,'threshold':t,'domains':{}}
        for d in ['original','bsp']:
            dd=[r for r in rr if r['domain']==d];cl=[r for r in dd if r['variant']=='clean' and r['condition']=='H0'];entry['domains'][d]={'space_f1':macro(dd,'space_f1'),'adjacency_f1':macro(dd,'adjacency_f1'),'wall_f1':macro(dd,'wall_surface_f1'),'clean_space_f1':macro(cl,'space_f1'),'clean_false_added_area':macro(cl,'false_added_wall_area_m2')}
        summary.append(entry)
    baseline=next(r for r in summary if r['model']=='Frozen-V5.1')
    learning=load(ROOT/'results/v6/model_learning.json');brier={r['family']:max(v['brier'] for v in r['domains'].values()) for r in learning['selected_families']}
    for r in summary:
        r['preservation_eligible']=all(r['domains'][d]['clean_space_f1']>=baseline['domains'][d]['clean_space_f1']-.01 and r['domains'][d]['clean_false_added_area']<=baseline['domains'][d]['clean_false_added_area']+.01 for d in ['original','bsp'])
        r['worst_domain_space_f1']=min(v['space_f1'] for v in r['domains'].values());r['worst_domain_brier']=brier[r['model']]
    eligible=[r for r in summary if r['preservation_eligible'] and not r['model'].startswith('Frozen')]
    ranking=lambda r:(-r['worst_domain_space_f1'],-np.mean([v['space_f1'] for v in r['domains'].values()]),r['worst_domain_brier'],-r['threshold'])
    best=min(eligible,key=ranking) if eligible else None
    mixed=[r for r in eligible if r['model'] in ['Mixed-domain','Balanced-Mixed']];mixed_best=min(mixed,key=ranking) if mixed else None
    dump(ROOT/'results/v6/cross_domain_downstream.json',rows);write_csv(ROOT/'results/v6/cross_domain_downstream.csv',rows);dump(ROOT/'results/v6/model_selection.json',{'baseline':baseline,'summary':summary,'selected':best,'mixed_strong_baseline':mixed_best,'gate2_preservation_pass':bool(best),'gate2_cross_domain_stability':'requires causal diagnosis and mechanism validation; preservation eligibility alone is insufficient','selection_rule_predeclared':True})
    if best:
        m=load(ROOT/'configs/v6/model_families'/(best['model']+'.json'));m.update(threshold=best['threshold'],selected_family=best['model']);dump(ROOT/'configs/v6/validation_winner_model.json',m)
    if mixed_best:
        m=load(ROOT/'configs/v6/model_families'/(mixed_best['model']+'.json'));m.update(threshold=mixed_best['threshold'],selected_family=mixed_best['model']);dump(ROOT/'configs/v6/mixed_evidence_model.json',m)
    print('GATE2 SELECTION',best,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--phase',choices=['fit','downstream','summarize','all'],default='all');p.add_argument('--workers',type=int,default=36);a=p.parse_args();js=load(ROOT/'configs/v6/learning_inputs.json')
    if a.one:downstream(next(j for j in js if j['id']==a.one))
    else:
        if a.phase in ['fit','all']:fit(js)
        if a.phase in ['downstream','all']:run_workers(__file__,[j['id'] for j in js if j['split']=='validation'],a.workers)
        if a.phase in ['summarize','all']:summarize(js)
