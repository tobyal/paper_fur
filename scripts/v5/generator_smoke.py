"""Pre-freeze engineering compatibility case; never one of the independent seeds."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from independent_buildings import build
from fur.io import dump,write_geo
from fur_v3.knowledge_reasoning import finish
from fur_v3.simulation import export
from fur_v5.simulation import simulate
if __name__=='__main__':
    out=ROOT/'experiments/v5/generator_compatibility';out.mkdir(parents=True,exist_ok=True);faces,truth,metadata=build(71019,2)
    write_geo(out/'observed.geo',faces);dump(out/'reference.json',truth);state,audit=finish(truth['spaces'],faces,out);idf,export_audit=export(state,faces,out/'energy','differential');performance=simulate(idf)
    dump(out/'result.json',{'scope':'development compatibility only; seed 71019 excluded from independent dataset','metadata':metadata,'engineering':audit,'export':export_audit,'simulation':{k:v for k,v in performance.items() if k!='zone_annual'}});print(performance['status'],performance.get('source_directory'))
