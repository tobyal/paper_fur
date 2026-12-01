"""Full fixed-geometry preflight before the final annual foundation batch."""
import sys,argparse,subprocess,concurrent.futures,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load,dump,read_geo,sha256
from fur_v5_1.canonical import finish
from foundation_energy import jobs

def one(j):
    out=ROOT/'experiments/v5_1/boundary_preflight'/j['id'];out.mkdir(parents=True,exist_ok=True);p=j['input_job']
    try:
        if j['method']=='Reference':source=ROOT/p['reference'];ss=load(source)['spaces'];faces=read_geo(ROOT/p['clean'])
        else:source=ROOT/'experiments/v5_r3/matrix'/p['id']/j['method']/'inference.json';s=load(source)['state'];ss=s['spaces'];faces=s['faces']
        state,audit=finish(ss,faces);dump(out/'state.json',state);dump(out/'audit.json',audit)
        r={'id':j['id'],'source_sha256':sha256(source),'status':'ok' if audit['geometry']['valid'] and audit['semantic']['conforms'] else 'precheck_failed',
            'geometry':audit['geometry'],'max_area_relative_change':max(abs(x['area_delta_m2'])/max(x['architectural_area_m2'],1e-9) for x in audit['space_changes']),
            'total_area_relative_change':sum(abs(x['area_delta_m2']) for x in audit['space_changes'])/sum(x['architectural_area_m2'] for x in audit['space_changes'])}
    except Exception as exc:r={'id':j['id'],'status':'failed','error':repr(exc),'traceback':traceback.format_exc()}
    dump(out/'result.json',r);print(j['id'],r['status'],r.get('error',''),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--workers',type=int,default=16);a=p.parse_args();js=[j for j in jobs() if j['regime']=='uniform']
    if a.one:one(next(j for j in js if j['id']==a.one))
    else:
        def launch(j):
            out=ROOT/'experiments/v5_1/boundary_preflight'/j['id'];out.mkdir(parents=True,exist_ok=True)
            with (out/'process.log').open('w') as log:return subprocess.run([sys.executable,__file__,'--one',j['id']],stdout=log,stderr=subprocess.STDOUT).returncode
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
            for j,rc in zip(js,pool.map(launch,js)):print(j['id'],rc,flush=True)
        dump(ROOT/'results/v5_1/boundary_preflight.json',[load(ROOT/'experiments/v5_1/boundary_preflight'/j['id']/'result.json') for j in js])
