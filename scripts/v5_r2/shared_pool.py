"""Strict selected-wall and candidate-pool controls, reference access only in evaluation."""
import sys,copy,json,argparse,time,concurrent.futures,subprocess,collections,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur.topology import relations
from fur_v3.spatial_hypotheses import spaces,partition
from fur_v3.pipeline import add_selected
from fur_v3.evaluation import measure
from fur_v3.knowledge_reasoning import finish
from fur_v2.m3_space.native import reconstruct
from fur_v5_r2.spatial_search import optimize
from run_matrix import jobs,strict

def one(job):
    source=ROOT/'experiments/v5_r2/matrix'/job['id']/'RAEK-V5/inference.json';r=load(source);out=ROOT/'experiments/v5_r2/shared_pool'/job['id'];out.mkdir(parents=True,exist_ok=True)
    config=load(ROOT/'configs/v5/protocol.json');observed=read_geo(ROOT/job['path']);clean=read_geo(ROOT/job['clean']);truth=load(ROOT/job['reference']);cs=r['candidates'];records=[]
    for name,mode in [('FinalPool-Independent','independent'),('FinalPool-Joint','joint'),('FinalPool-Separator','topology')]:
        ss=[];selected=[];hypotheses=0
        for t in r['inference']['levels']:
            mapping={int(k):int(v) for k,v in t['candidate_global_ids'].items()};arr=copy.deepcopy(t['arrangement']);arr['candidate_ids']=[mapping[i] for i in arr['candidate_ids']]
            for e in arr['edges']:e['candidate_ids']=[mapping[i] for i in e['candidate_ids']]
            for g in arr['closure_groups']:g['candidate_ids']=[mapping[i] for i in g['candidate_ids']]
            groups=copy.deepcopy(t['topology']['groups'])
            for g in groups:g['candidate_ids']=[mapping[i] for i in g['candidate_ids']]
            p=[.5]*len(cs)
            for old,new in mapping.items():p[new]=t['probabilities'][old]
            chosen,trace=optimize(arr,cs,p,groups,config,mode);selected+=chosen['selected'];ss+=spaces(arr,chosen['labels'],f"v5_{t['storey']}");hypotheses+=trace['evaluated_hypotheses']
        # Remove only V3 candidate walls; preserve exactly the same normalized/envelope geometry.
        faces=[f for f in r['state']['faces'] if not f['id'].startswith('v3_candidate_')];faces=add_selected(faces,cs,selected)
        folder=out/name;folder.mkdir(parents=True,exist_ok=True);state,audit=finish(ss,faces,folder);metrics=measure(state,observed,clean,truth,audit)
        records.append({'method':name,'selected':selected,'metrics':metrics,'candidate_pool':'exact final RAEK pool','hypotheses':hypotheses});dump(folder/'inference.json',{'state':state,'engineering':audit,'selected':selected})
    folder=out/'SameWalls-CCR';folder.mkdir(parents=True,exist_ok=True);ss,ca=reconstruct(r['state']['faces'],'ccr',{},folder);state,audit=finish(ss,r['state']['faces'],folder)
    dump(folder/'inference.json',{'state':state,'engineering':audit,'selected':r['selected'],'fixed_faces_source':str(source.relative_to(ROOT))});metrics=measure(state,observed,clean,truth,audit)
    records.append({'method':'SameWalls-CCR','metrics':metrics,'selected':r['selected'],'candidate_pool':'exact same final selected walls and all faces as RAEK','ccr_audit':ca})
    dump(out/'results.json',{'id':job['id'],'case_id':job['case_id'],'cohort':job['cohort'],'condition':job['condition'],'variant':job['variant'],'records':records})
def launch(job):
    folder=ROOT/'experiments/v5_r2/shared_pool'/job['id'];folder.mkdir(parents=True,exist_ok=True)
    if (folder/'results.json').exists():return 'cached'
    with (folder/'process.log').open('w') as f:
        try:subprocess.run([sys.executable,__file__,'--one',job['id']],stdout=f,stderr=subprocess.STDOUT,timeout=900)
        except subprocess.TimeoutExpired:return 'timeout'
    return 'ok' if (folder/'results.json').exists() else 'failed'
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--workers',type=int,default=12);a=p.parse_args();js=[j for j in jobs() if strict(j)]
    if a.one:one(next(j for j in js if j['id']==a.one))
    else:
        counts=collections.Counter()
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
            for i,f in enumerate(concurrent.futures.as_completed([pool.submit(launch,j) for j in js]),1):counts[f.result()]+=1;print(i,len(js),dict(counts),flush=True)
        dump(ROOT/'results/v5/shared_pool_execution.json',dict(counts))
