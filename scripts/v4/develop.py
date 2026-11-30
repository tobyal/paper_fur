#!/usr/bin/env python3
"""Development/validation-only paired trials of prospective V4 modifications."""
import sys,argparse,traceback,subprocess,concurrent.futures,time,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur_v3.spatial_hypotheses import build,partition,spaces
from fur_v3.pipeline import run,add_selected
from fur_v3.evaluation import measure
from fur.topology import relations
from fur_v4.reasoning import rescore,direct

GRID=[{'nonseparating_weight':a,'preservation_weight':b,'near_tie_energy':.15} for a,b in itertools.product([0.,.3,1.],[0.,.5,2.])]

def jobs():return [j for j in load(ROOT/'configs/v4/inputs.json') if j['formal'] and j['split']!='test' and j['condition'] in ['H0','H3','H5','I4'] and j['variant'] in ['clean','missing_interior_L3_S31']]

def execute(j):
    assert j['split']!='test';out=ROOT/'experiments/v4/development'/j['id'];out.mkdir(parents=True,exist_ok=True)
    prep=load(ROOT/'experiments/v4/prepared'/j['id']/'prepared.json');arr=[build(l,prep['candidates']) for l in prep['levels']];dump(out/'arrangements.json',arr)
    selected=load(ROOT/'configs/v4/model_selection.json')['selected_adapted_model'];model=load(ROOT/f'configs/v4/models/{selected}.json');protocol=load(ROOT/'configs/v3/protocol.json')
    observed=read_geo(ROOT/j['path']);clean=read_geo(ROOT/j['clean']);truth=load(ROOT/j['reference']);rows=[]
    for name,m,mode in [('Frozen-GEKR',load(ROOT/'configs/v3/evidence_model.json'),'GEKR'),('Adapted-GEKR',model,'GEKR'),('Adapted-Classifier-Cell',model,'direct')]:
        folder=out/name
        if (folder/'inference.json').exists():r=load(folder/'inference.json')
        else:r=direct(prep,m,arr,folder) if mode=='direct' else run(prep,m,protocol,folder,mode,arr)
        metrics=measure(r['state'],observed,clean,truth,r['engineering']);rows.append({'method':name,'metrics':metrics})
        if name=='Adapted-GEKR':base=r
    for index,config in enumerate(GRID):
        ss=[];ids=[];changes=0
        for li,(a,t) in enumerate(zip(arr,base['inference']['levels'])):
            h,record=rescore(t,a,prep['candidates'],base['probabilities'],config);ids+=h['selected'];ss+=spaces(a,h['labels'],f'v3_{li}');changes+=record['changed']
        state={'spaces':ss,'faces':add_selected(prep['faces'],prep['candidates'],ids),'adjacency':relations(ss)}
        rows.append({'method':'V4-grid-'+str(index),'config':config,'changed_levels':changes,'metrics':measure(state,observed,clean,truth)})
    result={'id':j['id'],'case_id':j['case_id'],'split':j['split'],'condition':j['condition'],'variant':j['variant'],'status':'ok','rows':rows}
    dump(out/'result.json',result);return result

def launch(j):
    out=ROOT/'experiments/v4/development'/j['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'result.json').exists():
        previous=load(out/'result.json')
        if previous['status']=='ok':return j['id'],'cached'
        dump(out/'initial_failed_attempt.json',previous)
    try:
        with (out/'process.log').open('w') as f:subprocess.run([sys.executable,__file__,'--one',j['id']],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,timeout=1800)
        return j['id'],load(out/'result.json')['status'] if (out/'result.json').exists() else 'process_failed'
    except subprocess.TimeoutExpired:return j['id'],'timeout'

def select():
    import pandas as pd
    rows=[]
    for j in jobs():
        r=load(ROOT/'experiments/v4/development'/j['id']/'result.json')
        assert r['status']=='ok',f'Incomplete development trial: {j["id"]}'
        for item in r['rows']:rows.append({**{k:r[k] for k in ['id','case_id','split','condition','variant']},'method':item['method'],**{k:v for k,v in item['metrics'].items() if k!='matching'},'changed_levels':item.get('changed_levels',0)})
    df=pd.DataFrame(rows);df.to_csv(ROOT/'results/v4/development_trials.csv',index=False)
    valid=df[df.split=='validation'];means=valid.groupby(['case_id','method'])[['space_f1','wall_surface_f1','false_added_wall_area_m2']].mean().groupby('method').mean()
    chosen=sorted([m for m in means.index if m.startswith('V4-grid-')],key=lambda m:(-means.loc[m,'space_f1'],-means.loc[m,'wall_surface_f1'],means.loc[m,'false_added_wall_area_m2'],int(m.split('-')[-1])))[0]
    record={'grid':GRID,'selected_config':GRID[int(chosen.split('-')[-1])],'selected_method':chosen,'selection_split':'validation','criterion':'building-macro space F1, wall F1, false added area, then lower grid index','validation_means':means.reset_index().to_dict('records')}
    dump(ROOT/'configs/v4/reasoning_selection.json',record);print(record,flush=True)

def main():
    assert not (ROOT/'configs/v4/frozen_protocol.json').exists(),'V4 selection is frozen; use a separate scientific revision'
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--workers',type=int,default=10);p.add_argument('--select',action='store_true');a=p.parse_args()
    if a.select:select();return
    if a.one:
        j=next(j for j in jobs() if j['id']==a.one)
        try:execute(j)
        except Exception as e:dump(ROOT/'experiments/v4/development'/j['id']/'result.json',{'status':'failed','error':str(e),'traceback':traceback.format_exc()})
        return
    while not (ROOT/'configs/v4/model_selection.json').exists():time.sleep(10)
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
        for i,f in enumerate(concurrent.futures.as_completed([pool.submit(launch,j) for j in jobs()]),1):print(i,len(jobs()),f.result(),flush=True)
    select()
if __name__=='__main__':main()
