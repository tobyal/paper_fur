"""Copy only unchanged measured baselines/routing results, retaining hashes."""
import sys,shutil,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
from run_matrix import jobs,BASELINES
if __name__=='__main__':
    counts=collections.Counter()
    for job in jobs():
        for method in BASELINES+['Building-Routing','Local-Routing','Oracle-Routing']:
            source=ROOT/'experiments/v5/matrix'/job['id']/method;out=ROOT/'experiments/v5_r2/matrix'/job['id']/method
            if (out/'result.json').exists() or not (source/'result.json').exists() or not (source/'inference.json').exists():continue
            r=load(source/'result.json');inference=load(source/'inference.json');out.mkdir(parents=True,exist_ok=True);shutil.copy2(source/'inference.json',out/'inference.json')
            r['revision_reuse']={'scope':'unchanged baseline or observed-only routing; R2 corrections affect V5 inference only','path':str(source.relative_to(ROOT)),'result_sha256':sha256(source/'result.json'),'inference_sha256':sha256(source/'inference.json')};dump(out/'result.json',r);counts[method]+=1
    dump(ROOT/'results/v5/revision_baseline_reuse.json',dict(counts));print(dict(counts))
