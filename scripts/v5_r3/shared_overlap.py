"""Overlap ready shared-pool controls with remaining reconstruction, without duplicates."""
import sys,os,signal,time,subprocess,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump
from run_matrix import jobs,strict

def master_pid():
    matches=[]
    for directory in Path('/proc').iterdir():
        if not directory.name.isdigit():continue
        try:args=(directory/'cmdline').read_bytes().split(b'\0')
        except (OSError,ProcessLookupError):continue
        if b'scripts/v5_r3/execute.py' in args and directory.stat().st_uid==os.getuid():matches.append(int(directory.name))
    assert len(matches)<=1,matches
    return matches[0] if matches else None

if __name__=='__main__':
    required=[j for j in jobs() if strict(j)];log=Path('/tmp/paper_fur_v5_r3_execution.log')
    while True:
        pid=master_pid()
        if pid is None:print('No active master; no action',flush=True);sys.exit(0)
        starts=[line for line in log.read_text().splitlines() if line.startswith('START ')]
        if not starts or 'run_matrix.py' not in starts[-1]:print('Master already advanced; no action',flush=True);sys.exit(0)
        if all((ROOT/'experiments/v5_r3/matrix'/j['id']/'RAEK-V5/result.json').exists() for j in required):break
        time.sleep(10)
    os.kill(pid,signal.SIGSTOP)
    try:
        starts=[line for line in log.read_text().splitlines() if line.startswith('START ')]
        if 'run_matrix.py' not in starts[-1]:print('Master advanced during handoff; no duplicate launch',flush=True);sys.exit(0)
        print('Shared controls starting; only orchestration parent is stopped, reconstruction children continue',pid,flush=True)
        start=time.perf_counter();process_log=ROOT/'experiments/v5_r3/execution/shared_pool_overlap.log'
        with process_log.open('w') as stream:result=subprocess.run([sys.executable,'scripts/v5_r3/shared_pool.py','--workers','12'],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
        record={'returncode':result.returncode,'seconds':time.perf_counter()-start,'ready_inputs':len(required),'main_parent_pid':pid,'execution_counts':load(ROOT/'results/v5/shared_pool_execution.json'),'policy':'immutable completed RAEK inputs; reconstruction continues; master prevented from launching duplicate shared controls'}
        dump(ROOT/'results/v5/shared_pool_overlap_execution.json',record);print(record,flush=True)
    finally:
        try:os.kill(pid,signal.SIGCONT)
        except ProcessLookupError:pass
        print('Orchestration parent resumed',flush=True)
