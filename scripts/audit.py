"""Final integrity audit, including plan coverage and exact simulation-cache provenance."""
from __future__ import annotations
import sys,re,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import numpy as np
import pandas as pd
from shapely.geometry import shape
from fur.io import *

checks=[]
def check(name,ok,details):
    checks.append({"check":name,"passed":bool(ok),"details":details})

manifest=load(ROOT/"data/processed/manifest.json")
variants=load(ROOT/"data/corrupted/manifest.json")
jobs=load(ROOT/"experiments/jobs_v1.json")
ejobs=load(ROOT/"experiments/energy_jobs_v1.json")
case_to_split={c["case_id"]:c["split"] for c in manifest}
check("split_integrity",all(v["split"]==case_to_split[v["case_id"]] for v in variants),f"{len(variants)} variants inherit building split")
check("geometry_group_uniqueness",len({c["group_id"] for c in manifest})==len(manifest),f"{len(manifest)} distinct geometry groups")
downloads=load(ROOT/"data/raw/download_manifest.json")
bad=[f["name"] for f in downloads if hashlib.md5((ROOT/f["local_path"]).read_bytes()).hexdigest()!=f["computed_md5"]]
check("public_download_checksums",not bad,{"files":len(downloads),"bad":bad})
missing=[j["output"] for j in jobs if not (ROOT/j["output"]/"metrics.json").exists()]
check("conversion_plan_complete",not missing,{"planned":len(jobs),"missing":missing})
metrics=[load(ROOT/j["output"]/"metrics.json") for j in jobs if (ROOT/j["output"]/"metrics.json").exists()]
csv=pd.read_csv(ROOT/"results/v1/case_metrics.csv")
check("conversion_table_cardinality",len(csv)==len(jobs),{"csv_rows":len(csv),"planned":len(jobs)})
invalid=[]
for j,r in zip(jobs,metrics):
    if not r["conversion_success"]:
        continue
    p=load(ROOT/j["output"]/"prediction.json")
    ids={s["id"] for s in p["spaces"]}
    valid=len(ids)==len(p["spaces"]) and all(shape(s["polygon"]).is_valid and s["volume"]>0 for s in p["spaces"])
    valid=valid and all(e["source"] in ids and e["target"] in ids and e["source"]!=e["target"] and e["area"]>0 for e in p["adjacency"])
    if not valid:invalid.append(j["output"])
check("space_graph_well_formed",not invalid,invalid)
frozen=[]
for line in (ROOT/"references/reconstruction_frozen_sha256.txt").read_text().splitlines():
    digest,name=line.split(maxsplit=1)
    if sha256(ROOT/name)!=digest:frozen.append(name)
check("frozen_reconstruction_code",not frozen,frozen)
emissing=[j["output"] for j in ejobs if not (ROOT/j["output"]/"result.json").exists()]
check("energy_plan_complete",not emissing,{"planned":len(ejobs),"missing":emissing})
erows=[load(ROOT/j["output"]/"result.json") for j in ejobs if (ROOT/j["output"]/"result.json").exists()]
ecsv=pd.read_csv(ROOT/"results/v1/energy_case_metrics.csv")
check("energy_table_cardinality",len(ecsv)==len(ejobs),{"csv_rows":len(ecsv),"planned":len(ejobs)})
energy_errors=[]
cache_errors=[]
for r in erows:
    if r["status"]!="ok":continue
    folder=ROOT/r["output"]
    frame=pd.read_csv(folder/"hourly.csv")
    valid=len(frame)==8760 and not frame[["Month","Day","Hour","Minute"]].duplicated().any()
    for key in ["heating_kwh","cooling_kwh"]:
        valid=valid and frame[key].notna().all() and frame[key].min()>-1e-7 and np.isclose(frame[key].sum(),r[key],rtol=1e-8,atol=1e-5)
    if not valid:energy_errors.append(r["output"])
    source=ROOT/r.get("source_simulation_dir",r["output"])
    if not r.get("simulation_executed",True):
        if sha256(source/"in.idf")!=sha256(folder/"in.idf") or sha256(source/"hourly.csv")!=sha256(folder/"hourly.csv"):
            cache_errors.append(r["output"])
    err=source/"eplusout.err"
    if not err.exists() or "EnergyPlus Completed Successfully" not in err.read_text(errors="replace"):
        energy_errors.append(r["output"]+": raw completion record missing")
check("annual_energy_outputs",not energy_errors,energy_errors)
check("exact_cache_provenance",not cache_errors,cache_errors)
captions=load(ROOT/"figures/v1/captions.json")
missing_fig=[f"{name}.{ext}" for name in captions for ext in ["png","pdf","svg"] if not (ROOT/"figures/v1"/(name+"."+ext)).exists()]
check("nineteen_figures_three_formats",len(captions)==19 and not missing_fig,missing_fig)
sources=load(ROOT/"figures/v1/source_manifest.json")
stale=[name for name,digest in sources.items() if sha256(ROOT/name)!=digest]
check("figures_use_final_tables",not stale,stale)
audit_path=ROOT/"results/v1/audit.json"
dump(audit_path,{"status":"checking","checks":checks})
badlinks=[]
for doc in [ROOT/"README.md",ROOT/"reports/v1/EXPERIMENT_REPORT_V1.md"]:
    for target in re.findall(r"\]\(([^)]+)\)",doc.read_text()):
        if target.startswith(("http:","https:","#")):continue
        if not (doc.parent/target.split("#")[0]).exists():badlinks.append(str(doc)+":"+target)
check("report_local_links",not badlinks,badlinks)
result={"status":"passed" if all(c["passed"] for c in checks) else "failed", "checks":checks,
        "conversion_jobs":len(jobs),"energy_conditions":len(ejobs),"figures":len(captions)}
dump(audit_path,result)
print(result["status"],len(checks),"checks",flush=True)
for c in checks:
    if not c["passed"]:print(c,flush=True)
sys.exit(0 if result["status"]=="passed" else 1)
