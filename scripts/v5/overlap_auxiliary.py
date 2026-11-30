"""Finite snapshot of ready controls and energy jobs, ahead of the full matrix.

Run only once while the main execution is still in its first matrix phase.
The normal full pass subsequently observes these completed result caches.
"""
import sys,time,concurrent.futures,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump
from run_matrix import jobs,strict
from shared_pool import launch as shared_launch
from run_energy import plan,launch as energy_launch
def batch(items,fn):
    counts=collections.Counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for i,f in enumerate(concurrent.futures.as_completed([pool.submit(fn,j) for j in items]),1):
            counts[f.result()]+=1;print(fn.__module__,i,len(items),dict(counts),flush=True)
    return dict(counts)
if __name__=='__main__':
    shared=[j for j in jobs() if strict(j) and (ROOT/'experiments/v5/matrix'/j['id']/'status.json').exists()]
    shared_counts=batch(shared,shared_launch)
    planned=plan();refs=[j for j in planned if j['method']=='Reference'];reference_counts=batch(refs,energy_launch)
    ready=[]
    for j in planned:
        if j['method']=='Reference':continue
        parent='shared_pool' if j['method']=='SameWalls-CCR' else 'matrix'
        folder=ROOT/'experiments/v5'/parent/j['input_job']['id']/j['method']
        ready_file=folder.parent/'results.json' if parent=='shared_pool' else folder/'result.json'
        if ready_file.exists() and (folder/'inference.json').exists():ready.append(j)
    energy_counts=batch(ready,energy_launch)
    dump(ROOT/'results/v5/overlap_execution.json',{'shared_jobs':len(shared),'shared_counts':shared_counts,'references':reference_counts,'energy_jobs':len(ready),'energy_counts':energy_counts})
