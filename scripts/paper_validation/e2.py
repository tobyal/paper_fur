"""Knowledge mechanisms evaluated separately from automatic goal localization."""
import argparse,copy
from common import ROOT,load,dump,workers,csvfile
from fur.io import read_geo
from fur_v4.recoverability import labels
from fur_v6.evidence_semantics import EvidenceContext
from fur_paper.paper_pipeline import rescore,select
from fur_paper.feature_protocols import original_equations
from fur_paper.minimal_support import enumerate_support,acquire
from e1 import inputs

def one(j):
    out=ROOT/'experiments/paper_validation/e2'/j['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'results.json').exists():return
    p=load(ROOT/'experiments/paper_validation/e1'/j['id']/'prepared.json');model=load(ROOT/'configs/paper_validation/evidence_model.json')
    if model.get('paper_kind')=='original':p=original_equations(p)
    scored=rescore(p,model);_,_,goals,_=select(p,scored,model)
    # Automatic localization spans ALL observed floors; the defect floor is
    # forbidden here. Only the explicitly supplied-target control below uses it.
    available=sorted([g for g in goals if 1<=len(g['candidate_ids'])<=8],key=lambda g:(len(g['candidate_ids']),g['id']))
    goals=[{**g,'localization_scope':'automatic'} for g in available[:3]]
    truth=labels(p['candidates'],read_geo(ROOT/j['clean']));rows=[];ctx=EvidenceContext(p['evidence_faces'],p['levels'])
    # Explicit extra mechanism control with a supplied true target; kept apart
    # from automatic localization and never used in Paper inference/selection.
    supplied=next((g for g in available if g['floor']==j['target_floor'] and all(truth[i]>=.9 for i in g['candidate_ids'])),None)
    if supplied:goals.append({**supplied,'localization_scope':'evaluation_supplied_true_target'})
    for goal in goals:
        enumeration=enumerate_support(p,goal,model,ctx);correct=all(truth[i]>=.9 for i in goal['candidate_ids']);enumeration.update(goal_geometrically_true=correct,candidate_truth_coverages=[truth[i] for i in goal['candidate_ids']])
        policies=[acquire(p,goal,model,strategy,budget,out/(goal['id'].replace(':','_')+'_'+goal['localization_scope'])/(strategy+'_'+str(budget))) for budget in [2,4] for strategy in ['Fixed-order','Flat-Goal-aware','Dependency-guided','Full-Evidence']]
        for policy in policies:
            policy['correct_recovery']=policy['final']['accepted'] and correct;policy['false_acceptance']=policy['final']['accepted'] and not correct
        rows.append({'case_id':j['case_id'],'input_id':j['id'],'automatic_goal':goal['localization_scope']=='automatic','localization_scope':goal['localization_scope'],'enumeration':enumeration,'acquisition':policies})
    dump(out/'results.json',{'case_id':j['case_id'],'input_id':j['id'],'available_observable_goals':len(available),'automatic_selected_goals':min(3,len(available)),'supplied_true_target_available':supplied is not None,'rows':rows,'no_goals_is_preserved':not goals})

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--one');ap.add_argument('--cohort',default='development');ap.add_argument('--workers',type=int,default=16);a=ap.parse_args();js=[j for j in inputs(a.cohort) if j['mechanism']=='access' and j['condition']=='R1']
    if a.one:one(next(j for j in js if j['id']==a.one))
    else:
        workers(__file__,[j['id'] for j in js],a.workers,extra=('--cohort',a.cohort));rows=[load(ROOT/'experiments/paper_validation/e2'/j['id']/'results.json') for j in js];dump(ROOT/f'results/paper_validation/e2_{a.cohort}.json',rows);print('E2 COMPLETE',len(rows),flush=True)
