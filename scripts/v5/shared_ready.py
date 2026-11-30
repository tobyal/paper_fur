"""Run a finite snapshot of finished reconstruction controls before the full pass."""
import sys,concurrent.futures,collections,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import dump
from run_matrix import jobs,strict
from shared_pool import launch
if __name__=='__main__':
    selected=[j for j in jobs() if strict(j) and (ROOT/'experiments/v5/matrix'/j['id']/'status.json').exists() and not (ROOT/'experiments/v5/shared_pool'/j['id']/'results.json').exists()];counts=collections.Counter();start=time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for i,f in enumerate(concurrent.futures.as_completed([pool.submit(launch,j) for j in selected]),1):counts[f.result()]+=1;print(i,len(selected),dict(counts),time.perf_counter()-start,flush=True)
    dump(ROOT/'results/v5/shared_ready_execution.json',{'conditions':len(selected),'counts':dict(counts),'seconds':time.perf_counter()-start})
