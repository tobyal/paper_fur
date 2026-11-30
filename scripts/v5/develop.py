"""Finite development/validation selection; historical and independent inputs excluded."""
import sys,json,copy,time,traceback,argparse,subprocess,concurrent.futures,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur_v5.pipeline import run
from fur_v3.evaluation import measure
from fur_v5.evaluation import evaluate_inference

def plans():
    cfg=load(ROOT/'configs/v5/protocol_development.json');configs={}
    for name,adaptive,weight,seed in [('conservative',False,.65,.7),('adaptive',True,.85,.55),('topology',False,.85,.55)]:configs[name]={**cfg,'adaptive_selection':adaptive,'distant_support_weight':weight,'separator_seed_probability':seed}
    jobs=[j for j in load(ROOT/'configs/v5/existing_inputs.json') if j['split']!='test' and j['variant']=='missing_interior_L3_S31' and j['condition'] in ['H0','H3','H4','H5','I4']]
    return configs,jobs
def one(name,identifier):
    configs,jobs=plans();job=next(j for j in jobs if j['id']==identifier);out=ROOT/'experiments/v5/development'/name/identifier;out.mkdir(parents=True,exist_ok=True)
    try:
        prep=load(ROOT/job['preparation']);r=run(prep,load(ROOT/'configs/v4/models/Horizontal-Robust.json'),configs[name],out)
        observed=read_geo(ROOT/job['path']);clean=read_geo(ROOT/job['clean']);truth=load(ROOT/job['reference']);m=measure(r['state'],observed,clean,truth,r['engineering']);extra=evaluate_inference(r,prep,observed,clean,truth)
        result={'status':'ok','id':identifier,'case_id':job['case_id'],'split':job['split'],'condition':job['condition'],'config':name,'metrics':m,'seconds':r['seconds'],'new_candidates':r['new_candidates'],'operations':r['operation_count'],'extra':extra}
    except Exception as e:result={'status':'failed','id':identifier,'config':name,'error':repr(e),'traceback':traceback.format_exc()}
    dump(out/'result.json',result);print(json.dumps({k:v for k,v in result.items() if k not in ['metrics','extra','traceback']}),flush=True)
def launch(name,job):
    out=ROOT/'experiments/v5/development'/name/job['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'result.json').exists():return 'cached'
    with (out/'process.log').open('w') as f:
        try:r=subprocess.run([sys.executable,__file__,'--one',job['id'],'--config',name],stdout=f,stderr=subprocess.STDOUT,timeout=1200);return load(out/'result.json')['status'] if (out/'result.json').exists() else 'process_failed'
        except subprocess.TimeoutExpired:return 'timeout'
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--config');p.add_argument('--workers',type=int,default=12);a=p.parse_args()
    assert not (ROOT/'configs/v5/frozen_protocol.json').exists()
    if a.one:one(a.config,a.one)
    else:
        configs,jobs=plans();dump(ROOT/'configs/v5/development_candidates.json',configs);counts=collections.Counter();t=time.perf_counter()
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
            for i,f in enumerate(concurrent.futures.as_completed([pool.submit(launch,n,j) for n in configs for j in jobs]),1):counts[f.result()]+=1;print(i,len(configs)*len(jobs),dict(counts),time.perf_counter()-t,flush=True)
        dump(ROOT/'results/v5/development_queue.json',{'counts':dict(counts),'conditions':len(jobs),'configs':len(configs)})
