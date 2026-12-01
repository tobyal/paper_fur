"""Evaluation/orchestration utilities, kept outside the inference package."""
import sys,subprocess,concurrent.futures,collections,json,csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
from fur_v5_1.engineering import digest

def run_workers(script,tasks,workers=24,flag='--one',log_root=None,extra=()):
    log_root=Path(log_root or ROOT/'experiments/v6/processes'/Path(script).stem)
    def launch(item):
        key=str(item);out=log_root/key;out.mkdir(parents=True,exist_ok=True)
        with (out/'process.log').open('a') as log:
            result=subprocess.run([sys.executable,str(script),flag,key,*extra],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        return key,result.returncode
    counts=collections.Counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for i,(key,rc) in enumerate(pool.map(launch,tasks),1):
            counts[str(rc)]+=1
            if i%20==0 or rc or i==len(tasks):print(i,len(tasks),key,dict(counts),flush=True)
    if counts.get('0',0)!=len(tasks):raise RuntimeError('Worker failures: '+str(counts))

def write_csv(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,keys,lineterminator='\n');w.writeheader()
        w.writerows({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in row.items()} for row in rows)

def macro(rows,key):
    import numpy as np
    values=[]
    for building in sorted({r['case_id'] for r in rows}):
        vv=[r.get(key) for r in rows if r['case_id']==building and r.get(key) is not None]
        if vv:values.append(float(np.mean(vv)))
    return float(np.mean(values)) if values else None
