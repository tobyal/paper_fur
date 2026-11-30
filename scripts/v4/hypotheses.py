#!/usr/bin/env python3
"""Predefined diagnostic selection of competing observed-only hypotheses for real simulation."""
import sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur_v3.spatial_hypotheses import spaces
from fur_v3.pipeline import add_selected
from fur_v3.knowledge_reasoning import finish
from fur_v3.evaluation import measure
from run_energy import DIFF_CASES

def main():
    inputs={j['id']:j for j in load(ROOT/'configs/v4/inputs.json')};jobs=[];diagnostics=[]
    deadline=time.monotonic()+14400
    needed=[ROOT/'experiments/v4/matrix'/(c+'__missing_interior_L3_S31__H3')/'GEKR-Adapted/inference.json' for c in sorted(DIFF_CASES)]
    while not all(p.exists() for p in needed):
        if time.monotonic()>deadline:raise TimeoutError('Waiting for prescribed ambiguity cohort')
        time.sleep(10)
    used=0
    for case in sorted(DIFF_CASES):
        key=case+'__missing_interior_L3_S31__H3';j=inputs[key];folder=ROOT/'experiments/v4/matrix'/key;base=load(folder/'GEKR-Adapted/inference.json');arrs=load(folder/'arrangements.json');prep=load(ROOT/'experiments/v4/prepared'/key/'prepared.json');possibilities=[]
        for li,t in enumerate(base['inference']['levels']):
            by={tuple(h['selected']):h for h in t['hypotheses']};unique={}
            for f in sorted(t['feedback'],key=lambda f:(f['updated_score'],f['selected'])):
                h=by[tuple(f['selected'])];signature=tuple(h['labels'])
                if signature not in unique:unique[signature]={**h,'updated_score':f['updated_score']}
            if len(unique)>1:
                alternatives=list(unique.values());possibilities.append((alternatives[1]['updated_score']-alternatives[0]['updated_score'],li,alternatives[:4]))
        if not possibilities:continue
        gap,li,alternatives=min(possibilities,key=lambda p:(p[0],p[1]));used+=1
        for rank,h in enumerate(alternatives):
            out=ROOT/'experiments/v4/hypotheses'/key/f'H{rank}';out.mkdir(parents=True,exist_ok=True);ss=[];ids=[]
            for i,(a,t) in enumerate(zip(arrs,base['inference']['levels'])):
                current=h if i==li else next(x for x in t['hypotheses'] if x['selected']==t['selected']);ids+=current['selected'];ss+=spaces(a,current['labels'],f'v3_{i}')
            state,engineering=finish(ss,add_selected(prep['faces'],prep['candidates'],ids),out,candidates=prep['candidates'],probabilities=base['probabilities'])
            dump(out/'inference.json',{'state':state,'engineering':engineering,'selected':ids,'source':'same adapted GEKR visited pool; only one ambiguous storey changed'})
            metrics=measure(state,read_geo(ROOT/j['path']),read_geo(ROOT/j['clean']),load(ROOT/j['reference']),engineering)
            diagnostics.append({'id':key,'case_id':case,'rank':rank,'storey':li,'z0':arrs[li]['z0'],'energy_gap':gap,'score':h['updated_score'],'selected':h['selected'],'metrics':metrics})
            for regime in ['uniform','differential']:
                jobs.append({'id':regime+'__'+key+f'__Hypothesis-{rank}','input_job':j,'regime':regime,'method':f'Hypothesis-{rank}','case_id':case,
                             'condition':'H3','variant':j['variant'],'experiment':'hypotheses','geometry_source':str(out/'inference.json')})
        if used==2:break
    dump(ROOT/'configs/v4/hypothesis_energy_jobs.json',jobs);dump(ROOT/'results/v4/hypothesis_diagnostics.json',diagnostics)
    dump(ROOT/'results/v4/hypothesis_selection.json',{'rule':'first two sorted pre-existing differential-cohort buildings with at least two distinct partitions among the same top-six feedback hypotheses; lowest-gap storey; up to four unique partitions','buildings':used,'simulation_conditions':len(jobs),'scope':'post-inference diagnostic selection, never parameter tuning or a population-level performance estimate'})
    print('hypothesis buildings',used,'energy conditions',len(jobs),flush=True)
if __name__=='__main__':main()
