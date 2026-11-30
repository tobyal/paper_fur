#!/usr/bin/env python3
"""Data generation/evaluation lives outside the observed-only inference package."""
import sys, argparse, hashlib, time, traceback, subprocess, concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo,write_geo,sha256
from fur.corrupt import corrupt
from fur_v3.candidates import normalize,exterior,generate
from fur_v2.m3_space.native import reconstruct

def manifest():
    rows=load(ROOT/'data/corrupted/manifest.json');meta=load(ROOT/'data/processed/manifest.json')
    existing={(r['case_id'],r['variant']):r for r in rows}
    training=[]
    for m in meta:
        if m['split']=='test':continue
        faces=read_geo(ROOT/m['clean_path']);truth=load(ROOT/m['truth_path'])
        for defect,location,severity in [('clean','none',0),('missing','interior',1),('missing','interior',2),('missing','interior',3),('missing','exterior',3),('displacement','interior',3)]:
            variant='clean' if defect=='clean' else f'{defect}_{location}_L{severity}_S31'
            if (m['case_id'],variant) in existing:r=existing[m['case_id'],variant].copy()
            else:
                seed=int(hashlib.sha256(f"{m['case_id']}:{defect}:{location}:31".encode()).hexdigest()[:8],16)
                observed,audit=corrupt(faces,truth,defect,severity,location,seed)
                folder=ROOT/'data/v3/training'/m['case_id']/variant;dump(folder/'corruption.json',audit)
                if observed is None:continue
                write_geo(folder/'observed.geo',observed,anonymize=True)
                r={'case_id':m['case_id'],'split':m['split'],'variant':variant,'defect':defect,'severity':severity,'location':location,
                   'seed':31,'path':str((folder/'observed.geo').relative_to(ROOT)),'core':m['core']}
            r['training']=True;training.append(r)
    jobs={(r['case_id'],r['variant']):{**r,'training':False} for r in rows if r['core']}
    for r in training:jobs[r['case_id'],r['variant']]=r
    meta={m['case_id']:m for m in meta}
    jobs=[{**r,'id':r['case_id']+'__'+r['variant'],'clean':meta[r['case_id']]['clean_path'],'reference':meta[r['case_id']]['truth_path']} for r in jobs.values()]
    dump(ROOT/'configs/v3/inputs.json',jobs);return jobs

def prepare(job):
    out=ROOT/'experiments/v3/prepared'/job['id'];out.mkdir(parents=True,exist_ok=True)
    t=time.perf_counter();faces=read_geo(ROOT/job['path']);norm,na=normalize(faces);repaired,ea=exterior(norm)
    initial,ca=reconstruct(repaired,'ccr',{},out)
    candidates,levels=generate(repaired,initial)
    record={'input':job['path'],'input_sha256':sha256(ROOT/job['path']),'normalized_faces':norm,'faces':repaired,
            'initial_spaces':initial,'candidates':candidates,'levels':levels,'normalization':na,'exterior':ea,'ccr':ca,
            'seconds':time.perf_counter()-t}
    dump(out/'prepared.json',record)
    return {'status':'ok','candidates':len(candidates),'initial_spaces':len(initial),'seconds':time.perf_counter()-t}

def launch(job,timeout=600):
    out=ROOT/'experiments/v3/prepared'/job['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'prepared.json').exists():return job['id'],{'status':'cached'}
    with (out/'process.log').open('w') as log:
        try:subprocess.run([sys.executable,__file__,'--one',job['id']],stdout=log,stderr=subprocess.STDOUT,timeout=timeout,cwd=ROOT)
        except subprocess.TimeoutExpired:dump(out/'status.json',{'status':'timeout','timeout':timeout})
    return job['id'],load(out/'status.json') if (out/'status.json').exists() else {'status':'process_failed'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--pilot',action='store_true');p.add_argument('--training',action='store_true');p.add_argument('--workers',type=int,default=10);p.add_argument('--generate',action='store_true');a=p.parse_args()
    jobs=manifest() if a.generate else load(ROOT/'configs/v3/inputs.json')
    if a.one:
        job=next(j for j in jobs if j['id']==a.one)
        try:r=prepare(job)
        except Exception as e:r={'status':'failed','error':str(e),'traceback':traceback.format_exc()}
        dump(ROOT/'experiments/v3/prepared'/job['id']/'status.json',r);print(r);return
    if a.training:jobs=[j for j in jobs if j['training']]
    if a.pilot:
        ids=sorted({j['case_id'] for j in jobs if j['core'] and j['split']=='development'})[:2]
        jobs=[j for j in jobs if j['case_id'] in ids and j['variant'] in ['clean','missing_interior_L3_S31','missing_exterior_L3_S31']]
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
        for i,(name,result) in enumerate(pool.map(launch,jobs),1):print(i,len(jobs),name,result,flush=True)

if __name__=='__main__':main()
