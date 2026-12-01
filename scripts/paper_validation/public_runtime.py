"""Disclosed E6-only runtime revision: avoid work discarded by the same guard.

No historical source is edited. The original add() discards support.length <
1e-7 after Python has evaluated a costly observations argument. Move that exact
guard before argument construction in the cross-storey loop. Returned records,
conditions, scores, thresholds and source policies remain unchanged.
"""
import argparse,datetime,inspect,textwrap,time,copy
from common import ROOT,load,dump,digest,sha256
from fur.io import read_geo
import fur_v6.evidence_semantics as semantics

ORIGINAL=semantics.EvidenceContext.evidence
SOURCE=textwrap.dedent(inspect.getsource(ORIGINAL))
TARGET='support=g.intersection(w.buffer(.025,cap_style=2));valid=similarity>=.5'
assert SOURCE.count(TARGET)==1 and 'if support.length<1e-7:return' in SOURCE
REVISED=SOURCE.replace(TARGET,TARGET+'\n                if support.length<1e-7:continue')
namespace=dict(semantics.__dict__);exec(compile(REVISED,'<E6 exact empty-support short-circuit>','exec'),namespace);ACCELERATED=namespace['evidence']
CONFIG=ROOT/'configs/paper_validation/public_runtime_revision.json'

def gate():
    assert not CONFIG.exists(),'Keep the original runtime gate'
    rows=[]
    paths=[('public_02 original','experiments/paper_validation/public/public_02/original/prepared.json',None),('public_02 controlled','experiments/paper_validation/public/public_02/controlled_missing/prepared.json',None),('public_10 original','experiments/paper_validation/public/public_10/original/prepared.json',[0,100,500,1000,1500,2000,2652]),('new grid fixed result','experiments/paper_validation/e1/paper_test_00__actual_R3/prepared.json',None)]
    for name,path,indices in paths:
        p=load(ROOT/path);ids=indices if indices is not None else range(len(p['candidates']));ctx=semantics.EvidenceContext(p['evidence_faces'],p['levels']);before=after=0.
        for i in ids:
            c=p['candidates'][i];start=time.perf_counter();a=ORIGINAL(ctx,c);before+=time.perf_counter()-start;start=time.perf_counter();b=ACCELERATED(ctx,c);after+=time.perf_counter()-start;assert a==b and digest(a)==digest(b),(name,i)
        rows.append({'input':name,'prepared_sha256':sha256(ROOT/path),'candidate_queries':len(ids),'record_values_and_order_identical':True,'original_seconds':before,'short_circuit_seconds':after})
        print('GATE',rows[-1],flush=True)
    p=ROOT/'experiments/paper_validation/public/public_10/original/prepared.json';source=next(r for r in load(ROOT/'results/paper_validation/public_case_audit.json') if r['case_id']=='public_10')['path']
    revision={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'method_freeze_sha256':sha256(ROOT/'configs/paper_validation/method_freeze.json'),'adapter_sha256':sha256(__file__),'original_module_sha256':sha256(ROOT/'src/fur_v6/evidence_semantics.py'),'original_method_sha256':digest(SOURCE),'revised_method_sha256':digest(REVISED),'scope':'public_10 only; E1-E5 and other public cases remain original frozen execution','reason':'Move the existing empty-support guard before expensive argument evaluation; no evidence records added/deleted beyond the same pre-existing guard','post_freeze_runtime_revision':True,'no_model_threshold_domain_or_geometry_change':True,'equivalence_checks':rows,'cached_original_preparation':{'path':str(p.relative_to(ROOT)),'sha256':sha256(p),'source_path':source,'source_sha256':sha256(ROOT/source),'source_faces_digest':digest(read_geo(ROOT/source)),'reuse_policy':'same frozen preparation computed before the runtime revision; exact source and preparation hashes checked; no result inferred from partial run'},'interrupted_original_attempt':'original public_10 process was active in applicability classification; prepared geometry retained; no completed reconstruction result existed'}
    dump(CONFIG,revision)

def run():
    cfg=load(CONFIG);assert cfg['adapter_sha256']==sha256(__file__) and cfg['method_freeze_sha256']==sha256(ROOT/'configs/paper_validation/method_freeze.json');assert cfg['original_module_sha256']==sha256(ROOT/'src/fur_v6/evidence_semantics.py')
    semantics.EvidenceContext.evidence=ACCELERATED
    import engineering_models
    original_prepare=engineering_models.prepare;cached=cfg['cached_original_preparation'];path=ROOT/cached['path'];assert sha256(path)==cached['sha256'] and sha256(ROOT/cached['source_path'])==cached['source_sha256'];cached_value=load(path);calls=[]
    def prepared(faces):
        hit=digest(faces)==cached['source_faces_digest'];calls.append({'same_source_preparation_cache_hit':hit,'faces_digest':digest(faces)})
        return copy.deepcopy(cached_value) if hit else original_prepare(faces)
    engineering_models.prepare=prepared
    start=time.perf_counter();engineering_models.public_case('public_10');dump(ROOT/'experiments/paper_validation/public/public_10/runtime_revision_execution.json',{'revision_sha256':sha256(CONFIG),'adapter_sha256':sha256(__file__),'seconds':time.perf_counter()-start,'preparation_calls':calls,'evidence_return_semantics_unchanged':True});print('PUBLIC RUNTIME FINISHED',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--gate',action='store_true');a=ap.parse_args();(gate if a.gate else run)()
