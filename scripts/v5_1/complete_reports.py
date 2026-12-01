"""Postprocess completed finite suites without interrupting annual simulations."""
import sys,time,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def run(name):
    print('START',name,flush=True);subprocess.run([sys.executable,str(ROOT/'scripts/v5_1'/name)],cwd=ROOT,check=True);print('DONE',name,flush=True)

if __name__=='__main__':
    required=['known_matrix','independent_matrix','mechanisms_matrix','identifiability_matrix','shared_pool']
    while not all((ROOT/f'results/v5_1/{name}.json').exists() for name in required):time.sleep(15)
    run('capture_failures.py');run('analyze_results.py');run('qualitative_figures.py')
    while not (ROOT/'results/v5_1/energy_matrix.json').exists():time.sleep(15)
    sys.path.insert(0,str(ROOT/'scripts/v5_1'));from analyze_results import energy_summary
    energy_summary();run('write_report.py');print('REPORTS COMPLETE',flush=True)
