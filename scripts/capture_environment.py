import sys,platform,subprocess,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import psutil
from fur.io import *

def command(args):
    p=subprocess.run(args,text=True,capture_output=True)
    return p.stdout.strip()

info={"python":sys.version,"platform":platform.platform(),"cpu_count_logical":os.cpu_count(),
      "memory_total_gib":psutil.virtual_memory().total/2**30,"workspace":str(ROOT),
      "cpu":command(["lscpu"]),"load_average_at_capture":list(os.getloadavg()),
      "gpu":command(["nvidia-smi","--query-gpu=name,memory.total","--format=csv,noheader"]),
      "energyplus":command([str(ROOT/"third_party/energyplus/energyplus"),"--version"]),
      "upstream_commit":command(["git","-C",str(ROOT/"third_party/moosas"),"rev-parse","HEAD"]),
      "upstream_worktree_changes":command(["git","-C",str(ROOT/"third_party/moosas"),"status","--porcelain"]),
      "reconstruction_workers":12,"energy_workers":6,"blas_threads":1,"priority_nice":10}
dump(ROOT/"references/environment.json",info)
print({k:v for k,v in info.items() if k not in ["cpu","gpu"]})
