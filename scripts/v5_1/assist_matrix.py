"""Safely add workers to a running frozen suite without duplicate inference.

Only the named coordinator is temporarily stopped. Its existing child workers
finish normally; these indices are excluded from the assistance set. The
coordinator is always resumed and retains responsibility for its final table.
"""
import sys,os,signal,time,argparse,subprocess,concurrent.futures,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load
from experiment import identity
from run_matrix import inputs

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--pid',type=int,required=True);p.add_argument('--suite',required=True);p.add_argument('--workers',type=int,default=48);a=p.parse_args()
    def command(pid):return Path(f'/proc/{pid}/cmdline').read_bytes().decode().split('\0')[:-1]
    cmd=command(a.pid);assert any(v.endswith('/scripts/v5_1/run_matrix.py') or v=='scripts/v5_1/run_matrix.py' for v in cmd);assert cmd[cmd.index('--suite')+1]==a.suite and '--one' not in cmd
    tasks=load(ROOT/f'configs/v5_1/{a.suite}_plan.json')['tasks'];js=inputs();cfg=load(ROOT/'configs/v5_1/protocol.json');root=ROOT/'experiments/v5_1/matrix';stopped=False
    try:
        os.kill(a.pid,signal.SIGSTOP);stopped=True
        for _ in range(200):
            state=next(l for l in Path(f'/proc/{a.pid}/status').read_text().splitlines() if l.startswith('State:'))
            if 'T' in state:break
            time.sleep(.01)
        assert 'T' in state,'Coordinator did not stop'
        active=set()
        for proc in Path('/proc').iterdir():
            if not proc.name.isdigit():continue
            try:
                status=proc.joinpath('status').read_text();ppid=int(next(l.split(':')[1] for l in status.splitlines() if l.startswith('PPid:')))
                if ppid!=a.pid:continue
                argv=command(int(proc.name))
                if '--one' in argv and '--suite' in argv and argv[argv.index('--suite')+1]==a.suite:active.add(int(argv[argv.index('--one')+1]))
            except (FileNotFoundError,ProcessLookupError,PermissionError):continue
        todo=[]
        for i,t in enumerate(tasks):
            _,out=identity(js[t['input_id']],t['method'],cfg,root,t['intervention'])
            if i not in active and not (out/'result.json').exists():todo.append((i,t,out))
        print('ASSIST',a.suite,'coordinator',a.pid,'adopted_children',len(active),'additional_tasks',len(todo),'workers',a.workers,flush=True)
        def launch(item):
            i,t,out=item;out.mkdir(parents=True,exist_ok=True)
            if not (out/'result.json').exists():
                with (out/'assisted_process.log').open('w') as log:subprocess.run([sys.executable,str(ROOT/'scripts/v5_1/run_matrix.py'),'--suite',a.suite,'--one',str(i)],stdout=log,stderr=subprocess.STDOUT,check=True,cwd=ROOT)
            return load(out/'result.json')['status']
        count=collections.Counter()
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
            for i,f in enumerate(concurrent.futures.as_completed([pool.submit(launch,t) for t in todo]),1):
                count[f.result()]+=1
                if i%40==0:print(i,len(todo),dict(count),flush=True)
        print('ASSIST COMPLETE',dict(count),flush=True)
    finally:
        if stopped:
            os.kill(a.pid,signal.SIGCONT);print('COORDINATOR RESUMED',a.pid,flush=True)
