"""Sequential A3 interventions, paired on the same diagnostic observed inputs."""
import sys,subprocess,concurrent.futures,argparse,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load,dump,read_geo
from fur_v4.recoverability import sources,labels
from fur_v5_1.candidates import node_pool
from train_evidence import acquire

def jobs():
    js=load(ROOT/'configs/v5/independent_inputs.json')+load(ROOT/'configs/v5/existing_inputs.json')
    return [j for j in js if (j['case_id'].startswith('independent') or j['case_id'] in ['2193_19_54_128_409','1196_26_63_131_358','5914_33_53_142_380']) and ((j['condition'] in ['H0','H3','I4'] and j['variant']!='clean') or (j['condition']=='H0' and j['variant']=='clean'))]

def one(j):
    out=ROOT/'experiments/v5_1/candidate_diagnostics'/j['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'results.json').exists():return
    p=load(ROOT/j['preparation']);clean=read_geo(ROOT/j['clean']);rows=[];unified=copy.deepcopy(p);cs=[]
    for l in unified['levels']:
        new=node_pool(l,p['candidates'],p['normalized_faces'],p['levels']);l['candidate_ids']=list(range(len(cs),len(cs)+len(new)));cs+=new
    for i,c in enumerate(cs):c['id']=i
    unified['candidates']=cs
    variants=[('initial_original',p,[]),('initial_unified',unified,[])]+[(name,*acquire(unified,name)) for name in ['global_dedup','storey_dedup','domain_refresh','target_anchors','all_fixes']]
    for name,q,ops in variants:
        metric=sources(q,clean)['sources'][0];ys=labels(q['candidates'],clean)
        rows.append({'input':j['id'],'case_id':j['case_id'],'variant':name,**metric,'candidate_wall_precision':sum(y>=.9 for y in ys)/max(len(ys),1),
            'operation_executions':sum(o['executed'] for o in ops),'inapplicable_executions':sum(o['executed'] and not o['applicability'] for o in ops)})
        dump(out/name/'operations.json',ops)
    dump(out/'results.json',rows)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--workers',type=int,default=10);a=p.parse_args();js=jobs()
    if a.one:one(next(j for j in js if j['id']==a.one))
    else:
        def launch(j):
            out=ROOT/'experiments/v5_1/candidate_diagnostics'/j['id'];out.mkdir(parents=True,exist_ok=True)
            with (out/'process.log').open('a') as log:return subprocess.run([sys.executable,__file__,'--one',j['id']],stdout=log,stderr=subprocess.STDOUT).returncode
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
            for j,rc in zip(js,pool.map(launch,js)):print(j['id'],rc,flush=True)
        dump(ROOT/'results/v5_1/candidate_diagnostics.json',[r for j in js for r in load(ROOT/'experiments/v5_1/candidate_diagnostics'/j['id']/'results.json')])
