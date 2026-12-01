"""Finite named suites; observations, parameters and code identify every run."""
import sys,argparse,subprocess,concurrent.futures,json,collections,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load,dump
from experiment import execute,identity,BASELINES

MAIN=BASELINES+['Without-Need','Without-Goal','Without-Topology','Without-Transaction','RAEK-V5.1']
MECHANISMS=['Always-Recovery','Availability-aware','Need-aware','Fixed-Workflow','Flat-Goal-aware','Forward-Dependency','Backward-Dependency',
    'Topology-guided-Acquisition','Evidence-constrained-Acquisition','Without-Revision','Unconditional-Update','Validation-only','RAEK-V5.1']
REPRESENTATIVE=['independent_bsp_01','independent_bsp_03','independent_bsp_06','2193_19_54_128_409','1196_26_63_131_358','5914_33_53_142_380']

def inputs():
    all=[]
    for name in ['existing','development','validation','test','identifiability','b0']:
        p=ROOT/f'configs/v5_1/{name}_inputs.json'
        if p.exists():all+=load(p)
    return {j['id']:j for j in all}

def plan(suite):
    js=list(inputs().values())
    if suite=='known':js=[j for j in js if j['cohort'] in ['historical','independent'] and (j['variant']!='clean' or j['condition']=='H0')];methods=MAIN
    elif suite=='independent':js=[j for j in js if j['cohort']=='new_test'];methods=MAIN
    elif suite=='b0_diagnostic':js=[j for j in js if j['cohort']=='new_test_b0'];methods=['RAEK-V5.1','Without-Need']
    elif suite=='mechanisms':js=[j for j in js if j['case_id'] in REPRESENTATIVE and ((j['variant']=='clean' and j['condition']=='H0') or (j['variant']!='clean' and j['condition'] in ['H0','H3','H5','I4']))];methods=MECHANISMS
    elif suite=='controls_probe':js=[j for j in js if j['case_id']=='v51_development_00' and ((j['variant']=='clean' and j['condition']=='H0') or (j['variant']!='clean' and j['condition'] in ['H0','H5','I4']))];methods=MECHANISMS
    elif suite=='identifiability':js=[j for j in js if j['cohort']=='identifiability'];methods=['RAEK-V5.1','Without-Need','Without-Transaction']
    else:raise KeyError(suite)
    tasks=[{'input_id':j['id'],'method':m,'intervention':None} for j in js for m in methods]
    if suite in ['mechanisms','controls_probe']:
        tasks += [{'input_id':j['id'],'method':'RAEK-V5.1','intervention':i} for j in js for i in ['remove_dependency','mask_alternative','completion_ablation']]
    dump(ROOT/f'configs/v5_1/{suite}_plan.json',{'suite':suite,'conditions':len(js),'methods':methods,'tasks':tasks});return tasks

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--suite',default='controls_probe');p.add_argument('--one',type=int);p.add_argument('--workers',type=int,default=24);a=p.parse_args()
    pp=ROOT/f'configs/v5_1/{a.suite}_plan.json';tasks=load(pp)['tasks'] if a.one is not None else plan(a.suite);js=inputs();config=load(ROOT/'configs/v5_1/protocol.json');root=ROOT/'experiments/v5_1/matrix'
    if a.one is not None:
        t=tasks[a.one];r=execute(js[t['input_id']],t['method'],config,root,t['intervention']);print(t,r['status'],r.get('error',''),flush=True)
    else:
        def launch(pair):
            index,t=pair;j=js[t['input_id']];_,out=identity(j,t['method'],config,root,t['intervention']);out.mkdir(parents=True,exist_ok=True)
            if not (out/'result.json').exists():
                with (out/'process.log').open('w') as log:rc=subprocess.run([sys.executable,__file__,'--suite',a.suite,'--one',str(index)],stdout=log,stderr=subprocess.STDOUT).returncode
            if not (out/'result.json').exists():raise RuntimeError((t,'missing result; inspect process.log'))
            return load(out/'result.json')
        rows=[];counts=collections.Counter();start=time.perf_counter()
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
            for f in concurrent.futures.as_completed([pool.submit(launch,pair) for pair in enumerate(tasks)]):
                r=f.result();rows.append(r);counts[r['status']]+=1
                if len(rows)%20==0:print(len(rows),len(tasks),dict(counts),round(time.perf_counter()-start,1),flush=True)
        rows.sort(key=lambda r:(r['id'],r['method'],str(r.get('intervention'))));dump(ROOT/f'results/v5_1/{a.suite}_matrix.json',rows);print('COMPLETE',a.suite,len(rows),dict(counts),flush=True)
