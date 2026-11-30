"""Increase local experiment concurrency without touching unrelated server jobs."""
from pathlib import Path
import json,time
import psutil
root=Path(__file__).resolve().parents[1]
records=[]
for p in psutil.process_iter(["pid","cmdline","cwd"]):
    args=p.info["cmdline"] or []
    if p.info["cwd"]==str(root) and "scripts/run_experiments.py" in args and "--workers" in args:
        children=p.children(recursive=True)
        records.append({"orchestrator_pid":p.pid,"command":args,"children":[c.pid for c in children]})
        p.terminate()
        _,alive=psutil.wait_procs(children,timeout=45)
        for child in alive:
            cmd=child.cmdline()
            if str(root/"scripts/worker.py") in cmd:
                child.terminate()
        psutil.wait_procs(alive,timeout=5)
(root/"logs/restart_batch.json").write_text(json.dumps(records,indent=2))
print(records,flush=True)
