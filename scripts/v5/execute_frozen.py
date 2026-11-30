"""Finite monitored run after explicit method freeze; no automatic model selection."""
import sys,subprocess,os,time,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];PY=str(ROOT/'.venv_v2/bin/python')
def call(script,args=()):
    env=os.environ.copy();env['PYTHONPATH']='src:third_party/moosas';out=ROOT/'experiments/v5/execution';out.mkdir(parents=True,exist_ok=True);name=Path(script).stem
    with (out/(name+'.log')).open('a') as log:
        print('START',name,time.time(),flush=True);r=subprocess.run([PY,script,*args],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT);print('END',name,r.returncode,time.time(),flush=True)
    if r.returncode:raise RuntimeError(script+' failed; retained logs')
if __name__=='__main__':
    assert (ROOT/'configs/v5/frozen_protocol.json').exists()
    out=ROOT/'experiments/v5/execution';out.mkdir(parents=True,exist_ok=True);env=os.environ.copy();env['PYTHONPATH']='src:third_party/moosas'
    with (out/'independent_buildings.log').open('a') as stream:
        generator=None if (ROOT/'configs/v5/independent_inputs.json').exists() else subprocess.Popen([PY,'scripts/v5/independent_buildings.py'],cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
        call('scripts/v5/run_matrix.py',['--phase','all','--workers','16'])
        if generator is not None:assert generator.wait()==0,'Independent generation failed'
    call('scripts/v5/run_matrix.py',['--phase','independent','--workers','12'])
    call('scripts/v5/shared_pool.py',['--workers','12'])
    call('scripts/v5/provenance_revision.py',['--workers','24'])
    call('scripts/v5/run_energy.py',['--plan','--workers','24'])
    call('scripts/v5/summarize.py');call('scripts/v5/audit.py');call('scripts/v5/figures.py');call('scripts/v5/report.py')
    print('FINITE V5 EXPERIMENT FINISHED',flush=True)
