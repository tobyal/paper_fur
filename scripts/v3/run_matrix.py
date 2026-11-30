#!/usr/bin/env python3
import sys,argparse,time,traceback,subprocess,concurrent.futures,resource
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo,sha256
from fur_v3.pipeline import run,add_selected
from fur_v3.spatial_hypotheses import build,partition,spaces
from fur_v3.evidence import predict
from fur_v3.joint_reconstruction import common_pool_select
from fur_v3.knowledge_reasoning import finish
from fur_v3.evaluation import measure,pool_metrics
from fur_v2.pipelines.runner import run_pipeline,code_digest
from fur_v2.evaluation.geometry import geometry_metrics
from fur_v2.m3_space import polygon_spaces
from fur.topology import relations
from train import labels

BASELINES=['CCR-Full','Geometry','Ours-V1','V2-C','V2-F']
ABLATIONS=['GeometryCell','GeometryRelations','NoPreservation','NoFeedback']

def baseline(job,method,out):
    t=time.perf_counter()
    if method in ['CCR-Full','Geometry','Ours-V1']:
        old=ROOT/'experiments/v1'/job['case_id']/job['variant']/method
        oldjob=load(old/'job.json');assert oldjob['path']==job['path']
        pred=load(old/'prediction.json');faces=read_geo(old/'repaired.geo') if (old/'repaired.geo').exists() else read_geo(ROOT/job['path'])
        source={'kind':'immutable V1 measured geometry reused; V3 engineering evaluation rerun','path':str(old),'prediction_sha256':sha256(old/'prediction.json'),'input_sha256':sha256(ROOT/job['path']),
                'original_pipeline_seconds':load(old/'metrics.json').get('pipeline_seconds'),'original_status':load(old/'metrics.json').get('status')}
        ss=pred['spaces']
    else:
        methods=['regularize','exterior','ccr','projection'] if method=='V2-C' else ['snap','factor_graph','cell','projection']
        config={k:{'method':v,'params':{}} for k,v in zip(['m1','m2','m3','m4'],methods)}
        pipe=run_pipeline(ROOT/job['path'],config,out,'m4',ROOT/'experiments/v3/v2_stage_cache')
        ss=pipe['state']['spaces'];faces=pipe['state']['faces'];source={'kind':'unchanged V2 modules; V3 cache','stages':pipe['stages'],'code_sha256':code_digest()}
    state,audit=finish(ss,faces,out)
    return {'state':state,'engineering':audit,'seconds':time.perf_counter()-t,'reuse':source}

def execute_one(job):
    root=ROOT/'experiments/v3/matrix'/job['id'];root.mkdir(parents=True,exist_ok=True)
    frozen=ROOT/'configs/v3/frozen_protocol.json'
    if frozen.exists():
        for path,digest in load(frozen)['files'].items():
            assert sha256(ROOT/path)==digest,'Frozen file changed: '+path
    model=load(ROOT/'configs/v3/evidence_model.json');protocol=load(ROOT/'configs/v3/protocol.json')
    prep=load(ROOT/'experiments/v3/prepared'/job['id']/'prepared.json')
    assert prep['input_sha256']==sha256(ROOT/job['path'])
    arrangements_file=root/'arrangements.json';started=time.perf_counter()
    if arrangements_file.exists():arrangements=load(arrangements_file)
    else:
        arrangements=[build(l,prep['candidates']) for l in prep['levels']];dump(arrangements_file,arrangements)
    arrangement_seconds=time.perf_counter()-started
    # Reference data is loaded in this orchestration/evaluation layer only.
    observed=read_geo(ROOT/job['path']);clean=read_geo(ROOT/job['clean']);reference=load(ROOT/job['reference'])
    full_ablation=job['variant']=='clean' or (job['defect']=='missing' and job['severity']==3)
    methods=BASELINES+['GeometryEvidence','GEKR']+(ABLATIONS if full_ablation else [])
    rows=[]
    for method in methods:
        out=root/method;out.mkdir(exist_ok=True)
        if (out/'result.json').exists():rows.append(load(out/'result.json'));continue
        t=time.perf_counter();result={'id':job['id'],'case_id':job['case_id'],'variant':job['variant'],'split':job['split'],'defect':job['defect'],'location':job['location'],'severity':job['severity'],'method':method}
        try:
            r=baseline(job,method,out) if method in BASELINES else run(prep,model,protocol,out,mode=method,arrangements=arrangements)
            if method in BASELINES:dump(out/'inference.json',r)
            metrics=measure(r['state'],observed,clean,reference,r['engineering'])
            result.update(status='ok' if r['state']['boundaries'] else 'boundary_failed',metrics=metrics,inference_seconds=r['seconds'],
                          preparation_seconds=prep['seconds'],arrangement_seconds=arrangement_seconds,candidate_count=len(prep['candidates']),
                          cell_count=sum(len(a['cells']) for a in arrangements),hypothesis_count=r.get('hypothesis_count',0),
                          feedback_changed_levels=r.get('feedback_changed_levels',0),reuse=r.get('reuse'),
                          boundary_error=r['engineering']['topology'].get('boundary_error'))
        except Exception as e:result.update(status='failed',error=str(e),traceback=traceback.format_exc())
        result.update(wall_seconds=time.perf_counter()-t,peak_rss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
        dump(out/'result.json',result);rows.append(result)
        print(job['id'],method,result['status'],result.get('metrics',{}).get('space_f1'),flush=True)
    # Shared-pool selection and Oracle are evaluation experiments, never model inputs.
    poolfile=root/'candidate_comparison.json'
    if not poolfile.exists():
        cs=prep['candidates'];p=predict(cs,model);y=labels(cs,clean);comparison=[]
        for method in ['Static','MILP','FactorGraph','Classifier','Oracle']:
            t=time.perf_counter()
            if method=='Oracle':selected=[c['id'] for c,v in zip(cs,y) if v>=.9];audit={'scope':'evaluation-only >=90% clean geometry coverage; not deployable, not a globally optimal space oracle'}
            else:selected,audit=common_pool_select(cs,arrangements,method,p,model['threshold'])
            faces=add_selected(prep['faces'],cs,selected);ss=[]
            for li,a in enumerate(arrangements):ss+=spaces(a,partition(a,selected)['labels'],f'pool_{li}')
            metrics=measure({'faces':faces,'spaces':ss,'adjacency':relations(ss)},observed,clean,reference)
            comparison.append({'method':method,'selected':selected,'metrics':metrics,'audit':audit,'seconds':time.perf_counter()-t})
        gekr=root/'GEKR/inference.json'
        if gekr.exists():
            r=load(gekr);comparison.append({'method':'GEKR','selected':r['selected'],'metrics':next(row['metrics'] for row in rows if row['method']=='GEKR'),'seconds':r['seconds']})
        dump(poolfile,{'pools':pool_metrics(cs,prep,clean),'selection':comparison,'labels':y,'probabilities':p})
    if full_ablation:
        out=root/'ExteriorCell';out.mkdir(exist_ok=True)
        if not (out/'result.json').exists():
            t=time.perf_counter();ss,a=polygon_spaces(prep['faces'],cell=True)
            result={'id':job['id'],'case_id':job['case_id'],'variant':job['variant'],'split':job['split'],'defect':job['defect'],'location':job['location'],'severity':job['severity'],'method':'ExteriorCell','status':'ok','metrics':measure({'faces':prep['faces'],'spaces':ss,'adjacency':relations(ss)},observed,clean,reference),'inference_seconds':time.perf_counter()-t}
            dump(out/'result.json',result);dump(out/'spaces.json',ss)
    return rows

def launch(job,timeout):
    out=ROOT/'experiments/v3/matrix'/job['id'];out.mkdir(parents=True,exist_ok=True)
    deadline=time.monotonic()+900
    prepared=ROOT/'experiments/v3/prepared'/job['id']/'prepared.json'
    while not prepared.exists() and time.monotonic()<deadline:time.sleep(2)
    if not prepared.exists():return job['id'],'preparation_missing'
    with (out/'process.log').open('a') as log:
        try:
            p=subprocess.run([sys.executable,__file__,'--one',job['id']],stdout=log,stderr=subprocess.STDOUT,timeout=timeout,cwd=ROOT)
            return job['id'],p.returncode
        except subprocess.TimeoutExpired:return job['id'],'timeout'

def main():
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--phase',choices=['pilot','development','historical','all'],default='all');p.add_argument('--workers',type=int,default=10);p.add_argument('--timeout',type=int,default=1200);a=p.parse_args()
    jobs=[j for j in load(ROOT/'configs/v3/inputs.json') if j['core']]
    if a.one:execute_one(next(j for j in jobs if j['id']==a.one));return
    if a.phase=='development':jobs=[j for j in jobs if j['split']!='test']
    if a.phase=='historical':jobs=[j for j in jobs if j['split']=='test']
    if a.phase=='pilot':
        ids=sorted({j['case_id'] for j in jobs if j['split']=='development'})[:2]
        jobs=[j for j in jobs if j['case_id'] in ids and j['variant'] in ['clean','missing_interior_L3_S31','missing_exterior_L3_S31']]
    energy_ids={j['case_id']+'__'+j['variant'] for j in load(ROOT/'configs/v2/full_pipeline.json')}
    jobs.sort(key=lambda j:(j['id'] not in energy_ids,j['split']=='test',j['case_id'],j['variant']))
    counts={};started=time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
        fs=[pool.submit(launch,j,a.timeout) for j in jobs]
        for i,f in enumerate(concurrent.futures.as_completed(fs),1):
            name,status=f.result();counts[str(status)]=counts.get(str(status),0)+1;print(i,len(jobs),name,status,counts,'seconds',time.perf_counter()-started,flush=True)
    dump(ROOT/f'results/v3/{a.phase}_execution.json',{'conditions':len(jobs),'counts':counts,'seconds':time.perf_counter()-started})

if __name__=='__main__':main()
