"""One isolated reconstruction/evaluation job with raw artifacts and failure logs."""
import sys, time, traceback, resource, random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import numpy as np
from fur.io import *
from fur.baseline import reconstruct
from fur.knowledge import repair
from fur.topology import knowledge_graph
from fur.evaluate import evaluate

def run(job):
    np.random.seed(31)
    random.seed(31)
    out=ROOT/job["output"]
    out.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    row={k:v for k,v in job.items() if k not in ["truth_path"]}
    audit={"coordinate_repairs":[],"candidates":[],"selected":[],"closure_fraction":None,"added_wall_area":0,
           "geometry_seconds":0,"constraint_seconds":0}
    prediction={"spaces":[],"adjacency":[]}
    try:
        path=ROOT/job["path"]
        if job["method"] in ["Geometry","Knowledge-Static","Ours-V1","Ours-NoHost"]:
            modes={"Geometry":"geometry","Knowledge-Static":"knowledge_static","Ours-V1":"ours","Ours-NoHost":"ours_no_host"}
            faces,audit=repair(read_geo(path),modes[job["method"]])
            path=out/"repaired.geo"
            write_geo(path,faces)
        row["repair_seconds"]=time.perf_counter()-start
        t=time.perf_counter()
        algo=job["method"] if job["method"] in ["BTG","VFG"] else "CCR"
        native=out/"moosas.ttl" if job["variant"]=="clean" else None
        prediction=reconstruct(path,method=algo,full=job["method"]!="CCR-Raw",export_native=native)
        row["transform_seconds"]=time.perf_counter()-t
        row["status"]="ok" if prediction["spaces"] else "empty_model"
        row["conversion_success"]=bool(prediction["spaces"])
    except Exception as exc:
        traceback.print_exc()
        row.update(status="failed",conversion_success=False,error=f"{type(exc).__name__}: {exc}")
    row["pipeline_seconds"]=time.perf_counter()-start
    # Reference access begins only after inference has returned.
    metrics=evaluate(prediction,load(ROOT/job["truth_path"]))
    dump(out/"prediction.json",prediction)
    dump(out/"knowledge.json",knowledge_graph(prediction["spaces"],prediction["adjacency"],
                                              {"source_geometry":job["path"],"repair_log":"repair.json"}))
    dump(out/"repair.json",audit)
    dump(out/"matching.json",metrics.pop("matching"))
    row.update(metrics)
    row.update(peak_rss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,
               closure_fraction=audit["closure_fraction"],added_wall_area=audit["added_wall_area"],
               candidate_count=len(audit["candidates"]),selected_candidate_count=len(audit["selected"]),
               geometry_seconds=audit["geometry_seconds"],constraint_seconds=audit["constraint_seconds"])
    dump(out/"metrics.json",row)
    return row

if __name__=="__main__":
    run(load(sys.argv[1]))
