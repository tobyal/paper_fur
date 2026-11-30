"""Finite dependency-aware handoff, not a recurring scheduled task."""
import os,sys,time,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from run_matrix import jobs
if __name__=='__main__':
    required=[ROOT/'results/v5'/name for name in ['overlap_execution.json','shared_ready_execution.json','provenance_revision.json']]
    while True:
        items=jobs();done=sum((ROOT/'experiments/v5/matrix'/j['id']/'status.json').exists() for j in items);aux=all(p.exists() for p in required)
        print('handoff waiting',done,len(items),'auxiliary snapshots finished',aux,flush=True)
        if done==426==len(items) and aux:break
        time.sleep(30)
    env=os.environ.copy();env['PYTHONPATH']='src:third_party/moosas'
    result=subprocess.run([sys.executable,'scripts/v5/execute_frozen.py'],cwd=ROOT,env=env)
    raise SystemExit(result.returncode)
