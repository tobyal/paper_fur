#!/usr/bin/env python3
"""Finite paired V4 reconstruction, candidate and feature experiments."""
import sys,argparse,time,traceback,subprocess,concurrent.futures,resource,collections,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.append(str(ROOT/'scripts/v3'))
import numpy as np
from fur.io import load,dump,read_geo,sha256
from fur.topology import relations
from fur.evaluate import evaluate
from fur_v3.pipeline import run as run_v3,add_selected
from fur_v3.spatial_hypotheses import build,partition,spaces
from fur_v3.evaluation import measure
from fur_v4.reasoning import direct,improved,choose_near
from fur_v4.evidence import predict
from fur_v4.recoverability import labels,sources
from fur_v4.exterior import prepare_variant
from evidence_metrics import evaluate_candidates
from analysis_helpers import no_feedback_choice

MAIN=['GeometryEvidence','Classifier-Cell','GEKR-V3','V4-Evidence','V4-Classifier-Cell','GEKR-Adapted','GEKR-V4','Full-V4']
ABLATIONS=['GeometryCell','GeometryRelations','NoFeedback','NoPreservation']

def strict(job):
    energy={r['case_id']+'__'+r['variant'] for r in load(ROOT/'configs/v2/full_pipeline.json')}
    return (job['condition'] in ['H0','H3','H5','I4'] and job['variant'] in ['clean','missing_interior_L3_S31']) or (job['condition']=='H0' and job['source_id'] in energy)

def from_selection(prep,arrs,selected):
    ss=[]
    for li,a in enumerate(arrs):ss+=spaces(a,partition(a,selected)['labels'],f'v3_{li}')
    return {'faces':add_selected(prep['faces'],prep['candidates'],selected),'spaces':ss,'adjacency':relations(ss)}

def constraint_diagnostics(base,prep,arrs,truth):
    traces=base['inference']['levels'];cs=prep['candidates'];term_rows=[];choices={k:[] for k in ['NoEvidence','NoPartition','NoEngineering','NoPreservation','NoModification','FirstStage-FixedPool','NoFeedback-FixedPool','Feedback-FixedPool']}
    for li,(t,a) in enumerate(zip(traces,arrs)):
        raw=[]
        for h in t['hypotheses']:
            p=partition(a,h['selected']);raw.append({**h['terms'],'auxiliary_cut_length':p['auxiliary_cut_length'],'raw_preservation_splits':p['preservation_splits'],'dangling_length':p['dangling_length']})
        for term in raw[0] if raw else []:
            values=[r[term] for r in raw];term_rows.append({'storey':li,'term':term,'n':len(values),'minimum':min(values),'maximum':max(values),'mean':float(np.mean(values)),'std':float(np.std(values)),'nonzero':sum(abs(v)>1e-10 for v in values)})
        for key,term in [('NoEvidence','evidence'),('NoPartition','partition'),('NoEngineering','engineering'),('NoPreservation','preservation'),('NoModification','modification')]:
            rows=[{**h,'counterfactual_score':h['score']-h['terms'][term]} for h in t['hypotheses']]
            choices[key]+=choose_near(rows,cs,'counterfactual_score')['selected']
        choices['FirstStage-FixedPool']+=no_feedback_choice(t,cs)
        shared={tuple(f['selected']) for f in t['feedback']}
        shared_hypotheses=[h for h in t['hypotheses'] if tuple(h['selected']) in shared] or t['hypotheses']
        choices['NoFeedback-FixedPool']+=choose_near(shared_hypotheses,cs)['selected'];choices['Feedback-FixedPool']+=t['selected']
    evaluated=[]
    for name,chosen in choices.items():
        state=from_selection(prep,arrs,chosen);metrics=evaluate(state,truth)
        control='NoFeedback-FixedPool' if name=='Feedback-FixedPool' else 'FirstStage-FixedPool'
        evaluated.append({'method':name,'selected':chosen,'changed_from_full':sorted(chosen)!=sorted(base['selected']),
                          'control':control,'changed_from_control':sorted(chosen)!=sorted(choices[control]),
                          'scope':'term removal uses all identical visited hypotheses without feedback; feedback pair uses exactly the same feedback-eligible hypotheses and identical near-tie rule',
                          'metrics':{k:v for k,v in metrics.items() if k!='matching'}})
    return {'terms':term_rows,'counterfactuals':evaluated}

def execute(job):
    # Orchestration-only lock: overlapping forward/reverse finite queues never
    # mutate one case concurrently. Scientific inference remains frozen.
    import fcntl
    folder=ROOT/'experiments/v4/matrix'/job['id'];folder.mkdir(parents=True,exist_ok=True)
    with (folder/'execution.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if (folder/'status.json').exists():return
        execute_locked(job)

def execute_locked(job):
    folder=ROOT/'experiments/v4/matrix'/job['id'];folder.mkdir(parents=True,exist_ok=True)
    freeze=ROOT/'configs/v4/frozen_protocol.json'
    if job['split']=='test':assert freeze.exists(),'Historical evaluation requires frozen V4 protocol'
    if freeze.exists():
        for p,h in load(freeze)['files'].items():assert sha256(ROOT/p)==h,'Frozen file changed: '+p
    prep=load(ROOT/'experiments/v4/prepared'/job['id']/'prepared.json');assert prep['input_sha256']==sha256(ROOT/job['path'])
    arrfile=folder/'arrangements.json';t=time.perf_counter();arrs=load(arrfile) if arrfile.exists() else [build(l,prep['candidates']) for l in prep['levels']];dump(arrfile,arrs);arrangement_seconds=time.perf_counter()-t
    v3=load(ROOT/'configs/v3/evidence_model.json');protocol=load(ROOT/'configs/v3/protocol.json');selected_model=load(ROOT/'configs/v4/model_selection.json')['selected_adapted_model'];adapted=load(ROOT/f'configs/v4/models/{selected_model}.json');config=load(ROOT/'configs/v4/reasoning_selection.json')['selected_config'];exterior_policy=load(ROOT/'configs/v4/exterior_selection.json')['selected_policy']
    observed=read_geo(ROOT/job['path']);clean=read_geo(ROOT/job['clean']);truth=load(ROOT/job['reference']);cs=prep['candidates'];ys=labels(cs,clean)
    if not (folder/'recoverability.json').exists():
        from fur_v2.evaluation.geometry import geometry_metrics
        recoverability=sources(prep,clean);recoverability['fixed_exterior_geometry_metrics']=geometry_metrics(prep['faces'],observed,clean)
        dump(folder/'recoverability.json',recoverability)
    baseline_scope=(job['condition'] in ['H0','H3','H4','I4'] and job['variant'] in ['clean','missing_interior_L3_S31']) or job['condition']=='H0'
    methods=MAIN+(ABLATIONS if strict(job) else [])+['High-Confidence','Conservative']+(['CCR-Full','V2-C'] if baseline_scope else [])
    records=[]
    for method in methods:
        out=folder/method;out.mkdir(parents=True,exist_ok=True)
        if (out/'result.json').exists():records.append(load(out/'result.json'));continue
        start=time.perf_counter();result={k:job[k] for k in ['id','case_id','split','variant','condition','defect','location','severity']};result['method']=method
        try:
            reuse=None
            old=ROOT/'experiments/v3/matrix'/job['source_id']/('GEKR' if method=='GEKR-V3' else method)/'inference.json'
            if job['condition']=='H0' and method in ['GeometryEvidence','GEKR-V3','CCR-Full','V2-C'] and old.exists():r=load(old);reuse={'kind':'immutable V3 measured inference on exact H0 input','path':str(old),'sha256':sha256(old)};dump(out/'inference.json',r)
            elif method in ['CCR-Full','V2-C']:
                from fur_v3.knowledge_reasoning import finish
                if method=='CCR-Full':
                    from fur_v2.m3_space.native import reconstruct
                    ss,_=reconstruct(observed,'ccr',{},out);faces=observed
                else:
                    from fur_v2.pipelines.runner import run_pipeline
                    cfg={k:{'method':v,'params':{}} for k,v in zip(['m1','m2','m3','m4'],['regularize','exterior','ccr','projection'])}
                    pipe=run_pipeline(ROOT/job['path'],cfg,out,'m4',ROOT/'experiments/v4/v2_stage_cache');ss=pipe['state']['spaces'];faces=pipe['state']['faces']
                state,audit=finish(ss,faces,out);r={'state':state,'engineering':audit,'seconds':time.perf_counter()-start};dump(out/'inference.json',r)
            elif method=='GeometryEvidence':r=run_v3(prep,v3,protocol,out,'GeometryEvidence',arrs)
            elif method=='Classifier-Cell':r=direct(prep,v3,arrs,out)
            elif method=='GEKR-V3' or method in ABLATIONS:r=run_v3(prep,v3,protocol,out,'GEKR' if method=='GEKR-V3' else method,arrs)
            elif method=='V4-Evidence':r=direct(prep,adapted,arrs,out,cell=False)
            elif method=='V4-Classifier-Cell':r=direct(prep,adapted,arrs,out)
            elif method=='GEKR-Adapted':r=run_v3(prep,adapted,protocol,out,'GEKR',arrs)
            elif method=='GEKR-V4':r=improved(prep,adapted,protocol,arrs,out,config,base=load(folder/'GEKR-Adapted/inference.json'))
            elif method=='Full-V4':
                if exterior_policy=='Original':r=load(folder/'GEKR-V4/inference.json');reuse={'kind':'selected exterior policy Original; exact GEKR-V4 result'};dump(out/'inference.json',r)
                else:
                    alternative=prepare_variant(prep,out/'preparation',exterior_policy);dump(out/'prepared.json',alternative)
                    if all(alternative[k]==prep[k] for k in ['faces','candidates','levels']):
                        aa=arrs;r=load(folder/'GEKR-V4/inference.json');reuse={'kind':'exterior policy produced identical fixed faces, candidates and levels; exact GEKR-V4 inference reused'};dump(out/'inference.json',r)
                    else:
                        aa=[build(l,alternative['candidates']) for l in alternative['levels']];r=improved(alternative,adapted,protocol,aa,out,config)
                    dump(out/'arrangements.json',aa)
            elif method=='High-Confidence':r=direct(prep,adapted,arrs,out,threshold=.8)
            elif method=='Conservative':r=direct(prep,adapted,arrs,out,threshold=.95)
            metrics=measure(r['state'],observed,clean,truth,r.get('engineering'));result.update(status='ok' if r['state']['spaces'] and r['state'].get('boundaries') else 'empty_or_boundary_failed',metrics=metrics,
                candidate_count=len(cs),cell_count=sum(len(a['cells']) for a in arrs),inference_seconds=r.get('seconds'),preparation_seconds=prep['seconds'],arrangement_seconds=arrangement_seconds,
                hypothesis_count=r.get('hypothesis_count',0),v4_changed_levels=r.get('v4_changed_levels',0),reuse=reuse)
            if method=='Full-V4':
                dump(out/'information_to_engineering.json',{'input':prep['information'],'model':selected_model,'model_sha256':sha256(ROOT/f'configs/v4/models/{selected_model}.json'),
                    'exterior_policy':exterior_policy,'reasoning':config,'selected':r['selected'],'probabilities':r['probabilities'],
                    'engineering_validation':r.get('engineering'),'alternative_hypotheses':'GEKR-Adapted/inference.json on common pool; Full-V4/base/inference.json if exterior changed',
                    'decision_scope':'actual observed-only chosen geometry; labels are stored separately for evaluation'})
        except Exception as e:result.update(status='failed',error=str(e),traceback=traceback.format_exc())
        result.update(wall_seconds=time.perf_counter()-start,peak_rss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
        dump(out/'result.json',result);records.append(result);print(job['id'],method,result['status'],result.get('metrics',{}).get('space_f1'),flush=True)
    # Reference-only Oracle geometry and feature-only cell reconstruction.
    evaluation=folder/'candidate_evaluation.json'
    if not evaluation.exists():
        oracle=[]
        for name in ['Oracle-Horizontal','Oracle-All']:
            ids=[c['id'] for c,y in zip(cs,ys) if y>=.9 and (name=='Oracle-All' or 'v1_horizontal' in c['sources'])];state=from_selection(prep,arrs,ids)
            oracle.append({'method':name,'selected':ids,'metrics':measure(state,observed,clean,truth),'spaces':state['spaces']})
        classification=[];feature_spatial=[]
        for file in sorted((ROOT/'configs/v4/models').glob('*.json')):
            model=load(file);p=predict(cs,model);result=evaluate_candidates(cs,ys,p,model['threshold']);classification.append({'model':file.stem,'probabilities':p,**result})
            if job['condition'] in ['H0','H3'] and job['variant'] in ['clean','missing_interior_L3_S31']:
                ids=[i for i,v in enumerate(p) if v>=model['threshold']];state=from_selection(prep,arrs,ids)
                feature_spatial.append({'model':file.stem,'selected':ids,'spaces':state['spaces'],'metrics':measure(state,observed,clean,truth)})
        dump(evaluation,{'labels':ys,'label_scope':'reference geometry only; never passed to reconstruction','oracles':oracle,'classification':classification,'feature_spatial':feature_spatial})
    if strict(job) and not (folder/'constraint_diagnostics.json').exists() and (folder/'GEKR-V3/inference.json').exists():dump(folder/'constraint_diagnostics.json',constraint_diagnostics(load(folder/'GEKR-V3/inference.json'),prep,arrs,truth))
    dump(folder/'status.json',{'status':'complete','methods':len(records),'method_statuses':dict(collections.Counter(r['status'] for r in records))})

def launch(job,timeout):
    folder=ROOT/'experiments/v4/matrix'/job['id'];folder.mkdir(parents=True,exist_ok=True)
    if (folder/'status.json').exists():return job['id'],'cached'
    try:
        with (folder/'process.log').open('a') as stream:r=subprocess.run([sys.executable,__file__,'--one',job['id']],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=timeout)
        return job['id'],r.returncode
    except subprocess.TimeoutExpired:return job['id'],'timeout'

def main():
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--phase',default='all',choices=['smoke','development','historical','all','all_reverse','all_middle']);p.add_argument('--workers',type=int,default=12);p.add_argument('--timeout',type=int,default=2400);a=p.parse_args()
    jobs=[j for j in load(ROOT/'configs/v4/inputs.json') if j['formal']]
    if a.one:execute(next(j for j in jobs if j['id']==a.one));return
    if a.phase=='smoke':jobs=[j for j in jobs if j['case_id']=='4205_4_24_34_118' and j['variant']=='missing_interior_L3_S31' and j['condition'] in ['H0','H3','H5']]
    elif a.phase=='development':jobs=[j for j in jobs if j['split']!='test']
    elif a.phase=='historical':jobs=[j for j in jobs if j['split']=='test']
    energy={r['case_id']+'__'+r['variant'] for r in load(ROOT/'configs/v2/full_pipeline.json')};jobs.sort(key=lambda j:(j['source_id'] not in energy,j['condition']!='H0',j['split']=='test',j['id']))
    if a.phase=='all_reverse':jobs.reverse()
    elif a.phase=='all_middle':jobs=jobs[len(jobs)//2:]+jobs[:len(jobs)//2]
    start=time.perf_counter();counts=collections.Counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
        for i,f in enumerate(concurrent.futures.as_completed([pool.submit(launch,j,a.timeout) for j in jobs]),1):
            name,status=f.result();counts[str(status)]+=1;print(i,len(jobs),name,status,dict(counts),'seconds',time.perf_counter()-start,flush=True)
    dump(ROOT/f'results/v4/matrix_{a.phase}.json',{'conditions':len(jobs),'counts':dict(counts),'seconds':time.perf_counter()-start})
if __name__=='__main__':main()
