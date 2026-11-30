"""Select on validation, learn operation utility on development only, then confirm."""
import sys,json,copy,collections,argparse,time,subprocess,concurrent.futures,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np
from fur.io import load,dump,read_geo,sha256
from fur_v5.pipeline import run
from fur_v3.evaluation import measure

def calibrate():
    rows=[load(f) for f in (ROOT/'experiments/v5/development').glob('*/*/result.json')];assert len(rows)==180
    scores={}
    for name in ['conservative','adaptive','topology']:
        group=[r for r in rows if r['config']==name and r.get('split')=='validation'];assert len(group)==30
        scores[name]=float(np.mean([r.get('metrics',{}).get('space_f1',0) for r in group]))
    chosen=max(scores,key=lambda n:(scores[n],n=='conservative'));config=load(ROOT/'configs/v5/development_candidates.json')[chosen];records=collections.defaultdict(list)
    for row in rows:
        if row['config']!=chosen or row.get('split')!='development' or row['status']!='ok':continue
        rr=load(ROOT/'experiments/v5/development'/chosen/row['id']/'inference.json');ys=row['extra']['candidate_labels']
        for level in rr['inference']['levels']:
            mapping={int(k):int(v) for k,v in level['candidate_global_ids'].items()}
            for op in level['operations']:
                kind=op['operation'].split(':')[-1]
                if kind not in ['cross','continuity','opening','horizontal','topology'] or 'added' not in op['result']:continue
                added=op['result']['added'];success=any(ys[mapping[i]]>=.9 for i in added)
                records[kind].append({'seconds':op['seconds'],'new_correct_candidate':success,'added_count':len(added)})
    time_scale=max(1e-4,min(np.median([x['seconds'] for x in group]) for group in records.values()))
    estimates={kind:{'reliability':(1+sum(x['new_correct_candidate'] for x in group))/(2+len(group)),
               'cost':float(np.clip(np.median([x['seconds'] for x in group])/time_scale,1,4)),'median_seconds':float(np.median([x['seconds'] for x in group])),'training_executions':len(group),'target':'at least one novel candidate >=90% clean-wall coverage; development labels only'} for kind,group in records.items()}
    candidates={'uniform':config,'learned':{**config,'operation_estimates':estimates}}
    dump(ROOT/'configs/v5/confirmation_candidates.json',candidates);dump(ROOT/'results/v5/model_selection_stage1.json',{'validation_scores':scores,'selected':chosen,'operation_training':dict(records),'estimates':estimates});print(scores,chosen,estimates)
def jobs():return [j for j in load(ROOT/'configs/v5/existing_inputs.json') if j['split']=='validation']
def fingerprint():
    import hashlib
    # topology_control is a separately tested comparator, never imported by the selected RAEK method.
    return hashlib.sha256(''.join(sha256(p) for p in sorted((ROOT/'src/fur_v5').glob('*.py')) if p.name!='topology_control.py').encode()).hexdigest()
def one(name,identifier):
    digest=fingerprint();job=next(j for j in jobs() if j['id']==identifier);out=ROOT/'experiments/v5/confirmation_final_rdf'/name/identifier;out.mkdir(parents=True,exist_ok=True)
    try:
        config=load(ROOT/'configs/v5/confirmation_candidates.json')[name];prep=load(ROOT/job['preparation']);r=run(prep,load(ROOT/'configs/v4/models/Horizontal-Robust.json'),config,out)
        metrics=measure(r['state'],read_geo(ROOT/job['path']),read_geo(ROOT/job['clean']),load(ROOT/job['reference']),r['engineering']);result={'status':'ok','id':identifier,'config':name,'case_id':job['case_id'],'variant':job['variant'],'condition':job['condition'],'metrics':metrics,'seconds':r['seconds'],'operations':r['operation_count']}
    except Exception as e:result={'status':'failed','id':identifier,'config':name,'error':repr(e),'traceback':traceback.format_exc()}
    result['implementation_sha256']=digest;result['config_sha256']=sha256(ROOT/'configs/v5/confirmation_candidates.json');dump(out/'result.json',result)
def launch(name,job):
    out=ROOT/'experiments/v5/confirmation_final_rdf'/name/job['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'result.json').exists():
        old=load(out/'result.json')
        if old.get('implementation_sha256')==fingerprint() and old.get('config_sha256')==sha256(ROOT/'configs/v5/confirmation_candidates.json'):return 'cached'
        raise RuntimeError('Incompatible confirmation cache; preserve it and use a new revision directory')
    with (out/'process.log').open('w') as f:
        try:subprocess.run([sys.executable,__file__,'--one',job['id'],'--name',name],stdout=f,stderr=subprocess.STDOUT,timeout=900)
        except subprocess.TimeoutExpired:return 'timeout'
    return load(out/'result.json')['status'] if (out/'result.json').exists() else 'process_failed'
def finalize():
    configs=load(ROOT/'configs/v5/confirmation_candidates.json');scores={};rows=[]
    for name in configs:
        records=[load(f) for f in (ROOT/'experiments/v5/confirmation_final_rdf'/name).glob('*/result.json')];assert len(records)==len(jobs());assert all(r['implementation_sha256']==fingerprint() for r in records)
        score=float(np.mean([r.get('metrics',{}).get('space_f1',0) for r in records]));scores[name]=score
        rows.append({'config':name,'space_f1':score,'cases':len(records),'failures':sum(r['status']!='ok' for r in records),'mean_operations':float(np.mean([r.get('operations',0) for r in records]))})
    chosen=max(configs,key=lambda n:(scores[n],n=='learned'));config={**configs[chosen],'status':'selected on validation; ready for freeze'};dump(ROOT/'configs/v5/protocol.json',config)
    dump(ROOT/'results/v5/model_selection.json',{'validation_comparisons':rows,'selected':chosen,'selection_rule':'maximum validation mean Space F1 over all six conditions and clean/severe variants; ties prefer trained operation estimates; no historical/independent observations used'});print(rows,chosen)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--calibrate',action='store_true');p.add_argument('--finalize',action='store_true');p.add_argument('--one');p.add_argument('--name');p.add_argument('--workers',type=int,default=12);a=p.parse_args();assert not (ROOT/'configs/v5/frozen_protocol.json').exists()
    if a.calibrate:calibrate()
    elif a.finalize:finalize()
    elif a.one:one(a.name,a.one)
    else:
        counts=collections.Counter()
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
            for i,f in enumerate(concurrent.futures.as_completed([pool.submit(launch,n,j) for n in load(ROOT/'configs/v5/confirmation_candidates.json') for j in jobs()]),1):counts[f.result()]+=1;print(i,dict(counts),flush=True)
