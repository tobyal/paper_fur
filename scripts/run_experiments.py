"""Resume-safe batch runner. Every job has a separate process and bounded runtime."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse, subprocess, sys, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from fur.io import *

def execute(job):
    out=ROOT/job["output"]
    out.mkdir(parents=True,exist_ok=True)
    if (out/"metrics.json").exists():
        return load(out/"metrics.json")
    dump(out/"job.json",job)
    with (out/"process.log").open("w") as log:
        try:
            proc=subprocess.run([sys.executable,str(ROOT/"scripts/worker.py"),str(out/"job.json")],
                                stdout=log,stderr=subprocess.STDOUT,timeout=180,cwd=ROOT)
            status="process_failed" if proc.returncode else "missing_result"
        except subprocess.TimeoutExpired:
            status="timeout"
    if (out/"metrics.json").exists():
        return load(out/"metrics.json")
    # Failures remain in denominators, with missing performance values kept null.
    from fur.evaluate import evaluate
    metrics=evaluate({"spaces":[],"adjacency":[]},load(ROOT/job["truth_path"]))
    metrics.pop("matching")
    row={**job,**metrics,"status":status,"conversion_success":False,"pipeline_seconds":180 if status=="timeout" else None,
         "peak_rss_mb":None}
    dump(out/"metrics.json",row)
    return row

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--workers",type=int,default=6)
    p.add_argument("--pilot",action="store_true")
    p.add_argument("--clean-only",action="store_true")
    args=p.parse_args()
    manifest={c["case_id"]:c for c in load(ROOT/"data/processed/manifest.json")}
    variants=load(ROOT/"data/corrupted/manifest.json")
    config=load(ROOT/"configs/experiment_v1.json")
    if args.pilot:
        development=sorted([c for c in manifest.values() if c["split"]=="development" and c["core"]],key=lambda c:c["zones_idf"])
        case=development[0]["case_id"]
        variants=[v for v in variants if v["case_id"]==case and (v["variant"]=="clean" or (v["severity"]==3 and v["location"]=="exterior"))]
    if args.clean_only:
        variants=[v for v in variants if v["variant"]=="clean"]
    jobs=[]
    for v in variants:
        methods=config["methods"] if v["core"] else ["CCR-Raw","CCR-Full"]
        if v["variant"]=="clean":
            methods=methods+config["clean_extra_methods"]
        for method in methods:
            jobs.append({**v,"method":method,"truth_path":manifest[v["case_id"]]["truth_path"],
                         "input_faces":manifest[v["case_id"]]["faces"],
                         "output":f"experiments/v1/{v['case_id']}/{v['variant']}/{method}"})
    dump(ROOT/"experiments"/("pilot_jobs.json" if args.pilot else "jobs_v1.json"),jobs)
    start=time.perf_counter()
    rows=[]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures={pool.submit(execute,j):j for j in jobs}
        for future in as_completed(futures):
            r=future.result()
            rows.append(r)
            if len(rows)%20==0 or len(rows)==len(jobs):
                print(f"{len(rows)}/{len(jobs)} completed; {time.perf_counter()-start:.1f}s; last={r['case_id']} {r['method']} {r['status']}",flush=True)
    dump(ROOT/"results/v1"/("pilot_metrics.json" if args.pilot else "case_metrics.json"),rows)
    print("Finished",len(rows),"jobs",flush=True)

if __name__=="__main__":
    main()
