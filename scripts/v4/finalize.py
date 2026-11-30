#!/usr/bin/env python3
"""Wait for the finite experiment batches, then audit and build deliverables."""
import sys,time,subprocess,datetime,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump

def main():
    steps=['summarize','uncertainty','audit','figures','report'];parser=argparse.ArgumentParser();parser.add_argument('--from-step',choices=steps,default=steps[0]);args=parser.parse_args();start=steps.index(args.from_step)
    prerequisites=['results/v4/summary.json','results/v4/uncertainty_summary.json','results/v4/final_audit.json','figures/v4/manifest.json']
    for path in prerequisites[:start]:assert (ROOT/path).exists(),'Missing prior completed step: '+path
    if start>=3:assert all(r['passed'] for r in load(ROOT/'results/v4/final_audit.json'))
    required=['matrix_all.json','energy_execution.json','hypothesis_energy_execution.json'];deadline=time.monotonic()+8*3600
    while not all((ROOT/'results/v4'/p).exists() for p in required):
        if time.monotonic()>deadline:raise TimeoutError('Finite experiment batches did not complete')
        time.sleep(20)
    for name in steps[start:]:
        print(datetime.datetime.now(datetime.timezone.utc).isoformat(),'starting',name,flush=True)
        subprocess.run([sys.executable,str(ROOT/f'scripts/v4/{name}.py')],cwd=ROOT,check=True)
    dump(ROOT/'results/v4/finalization.json',{'status':'complete','steps':steps,'resumed_from':args.from_step,'prior_completed_artifacts_reused':prerequisites[:start],'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
if __name__=='__main__':main()
