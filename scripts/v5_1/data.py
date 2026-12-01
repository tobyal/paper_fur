"""Separate development/validation generation; blind evaluation requires freeze."""
import sys,argparse,copy,subprocess,concurrent.futures,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5'))
from fur.io import dump,load,read_geo,write_geo,sha256
from fur_v4.information import transform,fraction
from independent_buildings import build
from fur_v5_1.candidates import prepare

def generate(split):
    freeze=ROOT/'configs/v5_1/method_freeze.json'
    if split=='test':assert freeze.exists(),'No independent evaluation generation before method freeze'
    n={'development':8,'validation':4,'test':12}[split];seedbase={'development':5101001,'validation':5201001,'test':5401001}[split];jobs=[];inventory=[]
    for i in range(n):
        case=f'v51_{split}_r1_{i:02}' if split=='test' else f'v51_{split}_{i:02}';folder='test_r1' if split=='test' else split;out=ROOT/'data/v5_1'/folder/case;out.mkdir(parents=True,exist_ok=True)
        faces,truth,meta=build(seedbase+i*101,i);write_geo(out/'clean.geo',faces);dump(out/'reference.json',truth);dump(out/'generation.json',meta)
        inventory.append({'case_id':case,'seed':meta['seed'],'clean_sha256':sha256(out/'clean.geo'),'reference_sha256':sha256(out/'reference.json')})
        for variant in ['clean','missing']:
            base=copy.deepcopy(faces)
            if variant=='missing':base=[f for f in base if f['id'] not in meta['interior_wall_ids'] or fraction(f['id'],5151,'v51_removal')>=.35]
            for condition in ['H0','H3','H5','I4']:
                identifier=case+'__'+variant+'__'+condition;observed,audit=transform(base,condition,5151);path=out/identifier/'observed.geo';write_geo(path,observed);dump(path.parent/'corruption_audit.json',audit)
                jobs.append({'id':identifier,'case_id':case,'cohort':'new_'+split,'split':split,'variant':variant,'condition':condition,
                    'path':str(path.relative_to(ROOT)),'clean':str((out/'clean.geo').relative_to(ROOT)),'reference':str((out/'reference.json').relative_to(ROOT)),
                    'preparation':f'experiments/v5_1/prepared/{identifier}/prepared.json'})
    dump(ROOT/f'configs/v5_1/{split}_inputs.json',jobs);dump(ROOT/f'results/v5_1/{split}_inventory.json',{'buildings':inventory,'freeze_sha256':sha256(freeze) if split=='test' else None,'diagnostic_bsp_excluded_from_training':True})
    return jobs

def one(job):
    out=ROOT/job['preparation'];out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists():return
    try:
        result=prepare(read_geo(ROOT/job['path']),out.parent);result.update(input_sha256=sha256(ROOT/job['path']));dump(out,result)
    except Exception as exc:dump(out.parent/'failure.json',{'error':repr(exc),'traceback':traceback.format_exc()});raise

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--split',choices=['development','validation','test','existing'],default='development');p.add_argument('--one');p.add_argument('--workers',type=int,default=12);a=p.parse_args()
    if a.split=='existing':
        js=[{**j,'preparation':f'experiments/v5_1/prepared/{j["id"]}/prepared.json'} for j in load(ROOT/'configs/v5/existing_inputs.json')+load(ROOT/'configs/v5/independent_inputs.json')]
        dump(ROOT/'configs/v5_1/existing_inputs.json',js)
    else:js=load(ROOT/f'configs/v5_1/{a.split}_inputs.json') if (ROOT/f'configs/v5_1/{a.split}_inputs.json').exists() else generate(a.split)
    if a.one:one(next(j for j in js if j['id']==a.one))
    else:
        def launch(j):
            out=ROOT/j['preparation'];out.parent.mkdir(parents=True,exist_ok=True)
            with (out.parent/'preparation.log').open('a') as log:return subprocess.run([sys.executable,__file__,'--split',a.split,'--one',j['id']],stdout=log,stderr=subprocess.STDOUT).returncode
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
            for j,rc in zip(js,pool.map(launch,js)):print(j['id'],rc,flush=True)
