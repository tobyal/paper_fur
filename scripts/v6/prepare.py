"""Recompute both training domains with the immutable common V5.1 pipeline."""
import argparse,copy,sys,traceback,collections
from common import ROOT,load,dump,sha256,run_workers,digest
from fur.io import read_geo,write_geo
from fur_v4.information import transform
from fur_v5_1.candidates import prepare
sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from train_evidence import acquire

def manifest():
    jobs=[];old=load(ROOT/'configs/v4/inputs.json');sources={}
    for j in old:
        if j['training'] and j['condition']=='H0':sources[(j['case_id'],j['variant'])]=j
    for (_,variant),j in sorted(sources.items()):
        for condition in (['H0'] if variant=='clean' else ['H0','H3','H5','I4']):
            ident=j['case_id']+'__'+variant+'__'+condition
            jobs.append({'id':ident,'case_id':j['case_id'],'domain':'original','cohort':'original_'+j['split'],'split':j['split'],
                'variant':variant,'condition':condition,'source_path':j['source_path'],'path':f'data/v6/development/{ident}/observed.geo',
                'clean':j['clean'],'reference':j['reference'],'preparation':f'experiments/v6/prepared/{ident}/prepared.json'})
    for split in ['development','validation']:
        jobs += [{**j,'domain':'bsp'} for j in load(ROOT/f'configs/v5_1/{split}_inputs.json')]
    dump(ROOT/'configs/v6/learning_inputs.json',jobs)
    counts={}
    for domain in ['original','bsp']:
        for split in ['development','validation']:
            rr=[j for j in jobs if j['domain']==domain and j['split']==split];counts[domain+'_'+split]={'inputs':len(rr),'buildings':len({j['case_id'] for j in rr})}
    assert [counts[k]['buildings'] for k in ['original_development','original_validation','bsp_development','bsp_validation']]==[44,13,8,4]
    assert not {j['case_id'] for j in jobs if j['split']=='development'} & {j['case_id'] for j in jobs if j['split']=='validation'}
    dump(ROOT/'results/v6/learning_inventory.json',{'counts':counts,'protocol_sha256':sha256(ROOT/'configs/v6/development_protocol.json'),'new_test_generated':False})
    return jobs

def one(j):
    out=ROOT/'experiments/v6/learning'/j['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'acquired.json').exists():return
    if j['domain']=='original':
        obs,audit=transform(read_geo(ROOT/j['source_path']),j['condition'],31);write_geo(ROOT/j['path'],obs);dump((ROOT/j['path']).parent/'information_audit.json',audit)
    path=ROOT/j['preparation']
    if path.exists():p=load(path)
    else:
        path.parent.mkdir(parents=True,exist_ok=True);p=prepare(read_geo(ROOT/j['path']),path.parent);p['input_sha256']=sha256(ROOT/j['path']);dump(path,p)
    assert p['input_sha256']==sha256(ROOT/j['path'])
    q,ops=acquire(p);dump(out/'acquired.json',q);dump(out/'queries.json',ops)
    dump(out/'provenance.json',{'prepared_sha256':sha256(path),'input_sha256':sha256(ROOT/j['path']),'public_candidate_sha256':sha256(ROOT/'src/fur_v5_1/candidates.py'),'source_domain':j['domain'],'split':j['split']})

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--one');a.add_argument('--workers',type=int,default=32);args=a.parse_args()
    js=load(ROOT/'configs/v6/learning_inputs.json') if (ROOT/'configs/v6/learning_inputs.json').exists() else manifest()
    if args.one:one(next(j for j in js if j['id']==args.one))
    else:run_workers(__file__,[j['id'] for j in js],args.workers)
