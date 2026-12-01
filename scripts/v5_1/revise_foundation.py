"""A1 scientific revision, with a hard gate before any Phase B inference."""
import sys,subprocess,concurrent.futures,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def task(name,args=()):
    with (ROOT/'experiments/v5_1'/('revision_'+name+'_'+('_'.join(args) or 'run')+'.log')).open('w') as log:
        rc=subprocess.run([sys.executable,str(ROOT/'scripts/v5_1'/f'{name}.py'),*args],stdout=log,stderr=subprocess.STDOUT,cwd=ROOT).returncode
    print(name,args,rc,flush=True)
    if rc:raise RuntimeError((name,args,rc))

if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures={s:pool.submit(task,'data',['--split',s,'--workers','8']) for s in ['development','validation','existing']}
        futures['development'].result();futures['validation'].result()
        task('train_evidence',['--workers','16'])
        futures['existing'].result()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures=[pool.submit(task,n,a) for n,a in [('model_geometry_diagnostics',['--workers','12']),('candidate_diagnostics',['--workers','12']),('foundation_diagnostics',['--revision','repaired','--workers','4']),('foundation_precision_checks',[])]]
        for f in futures:f.result()
    task('foundation_report')
