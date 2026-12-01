"""Small predeclared validation grid; no known or future test labels are used."""
import sys,argparse,subprocess,concurrent.futures,itertools,statistics,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load,dump
from fur_v5_1.pipeline import DEFAULT
from experiment import execute,identity

def configurations():
    return [{'name':f'config_{i}',**DEFAULT,'acceptance_margin':a,'competition_margin':c,'structural_seed_probability':s}
        for i,(a,c,s) in enumerate(itertools.product([0.,.25],[0.,.15],[.35,.5]))]

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--config');p.add_argument('--workers',type=int,default=20);a=p.parse_args();js=load(ROOT/'configs/v5_1/validation_inputs.json');cfgs=configurations();root=ROOT/'experiments/v5_1/selection'
    if a.one:
        j=next(j for j in js if j['id']==a.one);cfg=next(c for c in cfgs if c['name']==a.config);r=execute(j,'RAEK-V5.1',cfg,root/cfg['name']);print(j['id'],cfg['name'],r['status'],r.get('metrics',{}).get('space_f1'),flush=True)
    else:
        tasks=[(j,c) for c in cfgs for j in js];dump(ROOT/'configs/v5_1/selection_grid.json',{'grid':cfgs,'buildings':sorted({j['case_id'] for j in js}),'criterion':'building-macro space F1, wall F1, false added wall area, operation count; failures score 0'})
        def launch(pair):
            j,c=pair;out=root/c['name']/j['id'];out.mkdir(parents=True,exist_ok=True)
            with (out/'process.log').open('w') as log:rc=subprocess.run([sys.executable,__file__,'--one',j['id'],'--config',c['name']],stdout=log,stderr=subprocess.STDOUT).returncode
            _,exact=identity(j,'RAEK-V5.1',c,root/c['name'])
            if not (exact/'result.json').exists():raise RuntimeError((j['id'],c['name'],rc))
            return load(exact/'result.json')
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:rows=list(pool.map(launch,tasks))
        scores=[]
        for c in cfgs:
            rr=[r for r in rows if r['configuration']['name']==c['name']];groups=sorted({r['case_id'] for r in rr});score={'configuration':c['name'],'failures':sum(r['status']!='ok' for r in rr),'conditions':len(rr)}
            for key in ['space_f1','wall_surface_f1','false_added_wall_area_m2']:
                score[key]=statistics.mean(statistics.mean(r.get('metrics',{}).get(key,0. if key!='false_added_wall_area_m2' else 1000000.) for r in rr if r['case_id']==b) for b in groups)
            score['operations']=statistics.mean(r.get('operation_count',0) for r in rr);scores.append(score)
        best=max(scores,key=lambda s:(s['space_f1'],s['wall_surface_f1'],-s['false_added_wall_area_m2'],-s['operations'],-int(s['configuration'].split('_')[1])))
        chosen=next(c for c in cfgs if c['name']==best['configuration']);dump(ROOT/'configs/v5_1/protocol.json',{**chosen,'selection':'four building-disjoint validation buildings only','validation_buildings':sorted({j['case_id'] for j in js})})
        dump(ROOT/'results/v5_1/method_selection.json',{'scores':scores,'selected':chosen,'rows':rows});print(json.dumps(best,indent=2),flush=True)
