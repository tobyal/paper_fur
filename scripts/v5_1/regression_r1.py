"""Known implementation regressions plus unchanged-parameter validation gate."""
import sys,argparse,subprocess,concurrent.futures,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load,dump
from experiment import execute,identity
from run_matrix import inputs

def tasks():
    js=inputs();todo=[]
    for old in load(ROOT/'results/v5_1/revisions/b0/failure_diagnostics.json'):todo.append((js[old['id']],'RAEK-V5.1','regression'))
    for j in js.values():
        if j['case_id']=='v51_development_00' and ((j['variant']=='clean' and j['condition']=='H0') or (j['variant']!='clean' and j['condition'] in ['H0','H5','I4'])):
            todo += [(j,m,'regression') for m in ['Always-Recovery','Availability-aware','Without-Need']]
    todo += [(j,'RAEK-V5.1','validation') for j in load(ROOT/'configs/v5_1/validation_inputs.json')]
    return todo

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one',type=int);p.add_argument('--workers',type=int,default=24);a=p.parse_args();ts=tasks();cfg=load(ROOT/'configs/v5_1/protocol.json')
    def root(kind):return ROOT/('experiments/v5_1/validation_r1' if kind=='validation' else 'experiments/v5_1/regression_r1')
    if a.one is not None:
        j,m,kind=ts[a.one];r=execute(j,m,cfg,root(kind));print(j['id'],m,r['status'],r.get('error'),flush=True)
    else:
        def launch(pair):
            i,(j,m,kind)=pair;_,out=identity(j,m,cfg,root(kind));out.mkdir(parents=True,exist_ok=True)
            with (out/'launch.log').open('w') as log:subprocess.run([sys.executable,__file__,'--one',str(i)],stdout=log,stderr=subprocess.STDOUT,check=True)
            return kind,load(out/'result.json')
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:rows=list(pool.map(launch,enumerate(ts)))
        problems=[];canonical=collections.Counter()
        for kind,r in rows:
            if r['status']!='ok':problems.append({'id':r['id'],'method':r['method'],'error':r['error']});continue
            inf=load(ROOT/r['inference_directory']/'inference.json')
            for op in inf['inference']['reasoning']['records']:
                if op['kind']=='canonical':canonical[r['method']]+=1
                if not op['result'].get('execution_succeeded',True):problems.append({'id':r['id'],'method':r['method'],'operation':op['kind'],'error':op['result'].get('error',op['result'].get('reason'))})
            if r.get('exact_rollback_failures') or r.get('unaffected_preservation_failures'):problems.append({'id':r['id'],'error':'formal state invariant'})
        dump(ROOT/'results/v5_1/fixed_validation_r1.json',[r for kind,r in rows if kind=='validation'])
        result={'revision':'R1','parameter_retuning':False,'passed':not problems and sum(canonical.values())>0,'canonical_control_calls':dict(canonical),'problems':problems,'rows':[r for kind,r in rows if kind=='regression']};dump(ROOT/'results/v5_1/regression_r1.json',result);print({k:v for k,v in result.items() if k!='rows'},flush=True)
