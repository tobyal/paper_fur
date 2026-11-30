#!/usr/bin/env python3
import sys,argparse,time,traceback,subprocess,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur_v3.pipeline import run
from fur_v3.spatial_hypotheses import build
from fur_v3.evaluation import measure
from fur_v4.exterior import prepare_variant

def jobs():return [j for j in load(ROOT/'configs/v4/inputs.json') if j['formal'] and j['condition'] in ['H0','H3'] and j['variant'] in ['clean','missing_exterior_L3_S31']]

def execute(j):
    out=ROOT/'experiments/v4/exterior'/j['id'];out.mkdir(parents=True,exist_ok=True);original=load(ROOT/'experiments/v4/prepared'/j['id']/'prepared.json')
    model=load(ROOT/'configs/v3/evidence_model.json');protocol=load(ROOT/'configs/v3/protocol.json');observed=read_geo(ROOT/j['path']);clean=read_geo(ROOT/j['clean']);truth=load(ROOT/j['reference']);rows=[]
    for policy in ['Original','EvidenceAware','StructurePreserving']:
        folder=out/policy
        if (folder/'result.json').exists():rows.append(load(folder/'result.json'));continue
        try:
            prep=original if policy=='Original' else prepare_variant(original,folder,policy);dump(folder/'prepared.json',prep);arr=[build(l,prep['candidates']) for l in prep['levels']]
            r=run(prep,model,protocol,folder,mode='GEKR',arrangements=arr);row={'policy':policy,'status':'ok','metrics':measure(r['state'],observed,clean,truth,r['engineering'])}
        except Exception as e:row={'policy':policy,'status':'failed','error':str(e),'traceback':traceback.format_exc()}
        dump(folder/'result.json',row);rows.append(row)
    dump(out/'result.json',{'id':j['id'],'case_id':j['case_id'],'split':j['split'],'condition':j['condition'],'variant':j['variant'],'rows':rows})

def launch(j):
    out=ROOT/'experiments/v4/exterior'/j['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'result.json').exists():return j['id'],'cached'
    try:
        with (out/'process.log').open('w') as f:r=subprocess.run([sys.executable,__file__,'--one',j['id']],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,timeout=1800)
        return j['id'],r.returncode
    except subprocess.TimeoutExpired:return j['id'],'timeout'

def select():
    assert not (ROOT/'configs/v4/frozen_protocol.json').exists(),'Do not overwrite the frozen exterior selection'
    import pandas as pd
    rows=[]
    for j in jobs():
        file=ROOT/'experiments/v4/exterior'/j['id']/'result.json'
        if not file.exists():continue
        for r in load(file)['rows']:rows.append({**{k:j[k] for k in ['id','case_id','split','condition','variant']},'policy':r['policy'],'status':r['status'],**{k:v for k,v in r.get('metrics',{}).items() if k!='matching'}})
    df=pd.DataFrame(rows);df.to_csv(ROOT/'results/v4/exterior_cases.csv',index=False);valid=df[(df.split=='validation')&(df.status=='ok')];means=valid.groupby(['case_id','policy'])[['space_f1','wall_surface_f1','false_added_wall_area_m2']].mean().groupby('policy').mean()
    # Require a measured structural improvement; preserve original on ties.
    best=sorted(means.index,key=lambda n:(-means.loc[n,'space_f1'],-means.loc[n,'wall_surface_f1'],means.loc[n,'false_added_wall_area_m2'],['Original','EvidenceAware','StructurePreserving'].index(n)))[0]
    dump(ROOT/'configs/v4/exterior_selection.json',{'selected_policy':best,'selection_split':'validation','criterion':'building-macro space F1, wall F1, false added wall area; ties prefer Original','validation_means':means.reset_index().to_dict('records')});print('selected exterior',best,flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--phase',choices=['development','historical'],default='development');p.add_argument('--workers',type=int,default=6);a=p.parse_args()
    if a.one:execute(next(j for j in jobs() if j['id']==a.one));return
    js=[j for j in jobs() if (j['split']=='test')==(a.phase=='historical')]
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
        for i,f in enumerate(concurrent.futures.as_completed([pool.submit(launch,j) for j in js]),1):print(i,len(js),f.result(),flush=True)
    if a.phase=='development':select()
if __name__=='__main__':main()
