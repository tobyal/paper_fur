"""Case-isolated spare-capacity queue; nonblocking locks prevent duplicate work."""
import sys,argparse,subprocess,collections,concurrent.futures,fcntl,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump
from run_matrix import jobs,execute,BASELINES

def one(job):
    folder=ROOT/'experiments/v5_r3/matrix'/job['id'];folder.mkdir(parents=True,exist_ok=True)
    with (folder/'execution.lock').open('a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return 75
        if not (folder/'status.json').exists():execute(job,folder)
    return 0

def launch(job):
    folder=ROOT/'experiments/v5_r3/matrix'/job['id'];folder.mkdir(parents=True,exist_ok=True)
    if (folder/'status.json').exists():return 'cached'
    with (folder/'process.log').open('a') as stream:
        try:r=subprocess.run([sys.executable,__file__,'--one',job['id']],stdout=stream,stderr=subprocess.STDOUT,timeout=3600)
        except subprocess.TimeoutExpired:return 'timeout'
    if r.returncode==75:return 'busy_in_main_queue'
    return 'complete' if (folder/'status.json').exists() else 'process_failed'

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--one');parser.add_argument('--workers',type=int,default=32);args=parser.parse_args();js=jobs()
    if args.one:sys.exit(one(next(j for j in js if j['id']==args.one)))
    def measured_cost(job):
        folder=ROOT/'experiments/v5_r2/matrix'/job['id']
        return sum(load(p).get('seconds',0) for p in folder.glob('*/result.json') if p.parent.name not in BASELINES+['Building-Routing','Local-Routing','Oracle-Routing'])
    js.sort(key=measured_cost);counts=collections.Counter();start=time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i,future in enumerate(concurrent.futures.as_completed([pool.submit(launch,j) for j in js]),1):counts[future.result()]+=1;print(i,len(js),dict(counts),time.perf_counter()-start,flush=True)
    dump(ROOT/'results/v5/supplement_r3.json',{'counts':dict(counts),'workers':args.workers,'seconds':time.perf_counter()-start,'policy':'ascending measured R2 compute cost, no accuracy-based decisions; case process isolation and nonblocking case lock'})
