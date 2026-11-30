from pathlib import Path
import json,time,shutil
import psutil
root=Path(__file__).resolve().parents[1]
shutil.copy2(root/"experiments/energy_jobs_v1.json",root/"logs/energy_jobs_initial.json")
for p in psutil.process_iter(["pid","cmdline","cwd"]):
    args=p.info["cmdline"] or []
    if p.info["cwd"]==str(root) and "scripts/run_energy.py" in args:
        children=p.children(recursive=True)
        print("Stopping coordinator",p.pid,"and allowing active simulations to finish",[c.pid for c in children],flush=True)
        p.terminate()
        alive=children
        for attempt in range(30):
            _,alive=psutil.wait_procs(alive,timeout=30)
            if not alive:
                break
            print("Active simulations finishing:",[c.pid for c in alive],flush=True)
        if alive:
            raise RuntimeError("Active simulations still running; restart manually after completion")
print("Active simulations completed; ready to resume",flush=True)
