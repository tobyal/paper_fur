"""Finite R2 rerun, all raw outputs separate, parameters inherited without retuning."""
import os,sys,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def call(name,args=()):
    out=ROOT/'experiments/v5_r2/execution';out.mkdir(parents=True,exist_ok=True);env=os.environ.copy();env['PYTHONPATH']='src:third_party/moosas'
    print('START',name,time.time(),flush=True)
    with (out/(Path(name).stem+'.log')).open('a') as stream:r=subprocess.run([sys.executable,name,*args],cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
    print('END',name,r.returncode,time.time(),flush=True)
    if r.returncode:raise RuntimeError(name)
if __name__=='__main__':
    assert (ROOT/'configs/v5/frozen_protocol_r2.json').exists()
    call('scripts/v5_r2/run_matrix.py',['--workers','48'])
    call('scripts/v5_r2/shared_pool.py',['--workers','12'])
    call('scripts/v5_r2/run_energy.py',['--plan','--workers','24'])
    for script in ['summarize.py','energy_failure_diagnosis.py','audit.py','figures.py','report.py','update_readme.py']:call('scripts/v5_r2/'+script)
    print('R2 FINITE EXPERIMENT FINISHED',flush=True)
