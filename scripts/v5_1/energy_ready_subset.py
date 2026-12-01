"""Run already-ready frozen E8 cases while unrelated historical inference finishes."""
import sys,subprocess,concurrent.futures,fcntl,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load
from energy_matrix import ENERGY_ROOT

if __name__=='__main__':
    tasks=[t for t in load(ROOT/'configs/v5_1/energy_plan.json')['tasks'] if t['cohort']=='new_test' and t['method']!='Reference'];counts=collections.Counter()
    def launch(t):
        out=ENERGY_ROOT/t['id'];out.mkdir(parents=True,exist_ok=True)
        with (out/'launch.lock').open('w') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            if not (out/'result.json').exists():
                with (out/'process.log').open('w') as log:subprocess.run([sys.executable,str(ROOT/'scripts/v5_1/energy_matrix.py'),'--one',t['id']],stdout=log,stderr=subprocess.STDOUT,check=True,cwd=ROOT)
        return load(out/'result.json')
    with concurrent.futures.ThreadPoolExecutor(max_workers=24) as pool:
        for i,future in enumerate(concurrent.futures.as_completed([pool.submit(launch,t) for t in tasks]),1):
            r=future.result();counts[r['status']]+=1
            if i%10==0:print(i,len(tasks),dict(counts),flush=True)
    print('READY E8 SUBSET COMPLETE',dict(counts),flush=True)
