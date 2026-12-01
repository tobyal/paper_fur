"""Building-paired analysis and compact delivery; no inference/model mutation."""
import collections,copy,itertools
from pathlib import Path
import numpy as np
from common import ROOT,load,dump,csvfile,digest
from fur_paper.task_sufficiency import rank

OUT=ROOT/'results/paper_validation/compact'
METRICS=['candidate_coverage_global','candidate_coverage_in_domain','missing_recovery','separation_recovery','false_added_wall_m2','space_f1','adjacency_f1']

def mean(values):
    vv=[float(v) for v in values if v is not None];return float(np.mean(vv)) if vv else None

def paired(values):
    if not values:return {'buildings':0,'mean':None,'sd':None,'ci95':None}
    x=np.array(list(values.values()),float);rng=np.random.default_rng(9251);samples=x[rng.integers(0,len(x),(5000,len(x)))].mean(axis=1)
    return {'buildings':len(x),'mean':float(x.mean()),'sd':float(x.std(ddof=1)) if len(x)>1 else 0.,'ci95':np.quantile(samples,[.025,.975]).tolist(),'building_values':values}

def e1(cohort):
    rows=load(ROOT/f'results/paper_validation/e1_{cohort}.json');compact=[]
    denominators={r['id']:r['metrics']['missing_global_m2'] for r in rows if r['status']=='ok'}
    domains={r['id']:next((d['domain'] for d in r.get('domains',{}).get('floors',[]) if d['floor']==r['target_floor']),None) for r in rows if r['method']=='Paper-RAEK'}
    for r in rows:
        q={k:r.get(k) for k in ['id','case_id','cohort','condition','mechanism','method','pool_scope','status','error','seconds','inference_directory','observed_sha256','target_floor']};q.update(r.get('metrics',{}))
        q['target_domain']=domains.get(r['id'])
        if cohort=='independent':
            number=int(r['case_id'].rsplit('_',1)[1]);q['building_family']='repeated_grid' if number<4 else 'repeated_corridor' if number<8 else 'locally_varying_corridor' if number<10 else 'weak_grid'
        if r['status']!='ok':
            for k in ['space_f1','adjacency_f1','missing_recovery','separation_recovery']:
                q[k]=0. if k not in ['missing_recovery','separation_recovery'] or denominators.get(r['id'],0)>1e-8 else None
        # CCR has no explicit recoverability candidate pool. Its physical-face
        # and space outputs are still evaluated, but pool recall is NA.
        if r['method']=='CCR-Full':q['candidate_coverage_global']=q['candidate_coverage_in_domain']=None
        compact.append(q)
    dump(OUT/f'e1_{cohort}_cases.json',compact);csvfile(OUT/f'e1_{cohort}_cases.csv',[{k:v for k,v in r.items() if k!='floor_denominators'} for r in compact]);groups=[]
    for mechanism,condition,method in sorted({(r['mechanism'],r['condition'],r['method']) for r in compact}):
        rr=[r for r in compact if (r['mechanism'],r['condition'],r['method'])==(mechanism,condition,method)]
        groups.append({'mechanism':mechanism,'condition':condition,'method':method,'planned':len(rr),'successful':sum(r['status']=='ok' for r in rr),'buildings':len({r['case_id'] for r in rr}),**{m:mean(r.get(m) for r in rr) for m in METRICS},'metric_denominators':{m:sum(r.get(m) is not None for r in rr) for m in METRICS}})
    effects=[];contrasts=[('cross_given_no_horizontal','R3','R4'),('cross_given_horizontal','R1','R2'),('horizontal_given_cross','R1','R3'),('horizontal_given_no_cross','R2','R4'),('arbitrary_minus_room','Arbitrary','R1')]
    for mechanism,method in sorted({(r['mechanism'],r['method']) for r in compact if r['mechanism'] in ['actual','access']}):
        lookup={(r['case_id'],r['condition']):r for r in compact if r['mechanism']==mechanism and r['method']==method}
        for contrast,positive,negative in contrasts:
            for metric in METRICS:
                values={}
                for case in sorted({k[0] for k in lookup}):
                    a=lookup.get((case,positive),{}).get(metric);b=lookup.get((case,negative),{}).get(metric)
                    if a is not None and b is not None:values[case]=a-b
                if values:effects.append({'mechanism':mechanism,'method':method,'contrast':contrast,'metric':metric,**paired(values)})
        for metric in ['missing_recovery','separation_recovery','space_f1']:
            values={}
            for case in sorted({k[0] for k in lookup}):
                q=[lookup.get((case,c),{}).get(metric) for c in ['R1','R2','R3','R4']]
                if all(v is not None for v in q):values[case]=q[0]-q[1]-q[2]+q[3]
            effects.append({'mechanism':mechanism,'method':method,'contrast':'interaction_R1-R2-R3+R4','metric':metric,**paired(values)})
    method_effects=[]
    for mechanism,condition in sorted({(r['mechanism'],r['condition']) for r in compact}):
        for baseline in ['CCR-Full','GeometryEvidence','V4-Horizontal-Robust']:
            by={(r['case_id'],r['method']):r for r in compact if (r['mechanism'],r['condition'])==(mechanism,condition)}
            for metric in METRICS:
                values={}
                for case in sorted({k[0] for k in by}):
                    a=by.get((case,'Paper-RAEK'),{}).get(metric);b=by.get((case,baseline),{}).get(metric)
                    if a is not None and b is not None:values[case]=a-b
                if values:method_effects.append({'mechanism':mechanism,'condition':condition,'contrast':'Paper-RAEK minus '+baseline,'metric':metric,**paired(values)})
    subgroup=[]
    for field in ['target_domain','building_family']:
        for value,mechanism,condition,method in sorted({(r.get(field),r['mechanism'],r['condition'],r['method']) for r in compact if r.get(field) is not None}):
            rr=[r for r in compact if (r.get(field),r['mechanism'],r['condition'],r['method'])==(value,mechanism,condition,method)]
            subgroup.append({'grouping':field,'group':value,'mechanism':mechanism,'condition':condition,'method':method,'planned':len(rr),'successful':sum(r['status']=='ok' for r in rr),**{m:mean(r.get(m) for r in rr) for m in METRICS}})
    csvfile(OUT/f'e1_{cohort}_subgroups.csv',subgroup)
    result={'cohort':cohort,'records':len(compact),'successful':sum(r['status']=='ok' for r in compact),'groups':groups,'effects':effects,'method_effects':method_effects,'subgroups':subgroup,'failure_policy':'all planned conditions retained; failed reconstruction structure/recovery score zero where reference denominator exists; undefined denominators remain NA','metric_scope':'recovery and separation: fixed target-floor actual controlled missing structures; Space/Adjacency target floor; Wall F1 historical auxiliary is whole-building, not an isolated cross-floor intervention outcome','source_gate_vs_fixed_pool':'end-to-end gated pool versus all-source fixed geometry discrimination recorded separately','domain_counts':dict(collections.Counter(r['target_domain'] for r in compact if r['method']=='Paper-RAEK'))}
    dump(OUT/f'e1_{cohort}_summary.json',result);return result

def e2(cohort):
    source=load(ROOT/f'results/paper_validation/e2_{cohort}.json');subsets=[];policies=[];goals=[]
    for case in source:
        for r in case['rows']:
            e=r['enumeration'];gid=e['goal']['id'];scope=r['localization_scope'];base={'case_id':r['case_id'],'goal_id':gid,'scope':scope,'goal_geometrically_true':e['goal_geometrically_true']}
            goals.append({**base,'floor':e['goal']['floor'],'candidate_ids':e['goal']['candidate_ids'],'minimal_support_sets':e['minimal_support_sets'],'nonmonotonic_transitions':e['nonmonotonic_transitions']})
            subsets += [{**base,**s,'correct_recovery':s['accepted'] and e['goal_geometrically_true'],'false_acceptance':s['accepted'] and not e['goal_geometrically_true']} for s in e['subsets']]
            policies += [{**base,**{k:v for k,v in p.items() if k!='final'},'accepted':p['final']['accepted'],'final_probabilities':p['final']['probabilities']} for p in r['acquisition']]
    dump(OUT/f'e2_{cohort}_goals.json',goals);csvfile(OUT/f'e2_{cohort}_subsets.csv',subsets);dump(OUT/f'e2_{cohort}_acquisition.json',policies);csvfile(OUT/f'e2_{cohort}_acquisition.csv',[{k:v for k,v in r.items() if k not in ['trace','final_probabilities']} for r in policies]);summary=[]
    for scope,strategy,budget in sorted({(r['scope'],r['strategy'],r['budget']) for r in policies}):
        rr=[r for r in policies if (r['scope'],r['strategy'],r['budget'])==(scope,strategy,budget)];building_rows=[]
        for case in sorted({r['case_id'] for r in rr}):
            cc=[r for r in rr if r['case_id']==case];building_rows.append({'case_id':case,**{k:mean(x[k] for x in cc) for k in ['accepted','correct_recovery','false_acceptance','actual_operations','candidate_geometry_queries','seconds','query_seconds','unnecessary_or_inapplicable']}})
        summary.append({'scope':scope,'strategy':strategy,'budget':budget,'goals':len(rr),'buildings':len(building_rows),'label':'Full-Evidence budget-truncated' if strategy=='Full-Evidence' and budget<4 else strategy,**{k:mean(r[k] for r in building_rows) for k in ['accepted','correct_recovery','false_acceptance','actual_operations','candidate_geometry_queries','seconds','query_seconds','unnecessary_or_inapplicable']},'building_rows':building_rows})
    result={'cases':len(source),'goals':len(goals),'automatic_goals':sum(g['scope']=='automatic' for g in goals),'goals_with_support_sets':sum(bool(g['minimal_support_sets']) for g in goals),'multiple_minimal_sets':sum(len(g['minimal_support_sets'])>1 for g in goals),'nonmonotonic_goals':sum(bool(g['nonmonotonic_transitions']) for g in goals),'summaries':summary,'automatic_localization_scope':'all observed floors; no defect-floor restriction','supplied_target_scope':'separate evaluation-side true target; cannot count as automatic localization','cost_scope':'same precomputed candidates/origin catalogue; global context initialization included in seconds; family-target geometry calls and actual operations listed separately; no claim of cheaper whole pipeline from query counts alone'}
    effects=[]
    for scope,budget in sorted({(r['scope'],r['budget']) for r in summary}):
        for baseline in ['Fixed-order','Flat-Goal-aware','Full-Evidence']:
            aa=next(r for r in summary if (r['scope'],r['budget'],r['strategy'])==(scope,budget,'Dependency-guided'))['building_rows'];bb=next(r for r in summary if (r['scope'],r['budget'],r['strategy'])==(scope,budget,baseline))['building_rows'];bby={r['case_id']:r for r in bb}
            for metric in ['correct_recovery','false_acceptance','actual_operations','candidate_geometry_queries','seconds']:
                effects.append({'scope':scope,'budget':budget,'contrast':'Dependency-guided minus '+baseline,'metric':metric,**paired({r['case_id']:r[metric]-bby[r['case_id']][metric] for r in aa})})
    result['paired_effects']=effects
    result['unique_goals']=len({(g['case_id'],g['goal_id']) for g in goals})
    result['unique_supported_goals']=len({(g['case_id'],g['goal_id']) for g in goals if g['minimal_support_sets']})
    result['unique_goals_by_scope']={scope:len({(g['case_id'],g['goal_id']) for g in goals if g['scope']==scope}) for scope in sorted({g['scope'] for g in goals})}
    deduplicated=[]
    for group in summary:
        rr=[r for r in policies if (r['scope'],r['strategy'],r['budget'])==(group['scope'],group['strategy'],group['budget'])];unique={}
        for r in rr:
            k=(r['case_id'],r['goal_id'])
            if k in unique:
                assert all(r[v]==unique[k][v] for v in ['accepted','correct_recovery','false_acceptance','actual_operations','candidate_geometry_queries'])
            else:unique[k]=r
        rr=list(unique.values());buildings=sorted({r['case_id'] for r in rr});metrics=['correct_recovery','false_acceptance','actual_operations','candidate_geometry_queries']
        deduplicated.append({**{k:group[k] for k in ['scope','strategy','label','budget']},'unique_goals':len(rr),'buildings':len(buildings),**{k:mean(mean(r[k] for r in rr if r['case_id']==case) for case in buildings) for k in metrics}})
    result['deduplicated_policy_summaries']=deduplicated
    result['goal_membership_note']='Closure groups can repeat a geometry goal within automatic selection, and supplied controls can overlap automatic goals. Original planned memberships retained; unique goals and separate within-scope deduplicated building-macro outcome sensitivity reported. No new inference or timing claim.'
    dump(OUT/f'e2_{cohort}_summary.json',result);return result

def e3(cohort):
    source=load(ROOT/f'results/paper_validation/e3_{cohort}.json');rows=[{**{k:v for k,v in r.items() if k not in ['invalidated_nodes','traceback','changed_candidates','affected_candidates']},'changed_candidates_count':len(r.get('changed_candidates',[])),'affected_candidates_count':len(r.get('affected_candidates',[]))} for r in source];dump(OUT/f'e3_{cohort}_cases.json',rows);csvfile(OUT/f'e3_{cohort}_cases.csv',rows);groups=[]
    for event in sorted({r['event'] for r in rows}):
        rr=[r for r in rows if r['event']==event];ok=[r for r in rr if r['status']=='ok'];groups.append({'event':event,'planned':len(rr),'ok':len(ok),'geometry_equal':sum(r.get('update_consistent',False) for r in rr),'knowledge_states_equal':sum(r.get('knowledge_states_consistent',False) for r in rr),'idf_equal':sum(r.get('idf_equal',False) for r in rr),'unaffected_preserved':sum(r.get('unaffected_floors_preserved',False) for r in rr),**{k:mean(r.get(k) for r in ok) for k in ['full_recomputed','incremental_recomputed','full_evidence_seconds','incremental_evidence_seconds','kg_management_seconds','shared_preprocessing_seconds','shared_feature_recomputations','full_assembly_seconds','incremental_assembly_seconds','affected_identification_recall']}})
    costs=[]
    for event in sorted({r['event'] for r in rows}):
        rr=[r for r in rows if r['event']==event and r['status']=='ok']
        for metric in ['evidence_seconds','assembly_seconds']:
            costs.append({'event':event,'contrast':'incremental minus full','component':metric,**paired({r['case_id']:r['incremental_'+metric]-r['full_'+metric] for r in rr})})
    result={'events':len(rows),'successful':sum(r['status']=='ok' for r in rows),'groups':groups,'paired_cost_effects':costs,'scope':'fixed candidates/domain; family-access/condition changes and two physical observation edits; global feature/Cell refresh shared for physical edits, whole-building canonical assembly for every method'};dump(OUT/f'e3_{cohort}_summary.json',result);return result

def thermal():
    execution=load(ROOT/'results/paper_validation/energy_execution.json');comparisons=load(ROOT/'results/paper_validation/task_comparisons.json');dump(OUT/'energy_execution.json',execution);csvfile(OUT/'energy_execution.csv',[{**{k:r.get(k) for k in ['id','case_id','role','regime','option','study','status','solver_status','idf_exported','cache_hit','error','seconds']},**{k:r.get('performance',{}).get(k) for k in ['heating_kwh','cooling_kwh','runtime_seconds','cache_source','source_directory','idf_sha256','weather_sha256','engine_sha256']}} for r in execution]);flat=[];zone=[]
    for r in comparisons:
        base={k:r[k] for k in ['id','case_id','role','regime','option','study','reference_role','status']}
        for channel,m in r.get('metrics',{}).items():flat.append({**base,'channel':channel,**m,**r['sufficiency'][channel]})
        zone += [{**base,**z} for z in r.get('zone_metrics',[])]
    csvfile(OUT/'task_sufficiency_cases.csv',flat);csvfile(OUT/'zone_annual_and_peak_cases.csv',zone);dump(OUT/'task_sufficiency_cases.json',[{k:v for k,v in r.items() if k!='zone_metrics'} for r in comparisons]);groups=[]
    for study,role,regime,ref in sorted({(r['study'],r['role'],r['regime'],r['reference_role']) for r in comparisons if r['option']=='Base'}):
        rr=[r for r in flat if (r['study'],r['role'],r['regime'],r['reference_role'])==(study,role,regime,ref) and r['option']=='Base'];g={'study':study,'role':role,'regime':regime,'reference_role':ref,'buildings':len({r['case_id'] for r in rr})}
        for channel in ['heating','cooling']:
            cc=[r for r in rr if r['channel']==channel];g[channel]={k:mean(x.get(k) for x in cc) for k in ['building_relative_error','crosswalk_annual_zone_nmae','crosswalk_hourly_zone_rmse_kwh','crosswalk_peak_zone_mae_kw']};g[channel].update(building_pass=sum(x['building_sufficient'] is True for x in cc),zone_pass=sum(x['zone_sufficient'] is True for x in cc),pairs=len(cc),building_pass_zone_fail=sum(x['building_sufficient'] is True and x['zone_sufficient'] is False for x in cc))
        groups.append(g)
    lookup={(r['case_id'],r['role'],r['regime'],r['option']):r for r in execution};design=[];ranges=[]
    for case,regime in sorted({(r['case_id'],r['regime']) for r in execution if r['study']!='E6'}):
        roles=sorted({r['role'] for r in execution if r['case_id']==case});totals=[]
        for role in roles:
            rr=[lookup[(case,role,regime,o)] for o in ['Base','A_WallInsulation','B_RoofInsulation']]
            if any(r['status']!='ok' for r in rr):design.append({'case_id':case,'regime':regime,'role':role,'status':'unavailable_failed_simulation'});continue
            energy=[r['performance']['heating_kwh']+r['performance']['cooling_kwh'] for r in rr];design.append({'case_id':case,'regime':regime,'role':role,'status':'ok','base_heat_plus_cool_kwh':energy[0],'A_heat_plus_cool_kwh':energy[1],'B_heat_plus_cool_kwh':energy[2],'A_reduction_kwh':energy[0]-energy[1],'B_reduction_kwh':energy[0]-energy[2],'preferred':rank(energy[1],energy[2],energy[0])})
            totals.append((role,energy[0]))
        hypotheses=[(r,e) for r,e in totals if r!='Reference'];reference_total=next((e for r,e in totals if r=='Reference'),None)
        if hypotheses:
            from shapely.geometry import shape
            geometry_hashes={}
            for role,_ in hypotheses:
                t=lookup[(case,role,regime,'Base')];s=load(ROOT/t['raw_directory']/'state.json');geometry_hashes[role]=digest(sorted((z['z0'],z['z1'],shape(z['polygon']).normalize().wkb_hex) for z in s['spaces']))
            common_reference='Reference' if reference_total is not None else 'Reference-Partitioned';zone_rows=[r for r in comparisons if r['case_id']==case and r['regime']==regime and r['option']=='Base' and r['reference_role']==common_reference and r['role'] in dict(hypotheses) and r['status']=='ok'];spans={}
            for channel in ['heating','cooling']:
                ids=sorted({z['reference_zone'] for r in zone_rows for z in r['zone_metrics'] if z['channel']==channel});annual_span=peak_span=ref_energy=0.
                for zid in ids:
                    zz=[z for r in zone_rows for z in r['zone_metrics'] if z['reference_zone']==zid and z['channel']==channel]
                    annual_span+=max(z['crosswalk_predicted_kwh'] for z in zz)-min(z['crosswalk_predicted_kwh'] for z in zz);peak_span+=max(z['predicted_peak_hourly_kw'] for z in zz)-min(z['predicted_peak_hourly_kw'] for z in zz);ref_energy+=zz[0]['reference_kwh']
                spans[channel]={'sum_common_zone_annual_ranges_kwh':annual_span,'normalized_by_reference_annual':annual_span/ref_energy if ref_energy>1e-8 else None,'mean_common_zone_peak_range_kw':peak_span/len(ids) if ids else None,'common_zones':len(ids)}
            ranges.append({'case_id':case,'regime':regime,'hypothesis_memberships':len(hypotheses),'unique_thermal_geometries':len(set(geometry_hashes.values())),'geometry_hashes':geometry_hashes,'roles':[r for r,e in hypotheses],'min_annual_heat_plus_cool_kwh':min(e for r,e in hypotheses),'max_annual_heat_plus_cool_kwh':max(e for r,e in hypotheses),'range_kwh':max(e for r,e in hypotheses)-min(e for r,e in hypotheses),'reference_annual_heat_plus_cool_kwh':reference_total,'reference_inside_finite_range':min(e for r,e in hypotheses)<=reference_total<=max(e for r,e in hypotheses) if reference_total is not None else None,'common_zone_spans':spans,'interpretation':'finite declared hypotheses; complete reference excluded for fresh cases; controlled Open/Partitioned scenarios included for ambiguity study; not confidence interval or exhaustive bound'})
    zone_design=[]
    for case,role,regime,ref in sorted({(r['case_id'],r['role'],r['regime'],r['reference_role']) for r in comparisons}):
        ss=[r for r in comparisons if (r['case_id'],r['role'],r['regime'],r['reference_role'])==(case,role,regime,ref) and r['status']=='ok'];byopt={r['option']:r for r in ss}
        if not all(o in byopt for o in ['Base','A_WallInsulation','B_RoofInsulation']):continue
        zones=sorted({z['reference_zone'] for z in byopt['Base']['zone_metrics']})
        for zoneid in zones:
            values={o:sum(z['crosswalk_predicted_kwh'] for z in byopt[o]['zone_metrics'] if z['reference_zone']==zoneid) for o in byopt};truth={o:sum(z['reference_kwh'] for z in byopt[o]['zone_metrics'] if z['reference_zone']==zoneid) for o in byopt};pr=rank(values['A_WallInsulation'],values['B_RoofInsulation'],values['Base']);tr=rank(truth['A_WallInsulation'],truth['B_RoofInsulation'],truth['Base']);zone_design.append({'case_id':case,'role':role,'regime':regime,'reference_role':ref,'reference_zone':zoneid,'predicted_preference':pr,'reference_preference':tr,'ranking_preserved':pr==tr,'A_improvement_sign_preserved':(values['Base']>=values['A_WallInsulation'])==(truth['Base']>=truth['A_WallInsulation']),'B_improvement_sign_preserved':(values['Base']>=values['B_RoofInsulation'])==(truth['Base']>=truth['B_RoofInsulation'])})
    csvfile(OUT/'design_building_cases.csv',design);csvfile(OUT/'design_zone_cases.csv',zone_design);dump(OUT/'finite_hypothesis_ranges.json',ranges)
    success=[r for r in execution if r['status']=='ok'];summary={'planned':len(execution),'success':len(success),'failures':[{k:r.get(k) for k in ['id','status','error']} for r in execution if r['status']!='ok'],'new_solver_executions':sum(r['solver_status']!='not_run' and not r['cache_hit'] for r in execution),'exact_cache_reuses':sum(r['cache_hit'] for r in execution),'groups':groups,'design':design,'finite_ranges':ranges,'building_rank_changes':[{'case_id':c,'regime':g,'rankings':{r['role']:r['preferred'] for r in design if r['case_id']==c and r['regime']==g and r['status']=='ok'}} for c,g in sorted({(r['case_id'],r['regime']) for r in design}) if len({r['preferred'] for r in design if r['case_id']==c and r['regime']==g and r['status']=='ok'})>1],'zone_design_counts':{'pairs':len(zone_design),'ranking_changes':sum(not r['ranking_preserved'] for r in zone_design)},'hourly_scope':'hourly average loads; no instantaneous peak claim','crosswalk_scope':'volume-conserving accounting; predicted spaces are not split/re-simulated into truth zones'}
    nonself=[r for r in zone_design if r['role']!=r['reference_role']]
    summary['zone_design_counts']={'pairs':len(nonself),'ranking_changes':sum(not r['ranking_preserved'] for r in nonself),'all_records_in_csv':len(zone_design),'excluded_reference_self_controls':len(zone_design)-len(nonself),'unit':'common-zone comparison records, not independent buildings'}
    effects=[];by={(r['case_id'],r['role'],r['regime'],r['reference_role']):r for r in comparisons if r['option']=='Base' and r['status']=='ok'}
    for channel in ['heating','cooling']:
        for metric in ['building_relative_error','crosswalk_annual_zone_nmae','crosswalk_hourly_zone_rmse_kwh','crosswalk_peak_zone_mae_kw']:
            for regime in ['uniform','differential']:
                for baseline in ['Observed-Partial','Alternative']:
                    values={}
                    for case in sorted({r['case_id'] for r in comparisons if r['study']=='E5A'}):
                        a=by.get((case,'Reconstructed',regime,'Reference'));b=by.get((case,baseline,regime,'Reference'))
                        if a and b:values[case]=a['metrics'][channel][metric]-b['metrics'][channel][metric]
                    effects.append({'study':'E5A','regime':regime,'contrast':'Reconstructed minus '+baseline,'channel':channel,'metric':metric,**paired(values)})
            for study,ref in [('E5A','Reference'),('E5B','Reference-Partitioned')]:
                values={}
                for case in sorted({r['case_id'] for r in comparisons if r['study']==study}):
                    a=by.get((case,'Reconstructed','differential',ref));b=by.get((case,'Reconstructed','uniform',ref))
                    if a and b:values[case]=a['metrics'][channel][metric]-b['metrics'][channel][metric]
                effects.append({'study':study,'regime':'paired differential minus uniform','contrast':'Reconstructed','channel':channel,'metric':metric,**paired(values)})
    summary['paired_task_effects']=effects
    dump(OUT/'task_summary.json',summary);return summary

def score_diagnostics():
    """Post-outcome explanation of frozen decisions, never fed to inference."""
    from fur.io import read_geo
    from fur_v4.recoverability import labels
    model=load(ROOT/'configs/paper_validation/evidence_model.json');rows=[]
    for cohort in ['development','independent']:
        for j in load(ROOT/f'configs/paper_validation/{cohort}_inputs.json'):
            if j['mechanism']!='actual' or j['condition'] not in ['R1','R3']:continue
            path=ROOT/'experiments/paper_validation/e1'/j['id']/'Paper-RAEK/inference.json'
            if not path.exists():continue
            x=load(path);p=load(path.parents[1]/'prepared.json');truth=labels(x['candidates'],read_geo(ROOT/j['clean']));target=p['levels'][j['target_floor']]['z0'];ids=[i for i,c in enumerate(x['candidates']) if abs(c['z0']-target)<.025 and truth[i]>=.9];prob=[x['probabilities'][i] for i in ids]
            effects={name:mean(((x['candidates'][i]['features'][name]-mu)/scale)*coef for i in ids) for name,mu,scale,coef in zip(model['features'],model['mean'],model['scale'],model['coef'])}
            rows.append({'cohort':cohort,'case_id':j['case_id'],'condition':j['condition'],'true_candidate_pieces':len(ids),'model_threshold':model['threshold'],'probability_min':min(prob) if prob else None,'probability_max':max(prob) if prob else None,'probability_mean':mean(prob),'above_model_threshold':sum(v>=model['threshold'] for v in prob),'applicable_support_pass':sum(max(x['vectors'][i].get(f,0) for f in ['horizontal','cross','connection','opening'])>=.5 for i in ids),'conflict_pass':sum(x['vectors'][i].get('conflict',0)<=.02 for i in ids),'selected_true_pieces':len(set(ids)&set(x['selected'])),'mean_logit_contributions':effects,'intercept':model['intercept'],'interpretation':'post-outcome diagnostic of existing stored features and frozen logistic model; true labels evaluation-only, no fitting or selection'})
    dump(OUT/'frozen_score_diagnostics.json',rows)

def main():
    OUT.mkdir(parents=True,exist_ok=True);summary={}
    import csv
    if (ROOT/'results/paper_validation/development_models.csv').exists():
        with (ROOT/'results/paper_validation/development_models.csv').open(encoding='utf-8-sig',newline='') as source:
            csvfile(OUT/'development_models.csv',[{k:v for k,v in r.items() if k not in ['floor_denominators','denominator_policy']} for r in csv.DictReader(source)])
    for cohort in ['development','independent']:
        for number,fn in [('e1',e1),('e2',e2),('e3',e3)]:
            if (ROOT/f'results/paper_validation/{number}_{cohort}.json').exists():summary[number+'_'+cohort]=fn(cohort)
    if (ROOT/'results/paper_validation/e4_diagnostics.json').exists():dump(OUT/'e4_diagnostics.json',load(ROOT/'results/paper_validation/e4_diagnostics.json'))
    if (ROOT/'results/paper_validation/energy_execution.json').exists():summary['tasks']=thermal()
    if (ROOT/'results/paper_validation/e1_independent.json').exists():score_diagnostics()
    for name in ['public_case_audit','public_models','model_selection','reference_audit','control_checks','development_scale_audit','v4_unique_simulation_audit','task_models']:
        if (ROOT/f'results/paper_validation/{name}.json').exists():dump(OUT/(name+'.json'),load(ROOT/f'results/paper_validation/{name}.json'))
    dump(OUT/'summary.json',summary);print('ANALYZED',sorted(summary),flush=True)

if __name__=='__main__':main()
