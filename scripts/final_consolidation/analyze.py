"""All summaries from measured case records; no case/threshold optimization."""
import collections,statistics
from shapely.geometry import shape,box
from common import *

def mean(values):
    values=[v for v in values if v is not None];return statistics.mean(values) if values else None

def main():
    summary={};core=load(RESULTS/'C1_cases.json');groups={}
    for r in core:
        for m in r.get('methods',[]):groups.setdefault((r['variant'],r['condition'],m['method']),[]).append(m)
    c1=[{'variant':key[0],'condition':key[1],'method':key[2],'members':len(rows),'ok':sum(r['status']=='ok' for r in rows),'space_f1':mean(r.get('metrics',{}).get('space_f1') for r in rows),'adjacency_f1':mean(r.get('metrics',{}).get('adjacency_f1') for r in rows),'missing_wall_recall':mean(r.get('metrics',{}).get('missing_wall_recall') for r in rows)} for key,rows in sorted(groups.items())]
    csvfile(RESULTS/'C1_summary.csv',c1);summary['C1']={'inputs':len(core),'ok':sum(r['status']=='ok' for r in core),'all_checks_pass':all(all(r.get('checks',{}).values()) for r in core),'groups':c1}
    for study in ['C3','C3_controls','C5','X4','X5']:
        ep=RESULTS/(study+'_energy_execution.json')
        if not ep.exists():continue
        rr=load(ep);summary[study]={'memberships':len(rr),'statuses':dict(collections.Counter(r['status'] for r in rr)),'new_execution_memberships':sum(r['solver_status']!='not_run' and not r['cache_hit'] for r in rr),'exact_reuse_memberships':sum(r['cache_hit'] for r in rr),'unique_successful_sources':len({r['performance']['source_directory'] for r in rr if r['status']=='ok'})}
    c3=load(RESULTS/'C3_comparisons.json');transitions=[]
    for r in c3:
        if r['role']!='Integrated-EGKR' or r['status']!='ok':continue
        for baseline in ['Observed-Partial','CCR-Full']:
            b=next(x for x in c3 if x['case_id']==r['case_id'] and x['condition']==r['condition'] and x['regime']==r['regime'] and x['role']==baseline)
            for channel in ['heating','cooling']:
                for metric,threshold in [('building_relative_error',.05),('crosswalk_annual_zone_nmae',.10)]:
                    before=b.get('metrics',{}).get(channel,{}).get(metric);after=r['metrics'][channel][metric];transition=None if before is None else ('S' if before<=threshold else 'I')+'->'+('S' if after<=threshold else 'I')
                    transitions.append({'case_id':r['case_id'],'condition':r['condition'],'regime':r['regime'],'baseline':baseline,'channel':channel,'metric':metric,'threshold':threshold,'before':before,'after':after,'transition':transition})
    csvfile(RESULTS/'C3_transitions.csv',transitions);summary['C3']['transitions']={baseline:dict(collections.Counter(r['transition'] for r in transitions if r['baseline']==baseline)) for baseline in ['Observed-Partial','CCR-Full']}
    controls=load(RESULTS/'C3_controls_comparisons.json');ce=load(RESULTS/'C3_controls_energy_execution.json');fe=load(RESULTS/'C3_energy_execution.json');control_pairs=[]
    for c in controls:
        same=lambda r:r['case_id']==c['case_id'] and r['condition']==c['condition'] and r['regime']==c['regime']
        f=next(r for r in c3 if same(r) and r['role']=='Integrated-EGKR');cr=next(r for r in ce if same(r));fr=next(r for r in fe if same(r) and r['role']=='Integrated-EGKR')
        for channel in ['heating','cooling']:
            for metric,threshold in [('building_relative_error',.05),('crosswalk_annual_zone_nmae',.10)]:
                a=c.get('metrics',{}).get(channel,{}).get(metric);b=f.get('metrics',{}).get(channel,{}).get(metric)
                control_pairs.append({'case_id':c['case_id'],'condition':c['condition'],'regime':c['regime'],'channel':channel,'metric':metric,'threshold':threshold,'fixed_envelope_error':a,'integrated_error':b,'delta':a-b if a is not None and b is not None else None,'fixed_envelope_sufficient':a is not None and a<=threshold,'integrated_sufficient':b is not None and b<=threshold,'actual_idf_equal':cr.get('idf_sha256')==fr.get('idf_sha256'),'control_idf_sha256':cr.get('idf_sha256'),'integrated_idf_sha256':fr.get('idf_sha256')})
    dump(RESULTS/'C3_fixed_envelope_comparison.json',control_pairs);csvfile(RESULTS/'C3_fixed_envelope_comparison.csv',control_pairs)
    summary['C3_controls'].update(actual_idf_equal_memberships=sum(all(x['actual_idf_equal'] for x in control_pairs if x['case_id']==c['case_id'] and x['condition']==c['condition'] and x['regime']==c['regime']) for c in controls),metric_records=len(control_pairs),sufficient_metric_records=sum(x['fixed_envelope_sufficient'] for x in control_pairs))
    for study in ['X1','X2']:
        raw=load(RESULTS/(study+'_historical.json'));rows=[x for r in raw for x in r.get('rows',[])];csvfile(RESULTS/(study+'_cases.csv'),rows)
        if study=='X1':
            groups={}
            for r in rows:groups.setdefault((r['expression'],r['guard']),[]).append(r)
            stats=[{'expression':k[0],'guard':k[1],'n':len(rs),'space_f1':mean(r['metrics']['space_f1'] for r in rs),'recovery':mean(r['metrics']['missing_wall_recall'] for r in rs),'false_wall_m2':mean(r['metrics']['false_added_wall_area_m2'] for r in rs),'true_wall_m2':mean(r['metrics']['recovered_missing_wall_area_m2'] for r in rs)} for k,rs in sorted(groups.items())]
            pairs=[]
            for r in rows:
                if r['guard']=='Statistical-only':continue
                b=next(x for x in rows if x['id']==r['id'] and x['expression']==r['expression'] and x['guard']=='Statistical-only')
                pairs.append({'id':r['id'],'expression':r['expression'],'guard':r['guard'],'false_area_delta':r['metrics']['false_added_wall_area_m2']-b['metrics']['false_added_wall_area_m2'],'true_recovery_area_delta':r['metrics']['recovered_missing_wall_area_m2']-b['metrics']['recovered_missing_wall_area_m2'],'space_f1_delta':r['metrics']['space_f1']-b['metrics']['space_f1']})
            csvfile(RESULTS/'X1_guard_pairs.csv',pairs);summary['X1']={'case_statuses':dict(collections.Counter(r['status'] for r in raw)),'groups':stats,'flat_rdf_equal':all(r['flat_rdf_equal'] for r in rows),'scope':'classifier/Cell controlled adapter, not Full-V4 joint inference','admission':'conditional mechanism evidence only; assess false-area/true-recovery tradeoff per expression'}
        else:
            pairs=[]
            for r in rows:
                if r['condition']!='R3':continue
                b=next(x for x in rows if x['id']==r['id'] and x['condition']=='R4');a=r['candidate_coverage']['candidate_coverage'];bb=b['candidate_coverage']['candidate_coverage'];ra=r['metrics']['missing_wall_recall'];rb=b['metrics']['missing_wall_recall']
                pairs.append({'id':r['id'],'target_floor':r['target_floor'],'missing_area_m2':r['candidate_coverage']['missing_interior_area_m2'],'coverage_R3_minus_R4':a-bb if a is not None and bb is not None else None,'recovery_R3_minus_R4':ra-rb if ra is not None and rb is not None else None,'space_f1_R3_minus_R4':r['metrics']['space_f1']-b['metrics']['space_f1'],'adjacency_R3_minus_R4':r['metrics']['adjacency_f1']-b['metrics']['adjacency_f1']})
            csvfile(RESULTS/'X2_substitution_pairs.csv',pairs);summary['X2']={'case_statuses':dict(collections.Counter(r['status'] for r in raw)),'pairs':pairs,'mean_coverage_gain':mean(r['coverage_R3_minus_R4'] for r in pairs),'mean_recovery_gain':mean(r['recovery_R3_minus_R4'] for r in pairs),'mean_space_gain':mean(r['space_f1_R3_minus_R4'] for r in pairs),'scope':'actual remote-wall removal; target storey geometry fixed; horizontal H0/H3 also changes original V4 context'}
    rev=load(RESULTS/'X3_revisions.json');summary['X3']={'records':len(rev),'statuses':dict(collections.Counter(r['status'] for r in rev)),'idf_equal':sum(r.get('full_dependency_idf_equal',False) for r in rev),'nonempty_unaffected':sum(r.get('physically_unaffected_denominator',0)>0 for r in rev),'stale_edges':sum(x.get('stale_dependency_edges',0) for r in rev for x in r.get('outputs',{}).values()),'admission':'basic full-recomputation revision only; no independent incremental-speed claim'}
    xp=load(RESULTS/'X5_comparisons.json');paths=[]
    for case in load(CONFIG/'protocol.json')['C3']['buildings']:
        for regime in ['uniform','differential']:
            rr=[next(r for r in xp if r['case_id']==case and r['regime']==regime and r['role']=='K'+str(i)) for i in range(4)]
            for channel in ['heating','cooling']:
                for metric,threshold in [('building_relative_error',.05),('crosswalk_annual_zone_nmae',.10)]:
                    values=[r.get('metrics',{}).get(channel,{}).get(metric) for r in rr];sufficient=[v is not None and v<=threshold for v in values];first=next((i for i,b in enumerate(sufficient) if b),None)
                    paths.append({'case_id':case,'regime':regime,'channel':channel,'metric':metric,'errors':values,'sufficient':sufficient,'first_sufficient_index':first,'later_sufficiency_loss':any(not b for b in sufficient[first:]) if first is not None else None,'nonmonotonic_error':any(a is not None and b is not None and b>a+1e-8 for a,b in zip(values,values[1:]))})
    csvfile(RESULTS/'X5_paths.csv',paths);summary['X5']['paths']=paths
    # Task regions come from observed coordinates; reference geometry is used
    # only to evaluate SQL crosswalk errors in those already-fixed regions.
    x4=load(RESULTS/'X4_comparisons.json');regional=[]
    for r in x4:
        if r['role']=='FullReconstruction' or r['status']!='ok':continue
        ac=r['acquisition'];mid=ac['observed_x_mid'];west=ac['task_side']=='west';ref=load(BASE/'reference'/r['case_id']/'state.json');weights={}
        for s in ref['spaces']:
            p=shape(s['polygon']);region=box(-1e9,-1e9,mid,1e9) if west else box(mid,-1e9,1e9,1e9);weights[s['id']]=p.intersection(region).area/p.area
        for channel in ['heating','cooling']:
            zz=[z for z in r['zone_metrics'] if z['channel']==channel];num=sum(weights.get(z['reference_zone'],0)*abs(z['crosswalk_predicted_kwh']-z['reference_kwh']) for z in zz);den=sum(weights.get(z['reference_zone'],0)*abs(z['reference_kwh']) for z in zz)
            regional.append({'case_id':r['case_id'],'regime':r['regime'],'role':r['role'],'side':ac['task_side'],'channel':channel,'regional_zone_nmae':num/den if den else None,**ac})
    csvfile(RESULTS/'X4_regional_errors.csv',regional);summary['X4']['regional_records']=len(regional);summary['X4']['scope']='fixed cached candidates and closure-group acquisition; equal length caps, actual spent length reported; no full preprocessing speed claim'
    pairs=[]
    for r in regional:
        if not r['role'].endswith('_Task-aware'):continue
        for baseline in ['Confidence','Geometry-Topology']:
            name=r['role'].rsplit('_',1)[0]+'_'+baseline;b=next(x for x in regional if x['case_id']==r['case_id'] and x['regime']==r['regime'] and x['channel']==r['channel'] and x['role']==name)
            assert abs(r['length_budget_m']-b['length_budget_m'])<1e-8
            delta=r['regional_zone_nmae']-b['regional_zone_nmae'];pairs.append({'case_id':r['case_id'],'regime':r['regime'],'channel':r['channel'],'side':r['side'],'budget_fraction':r['role'].split('_')[1],'baseline':baseline,'baseline_error':b['regional_zone_nmae'],'task_error':r['regional_zone_nmae'],'task_minus_baseline':delta,'task_cost_m':r['actual_length_m'],'baseline_cost_m':b['actual_length_m'],'task_cost_not_greater':r['actual_length_m']<=b['actual_length_m']+1e-8,'outcome':'improved' if delta< -1e-10 else 'worse' if delta>1e-10 else 'equal'})
    csvfile(RESULTS/'X4_task_priority_pairs.csv',pairs);summary['X4']['priority_pair_outcomes']=dict(collections.Counter(p['outcome'] for p in pairs));summary['X4']['improved_without_more_cost']=sum(p['outcome']=='improved' and p['task_cost_not_greater'] for p in pairs)
    dump(RESULTS/'summary.json',summary);print('ANALYZED',list(summary),flush=True)

if __name__=='__main__':main()
