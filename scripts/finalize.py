"""Wait for the current experiment matrix, then regenerate every deliverable."""
from pathlib import Path
import sys,subprocess,time,json
root=Path(__file__).resolve().parents[1]
while True:
    jobs=json.loads((root/"experiments/energy_jobs_v1.json").read_text())
    remaining=[j for j in jobs if not (root/j["output"]/"result.json").exists()]
    if not remaining:break
    print("Awaiting",len(remaining),"energy results",flush=True)
    time.sleep(30)
for script in ["normalize_cache_provenance.py","capture_environment.py","export_graph_examples.py","summarize.py","figures.py","report.py","audit.py"]:
    print("Running",script,flush=True)
    subprocess.run([sys.executable,str(root/"scripts"/script)],cwd=root,check=True)
print("All final deliverables generated and audited",flush=True)
