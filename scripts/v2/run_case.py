#!/usr/bin/env python3
import sys,json,argparse,traceback,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur_v2.pipelines import run_pipeline
from fur_v2.pipelines.runner import code_digest
from fur_v2.evaluation.geometry import geometry_metrics
from fur.evaluate import evaluate

def main():
    p=argparse.ArgumentParser();p.add_argument('--input');p.add_argument('--config');p.add_argument('--output',required=True);p.add_argument('--job');p.add_argument('--stop-after',default='m4');args=p.parse_args()
    job=load(args.job) if args.job else {'input':args.input,'config':load(args.config),'stop_after':args.stop_after}
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True);started=time.perf_counter()
    result={'job':job,'status':'failed','code_sha256':code_digest()}
    try:
        pipeline=run_pipeline(ROOT/job['input'],job['config'],out,job.get('stop_after','m4'))
        result.update(status='ok',elapsed_seconds=pipeline['elapsed_seconds'],code_sha256=pipeline['code_sha256'],stages=pipeline['stages'])
        if 'performance' in pipeline['state']:
            performance=pipeline['state']['performance']
            result['performance']={k:v for k,v in performance.items() if k!='zone_annual'}
            if performance['status']!='ok':result['status']='simulation_failed'
        # References are opened only after inference has returned.
        if job.get('reference'):
            reference=load(ROOT/job['reference']);state=pipeline['state']
            if 'spaces' in state:
                from fur.topology import relations
                result['metrics']=evaluate({'spaces':state['spaces'],'adjacency':state.get('adjacency',relations(state['spaces']))},reference)
            if job.get('clean'):result['geometry_metrics']=geometry_metrics(state['faces'],read_geo(ROOT/job['input']),read_geo(ROOT/job['clean']))
    except Exception as error:
        result.update(error=str(error),traceback=traceback.format_exc())
    result['wall_seconds']=time.perf_counter()-started;dump(out/'result.json',result)
    print(json.dumps({'status':result['status'],'output':str(out),'error':result.get('error'),'seconds':result['wall_seconds']}),flush=True)
    return 0 if result['status']=='ok' else 1

if __name__=='__main__':raise SystemExit(main())
