"""Measured inference records; reference access begins only after reconstruction."""
import sys,time,copy,traceback,resource,importlib.util,fcntl,shutil
from common import ROOT,load,dump,sha256,digest
from fur.io import read_geo
from fur.topology import relations
from fur_v3.evaluation import measure
from fur_v2.common.geometry import add_walls
from fur_v5_1.pipeline import run as frozen
from fur_v5_1.baselines import run as baseline
from fur_v6.adaptive_recovery import run as direct
from fur_v6.selective_revision import run as selective

FROZEN=['Frozen-V5.1','Repaired-Full-V4','Repaired-RAEK-V5','CCR-Full']

def signature(j,method,config,evaluation_sha=None):
    files={str(p.relative_to(ROOT)):sha256(p) for p in sorted((ROOT/'src/fur_v6').glob('*.py'))}
    used={} if method in FROZEN+['Mixed-domain-V5.1'] else {k:v for k,v in config.items() if method=='V6-Selective' or k not in ['revision_margin','removal_confidence_limit','revision_min_piece']}
    return digest({'code':files,'evaluation':evaluation_sha or sha256(__file__),'prepared':sha256(ROOT/j['preparation']),'method':method,'config':used,'models':{name:sha256(ROOT/'configs/v6'/name) for name in ['mixed_evidence_model.json','kg_evidence_model.json']},'parent_freeze':sha256(ROOT/'configs/v5_1/method_freeze.json')})

def execute(j,method,config):
    sig=signature(j,method,config);out=ROOT/'experiments/v6/matrix'/j['id']/method/sig[:16];out.mkdir(parents=True,exist_ok=True)
    with (out/'run.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        return _execute(j,method,config)

def _execute(j,method,config):
    sig=signature(j,method,config);out=ROOT/'experiments/v6/matrix'/j['id']/method/sig[:16];out.mkdir(parents=True,exist_ok=True)
    if (out/'result.json').exists():return load(out/'result.json')
    row={k:j.get(k) for k in ['id','case_id','domain','cohort','split','variant','condition']};row.update(method=method,signature=sig,configuration=config,inference_directory=str(out.relative_to(ROOT)));start=time.perf_counter()
    try:
        p=load(ROOT/j['preparation']);old=load(ROOT/'configs/v5_1/evidence_model.json');oldconfig=load(ROOT/'configs/v5_1/protocol.json');kg=load(ROOT/'configs/v6/kg_evidence_model.json');kg={**kg,'threshold':config.get('kg_threshold',kg['threshold'])};mix=load(ROOT/'configs/v6/mixed_evidence_model.json');effective={**oldconfig,**config}
        previous=ROOT/'configs/v6/evaluation_cache_parent.json';cached=None
        if previous.exists():
            prior=signature(j,method,config,load(previous)['evaluation_sha256']);source=out.parent/prior[:16]
            if (source/'inference.json').exists() and (source/'final_graph/knowledge.ttl').exists():
                cached=load(source/'inference.json');shutil.copy2(source/'inference.json',out/'inference.json');shutil.copytree(source/'final_graph',out/'final_graph',dirs_exist_ok=True);row['inference_reused_from']=str(source.relative_to(ROOT));row['inference_reuse_policy']='exact same code/model/observation/config signature, previous evaluator only'
        if cached is not None:result=cached
        elif method in FROZEN:
            result=frozen(p,old,oldconfig,out,'RAEK-V5.1') if method=='Frozen-V5.1' else baseline(p,old,oldconfig,out,method)
        elif method=='Mixed-domain-V5.1':result=frozen(p,mix,oldconfig,out,'RAEK-V5.1')
        elif method=='V6-Selective':
            dependencies={}
            for name in ['Frozen-V5.1','V6-Direct','Mixed-domain-V5.1']:
                r=execute(j,name,config);dependencies[name]=load(ROOT/r['inference_directory']/'inference.json') if r['status']=='ok' else None
            if dependencies['Frozen-V5.1'] is None:raise RuntimeError('Frozen baseline unavailable; cannot claim preservation')
            result=selective(p,dependencies['Frozen-V5.1'],dependencies['V6-Direct'],dependencies['Mixed-domain-V5.1'],kg,effective,out)
        else:
            if method=='Without-Polarity':kg={**load(ROOT/'configs/v6/semantic_families/Without-Polarity.json'),'threshold':kg['threshold']}
            result=direct(p,kg,effective,out,method)
        # Only this evaluation layer can read clean/reference paths and labels.
        row['inference_status']='ok';truth=load(ROOT/j['reference']);observed=read_geo(ROOT/j['path']);clean=read_geo(ROOT/j['clean']);state=result['state'];invalid={r['case_id'] for r in load(ROOT/'results/v6/reference_audit.json') if not r['reference_valid']};reference_valid=j['case_id'] not in invalid
        if reference_valid:metric=measure({**state,'spaces':state['architectural_spaces'],'adjacency':relations(state['architectural_spaces'])},observed,clean,truth,engineering=result['engineering']);metric.pop('matching',None)
        else:
            from fur_v2.evaluation.geometry import geometry_metrics
            metric=geometry_metrics(state['faces'],observed,clean)
        row.update(reference_geometry_valid=reference_valid,evaluation_status='ok' if reference_valid else 'partial_invalid_reference_spaces',reference_error=None if reference_valid else 'Original reference has overlapping volumes; space/topology/reference-boundary metrics unavailable; original truth is preserved')
        row.update(status='ok',metrics=metric,inference_seconds=result['seconds'],operation_count=result['operation_count'],hypothesis_count=result.get('hypothesis_count'),evidence_queries=result.get('evidence_queries'),semantic_valid=result['engineering']['semantic']['conforms'],computational_precheck_valid=result['engineering']['geometry']['valid'])
        if method=='V6-Selective' and reference_valid:
            tx=[]
            for t in result['transactions']:
                before=measure({'spaces':t['full_before_spaces'],'adjacency':relations(t['full_before_spaces']),'faces':add_walls(observed,t['walls_before'])},observed,clean,truth)
                for h in t['alternatives']:
                    other=[s for s in t['full_before_spaces'] if abs(s['z0']-p['levels'][t['floor']]['z0'])>.025]+h['spaces'];walls=[c for c in t['walls_before'] if abs(c['z0']-p['levels'][t['floor']]['z0'])>.025]+h['walls'];after=measure({'spaces':other,'adjacency':relations(other),'faces':add_walls(observed,walls)},observed,clean,truth);ds=after['space_f1']-before['space_f1'];dw=after['wall_surface_f1']-before['wall_surface_f1'];quality='harmful' if ds< -1e-9 or abs(ds)<1e-9 and dw< -1e-9 else 'beneficial' if ds>1e-9 or dw>1e-9 else 'neutral';tx.append({'floor':t['floor'],'hypothesis':h['name'],'aliases':h['aliases'],'decision':h['decision'],'quality':quality,'space_f1_delta':ds,'wall_f1_delta':dw,'same_before_sha256':t['formal_before_sha256'],'score_gain':h.get('gain_over_base',0.),'valid':h['valid'],'new_true_walls_not_used_in_selection':True})
            dump(out/'proposal_evaluation.json',tx);row.update(commits=sum(t['decision']=='Commit' for t in result['transactions']),retained_base=sum(t['decision']!='Commit' for t in result['transactions']),rollback_integrity_failures=sum(not t['rollback_exact'] for t in result['transactions']),unaffected_failures=sum(not t['unaffected_storeys_unchanged'] for t in result['transactions']),observed_mutations=sum(not t['observed_geometry_unchanged'] for t in result['transactions']),retracted_walls=sum(len(next(h for h in t['alternatives'] if h['name']==t['chosen']).get('removed_walls',[])) for t in result['transactions'] if t['decision']=='Commit'))
    except Exception as exc:row.update(status='failed',error=repr(exc),traceback=traceback.format_exc())
    row.update(seconds=time.perf_counter()-start,peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024);dump(out/'result.json',row);return row
