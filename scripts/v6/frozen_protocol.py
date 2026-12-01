"""Frozen V4 original feature equations and adapted common-feature control."""
import argparse,copy
from common import ROOT,load,dump,run_workers,write_csv
from causal import original_protocol
from learn import metrics_by_domain
from fur_v4.recoverability import labels
from fur.io import read_geo
from fur_v5_1.evidence import predict

def one(j):
    model=load(ROOT/'configs/v4/models/Horizontal-Robust.json');out=ROOT/'experiments/v6/frozen_protocol'/j['id'];out.mkdir(parents=True,exist_ok=True);rr=[]
    for pool,p in [('initial',load(ROOT/j['preparation'])),('acquired',load(ROOT/'experiments/v6/learning'/j['id']/'acquired.json'))]:
        cs=p['candidates'];old=original_protocol(cs,p);ys=labels(cs,read_geo(ROOT/j['clean']));oldp=predict(old,model);newp=predict(cs,model)
        for c,y,a,b in zip(cs,ys,oldp,newp):rr.append({'case_id':j['case_id'],'domain':j['domain'],'pool':pool,'label':int(y>=.9),'area':c['length']*(c['z1']-c['z0']),'Frozen-V4':a,'Frozen-V4-AdaptedFeatures':b})
    dump(out/'rows.json',rr)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--workers',type=int,default=24);a=p.parse_args();js=[j for j in load(ROOT/'configs/v6/learning_inputs.json') if j['split']=='validation']
    if a.one:one(next(j for j in js if j['id']==a.one))
    else:
        run_workers(__file__,[j['id'] for j in js],a.workers);rows=[r for j in js for r in load(ROOT/'experiments/v6/frozen_protocol'/j['id']/'rows.json')];dump(ROOT/'results/v6/frozen_v4_calibration.json',{m:metrics_by_domain(rows,[r[m] for r in rows]) for m in ['Frozen-V4','Frozen-V4-AdaptedFeatures']})
