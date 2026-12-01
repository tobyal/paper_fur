"""Same-pool A4 candidate, area, calibration and downstream spatial controls."""
import sys,argparse,subprocess,concurrent.futures,numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur.topology import relations
from fur_v3.pipeline import add_selected
from fur_v3.evaluation import measure
from fur_v4.recoverability import labels
from fur_v5_1.cell_view import build,partition,spaces
from fur_v5_1.evidence import predict

def one(j):
    out=ROOT/'experiments/v5_1/model_geometry'/j['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'results.json').exists():return
    models={name:load(ROOT/'configs/v5_1/models'/f'{name}.json') for name in ['Frozen-V4','Unified-C0.1','SourceTarget-C0.1']};clean=read_geo(ROOT/j['clean']);obs=read_geo(ROOT/j['path']);truth=load(ROOT/j['reference']);rows=[]
    for pool,path in [('initial',ROOT/j['preparation']),('acquired',ROOT/'experiments/v5_1/calibration'/j['id']/'acquired.json')]:
        p=load(path);cs=p['candidates'];ys=np.array(labels(cs,clean));areas=np.array([c['length']*(c['z1']-c['z0']) for c in cs]);arrs=[build(l,cs) for l in p['levels']]
        for name,model in models.items():
            probs=np.array(predict(cs,model));selected=np.flatnonzero(probs>=.6).tolist();ss=[]
            for li,arr in enumerate(arrs):ss+=spaces(arr,partition(arr,selected)['labels'],f'control_{li}')
            state={'spaces':ss,'adjacency':relations(ss),'faces':add_selected(p['faces'],cs,selected)};met=measure(state,obs,clean,truth);met.pop('matching',None)
            bins=[]
            for lo in np.arange(0,1,.1):
                mask=(probs>=lo)&(probs<lo+.1)
                if mask.any():bins.append(mask.mean()*abs(probs[mask].mean()-(ys[mask]>=.9).mean()))
            rows.append({'case_id':j['case_id'],'input':j['id'],'pool':pool,'model':name,'common_threshold':.6,
                'brier':float(np.mean((probs-(ys>=.9))**2)),'ece_10_bins':float(sum(bins)),
                'high_confidence_false_count':int(((probs>=.9)&(ys<.9)).sum()),'high_confidence_count':int((probs>=.9).sum()),
                'selected_area_precision':float((areas[selected]*ys[selected]).sum()/max(areas[selected].sum(),1e-9)),**met})
            dump(out/pool/name/'state.json',state)
    dump(out/'results.json',rows)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--workers',type=int,default=12);a=p.parse_args();js=load(ROOT/'configs/v5_1/validation_inputs.json')
    if a.one:one(next(j for j in js if j['id']==a.one))
    else:
        def launch(j):
            out=ROOT/'experiments/v5_1/model_geometry'/j['id'];out.mkdir(parents=True,exist_ok=True)
            with (out/'process.log').open('w') as log:return subprocess.run([sys.executable,__file__,'--one',j['id']],stdout=log,stderr=subprocess.STDOUT).returncode
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
            for j,rc in zip(js,pool.map(launch,js)):print(j['id'],rc,flush=True)
        dump(ROOT/'results/v5_1/model_geometry_diagnostics.json',[r for j in js for r in load(ROOT/'experiments/v5_1/model_geometry'/j['id']/'results.json')])
