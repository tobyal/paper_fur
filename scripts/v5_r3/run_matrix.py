"""Case-isolated V5 comparisons, with immutable historical result reuse."""
import sys,time,json,copy,traceback,argparse,concurrent.futures,subprocess,collections,resource
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo,sha256
from fur.evaluate import evaluate
from fur.topology import relations
from fur_v3.evaluation import measure
from fur_v5_r3.cell_view import build
from fur_v3.pipeline import run as old_run
from fur_v3.knowledge_reasoning import finish
from fur_v4.reasoning import direct,improved
from fur_v4.exterior import prepare_variant
from fur_v5_r3.pipeline import run
from fur_v5_r3.evaluation import evaluate_inference
from fur_v5_r3.geometry import diagnose

BASELINES=['CCR-Full','V2-C','GeometryEvidence','Classifier-Cell','GEKR-V3','GEKR-Adapted','V4-Classifier-Cell','Full-V4']
CORE=['RAEK-V5','Without-Dependency','Without-Topology','Without-Refinement','Dependency-Reasoning','Adaptive-Operations']
CONTROLS=['Independent-Selection','Fixed-pool-GEKR','Separator-set','Topology-Driven-Recovery','Local-Adaptive','Fixed-pool-Refinement','Repeated-Recovery','Scheduler-Flat','Scheduler-Forward','Scheduler-Backward','Scheduler-Full','Intervention-Remove-Cross','Intervention-Replace-Cross']

def jobs():
    out=load(ROOT/'configs/v5/existing_inputs.json');p=ROOT/'configs/v5/independent_inputs.json'
    return out+(load(p) if p.exists() else [])
def strict(job):return job['variant']!='clean' and job['condition'] in ['H0','H3','H5','I4']
def baseline(method,job,prep,arrs,out):
    old=ROOT/'experiments/v4/matrix'/job['id']/method
    if (old/'inference.json').exists():
        r=load(old/'inference.json');r['reuse']={'path':str((old/'inference.json').relative_to(ROOT)),'sha256':sha256(old/'inference.json'),'condition':'exact previously measured observed input'};return r
    v3=load(ROOT/'configs/v3/evidence_model.json');v4=load(ROOT/'configs/v4/models/Horizontal-Robust.json');protocol=load(ROOT/'configs/v3/protocol.json')
    if method in ['CCR-Full','V2-C']:
        if method=='CCR-Full':
            from fur_v2.m3_space.native import reconstruct
            faces=read_geo(ROOT/job['path']);ss,_=reconstruct(faces,'ccr',{},out)
        else:
            from fur_v2.pipelines.runner import run_pipeline
            cfg={k:{'method':v,'params':{}} for k,v in zip(['m1','m2','m3','m4'],['regularize','exterior','ccr','projection'])};rr=run_pipeline(ROOT/job['path'],cfg,out,'m4',ROOT/'experiments/v5_r3/v2_stage_cache');faces=rr['state']['faces'];ss=rr['state']['spaces']
        state,audit=finish(ss,faces,out);return {'state':state,'engineering':audit}
    if method=='GeometryEvidence':return old_run(prep,v3,protocol,out,'GeometryEvidence',arrs)
    if method in ['Classifier-Cell','V4-Classifier-Cell']:return direct(prep,v3 if method=='Classifier-Cell' else v4,arrs,out)
    if method in ['GEKR-V3','GEKR-Adapted']:return old_run(prep,v3 if method=='GEKR-V3' else v4,protocol,out,'GEKR',arrs)
    alt=prepare_variant(prep,out/'preparation','EvidenceAware');aa=[build(l,alt['candidates']) for l in alt['levels']]
    return improved(alt,v4,protocol,aa,out,{'nonseparating_weight':0,'preservation_weight':0})

def routing(method,records,prep,truth,out):
    methods=['GeometryEvidence','V4-Classifier-Cell','GEKR-Adapted','Full-V4'];available=[m for m in methods if m in records]
    if method=='Oracle-Routing':
        chosen=max(available,key=lambda m:evaluate(records[m]['state'],truth)['space_f1']);return {**copy.deepcopy(records[chosen]),'routing':{'scope':'evaluation only; never used by inference','chosen':chosen}}
    diagnostics=[diagnose(l,prep['normalized_faces'],prep['levels'],prep['initial_spaces']) for l in prep['levels']]
    choices=['GeometryEvidence' if d['information']['horizontal']['seam_length']>.1 and not d['information']['wall']['dangling_endpoints'] else 'GEKR-Adapted' for d in diagnostics]
    if method=='Building-Routing':
        chosen='GeometryEvidence' if all(x=='GeometryEvidence' for x in choices) else 'Full-V4';return {**copy.deepcopy(records[chosen]),'routing':{'scope':'building observed-only','chosen':chosen}}
    ss=[];faces=[];seen=set()
    for li,(level,chosen) in enumerate(zip(prep['levels'],choices)):
        state=records[chosen]['state'];ss += [s for s in state['spaces'] if abs(s['z0']-level['z0'])<.01]
        for f in state['faces']:
            z=[v[2] for v in f['vertices']]
            if max(z)>=level['z0']-.01 and min(z)<=level['z1']+.01:
                signature=json.dumps(f,sort_keys=True)
                if signature not in seen:faces.append(f);seen.add(signature)
    state,audit=finish(ss,faces,out);return {'state':state,'engineering':audit,'routing':{'scope':'storey observed-only','choices':choices}}

def one(job):
    import fcntl
    folder=ROOT/'experiments/v5_r3/matrix'/job['id'];folder.mkdir(parents=True,exist_ok=True)
    with (folder/'execution.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if (folder/'status.json').exists():return
        execute(job,folder)
def execute(job,folder):
    freeze=load(ROOT/'configs/v5/frozen_protocol_r3.json')
    for p,h in freeze['files'].items():assert sha256(ROOT/p)==h,'Frozen method changed: '+p
    prep=load(ROOT/job['preparation']);assert sha256(ROOT/job['path'])==prep['input_sha256'];observed=read_geo(ROOT/job['path']);clean=read_geo(ROOT/job['clean']);truth=load(ROOT/job['reference'])
    config=load(ROOT/'configs/v5/protocol.json');model=load(ROOT/'configs/v4/models/Horizontal-Robust.json');arrs=[build(l,prep['candidates']) for l in prep['levels']];records={};results=[]
    methods=BASELINES+['Building-Routing','Local-Routing','Oracle-Routing']+CORE+(CONTROLS if strict(job) else [])
    for method in methods:
        out=folder/method;out.mkdir(parents=True,exist_ok=True)
        if (out/'result.json').exists():
            results.append(load(out/'result.json'))
            if (out/'inference.json').exists() and method in BASELINES:records[method]=load(out/'inference.json')
            continue
        start=time.perf_counter();row={k:job.get(k) for k in ['id','case_id','split','cohort','variant','condition']};row['method']=method
        try:
            if method in BASELINES:r=baseline(method,job,prep,arrs,out);records[method]=r
            elif method.endswith('Routing'):r=routing(method,records,prep,truth,out)
            else:
                intervention={'Intervention-Remove-Cross':'remove_cross','Intervention-Replace-Cross':'replace_cross_precondition'}.get(method)
                runner=run
                if method=='Topology-Driven-Recovery':
                    from fur_v5_r3.topology_control import run as runner
                r=runner(prep,model,config,out,'RAEK-V5' if intervention else method,intervention)
                extra=evaluate_inference(r,prep,observed,clean,truth);dump(out/'evaluation.json',extra)
                row.update(candidate_initial=extra['initial_coverage']['totals'],candidate_final=extra['final_coverage']['totals'],oracle=extra['oracle'],new_candidates=r['new_candidates'],operation_count=r['operation_count'],hypothesis_count=r['hypothesis_count'],unresolved_goals=sum(len(t['unresolved_goals']) for t in r['inference']['levels']),feedback_rounds=sum(len(t['feedback']) for t in r['inference']['levels']))
            dump(out/'inference.json',r);m=measure(r['state'],observed,clean,truth,r.get('engineering'));row.update(status='ok' if r['state']['spaces'] and r['state'].get('boundaries') and not r.get('rdf_bem_view_error') else 'empty_or_boundary_failed',metrics=m,inference_seconds=r.get('seconds'),reuse=r.get('reuse'),rdf_bem_view_error=r.get('rdf_bem_view_error'))
        except Exception as e:row.update(status='failed',error=repr(e),traceback=traceback.format_exc())
        row.update(seconds=time.perf_counter()-start,peak_rss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024);dump(out/'result.json',row);results.append(row);print(job['id'],method,row['status'],row.get('metrics',{}).get('space_f1'),flush=True)
    dump(folder/'status.json',{'status':'complete','methods':len(results),'counts':dict(collections.Counter(r['status'] for r in results))})
def launch(job):
    out=ROOT/'experiments/v5_r3/matrix'/job['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'status.json').exists():return 'cached'
    with (out/'process.log').open('a') as f:
        try:subprocess.run([sys.executable,__file__,'--one',job['id']],stdout=f,stderr=subprocess.STDOUT,timeout=3600)
        except subprocess.TimeoutExpired:return 'timeout'
    return 'complete' if (out/'status.json').exists() else 'process_failed'
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--phase',default='all');p.add_argument('--workers',type=int,default=16);a=p.parse_args();js=jobs()
    if a.one:one(next(j for j in js if j['id']==a.one))
    else:
        if a.phase!='all':js=[j for j in js if j['cohort']==a.phase]
        # Pure scheduling: start previously expensive cases first. No labels or
        # accuracy values enter inference or method selection.
        def measured_cost(job):
            folder=ROOT/'experiments/v5_r2/matrix'/job['id']
            return sum(load(p).get('seconds',0) for p in folder.glob('*/result.json') if p.parent.name not in BASELINES+['Building-Routing','Local-Routing','Oracle-Routing'])
        js.sort(key=measured_cost,reverse=True)
        counts=collections.Counter();t=time.perf_counter()
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
            for i,f in enumerate(concurrent.futures.as_completed([pool.submit(launch,j) for j in js]),1):counts[f.result()]+=1;print(i,len(js),dict(counts),time.perf_counter()-t,flush=True)
        dump(ROOT/f'results/v5/matrix_r3_{a.phase}.json',{'conditions':len(js),'counts':dict(counts),'seconds':time.perf_counter()-t})
