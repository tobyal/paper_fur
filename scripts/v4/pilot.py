#!/usr/bin/env python3
"""Development-only H0-H3 mechanism pilot before any V4 adaptation selection."""
import sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur_v3.pipeline import run,add_selected
from fur_v3.spatial_hypotheses import build,partition,spaces
from fur_v3.evaluation import measure
from fur.topology import relations
from fur_v4.recoverability import labels,sources

def main():
    model=load(ROOT/'configs/v3/evidence_model.json');protocol=load(ROOT/'configs/v3/protocol.json');rows=[]
    jobs=[j for j in load(ROOT/'configs/v4/inputs.json') if j['case_id'] in ['1482_28_51_136_388','4205_4_24_34_118'] and j['variant'] in ['clean','missing_interior_L3_S31'] and j['condition'] in ['H0','H1','H2','H3']]
    for j in jobs:
        assert j['split']=='development';folder=ROOT/'experiments/v4/pilot'/j['id'];prep=load(ROOT/'experiments/v4/prepared'/j['id']/'prepared.json');arr=[build(l,prep['candidates']) for l in prep['levels']]
        observed=read_geo(ROOT/j['path']);clean=read_geo(ROOT/j['clean']);truth=load(ROOT/j['reference']);ys=labels(prep['candidates'],clean);pool=sources(prep,clean);dump(folder/'recoverability.json',pool)
        for method in ['GeometryEvidence','GEKR','Oracle-Horizontal','Oracle-All']:
            out=folder/method
            if (out/'result.json').exists():rows.append(load(out/'result.json'));continue
            try:
                if method.startswith('Oracle'):
                    selected=[c['id'] for c,y in zip(prep['candidates'],ys) if y>=.9 and (method=='Oracle-All' or 'v1_horizontal' in c['sources'])];ss=[]
                    for li,a in enumerate(arr):ss+=spaces(a,partition(a,selected)['labels'],f'pilot_{li}')
                    state={'faces':add_selected(prep['faces'],prep['candidates'],selected),'spaces':ss,'adjacency':relations(ss)};engineering=None
                else:r=run(prep,model,protocol,out,mode=method,arrangements=arr);state=r['state'];engineering=r['engineering']
                metrics=measure(state,observed,clean,truth,engineering);row={'id':j['id'],'case_id':j['case_id'],'condition':j['condition'],'variant':j['variant'],'method':method,'status':'ok','metrics':metrics,'coverage':pool['sources'][0]['coverage']}
            except Exception as e:row={'id':j['id'],'method':method,'status':'failed','error':str(e),'traceback':traceback.format_exc()}
            dump(out/'result.json',row);rows.append(row);print(j['id'],method,row['status'],row.get('metrics',{}).get('space_f1'),flush=True)
        dump(ROOT/'results/v4/pilot.json',rows)
if __name__=='__main__':main()
