import sys,json,concurrent.futures,subprocess,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump
from fur.simulation import instrument_native_reference,_run_energy_uncached
from fur_v2.m7_simulation import read_zone_energy

def worker(source):
    out=source.parent/'energy_v2';out.mkdir(parents=True,exist_ok=True);record={'case_id':source.parent.parent.name,'method':source.parent.name,'source_idf':str(source)}
    try:
        instrument_native_reference(source,out/'instrumented.idf')
        result=_run_energy_uncached(out/'instrumented.idf',out/'raw',native=True,timeout=600)
        if result['status']=='ok':result['zone_annual']=read_zone_energy(out/'raw/eplusout.sql',out/'raw/zone_hourly.csv.gz')
        record.update(status=result['status'],performance=dict(result,source_directory=str(out/'raw')),native_reference=True,
                      interpretation='Historical native KG-to-IDF thermal/operational defaults; separate from uniform-thermal comparisons')
    except Exception as e:record.update(status='failed',error=str(e),traceback=traceback.format_exc())
    dump(out/'result.json',record);return record

if __name__=='__main__':
    if len(sys.argv)>1:
        print(json.dumps(worker(Path(sys.argv[1]))),flush=True)
    else:
        inputs=sorted((ROOT/'experiments/v2/legacy').glob('*/*/native.idf'))
        def launch(p):
            log=p.parent/'native_energy.log'
            with log.open('w') as f:subprocess.run([sys.executable,__file__,str(p)],stdout=f,stderr=subprocess.STDOUT,timeout=900)
            return load(p.parent/'energy_v2/result.json')
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            rows=list(pool.map(launch,inputs))
        dump(ROOT/'results/v2/legacy_energy_results.json',rows)
