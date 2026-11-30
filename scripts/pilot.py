import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from fur.io import *
from fur.dataset import build_dataset
from fur.baseline import reconstruct

manifest = build_dataset()
print("Unique buildings:", len(manifest), "core:", sum(c["core"] for c in manifest), flush=True)
c = sorted([c for c in manifest if c["split"] == "development"], key=lambda c:c["zones_idf"])[0]
st = time.perf_counter()
r = reconstruct(ROOT/c["clean_path"], export_native=ROOT/"results/v1/pilot_native.ttl")
dump(ROOT/"results/v1/pilot.json", {"case":c, "result":r, "seconds":time.perf_counter()-st})
print("PILOT", c["case_id"], "truth", c["zones_idf"], "prediction", len(r["spaces"]), "seconds",time.perf_counter()-st,flush=True)
