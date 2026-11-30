import sys,json,traceback,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump
from fur_v2.m6_transformation import run
records=[]
for source in sorted((ROOT/'experiments/v2/boundary_transform').glob('*/native/engineering_relations.json')):
    state=load(source);out=source.parent/'native_isolated';out.mkdir(parents=True,exist_ok=True);start=time.perf_counter();record={'case_id':source.parent.parent.name}
    try:output,audit=run(state,'native',{},out);record.update(status='ok',output=output,audit=audit)
    except Exception as error:record.update(status='failed',error=str(error),traceback=traceback.format_exc())
    record['seconds']=time.perf_counter()-start;dump(out/'result.json',record);records.append(record);print(json.dumps(record),flush=True)
dump(ROOT/'results/v2/native_export_results.json',records)
