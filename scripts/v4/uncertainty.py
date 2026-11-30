#!/usr/bin/env python3
"""Evaluation-only ambiguity diagnostics on already frozen, visited hypotheses.

No alternative is returned to inference. Storey-wise best F1 is a diagnostic
upper bound over a bounded visited pool, not an executable building predictor.
"""
import sys,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np,pandas as pd
from fur.io import load,dump
from fur.evaluate import evaluate
from fur.topology import relations
from fur_v3.spatial_hypotheses import spaces
from summarize import write,grouped

def one(j):
    folder=ROOT/'experiments/v4/matrix'/j['id'];dest=folder/'uncertainty_diagnostics.json'
    if dest.exists():return load(dest)
    rows=[];truth=load(ROOT/j['reference']);arrs=load(folder/'arrangements.json')
    for method in ['GEKR-V3','GEKR-Adapted']:
        path=folder/method/'inference.json'
        if not path.exists():continue
        r=load(path)
        for li,(trace,arr) in enumerate(zip(r['inference']['levels'],arrs)):
            by={tuple(h['selected']):h for h in trace['hypotheses']};unique={}
            for f in sorted(trace['feedback'],key=lambda f:(f['updated_score'],f['selected'])):
                h=by[tuple(f['selected'])];signature=tuple(h['labels'])
                unique.setdefault(signature,{**h,'updated_score':f['updated_score']})
            alternatives=list(unique.values());selected=by[tuple(trace['selected'])]
            ts=[s for s in truth['spaces'] if abs(s['z0']-arr['z0'])<.03 and abs(s['z1']-arr['z1'])<.03]
            base={k:j[k] for k in ['id','case_id','split','variant','condition']}
            row={**base,'method':method,'storey':li,'z0':arr['z0'],'visited_hypotheses':len(trace['hypotheses']),
                 'feedback_hypotheses':len(trace['feedback']),'distinct_feedback_partitions':len(alternatives),
                 'objective_gap':alternatives[1]['updated_score']-alternatives[0]['updated_score'] if len(alternatives)>1 else None,
                 'selected_candidate_count':len(trace['selected']),'reference_spaces':len(ts)}
            if ts:
                ref={'spaces':ts,'adjacency':relations(ts)}
                def score(h):
                    ss=spaces(arr,h['labels'],f'v3_{li}')
                    return evaluate({'spaces':ss,'adjacency':relations(ss)},ref)['space_f1']
                chosen=score(selected);values=[score(h) for h in alternatives]
                row.update(selected_space_f1=chosen,best_visited_space_f1=max(values+[chosen]),worst_visited_space_f1=min(values+[chosen]),
                           missed_better_partition=max(values+[chosen])-chosen>1e-10,selected_imperfect=chosen<1-1e-10,
                           best_partition_imperfect=max(values+[chosen])<1-1e-10)
                row['alternative_gain']=row['best_visited_space_f1']-chosen
            row['gap_bin']='single partition' if row['objective_gap'] is None else ('0–0.15' if row['objective_gap']<=.15 else ('0.15–1' if row['objective_gap']<=1 else '>1'))
            rows.append(row)
    dump(dest,rows);return rows

def main():
    # Exactly the pre-existing complete/severe-interior H0/H3 core cohort.
    jobs=[j for j in load(ROOT/'configs/v4/inputs.json') if j['formal'] and j['condition'] in ['H0','H3'] and j['variant'] in ['clean','missing_interior_L3_S31']]
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:rows=[r for result in pool.map(one,jobs) for r in result]
    f=write('uncertainty_storeys',rows)
    metrics=['visited_hypotheses','feedback_hypotheses','distinct_feedback_partitions','objective_gap','selected_space_f1','best_visited_space_f1','worst_visited_space_f1','alternative_gain','missed_better_partition','selected_imperfect','best_partition_imperfect']
    write('uncertainty',grouped(f,['split','condition','method','gap_bin'],metrics),True)
    checks={'conditions':len(jobs),'storey_method_results':len(rows),'evaluated_storeys':int(f.selected_space_f1.notna().sum()),
            'diagnostic_only':True,'scope':'same top-six feedback pool, deduplicated by cell partition; independent per-storey reference-only upper bound, not a globally realizable Oracle or retraining input',
            'objective_gap_is_thermal_energy':False,'selection_note':'selected hypothesis follows the frozen near-tie/simplicity rule, so it need not minimize the numerical objective'}
    dump(ROOT/'results/v4/uncertainty_summary.json',checks);print(checks,flush=True)
if __name__=='__main__':main()
