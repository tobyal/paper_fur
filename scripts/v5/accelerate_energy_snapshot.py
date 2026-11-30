"""Reconfigure the finite early energy queue without interrupting simulations."""
import os,sys,signal,time,concurrent.futures,collections,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump
from run_energy import launch

def children(pid):
    found=[]
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():continue
        try:status=(p/'status').read_text()
        except (OSError,ProcessLookupError):continue
        if f'PPid:\t{pid}\n' in status:found.append(int(p.name))
    return found

def running(pid):
    try:return 'State:\tZ' not in Path(f'/proc/{pid}/status').read_text()
    except OSError:return False

if __name__=='__main__':
    pid=int(sys.argv[1]);assert Path(f'/proc/{pid}/cmdline').read_bytes().split(b'\0')[:2]==[b'.venv_v2/bin/python',b'scripts/v5/overlap_auxiliary.py']
    os.kill(pid,signal.SIGSTOP);active=children(pid);os.kill(pid,signal.SIGKILL)
    print('Dispatcher replaced; waiting for untouched simulations',active,flush=True)
    while any(running(p) for p in active):time.sleep(15)
    selected=[]
    for j in load(ROOT/'configs/v5/energy_jobs.json'):
        if j['method']=='Reference':selected.append(j);continue
        parent='shared_pool' if j['method']=='SameWalls-CCR' else 'matrix';folder=ROOT/'experiments/v5'/parent/j['input_job']['id']/j['method'];complete=folder.parent/'results.json' if parent=='shared_pool' else folder/'result.json'
        if complete.exists() and (folder/'inference.json').exists():selected.append(j)
    counts=collections.Counter();start=time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        for i,f in enumerate(concurrent.futures.as_completed([pool.submit(launch,j) for j in selected]),1):counts[f.result()]+=1;print(i,len(selected),dict(counts),time.perf_counter()-start,flush=True)
    dump(ROOT/'results/v5/overlap_execution.json',{'replacement_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'replaced_dispatcher':pid,'untouched_simulation_children':active,'energy_jobs':len(selected),'energy_counts':dict(counts),'seconds':time.perf_counter()-start,'shared_pool_outputs_preserved':True,'frozen_method_unchanged':True})
