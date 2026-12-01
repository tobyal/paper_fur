"""Development gates precede final method freeze and test generation."""
import argparse,copy,collections
from common import ROOT,load,dump,run_workers,macro
from experiment import execute

GRID=[{'kg_threshold':t,'revision_margin':.1,'removal_confidence_limit':.35,'revision_min_piece':.15} for t in [.5,.6,.7]]

def plan(probe=False,selected=False):
    jobs=[j for j in load(ROOT/'configs/v6/learning_inputs.json') if j['split']=='validation']
    if probe:
        cases={next(j['case_id'] for j in jobs if j['domain']==d) for d in sorted({j['domain'] for j in jobs})};jobs=[j for j in jobs if j['case_id'] in cases and j['condition']=='H0']
    configs=[load(ROOT/'configs/v6/revalidated_protocol.json')] if selected else [GRID[1]] if probe else GRID
    tasks=[{'job':j,'config':c} for j in jobs for c in configs];dump(ROOT/'configs/v6'/('revalidation_plan.json' if selected else 'probe_plan.json' if probe else 'validation_plan.json'),tasks);return tasks

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--probe',action='store_true');p.add_argument('--selected',action='store_true');p.add_argument('--workers',type=int,default=32);a=p.parse_args();name='revalidation' if a.selected else 'probe' if a.probe else 'validation';tasks=load(ROOT/f'configs/v6/{name}_plan.json') if a.one else plan(a.probe,a.selected)
    if a.one:
        t=tasks[int(a.one)]
        for method in ['Frozen-V5.1','Mixed-domain-V5.1','V6-Direct','V6-Selective']:r=execute(t['job'],method,t['config'])
        print(r['status'],r.get('error'),flush=True)
    else:
        run_workers(__file__,list(range(len(tasks))),a.workers,extra=['--selected'] if a.selected else ['--probe'] if a.probe else [],log_root=ROOT/'experiments/v6/processes'/name)
        rows=[]
        for t in tasks:
            for m in ['Frozen-V5.1','Mixed-domain-V5.1','V6-Direct','V6-Selective']:rows.append(execute(t['job'],m,t['config']))
        dump(ROOT/f'results/v6/{name}_matrix.json',rows)
        print('VALIDATION',name,dict(collections.Counter(r['status'] for r in rows)),flush=True)
