"""Run fixed, complexity-stratified test buildings; await actual inference outputs."""
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
import argparse,subprocess,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import numpy as np
from fur.io import *
from fur.simulation import THERMAL

def prepare_jobs():
    manifest=load(ROOT/"data/processed/manifest.json")
    test=sorted([c for c in manifest if c["core"] and c["split"]=="test"],key=lambda c:(c["zones_idf"],c["case_id"]))
    selected=[test[i] for i in np.linspace(0,len(test)-1,6).round().astype(int)]
    available={(v["case_id"],v["variant"]) for v in load(ROOT/"data/corrupted/manifest.json")}
    jobs=[]
    excluded=[]
    for c in selected:
        common={"case_id":c["case_id"],"split":c["split"],"reference_area_m2":c["floor_area"],"reference_spaces":c["zones_idf"]}
        for method in ["Ground-Truth","Native-Reference"]:
            jobs.append({**common,"variant":"clean","method":method,"defect":"clean","severity":0,
                         "prediction":c["truth_path"],"geometry":c["clean_path"],
                         "source_idf":str(Path(c["source_dir"])/"in.idf"),
                         "output":f"experiments/energy_v1/{c['case_id']}/clean/{method}"})
        variants=[("clean","clean","none",0)]+[(f"{d}_exterior_L3_S31",d,"exterior",3) for d in ["gaps","missing","displacement"]]
        variants += [("missing_interior_L3_S31","missing","interior",3)]
        for variant,defect,location,severity in variants:
            if (c["case_id"],variant) not in available:
                excluded.append({"case_id":c["case_id"],"variant":variant,"methods":["CCR-Full","Geometry","Ours-V1"],
                                 "reason":"No eligible interior wall in this building; no corrupted geometry was generated"})
                continue
            for method in ["CCR-Full","Geometry","Ours-V1"]:
                experiment=f"experiments/v1/{c['case_id']}/{variant}/{method}"
                geometry=f"{experiment}/repaired.geo" if method!="CCR-Full" else c["clean_path"] if variant=="clean" else f"data/corrupted/{c['case_id']}/{variant}/observed.geo"
                jobs.append({**common,"variant":variant,"method":method,"defect":defect,"location":location,"severity":severity,
                             "prediction":experiment+"/prediction.json","geometry":geometry,"metrics":experiment+"/metrics.json",
                             "output":f"experiments/energy_v1/{c['case_id']}/{variant}/{method}"})
    dump(ROOT/"configs/thermal_v1.json",THERMAL)
    dump(ROOT/"experiments/energy_jobs_v1.json",jobs)
    dump(ROOT/"experiments/energy_exclusions_v1.json",excluded)
    return jobs

def execute(job):
    out=ROOT/job["output"]
    out.mkdir(parents=True,exist_ok=True)
    if (out/"result.json").exists():
        return load(out/"result.json")
    if "metrics" in job and not load(ROOT/job["metrics"]).get("conversion_success"):
        r={**job,"status":"upstream_failed","error":"No valid reconstructed geometry"}
        dump(out/"result.json",r)
        return r
    dump(out/"job.json",job)
    with (out/"worker.log").open("w") as log:
        try:
            p=subprocess.run([sys.executable,str(ROOT/"scripts/energy_worker.py"),str(out/"job.json")],stdout=log,stderr=subprocess.STDOUT,timeout=900)
            status="worker_failed"
        except subprocess.TimeoutExpired:
            status="timeout"
    if (out/"result.json").exists():
        return load(out/"result.json")
    row={**job,"status":status}
    dump(out/"result.json",row)
    return row

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,default=4)
    args=parser.parse_args()
    pending=prepare_jobs()
    total=len(pending)
    rows=[]
    start=time.perf_counter()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        running={}
        while pending or running:
            for job in pending[:]:
                if len(running)>=args.workers:
                    break
                if "metrics" not in job or (ROOT/job["metrics"]).exists():
                    running[pool.submit(execute,job)]=job
                    pending.remove(job)
            if not running:
                time.sleep(5)
                continue
            done,_=wait(running,timeout=5,return_when=FIRST_COMPLETED)
            for f in done:
                job=running.pop(f)
                row=f.result()
                rows.append(row)
                dump(ROOT/"results/v1/energy_results.json",rows)
                print(f"{len(rows)}/{total}: {job['case_id']} {job['variant']} {job['method']}: {row['status']} ({time.perf_counter()-start:.1f}s)",flush=True)
    print("Energy batch complete",len(rows),flush=True)

if __name__=="__main__":
    main()
