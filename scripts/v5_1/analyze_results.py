"""Reference-only post-freeze statistics, mechanism audits and proposal replay."""
import sys,collections,csv,json,statistics,datetime
from pathlib import Path
import numpy as np
from shapely.geometry import shape
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load,dump,read_geo,sha256
from fur.evaluate import evaluate
from fur_v3.evaluation import pool_metrics
from fur_v5_1.engineering import digest
from run_matrix import inputs,MAIN,MECHANISMS

OUT=ROOT/'results/v5_1'
METRICS=['space_f1','wall_precision','wall_recall','wall_surface_f1','false_added_wall_area_m2','mean_matched_iou','adjacency_f1','boundary_1lsb_area_f1','shared_2lsb_area_f1','split_reference_spaces','merged_prediction_spaces','boundary_element_accuracy','opening_host_accuracy']
COUNTS=['operation_count','hypothesis_count','seconds','inference_seconds','peak_rss_mib','new_candidates','goals','completed_goals','unresolved_goals','acquisition_calls','prerequisite_calls','committed_transactions','alternative_transactions','rollback_transactions','inapplicable_acquisition_calls','false_structural_goals','localized_structural_goals','missing_wall_target_recall','beneficial_proposals','beneficial_accepted','harmful_proposals','harmful_accepted']

def write_csv(path,rows):
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,keys,lineterminator='\n');w.writeheader();w.writerows([{k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in r.items()} for r in rows])

def mean(values):
    a=[v for v in values if v is not None];return float(np.mean(a)) if a else None

def value(r,key):
    if key=='space_f1' and r['status']!='ok':return 0.
    return r.get('metrics',{}).get(key) if key in METRICS else r.get(key)

def macro(rows,key):
    return mean([mean([value(r,key) for r in rows if r['case_id']==b]) for b in sorted({r['case_id'] for r in rows})])

def summaries(rows,groupkeys):
    groups=collections.defaultdict(list)
    for r in rows:groups[tuple(r.get(k) for k in groupkeys)].append(r)
    result=[]
    for group,rr in sorted(groups.items(),key=lambda p:str(p[0])):
        record=dict(zip(groupkeys,group));record.update(conditions=len(rr),buildings=len({r['case_id'] for r in rr}),successes=sum(r['status']=='ok' for r in rr),failures=sum(r['status']!='ok' for r in rr))
        record.update({k:macro(rr,k) for k in METRICS+COUNTS});result.append(record)
    return result

def paired(rows):
    rng=np.random.default_rng(5151);records=[]
    for cohort in sorted({r['cohort'] for r in rows}):
        rr=[r for r in rows if r['cohort']==cohort];full={r['id']:r for r in rr if r['method']=='RAEK-V5.1'}
        for method in MAIN:
            if method=='RAEK-V5.1':continue
            other={r['id']:r for r in rr if r['method']==method}
            for key in ['space_f1','wall_surface_f1','adjacency_f1','false_added_wall_area_m2','operation_count']:
                grouped=collections.defaultdict(list);condition_pairs=0
                for id in sorted(full.keys()&other.keys()):
                    a,b=value(full[id],key),value(other[id],key)
                    if a is None or b is None:continue
                    grouped[full[id]['case_id']].append(a-b);condition_pairs+=1
                x=np.array([np.mean(grouped[b]) for b in sorted(grouped)]);n=len(x)
                if not n:continue
                boot=np.mean(x[rng.integers(0,n,size=(5000,n))],axis=1)
                records.append({'cohort':cohort,'comparison':'RAEK-V5.1 minus '+method,'metric':key,'building_pairs':n,'condition_pairs':condition_pairs,'difference':float(x.mean()),'ci95_low':float(np.quantile(boot,.025)),'ci95_high':float(np.quantile(boot,.975)),'bootstrap_unit':'source building; all corruptions together','replicates':5000,'seed':5151,'missing_policy':'failed Space F1=0; other metrics require available pair'})
    return records

def tolerant_1lsb(inference,reference):
    p=inference['state']['architectural_spaces'];t=reference['spaces'];matching=evaluate({'spaces':p,'adjacency':[]},reference)['matching'];pi={s['id']:s for s in p};ti={s['id']:s for s in t};common=0.
    for m in matching:
        a,b=pi[m['prediction']],ti[m['reference']];pa,pb=shape(a['polygon']),shape(b['polygon']);height=max(0,min(a['z1'],b['z1'])-max(a['z0'],b['z0']))
        common+=min(pa.boundary.intersection(pb.boundary.buffer(.03,cap_style=2)).length,pb.boundary.intersection(pa.boundary.buffer(.03,cap_style=2)).length)*height
        for key in ['z0','z1']:
            if abs(a[key]-b[key])<.025:common+=pa.intersection(pb).area
    den=sum(shape(s['polygon']).length*(s['z1']-s['z0'])+2*shape(s['polygon']).area for s in p+t)
    return min(1.,2*common/den) if den else None

def audits(rows):
    jobs=inputs();unique={r['inference_directory']:r for r in rows if r['status']=='ok'};audit=collections.Counter();goaltypes=collections.Counter();decisions=collections.Counter();operation_errors=collections.Counter();dynamic=[];txrows=[];supp=[];qual=[]
    for idx,(folder,r) in enumerate(unique.items()):
        out=ROOT/folder;inf=load(out/'inference.json');j=jobs[r['id']]
        if r['method'] in MAIN and not r.get('intervention'):
            supp.append({'id':r['id'],'case_id':r['case_id'],'cohort':r['cohort'],'method':r['method'],'tolerance_1lsb_area_f1':tolerant_1lsb(inf,load(ROOT/j['reference']))})
        if 'goals' not in inf:continue
        audit['successful_new_mechanism_runs']+=1
        reasoning=inf['inference']['reasoning'];audit['operation_budget_violations']+=reasoning['spent']>reasoning['budget']
        audit['hypothesis_budget_violations']+=sum(int(n)>r['configuration']['hypothesis_budget'] for n in inf['inference']['hypotheses_used_per_storey'].values())
        for goal in inf['goals']:goaltypes[goal['type']]+=1
        for h in inf['inference']['assessments']:
            audit['assessments']+=1;audit['missing_H0_competitor']+=not any(x['id']=='H0' for x in h.get('hypotheses',[]))
            for g in h.get('topology',{}).get('groups',[]):audit['integer_cut_certificates']+=1;audit['invalid_cut_certificates']+=g['cut_capacity_units']!=g['reconstructed_cut_capacity_units']
            audit['existence_topology_bonus_violations']+=sum(x.get('topological_impact_used_in_existence_score',False) for x in h.get('hypotheses',[]))
        graph=load(out/'final_graph/knowledge.json');edge={(e['source'],e['relation'],e['target']) for e in graph['edges']};nodes={n['id']:n for n in graph['nodes']}
        for op in reasoning['records']:
            result=op['result'];audit['acquisition_invalidations']+=bool(result.get('formal_invalidation_on_acquisition',False))
            if not result.get('execution_succeeded',True):operation_errors[(r['method'],r.get('intervention'),op['kind'],result.get('error',result.get('reason','unspecified')))]+=1
        for t in inf['transactions']:
            decisions[t['decision']]+=1;audit['transactions']+=1;audit['rollback_integrity_failures']+=not t['rollback_exact'];audit['unaffected_geometry_failures']+=not t['unaffected_spaces_unchanged'];audit['observation_preservation_failures']+=not t['observed_faces_unchanged'];audit['temporary_formal_state_mutations']+=not t['formal_dependencies_unchanged_during_validation']
            audit['rejected_transaction_invalidations']+=t['decision']!='Commit' and bool(t.get('invalidated'))
            p=t['id'];required=[(p,'decides',p+':hypothesis'),(p+':hypothesis','targets',t['goal']),(p+':hypothesis','verifiedBy',p+':validation'),(t['goal'],'verifiedBy',p+':validation')]
            audit['missing_transaction_RDF_links']+=sum(e not in edge for e in required)
        if r['method']=='RAEK-V5.1' and not r.get('intervention'):
            for evaluation in load(out/'transaction_evaluation.json'):
                t=next(t for t in inf['transactions'] if t['id']==evaluation['transaction'])
                for policy in ['Without-Revision','Unconditional-Update','Validation-only','Transactional']:
                    accepted=False if policy=='Without-Revision' else t['decision']=='Commit' if policy=='Transactional' else True
                    txrows.append({'input':r['id'],'case_id':r['case_id'],'cohort':r['cohort'],'proposal':t['id'],'policy':policy,'quality':evaluation['quality'],'accepted':accepted,'space_f1_delta_if_accepted':evaluation['space_f1_delta'] if accepted else 0.,'wall_f1_delta_if_accepted':evaluation['wall_f1_delta'] if accepted else 0.,'exact_formal_rollback':t['rollback_exact'],'shared_proposal_before_sha256':t['formal_before_hash'],'interpretation':'reset to each actual proposal before-state; not a sequential policy trajectory'})
                if evaluation['quality']=='harmful' or t['decision']!='Commit':qual.append({'id':r['id'],'folder':folder,'decision':t['decision'],'quality':evaluation['quality'],'transaction':t['id']})
        if r['method'] in ['Topology-guided-Acquisition','Evidence-constrained-Acquisition','RAEK-V5.1'] and r.get('intervention') is None and r['cohort'] in ['historical','independent']:
            prep=load(ROOT/j['preparation']);clean=read_geo(ROOT/j['clean']);initial=next(x for x in pool_metrics(prep['candidates'],prep,clean) if x['pool']=='V3_all');final=next(x for x in pool_metrics(inf['candidates'],prep,clean) if x['pool']=='V3_all')
            dynamic.append({'id':r['id'],'case_id':r['case_id'],'method':r['method'],'initial_pool_sha256':digest(prep['candidates']),'initial':initial,'final':final,'new_covered_missing_area_m2':final['covered_missing_interior_area_m2']-initial['covered_missing_interior_area_m2'],'new_false_candidate_area_m2':final['false_candidate_area_m2']-initial['false_candidate_area_m2'],'note':'final is accumulated acquired evidence inventory; scoped views may retain unused alternatives'})
        if idx%100==0:print('audit',idx,len(unique),flush=True)
    result={'invariants':dict(audit),'goal_types':dict(goaltypes),'decisions':dict(decisions),'operation_failures':[{'method':m,'intervention':it,'kind':k,'error':e,'count':n} for (m,it,k,e),n in operation_errors.items()],'scope':'unique successful versioned runs across formal suites; failures retained separately'}
    dump(OUT/'mechanism_audit.json',result);dump(OUT/'dynamic_acquisition.json',dynamic);dump(OUT/'proposal_replay.json',txrows);dump(OUT/'qualitative_candidates.json',qual);dump(OUT/'tolerant_boundary_metrics.json',supp);write_csv(OUT/'proposal_replay.csv',txrows)
    return result

def identifiability(rows):
    js=inputs();results=[]
    for case in sorted({r['case_id'] for r in rows}):
        for method in sorted({r['method'] for r in rows}):
            rr=[r for r in rows if r['case_id']==case and r['method']==method];pair=[r for r in rr if js[r['id']]['stage']==0];hashes=[];unknown=[]
            for r in pair:
                inf=load(ROOT/r['inference_directory']/'inference.json');hashes.append(digest(inf['state']['architectural_spaces']));g=load(ROOT/r['inference_directory']/'final_graph/knowledge.json');unknown.append(sum(n.get('evidenceState')=='Unknown' for n in g['nodes']))
            stages=[]
            for r in sorted(rr,key=lambda r:js[r['id']]['stage']):
                stages.append({'stage':js[r['id']]['stage'],'truth':r['variant'],'space_f1':r.get('metrics',{}).get('space_f1'),'unresolved_goals':r.get('unresolved_goals'),'commits':r.get('committed_transactions'),'status':r['status']})
            results.append({'case_id':case,'method':method,'same_preparation':len({sha256(ROOT/js[r['id']]['preparation']) for r in pair})==1,'same_output_geometry':len(set(hashes))==1,'unknown_assertions':unknown,'stages':stages})
    dump(OUT/'identifiability_analysis.json',results);assert all(r['same_preparation'] and r['same_output_geometry'] for r in results)
    model=load(ROOT/'configs/v5_1/evidence_model.json');evidence=[]
    for case in sorted({r['case_id'] for r in rows}):
        hs={}
        for stage in [2,3]:
            r=next(r for r in rows if r['id']==case+f'__stage_{stage}__partitioned' and r['method']=='RAEK-V5.1');inf=load(ROOT/r['inference_directory']/'inference.json');h=next(h for h in inf['inference']['assessments'] if h.get('probabilities'));hs[stage]=h
        a,b=hs[2]['candidates'][0],hs[3]['candidates'][0];changes=[]
        for key,scale,coef in zip(model['features'],model['scale'],model['coef']):
            delta=(b['features'][key]-a['features'][key])/scale*coef
            if abs(delta)>1e-8:changes.append({'feature':key,'stage2':a['features'][key],'stage3':b['features'][key],'coefficient':coef,'logit_delta':delta})
        evidence.append({'case_id':case,'same_candidate_geometry':digest([a['a'],a['b'],a['z0'],a['z1']])==digest([b['a'],b['b'],b['z0'],b['z1']]),'probability_stage2':hs[2]['probabilities'][0],'probability_stage3':hs[3]['probabilities'][0],'logit_changes':changes,'interpretation':'exact linear-model contribution decomposition; observational stage comparison, not a retrained model ablation'})
    dump(OUT/'identifiability_evidence_diagnosis.json',evidence)

def interventions(rows):
    records=[]
    normal={r['id']:r for r in rows if r['method']=='RAEK-V5.1' and r.get('intervention') is None}
    for r in rows:
        if not r.get('intervention'):continue
        base=normal[r['id']];records.append({'id':r['id'],'case_id':r['case_id'],'intervention':r['intervention'],'operations_delta':value(r,'operation_count')-value(base,'operation_count') if value(r,'operation_count') is not None and value(base,'operation_count') is not None else None,'space_f1_delta':value(r,'space_f1')-value(base,'space_f1'),'completed_goals_delta':r.get('completed_goals',0)-base.get('completed_goals',0),'status':r['status']})
    dump(OUT/'dependency_interventions.json',records);write_csv(OUT/'dependency_interventions.csv',records)

def energy_summary():
    path=OUT/'energy_matrix.json'
    if not path.exists():return
    rows=load(path);groups=collections.defaultdict(list);out=[]
    for r in rows:groups[(r['cohort'],r['method'],r['regime'])].append(r)
    for (cohort,method,regime),rr in sorted(groups.items()):
        result={'cohort':cohort,'method':method,'regime':regime,'planned':len(rr),'idf_exported':sum(r['idf_exported'] for r in rr),'solver_success':sum(r['solver_status']=='ok' for r in rr),'paired_errors_available':sum(r['comparison_status']=='ok' for r in rr),'new_solver_launches':sum(r.get('performance',{}).get('simulation_executed',False) and not r['cache_hit'] for r in rr),'cache_hits':sum(r['cache_hit'] for r in rr)}
        for channel in ['heating','cooling']:
            keys=sorted(set(k for r in rr for k in r.get('energy_comparison',{}).get(channel,{})))
            for key in keys:result[channel+'_'+key]=mean([mean([r.get('energy_comparison',{}).get(channel,{}).get(key) for r in rr if r['case_id']==b]) for b in sorted({r['case_id'] for r in rr})])
        out.append(result)
    dump(OUT/'energy_summary.json',out);write_csv(OUT/'energy_summary.csv',out)

if __name__=='__main__':
    suites={s:load(OUT/(s+'_matrix.json')) for s in ['known','independent','mechanisms','identifiability']};main=suites['known']+suites['independent'];allrows=sum(suites.values(),[])
    summary=summaries(main,['cohort','method']);conditions=summaries(main,['cohort','variant','condition','method']);mechanism=summaries(suites['mechanisms'],['method','intervention'])
    for name,rows in [('main_summary',summary),('condition_summary',conditions),('mechanism_summary',mechanism),('paired_building_bootstrap',paired(main))]:dump(OUT/(name+'.json'),rows);write_csv(OUT/(name+'.csv'),rows)
    compact=[{**{k:r.get(k) for k in ['id','case_id','cohort','variant','condition','method','status','error','inference_directory']},**{k:value(r,k) for k in METRICS+COUNTS}} for r in main];write_csv(OUT/'case_metrics.csv',compact)
    failures=[{k:r.get(k) for k in ['id','case_id','cohort','method','intervention','status','error','traceback','inference_directory']} for r in allrows if r['status']!='ok'];dump(OUT/'failures.json',failures)
    audits(allrows);identifiability(suites['identifiability']);interventions(suites['mechanisms']);energy_summary();print('ANALYSIS COMPLETE',len(main),len(failures),flush=True)
