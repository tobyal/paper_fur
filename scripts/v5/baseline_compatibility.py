"""Check inherited APIs on the separate generator compatibility case before freeze."""
import sys,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump
from fur_v5.cell_view import build
from prepare import prepare
from run_matrix import baseline
if __name__=='__main__':
    job={'id':'generator_compatibility','path':'experiments/v5/generator_compatibility/observed.geo'};prep=prepare(job);arrs=[build(l,prep['candidates']) for l in prep['levels']];rows=[]
    for method in ['CCR-Full','V2-C','GeometryEvidence','Classifier-Cell','GEKR-Adapted','Full-V4']:
        folder=ROOT/'experiments/v5/generator_compatibility'/method;folder.mkdir(parents=True,exist_ok=True)
        try:r=baseline(method,job,prep,arrs,folder);dump(folder/'inference.json',r);row={'method':method,'status':'ok','spaces':len(r['state']['spaces']),'boundaries':len(r['state']['boundaries'])}
        except Exception as e:row={'method':method,'status':'failed','error':repr(e),'traceback':traceback.format_exc()}
        rows.append(row);print(row,flush=True)
    dump(ROOT/'results/v5/generator_baseline_compatibility.json',rows)
