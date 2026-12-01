"""Paired information substitution, access interventions and fixed-pool controls."""
import argparse,copy,time,traceback
from common import ROOT,load,dump,sha256,digest,workers,csvfile
from fur.io import read_geo
from fur_v2.m3_space.native import reconstruct
from fur_v5_1.engineering import assemble
from fur_paper.paper_pipeline import prepare,run
from fur_paper.feature_protocols import original_equations
from fur_paper.applicability_domain import classify
from fur_paper.information_intervention import access_view,FAMILIES
from evaluate import evaluate

METHODS=['CCR-Full','GeometryEvidence','V4-Horizontal-Robust','Paper-RAEK']

def inputs(cohort):return load(ROOT/f'configs/paper_validation/{cohort}_inputs.json')

def one(j,prepare_only=False):
    out=ROOT/'experiments/paper_validation/e1'/j['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'prepared.json').exists():p=load(out/'prepared.json')
    else:p=prepare(read_geo(ROOT/j['path']),j['allowed']);dump(out/'prepared.json',p);dump(out/'applicability.json',classify(p))
    if prepare_only:return
    if (out/'results.json').exists():return
    rows=[];removed=load(ROOT/j['defect'])['removed_face_ids'] if j.get('defect') else []
    models={'GeometryEvidence':{**load(ROOT/'configs/v3/evidence_model.json'),'paper_kind':'original'},'V4-Horizontal-Robust':{**load(ROOT/'configs/v4/models/Horizontal-Robust.json'),'paper_kind':'original'},'Paper-RAEK':load(ROOT/'configs/paper_validation/evidence_model.json')}
    for method in METHODS:
        folder=out/method;folder.mkdir(parents=True,exist_ok=True);r={**j,'method':method,'pool_scope':'source-gated generation','preparation_sha256':sha256(out/'prepared.json'),'input_sha256':sha256(ROOT/j['path']),'domains':load(out/'applicability.json')};start=time.perf_counter()
        try:
            if method=='CCR-Full':
                view=access_view(p['normalized_faces'],j['allowed']);ss,ca=reconstruct(view,'ccr',{},folder);state,audit,g=assemble(ss,p['normalized_faces']);result={'state':{**state,'architectural_spaces':ss},'engineering':audit,'candidates':[],'selected':[],'native':ca,'source_policy':'official CCR, horizontal-access projection; CCR does not copy adjacent-storey wall candidates'};dump(folder/'inference.json',result);g.save(folder/'final_graph')
            else:
                model=models[method];q=original_equations(p) if model.get('paper_kind')=='original' else p
                result,g=run(q,model,folder,method)
            metric=evaluate(p,result,read_geo(ROOT/j['clean']),load(ROOT/j['reference']),j['target_floor'],removed);r.update(status='ok',metrics=metric,semantic_valid=result['engineering']['semantic']['conforms'],computational_valid=result['engineering']['geometry']['valid'],inference_directory=str(folder.relative_to(ROOT)))
        except Exception as exc:r.update(status='failed',error=repr(exc),traceback=traceback.format_exc(),inference_directory=str(folder.relative_to(ROOT)))
        r['seconds']=time.perf_counter()-start;dump(folder/'result.json',r);rows.append(r)
    # Same observed geometry and union candidate pool; only evaluation access
    # changes. These are explicitly conditional discrimination controls.
    if j['mechanism']=='access':
        sibling=ROOT/'experiments/paper_validation/e1'/(j['case_id']+'__access_R1')/'prepared.json'
        fixed=load(sibling) if sibling.exists() else prepare(read_geo(ROOT/j['path']),FAMILIES)
        model=models['Paper-RAEK'];q=original_equations(fixed) if model.get('paper_kind')=='original' else fixed;folder=out/'FixedPool-Paper';start=time.perf_counter()
        r={**j,'method':'FixedPool-Paper','pool_scope':'all-source fixed candidate geometry; conditional discrimination only','pool_sha256':digest(fixed['candidates'])}
        try:
            result,g=run(q,model,folder,'Paper-RAEK',False,j['allowed']);r.update(status='ok',metrics=evaluate(q,result,read_geo(ROOT/j['clean']),load(ROOT/j['reference']),j['target_floor'],removed))
        except Exception as exc:r.update(status='failed',error=repr(exc),traceback=traceback.format_exc())
        r['seconds']=time.perf_counter()-start;rows.append(r)
    dump(out/'results.json',rows)

def finish(js,cohort):
    rows=[r for j in js for r in load(ROOT/'experiments/paper_validation/e1'/j['id']/'results.json')]
    dump(ROOT/f'results/paper_validation/e1_{cohort}.json',rows)
    csvfile(ROOT/f'results/paper_validation/e1_{cohort}.csv',[{**{k:r.get(k) for k in ['id','case_id','cohort','condition','mechanism','method','pool_scope','status','error','seconds','inference_directory']},**{k:v for k,v in r.get('metrics',{}).items() if k!='floor_denominators'}} for r in rows])
    print('E1 COMPLETE',cohort,len(rows),'ok',sum(r['status']=='ok' for r in rows),flush=True)

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--one');a.add_argument('--cohort',default='development');a.add_argument('--prepare-only',action='store_true');a.add_argument('--workers',type=int,default=20);a.add_argument('--finish',action='store_true');args=a.parse_args();js=inputs(args.cohort)
    if args.one:one(next(j for j in js if j['id']==args.one),args.prepare_only)
    else:
        if not args.finish:workers(__file__,[j['id'] for j in js],args.workers,extra=('--cohort',args.cohort,*(['--prepare-only'] if args.prepare_only else [])))
        if not args.prepare_only:finish(js,args.cohort)
