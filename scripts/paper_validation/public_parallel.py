"""E6 public_10 runtime scheduling only: original queries, parallel exact cache.

Every cached record is computed by the unmodified frozen EvidenceContext.evidence.
No classifier/geometry/validation policy changes; all large raw records stay remote.
"""
import argparse,concurrent.futures,copy,datetime,inspect,multiprocessing,time
from common import ROOT,load,dump,digest,sha256
from fur.io import read_geo
from fur_v6.evidence_semantics import EvidenceContext
from fur_v6.evidence_graph import FAMILIES

ORIGINAL=EvidenceContext.evidence
CONFIG=ROOT/'configs/paper_validation/public_parallel_revision.json'
CACHE={};ACTIVE_CONTEXT=None;COUNTS={'cache_hits':0,'fallback_queries':0};CONTEXT=None

def candidate_key(c):return digest([c['a'],c['b'],c['z0'],c['z1']])
def context_key(faces,levels):return digest([faces,levels])
def initialize(faces,levels):
    global CONTEXT
    CONTEXT=EvidenceContext(faces,levels)
def query(c):return candidate_key(c),ORIGINAL(CONTEXT,c)

def cached_query(self,c,families=None):
    if not hasattr(self,'_paper_parallel_context_key'):self._paper_parallel_context_key=context_key(self.faces,self.levels)
    key=candidate_key(c)
    if self._paper_parallel_context_key==ACTIVE_CONTEXT and set(families or FAMILIES)==set(FAMILIES) and key in CACHE:
        COUNTS['cache_hits']+=1;return copy.deepcopy(CACHE[key])
    COUNTS['fallback_queries']+=1;return ORIGINAL(self,c,families)

def prepare_cache(p,index):
    global CACHE,ACTIVE_CONTEXT
    start=time.perf_counter();faces=p['evidence_faces'];levels=p['levels'];cs=p['candidates'];ACTIVE_CONTEXT=context_key(faces,levels);out=ROOT/'experiments/paper_validation/public/public_10/parallel_evidence'/str(index);out.mkdir(parents=True,exist_ok=True)
    # Each worker initializes the same frozen context once. Ordered map preserves
    # input and output order; candidates do not communicate or share mutable RDF.
    with concurrent.futures.ProcessPoolExecutor(max_workers=16,mp_context=multiprocessing.get_context('spawn'),initializer=initialize,initargs=(faces,levels)) as pool:
        records=[]
        for i,(key,rows) in enumerate(pool.map(query,cs,chunksize=8),1):
            records.append((key,rows))
            if i%250==0 or i==len(cs):print('ORIGINAL QUERIES',index,i,len(cs),flush=True)
    assert len(records)==len(cs);CACHE=dict(records);assert len(CACHE)==len(cs),'Unexpected identical directed candidate geometry'
    # Check cache/context identity with actual serial queries at fixed indices.
    ctx=EvidenceContext(faces,levels);checks=[]
    for i in sorted({0,len(cs)//2,len(cs)-1}) if cs else []:
        expected=ORIGINAL(ctx,cs[i]);actual=cached_query(ctx,cs[i]);assert expected==actual;checks.append({'candidate_index':i,'record_sha256':digest(actual),'serial_and_cached_records_equal':True})
    dump(out/'records.json',CACHE);meta={'context_sha256':ACTIVE_CONTEXT,'candidate_queries':len(cs),'workers':16,'source':'unmodified frozen EvidenceContext.evidence in isolated workers','record_values_and_order_retained':True,'serial_identity_checks':checks,'seconds':time.perf_counter()-start,'records_sha256':sha256(out/'records.json')};dump(out/'audit.json',meta);return meta

def freeze_runtime():
    assert not CONFIG.exists();previous=load(ROOT/'configs/paper_validation/public_runtime_revision.json')
    dump(CONFIG,{'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'method_freeze_sha256':sha256(ROOT/'configs/paper_validation/method_freeze.json'),'adapter_sha256':sha256(__file__),'frozen_module_sha256':sha256(ROOT/'src/fur_v6/evidence_semantics.py'),'frozen_method_sha256':digest(inspect.getsource(ORIGINAL)),'scope':'public_10 only; all other studies unchanged','post_freeze_runtime_revision':True,'scheduling':'16 isolated processes compute original per-candidate records before unchanged classification/reconstruction; exact geometry/context keyed deep-copy cache avoids duplicate evidence queries','scientific_rules_unchanged':True,'previous_attempt':'configs/paper_validation/public_runtime_revision.json; verified short-circuit attempt preserved but superseded; final executor uses original evidence function','cached_original_preparation':previous['cached_original_preparation'],'interrupted_attempts_directory':'experiments/paper_validation/revisions/public_10_pre_runtime and public_10_short_circuit_attempt'})

def run():
    global CACHE,ACTIVE_CONTEXT
    cfg=load(CONFIG);assert sha256(__file__)==cfg['adapter_sha256'];assert sha256(ROOT/'src/fur_v6/evidence_semantics.py')==cfg['frozen_module_sha256'];assert digest(inspect.getsource(ORIGINAL))==cfg['frozen_method_sha256'];assert cfg['method_freeze_sha256']==sha256(ROOT/'configs/paper_validation/method_freeze.json')
    import engineering_models
    old_prepare=engineering_models.prepare;cached=cfg['cached_original_preparation'];path=ROOT/cached['path'];assert sha256(path)==cached['sha256'] and sha256(ROOT/cached['source_path'])==cached['source_sha256'];original_prepared=load(path);calls=[];audits=[]
    def prepare(faces):
        hit=digest(faces)==cached['source_faces_digest'];print('PREPARING',len(calls),'frozen preparation cache',hit,flush=True);p=copy.deepcopy(original_prepared) if hit else old_prepare(faces);calls.append({'original_preparation_reused':hit,'source_faces_digest':digest(faces)});audits.append(prepare_cache(p,len(calls)-1));return p
    engineering_models.prepare=prepare;EvidenceContext.evidence=cached_query
    start=time.perf_counter();engineering_models.public_case('public_10');dump(ROOT/'experiments/paper_validation/public/public_10/parallel_runtime_execution.json',{'revision_sha256':sha256(CONFIG),'adapter_sha256':sha256(__file__),'seconds':time.perf_counter()-start,'preparation_calls':calls,'original_query_batches':audits,'cache_counters':COUNTS,'original_evidence_function_used':True});print('PUBLIC PARALLEL FINISHED',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--freeze-runtime',action='store_true');a=ap.parse_args();(freeze_runtime if a.freeze_runtime else run)()
