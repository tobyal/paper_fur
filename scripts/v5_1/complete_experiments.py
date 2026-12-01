"""Resume finite frozen suites; raw inference and solver records stay remote."""
import sys,subprocess,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo,sha256
from fur_v5_1.engineering import digest

def run(script,*args):
    log=ROOT/'experiments/v5_1'/('formal_'+script.replace('.py','')+'_'+('_'.join(args).replace('--',''))+'.log')
    print('START',script,args,flush=True)
    with log.open('a') as f:subprocess.run([sys.executable,str(ROOT/'scripts/v5_1'/script),*args],stdout=f,stderr=subprocess.STDOUT,check=True,cwd=ROOT)
    print('DONE',script,args,flush=True)

def split_audit():
    rows=[]
    for split in ['development','validation','test','existing','b0']:
        seen=set()
        for j in load(ROOT/f'configs/v5_1/{split}_inputs.json'):
            if j['case_id'] in seen:continue
            seen.add(j['case_id']);faces=read_geo(ROOT/j['clean']);canon=sorted((f['category'],tuple(sorted(tuple(round(v,5) for v in p) for p in f['vertices']))) for f in faces)
            rows.append({'case_id':j['case_id'],'split':split,'geometry_sha256':digest(canon),'file_sha256':sha256(ROOT/j['clean'])})
    duplicates=[]
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            if a['geometry_sha256']==b['geometry_sha256']:duplicates.append([a,b])
    bad=[p for p in duplicates if p[0]['split']!=p[1]['split'] and ('test' in [p[0]['split'],p[1]['split']] or 'development' in [p[0]['split'],p[1]['split']])]
    dump(ROOT/'results/v5_1/split_audit.json',{'buildings':rows,'duplicates':duplicates,'new_split_leakage':bad,'definition':'category plus unordered rounded 3D vertex sets; IDs removed; exact geometry duplicate check'})
    assert not bad,'Duplicate geometry crosses a new development/test boundary'

def historical():
    run('run_matrix.py','--suite','known','--workers','28')
    run('run_matrix.py','--suite','mechanisms','--workers','24')
    run('run_matrix.py','--suite','identifiability','--workers','16')
    run('shared_pool.py','--workers','16')

def fresh():
    run('data.py','--split','test','--workers','20');split_audit()
    run('run_matrix.py','--suite','independent','--workers','28')
    run('run_matrix.py','--suite','b0_diagnostic','--workers','24')

if __name__=='__main__':
    frozen=load(ROOT/'configs/v5_1/method_freeze.json')
    for p,h in frozen['files'].items():assert sha256(ROOT/p)==h,p
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures=[pool.submit(historical),pool.submit(fresh)]
        for f in futures:f.result()
    run('energy_matrix.py','--workers','32')
    print('ALL FROZEN EXPERIMENTS COMPLETE',flush=True)
