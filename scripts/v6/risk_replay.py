"""Development revision A2: same proposals, changed removal-risk threshold.

Every replay uses the identical recorded pre-modification floor and proposal
set. Replays are parameter diagnostics; selected settings require a subsequent
full actual selective run before independent freeze.
"""
import argparse,copy,collections,numpy as np
from common import ROOT,load,dump,digest,run_workers
from paired_statistics import paired,macro
from fur.io import read_geo
from fur.topology import relations
from fur_v2.common.geometry import add_walls
from fur_v3.evaluation import measure
from fur_v5_1.engineering import assemble

RISK_GRID=[0.,.01,.05,.10,.20,.35]

def one(index):
    tasks=load(ROOT/'configs/v6/risk_replay_plan.json');t=tasks[index];source=load(ROOT/t['inference_directory']/'inference.json');j=t['job'];p=load(ROOT/j['preparation']);cache={};rows=[];quality=[];bad={r['case_id'] for r in load(ROOT/'results/v6/reference_audit.json') if not r['reference_valid']}
    for risk in RISK_GRID:
        ss=[];walls=[];choices=[]
        for tx in source['transactions']:
            eligible=[];base=next(h for h in tx['alternatives'] if 'Hbase' in h['aliases'])
            for h in tx['alternatives']:
                if 'Hbase' in h['aliases']:continue
                checks=h['checks'];ap=h.get('added_confidences',[]);rp=h.get('removed_confidences',[]);ev=(not ap or min(ap)>=.15 and np.average(ap,weights=[c['length'] for c in h['added_walls']])>=t['configuration']['kg_threshold']) and (not rp or np.average(rp,weights=[c['length'] for c in h['removed_walls']])<=risk)
                valid=all(v for k,v in checks.items() if k!='EvidenceValidity') and ev;accept=bool(valid and h['gain_over_base']>.1)
                quality.append({'input':j['id'],'floor':tx['floor'],'hypothesis':h['name'],'before_sha256':tx['formal_before_sha256'],'configuration':{**t['configuration'],'removal_confidence_limit':risk},'would_be_eligible':accept,'same_proposal_and_before':True})
                if accept:eligible.append(h)
            chosen=max(eligible,key=lambda h:(h['gain_over_base'],-len(h['walls']),h['name'])) if eligible else base;ss+=chosen['spaces'];walls+=chosen['walls'];choices.append({'floor':tx['floor'],'chosen':chosen['name'],'aliases':chosen['aliases'],'changed':chosen is not base,'retracted_walls':len(chosen.get('removed_walls',[])) if chosen is not base else 0})
        ident=digest([ss,walls]);row={'id':j['id'],'case_id':j['case_id'],'domain':j['domain'],'variant':j['variant'],'condition':j['condition'],'method':'V6-Selective','configuration':{**t['configuration'],'removal_confidence_limit':risk},'choices':choices,'proposal_source':t['inference_directory'],'geometry_sha256':ident,'reference_geometry_valid':j['case_id'] not in bad}
        if ident not in cache:
            try:
                state,audit,g=assemble(ss,add_walls(p['normalized_faces'],walls));metric=measure({**state,'spaces':ss,'adjacency':relations(ss)},read_geo(ROOT/j['path']),read_geo(ROOT/j['clean']),load(ROOT/j['reference']),engineering=audit if j['case_id'] not in bad else None);metric.pop('matching',None);cache[ident]={'status':'ok','metrics':metric,'semantic_valid':audit['semantic']['conforms'],'computational_precheck_valid':audit['geometry']['valid']}
            except Exception as e:cache[ident]={'status':'failed','error':repr(e)}
        row.update(cache[ident]);rows.append(row)
    out=ROOT/'experiments/v6/risk_replay'/str(index);dump(out/'results.json',rows);dump(out/'same_proposal_decisions.json',quality)

def plan():
    allrows=load(ROOT/'results/v6/validation_matrix.json');js={j['id']:j for j in load(ROOT/'configs/v6/learning_inputs.json')};tasks=[]
    for r in allrows:
        if r['method']=='V6-Selective' and (ROOT/r['inference_directory']/'inference.json').exists():tasks.append({**r,'job':js[r['id']]})
    dump(ROOT/'configs/v6/risk_replay_plan.json',tasks);return tasks

def summarize(tasks):
    rows=[r for i in range(len(tasks)) for r in load(ROOT/'experiments/v6/risk_replay'/str(i)/'results.json')];baseline={r['id']:r for r in load(ROOT/'results/v6/validation_matrix.json') if r['method']=='Frozen-V5.1'};bad={r['case_id'] for r in load(ROOT/'results/v6/reference_audit.json') if not r['reference_valid']};configs={digest(r['configuration']):r['configuration'] for r in rows};options=[]
    for conf in configs.values():
        rr=[r for r in rows if r['configuration']==conf and r['case_id'] not in bad];rr+=[baseline[r['id']] for r in list(rr)];domains={}
        for domain in ['original','bsp']:
            dd=[r for r in rr if r['domain']==domain];checks=[paired(dd,'V6-Selective','Frozen-V5.1','metrics.'+m) for m in ['space_f1','wall_surface_f1','adjacency_f1']];clean=[r for r in dd if r['variant']=='clean' and r['condition']=='H0'];checks.append(paired(clean,'V6-Selective','Frozen-V5.1','metrics.space_f1'));domains[domain]={'checks':checks,'space_f1':macro([r for r in dd if r['method']=='V6-Selective'],'metrics.space_f1'),'baseline_space_f1':macro([r for r in dd if r['method']=='Frozen-V5.1'],'metrics.space_f1')}
        eligible=all(r['status']=='ok' for r in rr) and all(c['noninferior'] for d in domains.values() for c in d['checks']);options.append({'configuration':conf,'domains':domains,'gate_passed':eligible,'worst_domain_change':min(d['space_f1']-d['baseline_space_f1'] for d in domains.values()),'mean_domain_space_f1':sum(d['space_f1'] for d in domains.values())/2})
    passing=[o for o in options if o['gate_passed']];selected=max(passing or options,key=lambda o:(o['worst_domain_change'],o['mean_domain_space_f1'],-o['configuration']['removal_confidence_limit'],o['configuration']['kg_threshold']));dump(ROOT/'results/v6/risk_replay.json',rows);dump(ROOT/'results/v6/risk_selection.json',{'grid':RISK_GRID,'scope':'validation-only diagnostic replay; full actual revalidation required','excluded_unscorable_reference_buildings':sorted(bad),'options':options,'selected':selected});dump(ROOT/'configs/v6/revalidated_protocol.json',selected['configuration']);print('RISK SELECTION',selected,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one',type=int);p.add_argument('--workers',type=int,default=48);a=p.parse_args()
    if a.one is not None:one(a.one)
    else:tasks=plan();run_workers(__file__,range(len(tasks)),a.workers);summarize(tasks)
