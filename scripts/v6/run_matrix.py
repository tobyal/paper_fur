"""Frozen independent and explicitly diagnostic cohorts; finite denominators."""
import argparse,collections
from common import ROOT,load,dump,run_workers
from experiment import execute

PRIMARY=['CCR-Full','Repaired-Full-V4','Repaired-RAEK-V5','Frozen-V5.1','Mixed-domain-V5.1','V6-Direct','V6-Selective']
ABLATIONS=['Candidate-KG','Flat-Fusion','Without-Applicability','Without-Polarity','Without-Origin','Without-Contradiction']
DIAGNOSTIC_CASES=['independent_bsp_01','independent_bsp_03','independent_bsp_06','2193_19_54_128_409','1196_26_63_131_358','5914_33_53_142_380']+[f'v51_test_r1_{i:02}' for i in range(12)]

def inputs():
    result={}
    for name in ['configs/v5_1/existing_inputs.json','configs/v5_1/test_inputs.json','configs/v5_1/identifiability_inputs.json','configs/v6/test_inputs.json']:
        if (ROOT/name).exists():
            for j in load(ROOT/name):result[j['id']]=j
    return result

def plan(suite):
    js=list(inputs().values())
    if suite=='independent':js=[j for j in js if j['cohort']=='v6_independent'];tasks=[{'input_id':j['id'],'method':m} for j in js for m in PRIMARY]
    elif suite=='diagnostic':
        js=[j for j in js if j['case_id'] in DIAGNOSTIC_CASES and (j['variant']=='clean' and j['condition']=='H0' or j['variant']!='clean' and j['condition'] in ['H0','H3','H5','I4','H4','I1'])];tasks=[{'input_id':j['id'],'method':m} for j in js for m in PRIMARY]
    elif suite=='ablations':
        js=[j for j in js if j['case_id'] in [f'v6_test_{i:02}' for i in [0,1,2,12,13,14]] and j['variant']=='missing' and j['condition'] in ['H0','H3','I4']];tasks=[{'input_id':j['id'],'method':m} for j in js for m in ABLATIONS]
    elif suite=='identifiability':js=[j for j in js if j['cohort']=='identifiability'];tasks=[{'input_id':j['id'],'method':m} for j in js for m in ['Frozen-V5.1','V6-Direct','V6-Selective']]
    else:raise KeyError(suite)
    dump(ROOT/f'configs/v6/{suite}_plan.json',{'suite':suite,'tasks':tasks,'conditions':len(js)});return tasks

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--suite',default='independent');p.add_argument('--one',type=int);p.add_argument('--workers',type=int,default=48);a=p.parse_args();tasks=load(ROOT/f'configs/v6/{a.suite}_plan.json')['tasks'] if a.one is not None else plan(a.suite);js=inputs();config=load(ROOT/'configs/v6/protocol.json')
    if a.one is not None:
        t=tasks[a.one];r=execute(js[t['input_id']],t['method'],config);print(r['status'],r.get('error'),flush=True)
    else:
        run_workers(__file__,range(len(tasks)),a.workers,extra=['--suite',a.suite],log_root=ROOT/'experiments/v6/processes'/a.suite);rows=[execute(js[t['input_id']],t['method'],config) for t in tasks];dump(ROOT/f'results/v6/{a.suite}_matrix.json',rows);print('MATRIX',a.suite,len(rows),dict(collections.Counter(r['status'] for r in rows)),flush=True)
