"""Regression invariant found by actual A0 downstream experiments, not a mock."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump
from fur.evaluate import evaluate
from fur.topology import relations
from fur_v5_1.cell_view import build,partition,spaces

def run():
    js=load(ROOT/'configs/v5_1/existing_inputs.json')+load(ROOT/'configs/v5_1/validation_inputs.json');rows=[]
    for j in js:
        if j['variant']!='clean' or j['condition']!='H0':continue
        if not (j['case_id'].startswith(('independent','v51_validation')) or j['case_id'] in ['2193_19_54_128_409','1196_26_63_131_358','5914_33_53_142_380']):continue
        p=load(ROOT/j['preparation']);ss=[];small=0
        for i,l in enumerate(p['levels']):
            a=build(l,p['candidates']);q=partition(a,[]);ss+=spaces(a,q['labels'],f'invariant_{i}');small+=sum(v<.01 for v in q['areas'].values())
        metric=evaluate({'spaces':ss,'adjacency':relations(ss)},load(ROOT/j['reference']))
        rows.append({'input':j['id'],'case_id':j['case_id'],'candidate_pool_size':len(p['candidates']),'space_f1':metric['space_f1'],'predicted_spaces':len(ss),'tiny_spaces_below_0_01_m2':small})
    dump(ROOT/'results/v5_1/precision_invariants.json',rows)
    # Existing historical sources may contain genuine partial geometry; the
    # controlled complete synthetic inputs must be invariant to auxiliary lines.
    controlled=[r for r in rows if r['case_id'].startswith(('independent','v51_validation'))]
    assert all(r['space_f1']>.999 and r['tiny_spaces_below_0_01_m2']==0 for r in controlled),controlled
    print('Candidate-presence invariant passed',len(controlled),flush=True)

if __name__=='__main__':run()
