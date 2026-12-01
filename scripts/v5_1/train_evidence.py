"""Phase A: paired pool revisions and building-disjoint evidence calibration."""
import sys,argparse,copy,subprocess,concurrent.futures,json,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss,average_precision_score,precision_recall_fscore_support
from shapely.geometry import shape,mapping,Point
from fur.io import load,dump,read_geo,sha256
from fur_v3.candidates import FEATURES
from fur_v4.recoverability import labels,sources
from fur_v5_r3.geometry import diagnose,domain_check
from fur_v5_1.candidates import node_pool,query_raw,EXTRA
from fur_v5_1.evidence import predict

def acquire(prepared,variant='all_fixes'):
    cs=copy.deepcopy(prepared['candidates']);levels=copy.deepcopy(prepared['levels']);records=[]
    for li,l in enumerate(levels):
        d=diagnose(l,prepared['normalized_faces'],levels,l['initial_spaces']);original=l
        if variant in ['domain_refresh','target_anchors','all_fixes']:
            l,delta=domain_check(l,d);levels[li]=l;l['domain_version']=int(bool(delta))
        target={'type':'GeometricConnection' if d['information']['wall']['dangling_endpoints'] else 'StructuralHypothesis',
            'region':l['footprint'],'anchors':d['information']['wall']['dangling_endpoints']}
        # Explicit per-operation prerequisites, distinct from merely having a face array.
        applicable={'horizontal':d['information']['horizontal']['seam_length']>.1,
            'continuity':bool(target['anchors']),'cross':d['information']['cross_storey']['layout_similarity']>=.7,
            'opening':bool(d['information']['opening']['unhosted'])}
        for op in ['horizontal','cross','continuity','opening']:
            if variant=='all_fixes' and not applicable[op]:records.append({'floor':li,'operation':op,'executed':False,'applicability':False});continue
            raw=query_raw(l,prepared['normalized_faces'],levels,op,target,all_anchors=variant not in ['target_anchors','all_fixes'])
            fresh=node_pool(l,cs,prepared['normalized_faces'],levels,raw,target,storey_dedup=variant!='global_dedup')
            cs=[c for c in cs if not (abs(c['z0']-l['z0'])<.02 and abs(c['z1']-l['z1'])<.02)]+fresh
            records.append({'floor':li,'operation':op,'executed':True,'applicability':applicable[op],'queried':len(raw),'pool_count':len(fresh)})
    for i,c in enumerate(cs):c['id']=i
    for l in levels:l['candidate_ids']=[i for i,c in enumerate(cs) if abs(c['z0']-l['z0'])<.02 and abs(c['z1']-l['z1'])<.02]
    return {**prepared,'candidates':cs,'levels':levels},records

def one(job):
    out=ROOT/'experiments/v5_1/calibration'/job['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'rows.json').exists():return
    p=load(ROOT/job['preparation']);clean=read_geo(ROOT/job['clean']);q,ops=acquire(p)
    rows=[]
    for pool,cs in [('initial',p['candidates']),('acquired',q['candidates'])]:
        for c,y in zip(cs,labels(cs,clean)):rows.append({'building':job['case_id'],'input':job['id'],'split':job['split'],'pool':pool,'features':c['features'],'label':int(y>=.9),'support_fraction':y,'sources':c['sources'],'length':c['length']})
    dump(out/'acquired.json',q);dump(out/'operations.json',ops);dump(out/'rows.json',rows)

def metrics(rows,prob):
    y=np.array([r['label'] for r in rows]);p=np.array(prob)
    by={b:np.flatnonzero(np.array([r['building'] for r in rows])==b) for b in sorted({r['building'] for r in rows})}
    return {'brier':float(brier_score_loss(y,p)),'group_mean_brier':float(np.mean([brier_score_loss(y[i],p[i]) for i in by.values()])),
        'average_precision':float(average_precision_score(y,p)),'candidates':len(rows),'buildings':len(by)}

def fit(js):
    rows=[r for j in js for r in load(ROOT/'experiments/v5_1/calibration'/j['id']/'rows.json')];train=[r for r in rows if r['split']=='development'];val=[r for r in rows if r['split']=='validation']
    models={'Frozen-V4':load(ROOT/'configs/v4/models/Horizontal-Robust.json')};scores=[]
    for name,keys in [('Unified',FEATURES),('SourceTarget',FEATURES+EXTRA)]:
        x=np.array([[r['features'][k] for k in keys] for r in train]);y=np.array([r['label'] for r in train]);mean=x.mean(axis=0);scale=x.std(axis=0);scale[scale<1e-8]=1
        counts={b:sum(r['building']==b for r in train) for b in {r['building'] for r in train}};weight=np.array([len(train)/len(counts)/counts[r['building']] for r in train])
        for C in [.1,1.,10.]:
            fit=LogisticRegression(C=C,max_iter=2000,random_state=5151).fit((x-mean)/scale,y,sample_weight=weight)
            m={'name':name+'-C'+str(C),'features':keys,'mean':mean.tolist(),'scale':scale.tolist(),'coef':fit.coef_[0].tolist(),'intercept':float(fit.intercept_[0]),'threshold':.5,'training_buildings':sorted(counts),'training_rows':len(train),'C':C}
            models[m['name']]=m
    for name,m in models.items():
        p=predict(val,m);met=metrics(val,p);scores.append({'model':name,**met})
    best=min(scores,key=lambda s:s['group_mean_brier']);model=copy.deepcopy(models[best['model']]);ps=np.array(predict(val,model));y=[r['label'] for r in val];thresholds=[]
    for t in [.5,.6,.7,.8,.9]:
        precision,recall,f1,_=precision_recall_fscore_support(y,ps>=t,average='binary',zero_division=0);thresholds.append({'threshold':t,'precision':float(precision),'recall':float(recall),'f1':float(f1)})
    eligible=[r for r in thresholds if r['precision']>=.85];chosen=max(eligible or thresholds,key=lambda r:r['f1']);model['threshold']=chosen['threshold']
    model.update(selection='minimum building-mean validation Brier; threshold maximum F1 subject to precision >= .85 if feasible',validation_buildings=sorted({r['building'] for r in val}),seed=5151)
    for name,m in models.items():dump(ROOT/'configs/v5_1/models'/f'{name}.json',m)
    dump(ROOT/'configs/v5_1/evidence_model.json',model);dump(ROOT/'results/v5_1/evidence_models.json',{'scores':scores,'thresholds':thresholds,'selected_model':best['model'],'selected_threshold':model['threshold'],'training_buildings':sorted({r['building'] for r in train}),'validation_buildings':model['validation_buildings'],'known_bsp_training_rows':0})
    print(json.dumps({'model':best,'threshold':chosen},indent=2),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--workers',type=int,default=12);a=p.parse_args();js=load(ROOT/'configs/v5_1/development_inputs.json')+load(ROOT/'configs/v5_1/validation_inputs.json')
    if a.one:one(next(j for j in js if j['id']==a.one))
    else:
        def launch(j):
            out=ROOT/'experiments/v5_1/calibration'/j['id'];out.mkdir(parents=True,exist_ok=True)
            with (out/'process.log').open('a') as log:return subprocess.run([sys.executable,__file__,'--one',j['id']],stdout=log,stderr=subprocess.STDOUT).returncode
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
            for j,rc in zip(js,pool.map(launch,js)):print(j['id'],rc,flush=True)
        fit(js)
