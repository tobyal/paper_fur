"""Reuse exact frozen V4 geometry measurements; never overwrite a running case.

This is a cache materializer, not a new inference method. The evaluator and
observed/reference inputs are unchanged, and both source files are hashed.
"""
import sys,time,shutil,fcntl,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
from run_matrix import BASELINES
if __name__=='__main__':
    counts=collections.Counter()
    for job in load(ROOT/'configs/v5/existing_inputs.json'):
        folder=ROOT/'experiments/v5/matrix'/job['id'];folder.mkdir(parents=True,exist_ok=True)
        with (folder/'execution.lock').open('a') as lock:
            try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:counts['running_case_skipped']+=1;continue
            for method in BASELINES:
                old=ROOT/'experiments/v4/matrix'/job['id']/method;out=folder/method
                if (out/'result.json').exists():continue
                if not (old/'result.json').exists() or not (old/'inference.json').exists():continue
                prep=load(ROOT/job['preparation']);assert prep['input_sha256']==sha256(ROOT/job['path'])
                source=load(old/'result.json');assert source['id']==job['id'] and source['method']==method
                out.mkdir(parents=True,exist_ok=True);shutil.copy2(old/'inference.json',out/'inference.json')
                reuse={'kind':'exact V4 measured geometry evaluation; unchanged evaluator and same observed/reference inputs','result_path':str((old/'result.json').relative_to(ROOT)),'result_sha256':sha256(old/'result.json'),'inference_path':str((old/'inference.json').relative_to(ROOT)),'inference_sha256':sha256(old/'inference.json'),'observed_sha256':sha256(ROOT/job['path']),'reference_sha256':sha256(ROOT/job['reference']),'clean_sha256':sha256(ROOT/job['clean'])}
                row={k:job.get(k) for k in ['id','case_id','split','cohort','variant','condition']};row.update(method=method,status=source['status'],metrics=source.get('metrics',{}),inference_seconds=source.get('inference_seconds'),seconds=source.get('wall_seconds'),peak_rss_mb=source.get('peak_rss_mb'),reuse=reuse,cost_scope='original V4 measurement reused; no new reconstruction/evaluation executed')
                dump(out/'reuse_measurement.json',reuse);dump(out/'result.json',row);counts['reused_results']+=1
    dump(ROOT/'results/v5/baseline_reuse_execution.json',dict(counts));print(dict(counts))
