"""Flatten existing exact-input cache chains without changing any simulation value."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from fur.io import ROOT,load,dump
from fur.simulation import resolve_simulation_source

changes=[]
for job in load(ROOT/"experiments/energy_jobs_v1.json"):
    folder=ROOT/job["output"]
    row=load(folder/"result.json")
    if row.get("simulation_executed",True) or row["status"]!="ok":continue
    source,original=resolve_simulation_source(folder)
    resolved=str(source.relative_to(ROOT))
    if row["source_simulation_dir"]!=resolved:
        changes.append({"output":job["output"],"previous_source":row["source_simulation_dir"],"actual_source":resolved})
        for name in ["result.json","simulation_result.json"]:
            record=load(folder/name)
            record.update(source_simulation_dir=resolved,source_runtime_seconds=original["runtime_seconds"])
            dump(folder/name,record)
for path in (ROOT/"experiments/energy_cache").glob("*.json"):
    record=load(path)
    source,result=resolve_simulation_source(record["source"])
    if str(source)!=record["source"]:dump(path,{"source":str(source),"result":result})
history=ROOT/"results/v1/cache_provenance_normalization.json"
previous=load(history).get("changes",[]) if history.exists() else []
dump(history,{
    "reason":"Early cache adoption could reference another cache entry; flattened after final audit.",
    "verification":"IDF and hourly CSV SHA-256 identical at every hop; raw completion record verified.",
    "numerical_outputs_changed":False,"changes":previous+changes})
print(f"Normalized {len(changes)} cache provenance chains; numerical outputs unchanged",flush=True)
