"""Finite tail queue; only orchestration changes, case flock protects frozen work."""
import sys,time,concurrent.futures,collections,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import dump
from run_matrix import jobs,launch
if __name__=='__main__':
    cohorts=[]
    for cohort in ['historical','independent']:
        cohorts.append(list(reversed([j for j in jobs() if j['cohort']==cohort and not (ROOT/'experiments/v5/matrix'/j['id']/'status.json').exists()]))[:64])
    # Interleave the two cohorts so all workers do independent cases as well.
    selected=[j for pair in itertools.zip_longest(*cohorts) for j in pair if j is not None];counts=collections.Counter();start=time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        for i,f in enumerate(concurrent.futures.as_completed([pool.submit(launch,j) for j in selected]),1):
            counts[f.result()]+=1;print(i,len(selected),dict(counts),time.perf_counter()-start,flush=True)
    dump(ROOT/'results/v5/tail_queue_execution.json',{'conditions':len(selected),'counts':dict(counts),'seconds':time.perf_counter()-start})
