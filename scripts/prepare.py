import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from fur.dataset import build_dataset
from fur.corrupt import generate
from fur.io import ROOT, dump
manifest=build_dataset()
variants=generate(manifest,seeds=(31,))
dump(ROOT/"configs/experiment_v1.json",{
    "version":"1.0.0","seed":31,"split_seed":"fur-v1-split-20261130",
    "core_per_split":[6,6,12],"methods":["CCR-Raw","CCR-Full","Geometry","Knowledge-Static","Ours-V1","Ours-NoHost"],
    "clean_extra_methods":["BTG","VFG"],"snap_tolerance_m":.65,
    "closure_weight":1.4,"host_weight":.8,"space_iou_threshold":.5,
    "worker_count":6,"case_timeout_seconds":180,
    "geometry_cases":len(manifest),"core_buildings":sum(c["core"] for c in manifest),"variants":len(variants),
    "parameter_policy":"Fixed engineering choices before held-out experiments; development pilot only.",
    "simulation":"EnergyPlus 23.1, Beijing EPW, identical ideal-load schedules and constructions across methods"})
print("Prepared",len(manifest),"unique buildings;",sum(c["core"] for c in manifest),"core;",len(variants),"inputs",flush=True)
