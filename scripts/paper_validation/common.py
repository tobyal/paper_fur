"""Evaluation-side utilities. Never imported by reconstruction modules."""
import sys,json,csv,subprocess,concurrent.futures,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
from fur_v5_1.engineering import digest

def workers(script,keys,n=16,extra=()):
    def one(key):
        out=ROOT/'experiments/paper_validation/processes'/Path(script).stem/str(key)
        out.mkdir(parents=True,exist_ok=True)
        with (out/'process.log').open('a') as log:
            p=subprocess.run([sys.executable,str(script),'--one',str(key),*extra],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        return key,p.returncode
    count=collections.Counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=n) as pool:
        for i,(key,rc) in enumerate(pool.map(one,keys),1):
            count[str(rc)]+=1
            if i%10==0 or rc or i==len(keys):print(i,len(keys),key,dict(count),flush=True)
    if count.get('0',0)!=len(keys):raise RuntimeError(str(count))

def csvfile(path,rows):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,keys,lineterminator='\n');w.writeheader()
        w.writerows({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in r.items()} for r in rows)

def reference_quality(reference):
    from shapely.geometry import shape
    ss=reference.get('spaces',[]);bad=[]
    for i,a in enumerate(ss):
        p=shape(a['polygon'])
        if not p.is_valid or p.area<=0 or a['z1']<=a['z0']:bad.append({'invalid':a['id']})
        for b in ss[i+1:]:
            dz=min(a['z1'],b['z1'])-max(a['z0'],b['z0'])
            if dz>.01:
                area=p.intersection(shape(b['polygon'])).area
                if area>.01:bad.append({'a':a['id'],'b':b['id'],'area_m2':area,'height_m':dz})
    return {'valid':bool(ss) and not bad,'spaces':len(ss),'issues':bad}
