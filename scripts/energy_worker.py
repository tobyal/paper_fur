import sys,time,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from fur.io import *
from fur.simulation import *

job=load(sys.argv[1])
out=ROOT/job["output"]
out.mkdir(parents=True,exist_ok=True)
row=dict(job)
st=time.perf_counter()
try:
    if job["method"]=="Native-Reference":
        instrument_native_reference(ROOT/job["source_idf"],out/"in.idf")
        row["reference_definition"]="Author IDF with output instrumentation and common EPW only"
    else:
        prediction=load(ROOT/job["prediction"])
        row.update(export_idf(prediction["spaces"],ROOT/job["geometry"],out/"in.idf"))
        row["reference_definition"]="Source IDF geometry with uniform V1 thermal settings" if job["method"]=="Ground-Truth" else "Reconstructed geometry with uniform V1 thermal settings"
    row["export_seconds"]=time.perf_counter()-st
    row.update(run_energy(out/"in.idf",out,native=job["method"]=="Native-Reference"))
except Exception as e:
    traceback.print_exc()
    row.update(status="failed",error=f"{type(e).__name__}: {e}")
row["total_seconds"]=time.perf_counter()-st
dump(out/"result.json",row)
print(job["case_id"],job["variant"],job["method"],row["status"],flush=True)
