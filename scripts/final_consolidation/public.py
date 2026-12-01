"""Two distinct C5 pipelines on exactly the fixed Paper observed files."""
import argparse,traceback,time,copy,concurrent.futures,multiprocessing,shutil,os,signal,subprocess
from common import *
from core import save
from fur.io import read_geo
from fur_final.structural import run as frozen_run,architectural
from fur_final.compatibility import adapters
from fur_final.runtime import cell_buffer_cache,candidate_context_cache
from fur_paper.paper_pipeline import prepare,run
from fur_paper.feature_protocols import original_equations
from fur_v6.evidence_semantics import EvidenceContext
from fur_v6.evidence_graph import FAMILIES
ORIGINAL=EvidenceContext.evidence
CTX=None

def initialize(faces,levels):
    global CTX
    CTX=EvidenceContext(faces,levels)

def query(c):return digest([c['a'],c['b'],c['z0'],c['z1']]),ORIGINAL(CTX,c)

def paper_inference(p,out):
    # Scheduling/cache only, original evidence records unchanged and checked.
    with concurrent.futures.ProcessPoolExecutor(max_workers=8,mp_context=multiprocessing.get_context('spawn'),initializer=initialize,initargs=(p['evidence_faces'],p['levels'])) as pool:cache=dict(pool.map(query,p['candidates'],chunksize=8))
    ctx=EvidenceContext(p['evidence_faces'],p['levels']);checks=[]
    for i in sorted({0,len(p['candidates'])//2,len(p['candidates'])-1}) if p['candidates'] else []:
        c=p['candidates'][i];k=digest([c['a'],c['b'],c['z0'],c['z1']]);assert cache[k]==ORIGINAL(ctx,c);checks.append(i)
    context=digest([p['evidence_faces'],p['levels']])
    def cached(self,c,families=None):
        if not hasattr(self,'_final_context'):self._final_context=digest([self.faces,self.levels])
        k=digest([c['a'],c['b'],c['z0'],c['z1']])
        if self._final_context==context and set(families or FAMILIES)==set(FAMILIES) and k in cache:return copy.deepcopy(cache[k])
        return ORIGINAL(self,c,families)
    EvidenceContext.evidence=cached
    try:
        model=load(ROOT/'configs/paper_validation/evidence_model.json');q=original_equations(p) if model.get('paper_kind')=='original' else p
        r,g=run(q,model,out,'Paper-RAEK');dump(out/'runtime_identity.json',{'original_queries':len(cache),'serial_checked_indices':checks,'context_digest':context});return r,g
    finally:EvidenceContext.evidence=ORIGINAL

def one(key):
    case,condition,pipeline=key.split('__');out=BASE/'public'/key;out.mkdir(parents=True,exist_ok=True)
    if (out/'result.json').exists():return load(out/'result.json')
    row={'id':key,'case_id':case,'condition':condition,'pipeline':pipeline,'accuracy_claim':False};start=time.perf_counter()
    path=ROOT/'experiments/paper_validation/public'/case/condition/'observed.geo'
    try:
        faces=read_geo(path);row['input_sha256']=sha256(path)
        if pipeline=='Paper-compatible':
            old=path.parent/'inference/inference.json'
            frozen_model=ROOT/'experiments/paper_validation/engineering_models'/case/condition
            if old.exists() and (frozen_model/'state.json').exists():
                # Byte-identical canonical files are sufficient for an export-
                # only compatibility experiment; reparsing/reserializing a large
                # unchanged evidence graph is not a new scientific computation.
                shutil.copytree(frozen_model,out/'model',dirs_exist_ok=True)
                state=load(out/'model/state.json');audit=load(out/'model/audit.json')
                assert sha256(out/'model/state.json')==sha256(frozen_model/'state.json')
                row.update(status='ok',directory=str((out/'model').relative_to(ROOT)),observation_path=str(path.relative_to(ROOT)),architectural_spaces=len(state['architectural_spaces']),thermal_spaces=len(state['spaces']),geometry_valid=audit['geometry']['valid'],semantic_valid=audit['semantic']['conforms'],canonical_reuse={'path':str(frozen_model.relative_to(ROOT)),'state_sha256':sha256(frozen_model/'state.json'),'inference_sha256':sha256(old),'basis':'same saved observed input and authoritative Paper canonical output; only IDF window compatibility changes'},seconds=time.perf_counter()-start)
                dump(out/'result.json',row);return row
            if old.exists():
                r=load(old);g=graph_from(path.parent/'inference/final_graph');row['reuse']={'path':str(old.relative_to(ROOT)),'sha256':sha256(old),'basis':'same original measured Paper structure; compatibility applies only to export'}
            else:
                gate=load(RESULTS/'C5_runtime_equivalence.json');assert all(c['exact_equal'] for c in gate['checks'])
                assert load(RESULTS/'C5_candidate_runtime_equivalence.json')['exact_equal']
                with adapters() as changes,cell_buffer_cache() as runtime,candidate_context_cache() as candidate_runtime:
                    try:
                        p=prepare(faces);dump(out/'prepared.json',p);r,g=paper_inference(p,out/'inference')
                    finally:dump(out/'runtime_buffer_cache.json',runtime);dump(out/'runtime_candidate_cache.json',candidate_runtime)
                row['compatibility']='guard empty ray intersection before endpoint access'
            # The Paper inference already used the common canonical assembler.
            # Reuse its actual state/graph, avoiding a redundant geometry pass.
            original_model=ROOT/'experiments/paper_validation/engineering_models'/case/condition
            if old.exists() and (original_model/'state.json').exists():
                state=load(original_model/'state.json');audit=load(original_model/'audit.json');ng=graph_from(original_model/'graph');row['canonical_reuse']={'path':str(original_model.relative_to(ROOT)),'state_sha256':sha256(original_model/'state.json'),'audit_sha256':sha256(original_model/'audit.json')}
            else:state=r['state'];audit=r['engineering'];ng=g
            (out/'model').mkdir(parents=True,exist_ok=True);dump(out/'model/state.json',state);dump(out/'model/audit.json',audit);dump(out/'model/provenance.json',{'pipeline':pipeline,'observation':str(path.relative_to(ROOT)),'input_sha256':row['input_sha256'],'canonical_assembly':'actual existing Paper canonical result; no redundant reassembly'});ng.save(out/'model/graph')
        else:
            p,r,aa=frozen_run(faces,out/'structural');state,audit,ng=save(out/'model',architectural(p,aa,r['selected']),r['state']['faces'],{'pipeline':pipeline,'input_sha256':sha256(path)},p,r)
        row.update(status='ok',directory=str((out/'model').relative_to(ROOT)),observation_path=str(path.relative_to(ROOT)),architectural_spaces=len(state['architectural_spaces']),thermal_spaces=len(state['spaces']),geometry_valid=audit['geometry']['valid'],semantic_valid=audit['semantic']['conforms'])
    except Exception as exc:row.update(status='failed',error=repr(exc),traceback=traceback.format_exc(),directory=str((out/'model').relative_to(ROOT)),observation_path=str(path.relative_to(ROOT)))
    row['seconds']=time.perf_counter()-start;dump(out/'result.json',row);return row

def bounded_one(key):
    """Reproduce the documented final-attempt budget without manual PID setup."""
    policy=CONFIG/'C5_runtime_budget.json';out=BASE/'public'/key
    if (out/'result.json').exists():return load(out/'result.json')
    if not policy.exists() or key not in load(policy)['scope']:return one(key)
    limit=load(policy)['seconds_per_final_attempt'];start=time.perf_counter()
    proc=subprocess.Popen([sys.executable,__file__,'--one',key,'--internal-unbounded'],cwd=ROOT,start_new_session=True)
    try:proc.wait(timeout=limit)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid,signal.SIGTERM)
        try:proc.wait(timeout=2)
        except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait()
        if not (out/'result.json').exists():
            case,condition,pipeline=key.split('__');path=ROOT/'experiments/paper_validation/public'/case/condition/'observed.geo'
            row={'id':key,'case_id':case,'condition':condition,'pipeline':pipeline,'status':'failed','failure_stage':'inference_or_assembly' if (out/'prepared.json').exists() else 'preparation','error':f'RuntimeBudgetExceeded: final compatibility attempt exceeded {limit} seconds','computability_limit_not_structural_inaccuracy':True,'input_sha256':sha256(path),'observation_path':str(path.relative_to(ROOT)),'directory':str((out/'model').relative_to(ROOT)),'accuracy_claim':False,'seconds':time.perf_counter()-start,'raw_partial_outputs_retained':True}
            dump(out/'runtime_budget_failure.json',row);dump(out/'result.json',row)
    return load(out/'result.json')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--one');ap.add_argument('--workers',type=int,default=3);ap.add_argument('--finish',action='store_true');ap.add_argument('--internal-unbounded',action='store_true',help=argparse.SUPPRESS);a=ap.parse_args();cfg=load(CONFIG/'protocol.json')['C5'];keys=['__'.join([c,k,p]) for c in cfg['cases'] for k in cfg['conditions'] for p in cfg['pipelines']]
    if a.one:print((one if a.internal_unbounded else bounded_one)(a.one)['status'],flush=True)
    else:
        if not a.finish:workers(__file__,keys,a.workers)
        rows=[load(BASE/'public'/k/'result.json') for k in keys];dump(RESULTS/'C5_models.json',rows)
        tasks=[{'id':r['id']+'__'+regime,'case_id':r['case_id'],'condition':r['condition'],'role':r['pipeline'],'regime':regime,'study':'C5','directory':r['directory'],'observation_path':r['observation_path']} for r in rows for regime in ['uniform','differential']];dump(CONFIG/'energy_plan_C5.json',tasks)
        print('C5 models',len(rows),'ok',sum(r['status']=='ok' for r in rows),flush=True)
