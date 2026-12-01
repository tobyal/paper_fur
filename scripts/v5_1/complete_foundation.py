"""Prioritize actual foundation controls while the remaining mirror prep runs."""
import sys,subprocess,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load
from revise_foundation import task

if __name__=='__main__':
    js=[j for j in load(ROOT/'configs/v5_1/existing_inputs.json') if j['variant']=='clean' and j['condition']=='H0' and (j['case_id'].startswith('independent') or j['case_id'] in ['2193_19_54_128_409','1196_26_63_131_358','5914_33_53_142_380'])]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        fs=[pool.submit(task,'data',['--split','existing','--one',j['id']]) for j in js]
        for f in fs:f.result()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        fs=[pool.submit(task,n,a) for n,a in [('model_geometry_diagnostics',['--workers','12']),('candidate_diagnostics',['--workers','12']),('foundation_diagnostics',['--revision','repaired','--workers','4']),('foundation_precision_checks',[])]]
        for f in fs:f.result()
    task('foundation_report')
