#!/usr/bin/env python3
"""Quantify M1 dependence; fixed-M1 diagnostic is explicitly privileged, evaluation-only."""
import sys,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np
from fur.io import load,dump,read_geo,vertical
from fur_v4.information import transform
from fur_v3.candidates import exterior,generate
from fur_v2.m3_space.native import reconstruct
from fur_v3.pipeline import run
from fur_v3.evaluation import measure

def main():
    p=argparse.ArgumentParser();p.add_argument('--run',action='store_true');a=p.parse_args();rows=[]
    for j in load(ROOT/'configs/v4/inputs.json'):
        if not j['formal'] or j['condition']!='H3':continue
        pre=load(ROOT/'experiments/v4/prepared'/(j['source_id']+'__H0')/'prepared.json');post=load(ROOT/'experiments/v4/prepared'/j['id']/'prepared.json')
        previous={f['id']:f for f in pre['normalized_faces'] if vertical(f)};changes=[]
        for f in post['normalized_faces']:
            if f['id'] in previous:
                delta=float(np.max(np.abs(np.asarray(f['vertices'])-np.asarray(previous[f['id']]['vertices']))))
                if delta>1e-7:changes.append({'id':f['id'],'max_vertex_change_m':delta})
        row={k:j[k] for k in ['id','case_id','split','variant','condition']};row.update(changed_faces=len(changes),maximum_change_m=max((x['max_vertex_change_m'] for x in changes),default=0.))
        if a.run and changes:
            out=ROOT/'experiments/v4/fixed_m1_diagnostic'/j['id'];out.mkdir(parents=True,exist_ok=True)
            if (out/'result.json').exists():row.update(load(out/'result.json'))
            else:
                controlled,_=transform(pre['normalized_faces'],'H3');faces,ea=exterior(controlled);initial,ca=reconstruct(faces,'ccr',{},out);cs,levels=generate(faces,initial)
                prepared={'normalized_faces':controlled,'faces':faces,'initial_spaces':initial,'candidates':cs,'levels':levels};dump(out/'prepared.json',prepared)
                r=run(prepared,load(ROOT/'configs/v3/evidence_model.json'),load(ROOT/'configs/v3/protocol.json'),out/'GEKR',mode='GEKR')
                result={'scope':'evaluation-only controlled M1 from H0, not a deployable H3 input; separates changed snapping from reduced seams','changes':changes,
                        'metrics':measure(r['state'],read_geo(ROOT/j['path']),read_geo(ROOT/j['clean']),load(ROOT/j['reference']),r['engineering'])};dump(out/'result.json',result);row.update(result)
        rows.append(row)
    dump(ROOT/'results/v4/normalization_diagnostic.json',rows);print('H3 conditions',len(rows),'with changed M1 geometry',sum(r['changed_faces']>0 for r in rows),flush=True)
if __name__=='__main__':main()
