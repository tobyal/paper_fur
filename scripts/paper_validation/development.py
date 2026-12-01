"""Finite comparison of existing models; no new classifier or hyperparameter fit."""
import argparse,time,traceback,collections,copy
import numpy as np
from common import ROOT,load,dump,sha256,digest,workers,csvfile
from fur.io import read_geo
from fur_v5_1.cell_view import build
from fur_paper.paper_pipeline import prepare,rescore,select,run,probabilities
from fur_paper.feature_protocols import original_equations
from fur_paper.applicability_domain import classify
from fur_v2.common.geometry import add_walls
from evaluate import evaluate

MODELS={
 'GeometryEvidence-V3':('configs/v3/evidence_model.json','original'),
 'Horizontal-Robust-V4':('configs/v4/models/Horizontal-Robust.json','original'),
 'Horizontal-Robust-V4-Common':('configs/v4/models/Horizontal-Robust.json','common'),
 'Original-domain-V6':('configs/v6/model_families/Original-domain.json','common'),
 'Source-conditioned-V6':('configs/v6/model_families/Source-conditioned.json','common'),
 'Semantic-KG-V6':('configs/v6/kg_evidence_model.json','semantic'),
 'Frozen-V5.1-Scorer':('configs/v5_1/evidence_model.json','common')}

def inputs():return [j for j in load(ROOT/'configs/v6/learning_inputs.json') if j['domain']=='original' and (j['variant']=='clean' and j['condition']=='H0' or j['variant']!='clean' and j['condition'] in ['H0','H3'])]

def one(j):
    out=ROOT/'experiments/paper_validation/development'/j['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'results.json').exists():return
    faces=read_geo(ROOT/j['path']);p=prepare(faces);dump(out/'prepared.json',p);domain=classify(p);dump(out/'applicability.json',domain)
    arr=[build(l,p['candidates']) for l in p['levels']];rows=[];original=original_equations(p)
    base_scored=rescore(p,load(ROOT/'configs/v5_1/evidence_model.json'));evaluation_cache={}
    for name,(path,protocol) in MODELS.items():
        start=time.perf_counter();r={k:j[k] for k in ['id','case_id','split','variant','condition']};r.update(model=name,feature_protocol=protocol,domains=domain['building_domains'])
        try:
            model=load(ROOT/path);model={**model,'paper_kind':protocol};q=original if protocol=='original' else p;sc={**base_scored,'probabilities':probabilities(q,model,q['access'],base_scored['vectors'],base_scored['ids'])}
            for guard in [False,True]:
                ids,ss,goals,_=select(q,sc,model,guard,arr);result={'candidates':q['candidates'],'selected':ids,'state':{'architectural_spaces':ss,'faces':add_walls(q['normalized_faces'],[q['candidates'][i] for i in ids])}}
                cachekey=tuple(ids)
                if cachekey not in evaluation_cache:evaluation_cache[cachekey]=evaluate(q,result,read_geo(ROOT/j['clean']),load(ROOT/j['reference']))
                metric=evaluation_cache[cachekey]
                rows.append({**r,'guard':guard,'status':'ok','selected':len(ids),'goals':len(goals),'satisfied_goals':sum(g['accepted'] for g in goals),'seconds':time.perf_counter()-start,**metric})
        except Exception as exc:rows.append({**r,'status':'failed','error':repr(exc),'traceback':traceback.format_exc()})
    dump(out/'results.json',rows)

def finish(js):
    rows=[r for j in js for r in load(ROOT/'experiments/paper_validation/development'/j['id']/'results.json')];csvfile(ROOT/'results/paper_validation/development_models.csv',rows);summary=[]
    for name in MODELS:
        for guard in [False,True]:
            rr=[r for r in rows if r['model']==name and r.get('guard')==guard and r['split']=='validation' and r['status']=='ok'];groups=[]
            for case in sorted({r['case_id'] for r in rr}):
                records=[r for r in rr if r['case_id']==case];scope=[r for r in records if set(r['domains'])&{'A','B'} and r['reference_valid']];missing=[r for r in scope if r['variant']!='clean'];clean=[r for r in records if r['variant']=='clean']
                def mean(key,rs):
                    a=[r[key] for r in rs if r.get(key) is not None];return float(np.mean(a)) if a else None
                groups.append({'case_id':case,'missing_recovery':mean('missing_recovery',missing),'separation_recovery':mean('separation_recovery',missing),'space_f1':mean('space_f1',missing),'adjacency_f1':mean('adjacency_f1',missing),'false_added_wall_m2':mean('false_added_wall_m2',missing),'clean_false_added_wall_m2':mean('false_added_wall_m2',clean),'clean_space_f1':mean('space_f1',clean)})
            metrics={k:float(np.mean([g[k] for g in groups if g[k] is not None])) if any(g[k] is not None for g in groups) else None for k in ['missing_recovery','separation_recovery','space_f1','adjacency_f1','false_added_wall_m2','clean_false_added_wall_m2','clean_space_f1']}
            # Declared before running: equal structural terms and bounded risk.
            utility=sum(metrics[k] or 0 for k in ['missing_recovery','separation_recovery','space_f1','adjacency_f1'])/4-.1*np.tanh((metrics['false_added_wall_m2'] or 0)/100)-.2*(1-(metrics['clean_space_f1'] or 0))-.1*np.tanh((metrics['clean_false_added_wall_m2'] or 0)/100)
            summary.append({'model':name,'guard':guard,'utility':float(utility),'metrics':metrics,'building_rows':groups,'validation_inputs':len(rr)})
    # Final Paper-RAEK retains explicit semantic support/contradiction guard;
    # raw scorer controls are still reported, not mixed into a new result.
    winner=max([r for r in summary if r['guard']],key=lambda r:(r['utility'],r['model']));name=winner['model'];path,kind=MODELS[name];model={**load(ROOT/path),'paper_kind':kind,'paper_source':path,'paper_source_sha256':sha256(ROOT/path)}
    dump(ROOT/'configs/paper_validation/evidence_model.json',model);dump(ROOT/'results/paper_validation/model_selection.json',{'selection_policy':'validation Domain A/B missing recovery, separation, Space and Adjacency macro mean; bounded false-wall and clean-space penalties; existing thresholds only; guarded integration selected','models':summary,'selected':winner,'no_new_model_training':True})
    dump(ROOT/'configs/paper_validation/development_plan.json',{'inputs':js,'models':MODELS,'utility':'mean(recovery,separation,space,adj) - .1*tanh(false_m2/100) - .2*(1-clean_space) - .1*tanh(clean_false_m2/100)','phase':'development, before new controlled test generation'})
    print('SELECTED',name,winner['metrics'],'rows',len(rows),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--one');ap.add_argument('--workers',type=int,default=20);ap.add_argument('--finish',action='store_true');a=ap.parse_args();js=inputs()
    if a.one:one(next(j for j in js if j['id']==a.one))
    else:
        if not a.finish:workers(__file__,[j['id'] for j in js],a.workers)
        finish(js)
