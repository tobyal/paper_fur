#!/usr/bin/env python3
"""Generate and execute a reproducible matrix with bounded subprocess workers."""
import sys,argparse,json,subprocess,concurrent.futures,time,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump

def configuration(m1='snap',m2='short_gap',m3='ccr',m4='v1'):
    return {k:{'method':v,'params':{}} for k,v in zip(['m1','m2','m3','m4'],[m1,m2,m3,m4])}

def jobs_for(phase):
    source=load(ROOT/'data/corrupted/manifest.json');meta={r['case_id']:r for r in load(ROOT/'data/processed/manifest.json')}
    variants=[r for r in source if r['core'] and (r['split'] in ['development','validation'] if phase!='historical' else r['split']=='test')]
    if phase=='pilot':
        ids=sorted({r['case_id'] for r in variants if r['split']=='development'})[:2]
        variants=[r for r in variants if r['case_id'] in ids and (r['variant']=='clean' or (r['severity']==3 and r['location']=='exterior' and r['defect'] in ['missing','displacement']))]
    output=[]
    def add(row,label,config,scope):
        m=meta[row['case_id']];key=f"{row['case_id']}__{row['variant']}__{label}"
        output.append({'id':key,'phase':phase,'scope':scope,**row,'input':row['path'],'clean':m['clean_path'],'reference':m['truth_path'],'config':config,'stop_after':'m4'})
    for r in variants:
        if r['defect'] in ['clean','gaps','displacement'] and (r['severity'] in [0,1,3]):
            for m1 in ['identity','snap','regularize','adaptive','moosas_cleanse']:
                add(r,'M1_'+m1,configuration(m1,'none'),'M1 replacement with CCR fixed')
        if r['defect'] in ['clean','missing']:
            for m2 in ['none','short_gap','v1_static','v1_milp','exterior','conservative','gestalt','kinetic','factor_graph']:
                add(r,'M2_'+m2,configuration('snap',m2),'M2 replacement with CCR fixed')
        if r['variant']=='clean' or (r['severity']==3 and r['defect']=='missing'):
            for m3 in ['ccr_raw','btg','vfg','polygonize','cell','watershed']:
                add(r,'M3_'+m3,configuration('snap','short_gap',m3),'M3 replacement')
            for m2,m3 in [('exterior','cell'),('kinetic','cell'),('gestalt','polygonize'),('factor_graph','cell')]:
                add(r,'joint_'+m2+'_'+m3,configuration('regularize',m2,m3),'M1+M2+M3 joint')
    return output

def execute(job,base,python,timeout,resume):
    folder=base/job['id'];folder.mkdir(parents=True,exist_ok=True);dump(folder/'job.json',job)
    result=folder/'result.json'
    if resume and result.exists():return load(result)['status'],str(folder)
    with (folder/'process.log').open('w') as log:
        try:
            process=subprocess.run([python,str(ROOT/'scripts/v2/run_case.py'),'--job',str(folder/'job.json'),'--output',str(folder)],stdout=log,stderr=subprocess.STDOUT,timeout=timeout,cwd=ROOT)
            if result.exists():return load(result)['status'],str(folder)
            dump(result,{'job':job,'status':'process_failed','returncode':process.returncode})
        except subprocess.TimeoutExpired:dump(result,{'job':job,'status':'timeout','timeout_seconds':timeout})
    return load(result)['status'],str(folder)

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=['pilot','development','historical'],default='pilot');p.add_argument('--workers',type=int,default=8);p.add_argument('--timeout',type=int,default=300);p.add_argument('--manifest');p.add_argument('--resume',action='store_true');a=p.parse_args()
    jobs=load(a.manifest) if a.manifest else jobs_for(a.phase)
    run_name=jobs[0].get('phase',a.phase) if a.manifest and jobs else a.phase
    base=ROOT/'experiments/v2'/run_name
    dump(ROOT/f'configs/v2/{run_name}_manifest.json',jobs)
    counts={};start=time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
        futures=[pool.submit(execute,j,base,sys.executable,a.timeout,a.resume) for j in jobs]
        for i,f in enumerate(concurrent.futures.as_completed(futures),1):
            status,path=f.result();counts[status]=counts.get(status,0)+1
            print(json.dumps({'completed':i,'total':len(jobs),'counts':counts,'seconds':round(time.time()-start,1),'last':path}),flush=True)
    dump(ROOT/f'results/v2/{run_name}_execution.json',{'jobs':len(jobs),'counts':counts,'seconds':time.time()-start})

if __name__=='__main__':main()
