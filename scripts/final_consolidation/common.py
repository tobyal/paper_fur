import sys,json,csv,hashlib,subprocess,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
from fur_v5_1.engineering import digest
BASE=ROOT/'experiments/final_consolidation'
RESULTS=ROOT/'results/final_consolidation'
CONFIG=ROOT/'configs/final_consolidation'

def workers(script,keys,n=8,extra=()):
    def one(key):
        out=BASE/'processes'/Path(script).stem/str(key);out.mkdir(parents=True,exist_ok=True)
        with (out/'process.log').open('a') as log:
            p=subprocess.run([sys.executable,str(script),'--one',str(key),*extra],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        return key,p.returncode
    rows=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=n) as pool:
        for key,rc in pool.map(one,keys):
            rows.append({'id':key,'returncode':rc});print(len(rows),len(keys),key,rc,flush=True)
    dump(RESULTS/(Path(script).stem+'_processes.json'),rows)
    return rows

def csvfile(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,keys,lineterminator='\n');w.writeheader()
        w.writerows({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in r.items()} for r in rows)

def graph_from(folder):
    from fur_v5_r3.knowledge_graph import KnowledgeGraph
    m=load(folder/'knowledge.json');g=KnowledgeGraph(m['scope']);g.rdf.parse(folder/'knowledge.ttl',format='turtle');g.geometry=load(folder/'geometry_registry.json');g.updates=m['updates'];return g
