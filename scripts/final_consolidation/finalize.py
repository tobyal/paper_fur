"""Finish this delivery only after every predeclared C5 member has a result."""
import time,subprocess
from common import *

def call(name,*args):
    print('FINALIZE',name,*args,flush=True)
    subprocess.run([sys.executable,str(Path(__file__).parent/(name+'.py')),*args],cwd=ROOT,check=True)

def main():
    cfg=load(CONFIG/'protocol.json')['C5'];keys=['__'.join([c,k,p]) for c in cfg['cases'] for k in cfg['conditions'] for p in cfg['pipelines']]
    tasks=load(CONFIG/'energy_plan_C5.json')
    while not all((BASE/'public'/k/'result.json').exists() for k in keys) or not all((BASE/'energy'/t['id']/'result.json').exists() for t in tasks):time.sleep(15)
    # An already launched legacy worker must not misclassify a solver timeout
    # as a pre-solver conversion failure. Stop for an explicit logged repair.
    for t in tasks:
        r=load(BASE/'energy'/t['id']/'result.json')
        assert not (r['solver_status']=='not_run' and 'TimeoutExpired' in r.get('error','')),'Legacy solver timeout needs failure-stage reconciliation'
    call('public','--finish');call('energy','--study','C5','--finish');call('public_audit');call('analyze');call('verify');call('qualitative');call('report');call('delivery_index');call('delivery')
    print('FINALIZE COMPLETE; review figures and Git delivery before publishing',flush=True)

if __name__=='__main__':main()
