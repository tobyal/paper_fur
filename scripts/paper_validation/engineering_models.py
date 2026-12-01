"""Planned real geometry hypotheses for E5/E6, never simulated predictions."""
import copy,argparse,traceback
from common import ROOT,load,dump,sha256,digest,workers,reference_quality
from fur.io import read_geo,write_geo
from fur_v5_1.engineering import assemble
from fur_v5_1.cell_view import build,partition,spaces
from fur_v2.common.geometry import add_walls
from fur_paper.paper_pipeline import prepare,run
from fur_paper.feature_protocols import original_equations
from fur_paper.applicability_domain import classify
from fur_paper.information_intervention import horizontal_expression
from information_data import defect

FRESH_CASES=['paper_test_00','paper_test_04','paper_test_08','paper_test_10']
AMBIGUITY_CASES=['identifiability_00','identifiability_01']

def save_model(case,role,ss,faces,provenance,graph=None):
    out=ROOT/'experiments/paper_validation/engineering_models'/case/role;out.mkdir(parents=True,exist_ok=True)
    state,audit,g=assemble(ss,faces,graph);g.save(out/'graph');dump(out/'state.json',state);dump(out/'audit.json',audit);dump(out/'provenance.json',provenance)
    return {'case_id':case,'role':role,'directory':str(out.relative_to(ROOT)),'status':'ok','semantic_valid':audit['semantic']['conforms'],'geometry_valid':audit['geometry']['valid'],'state_sha256':sha256(out/'state.json'),'spaces':len(state['spaces']),'provenance':provenance}

def inferred_models(case,path,model):
    p=prepare(read_geo(ROOT/path));q=original_equations(p) if model.get('paper_kind')=='original' else p;out=ROOT/'experiments/paper_validation/engineering_models'/case;dump(out/'prepared.json',p);dump(out/'applicability.json',classify(p));result,g=run(q,model,out/'Paper-RAEK','Paper-RAEK');rows=[]
    rows.append(save_model(case,'Reconstructed',result['state']['architectural_spaces'],result['state']['faces'],{'kind':'actual Paper-RAEK inference','input':path,'input_sha256':sha256(ROOT/path)},g))
    rows.append(save_model(case,'Observed-Partial',p['initial_spaces'],p['normalized_faces'],{'kind':'direct observed-wall Cell geometry; unresolved candidates retained in prepared.json','roles':['Observed Model','Partial Knowledge Model'],'no_new_inferred_partition':True}))
    # One fixed alternative: existing V4 model with the same support validator.
    # Identical geometries remain as duplicates and are declared, not replaced
    # post hoc by an artificially more different hypothesis.
    altmodel={**load(ROOT/'configs/v4/models/Horizontal-Robust.json'),'paper_kind':'original'};alt,ag=run(original_equations(p),altmodel,out/'Alternative-inference','Paper-RAEK')
    rows.append(save_model(case,'Alternative',alt['state']['architectural_spaces'],alt['state']['faces'],{'kind':'actual existing V4 Horizontal-Robust scoring on common candidates and Paper semantic acceptance; predefined before test','input':path},ag))
    return rows,p

def task_case(case):
    out=ROOT/'experiments/paper_validation/engineering_models'/case;out.mkdir(parents=True,exist_ok=True);model=load(ROOT/'configs/paper_validation/evidence_model.json');rows=[]
    try:
        if case in FRESH_CASES:
            j=next(j for j in load(ROOT/'configs/paper_validation/independent_inputs.json') if j['case_id']==case and j['id'].endswith('actual_R3'));rows,p=inferred_models(case,j['path'],model);truth=load(ROOT/j['reference']);assert reference_quality(truth)['valid'];rows.append(save_model(case,'Reference',truth['spaces'],read_geo(ROOT/j['clean']),{'kind':'controlled complete structure; evaluation only','source':j['reference']}));common=j['path']
        else:
            base=ROOT/'data/v5_1/identifiability'/case;common=str((base/'observed_0.geo').relative_to(ROOT));p=prepare(read_geo(ROOT/common));result,g=run(p,model,out/'Paper-RAEK','Paper-RAEK');rows.append(save_model(case,'Reconstructed',result['state']['architectural_spaces'],result['state']['faces'],{'kind':'single identical observed input for both truth explanations','input_sha256':sha256(ROOT/common)},g))
            for role,name in [('Reference-Open','open'),('Reference-Partitioned','partitioned')]:
                truth=load(base/(name+'_reference.json'));clean=read_geo(base/(name+'_clean.geo'))
                # Common available aperture/envelope assumptions; the comparison
                # isolates internal subdivision, not a hidden extra window.
                faces=[f for f in clean if f['category']==0]+[f for f in p['normalized_faces'] if f['category']==1]
                rows.append(save_model(case,role,truth['spaces'],faces,{'kind':'declared controlled competing physical structure','reference':str((base/(name+'_reference.json')).relative_to(ROOT)),'same_observation_sha256':sha256(ROOT/common),'common_apertures':True}))
        for r in rows:r['observation_path']=common;r['study']='E5B' if case in AMBIGUITY_CASES else 'E5A'
    except Exception as exc:rows.append({'case_id':case,'status':'failed','error':repr(exc),'traceback':traceback.format_exc()})
    dump(out/'manifest.json',rows)

def public_case(case):
    j=next(r for r in load(ROOT/'results/paper_validation/public_case_audit.json') if r['case_id']==case);out=ROOT/'experiments/paper_validation/public'/case;out.mkdir(parents=True,exist_ok=True);model=load(ROOT/'configs/paper_validation/evidence_model.json');clean=read_geo(ROOT/j['path']);rows=[]
    for condition in ['original','controlled_missing']:
        r={'case_id':case,'condition':condition,'source':j['path'],'accuracy_evaluation_permitted':False,'reference_quality':'no independent ground truth'}
        try:
            obs=clean;corruption=None
            if condition!='original':obs,corruption=defect(clean,9251,1)
            folder=out/condition;folder.mkdir(parents=True,exist_ok=True);write_geo(folder/'observed.geo',obs,anonymize=True);path=str((folder/'observed.geo').relative_to(ROOT));p=prepare(obs);dump(folder/'prepared.json',p);domain=classify(p);dump(folder/'applicability.json',domain);q=original_equations(p) if model.get('paper_kind')=='original' else p;result,g=run(q,model,folder/'inference','Paper-RAEK');record=save_model(case,condition,result['state']['architectural_spaces'],result['state']['faces'],{'kind':'public design geometry controlled local deletion' if corruption else 'public design geometry','original_source':j['path'],'corruption':corruption,'no_recovery_accuracy_claim':True},g);r.update(**{k:v for k,v in record.items() if k!='case_id'},study='E6',observation_path=path,domain=domain,goals=len(result['goals']),verified_goals=sum(g['accepted'] for g in result['goals']),selected_candidates=len(result['selected']))
        except Exception as exc:r.update(status='failed',error=repr(exc),traceback=traceback.format_exc())
        rows.append(r)
    dump(out/'manifest.json',rows)

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--one');a.add_argument('--public',action='store_true');a.add_argument('--workers',type=int,default=6);args=a.parse_args();cases=load(ROOT/'configs/paper_validation/public_case_selection.json')['selected'] if args.public else FRESH_CASES+AMBIGUITY_CASES
    if args.one:(public_case if args.public else task_case)(args.one)
    else:
        workers(__file__,cases,args.workers,extra=('--public',) if args.public else ());rows=[r for c in cases for r in load(ROOT/('experiments/paper_validation/public' if args.public else 'experiments/paper_validation/engineering_models')/c/'manifest.json')];dump(ROOT/('results/paper_validation/public_models.json' if args.public else 'results/paper_validation/task_models.json'),rows);print('MODELS',len(rows),'ok',sum(r['status']=='ok' for r in rows),flush=True)
