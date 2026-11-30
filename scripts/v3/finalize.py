#!/usr/bin/env python3
"""Finish the current finite experiment run, then audit and publish local artifacts."""
import sys,time,subprocess,argparse,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump

def main():
    p=argparse.ArgumentParser();p.add_argument('--wait-seconds',type=int,default=3600);a=p.parse_args();deadline=time.monotonic()+a.wait_seconds
    execution=ROOT/'results/v3/all_execution.json'
    while not execution.exists():
        if time.monotonic()>deadline:raise TimeoutError('Formal geometry matrix is not yet complete')
        time.sleep(5)
    status=load(execution);assert status['conditions']==447 and status['counts']=={'0':447},status
    records=[]
    for name in ['summarize','audit','figures','report']:
        started=time.perf_counter();log=ROOT/f'logs/v3/final_{name}.log'
        with log.open('w') as stream:proc=subprocess.run([sys.executable,str(ROOT/f'scripts/v3/{name}.py')],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
        record={'stage':name,'returncode':proc.returncode,'seconds':time.perf_counter()-started,'log':str(log.relative_to(ROOT))};records.append(record);print(record,flush=True)
        dump(ROOT/'results/v3/finalization.json',{'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stages':records})
        if proc.returncode:raise SystemExit(proc.returncode)

if __name__=='__main__':main()
