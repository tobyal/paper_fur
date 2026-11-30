#!/usr/bin/env python3
import sys,time,traceback,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur_v3.pipeline import run
from fur_v3.spatial_hypotheses import build
from fur.evaluate import evaluate
from fur_v2.evaluation.geometry import geometry_metrics

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--one');args=parser.parse_args()
    jobs=load(ROOT/'configs/v3/inputs.json');ids=sorted({j['case_id'] for j in jobs if j['core'] and j['split']=='development'})[:2]
    jobs=[j for j in jobs if j['case_id'] in ids and j['variant'] in ['clean','missing_interior_L3_S31','missing_exterior_L3_S31']]
    if args.one:jobs=[j for j in jobs if j['id']==args.one]
    model=load(ROOT/'configs/v3/evidence_model.json');protocol=load(ROOT/'configs/v3/protocol.json');results=[]
    for job in jobs:
        out=ROOT/'experiments/v3/pilot'/job['id'];out.mkdir(parents=True,exist_ok=True)
        try:
            prep=load(ROOT/'experiments/v3/prepared'/job['id']/'prepared.json');t=time.perf_counter()
            arrangements=[build(level,prep['candidates']) for level in prep['levels']]
            dump(out/'arrangements.json',arrangements)
            print(job['id'],'cells',sum(len(a['cells']) for a in arrangements),'arrangement_seconds',time.perf_counter()-t,flush=True)
            r=run(prep,model,protocol,out,arrangements=arrangements)
            metrics=evaluate(r['state'],load(ROOT/job['reference']));gm=geometry_metrics(r['state']['faces'],read_geo(ROOT/job['path']),read_geo(ROOT/job['clean']))
            result={'id':job['id'],'status':'ok','metrics':metrics,'geometry_metrics':gm,'seconds':r['seconds'],
                    'candidates':r['candidate_count'],'cells':r['cell_count'],'hypotheses':r['hypothesis_count'],'feedback_changed_levels':r['feedback_changed_levels']}
        except Exception as e:result={'id':job['id'],'status':'failed','error':str(e),'traceback':traceback.format_exc()}
        dump(out/'result.json',result);results.append(result);print(result,flush=True)
    dump(ROOT/'results/v3/pilot.json',results)

if __name__=='__main__':main()
