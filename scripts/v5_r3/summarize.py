"""Compact factual results for seven experiments; failures stay in denominators."""
import sys,json,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np,pandas as pd
from fur.io import load,dump

OUT=ROOT/'results/v5/tables'
METRICS=['space_f1','mean_matched_iou','adjacency_f1','wall_surface_f1','false_added_wall_area_m2','new_wall_precision','missing_wall_recall','boundary_1lsb_area_f1','shared_2lsb_area_f1','boundary_element_accuracy','opening_host_accuracy','geometry_constraint_violation_rate','split_reference_spaces','merged_prediction_spaces','area_relative_error','new_candidates','operation_count','hypothesis_count','seconds','peak_rss_mb','unresolved_goals','feedback_rounds']
def write(name,rows):
    OUT.mkdir(parents=True,exist_ok=True);f=rows if isinstance(rows,pd.DataFrame) else pd.DataFrame(rows);f.to_csv(OUT/(name+'.csv'),index=False);return f
def grouped(f,keys,metrics):
    records=[]
    if f.empty:return pd.DataFrame()
    for key,g in f.groupby(keys,dropna=False):
        key=key if isinstance(key,tuple) else (key,);r=dict(zip(keys,key));r['rows']=len(g);r['buildings']=g.case_id.nunique() if 'case_id' in g else None
        if 'status' in g:r['failed']=int((g.status!='ok').sum())
        for m in metrics:
            if m not in g:continue
            v=pd.to_numeric(g[m],errors='coerce');r[m]=float(v.mean()) if v.notna().any() else None;r[m+'_n']=int(v.notna().sum())
            if 'case_id' in g:r[m+'_building_macro']=float(pd.DataFrame({'case_id':g.case_id,'value':v}).groupby('case_id').value.mean().mean()) if v.notna().any() else None
        if 'space_f1' in g:r['space_f1_failure_as_zero']=float(pd.to_numeric(g.space_f1,errors='coerce').fillna(0).where(g.status=='ok',0).mean()) if 'status' in g else None
        records.append(r)
    return pd.DataFrame(records)
def paired(frame,method,base,metric,cohort):
    f=frame[frame.cohort==cohort];a=f[f.method==method][['id','case_id',metric]];b=f[f.method==base][['id',metric]];pair=a.merge(b,on='id',suffixes=('_new','_base')).dropna();d=pair.assign(delta=pair[metric+'_new']-pair[metric+'_base']).groupby('case_id').delta.mean().to_numpy()
    if not len(d):return None
    rng=np.random.default_rng(51);samples=np.array([rng.choice(d,len(d),replace=True).mean() for _ in range(2000)])
    return {'cohort':cohort,'method':method,'baseline':base,'metric':metric,'conditions':len(pair),'buildings':len(d),'building_mean_delta':float(d.mean()),'ci_low':float(np.quantile(samples,.025)) if len(d)>=2 else None,'ci_high':float(np.quantile(samples,.975)) if len(d)>=2 else None,'interval_note':'building-cluster bootstrap, 2000 samples, seed 51' if len(d)>=2 else 'one paired building; interval not estimable'}

def main():
    geometry=[];coverage=[];diagnosis=[];localization=[];bottlenecks=[];groups=[];feedback=[];operations=[];interventions=[];failures=[];failure_traces=[]
    for file in sorted((ROOT/'experiments/v5_r3/matrix').glob('*/*/result.json')):
        r=load(file);base={k:r.get(k) for k in ['id','case_id','cohort','split','variant','condition','method']};row={**base,'status':r['status'],**{k:v for k,v in r.get('metrics',{}).items() if k!='matching'},**{k:r.get(k) for k in METRICS if k not in r.get('metrics',{})}}
        if r['status']!='ok':
            failures.append({**base,'status':r['status'],'error':r.get('error',r.get('rdf_bem_view_error'))})
            if r['status']=='failed':
                levels=[]
                for path in sorted(file.parent.glob('level_*/trace.json')):
                    trace=load(path);levels.append({k:trace.get(k) for k in ['storey','spent','budget','unresolved_goals','validation']})
                failure_traces.append({**base,'error':r.get('error'),'traceback':r.get('traceback'),'preserved_level_traces':levels})
        if r['status']=='empty_or_boundary_failed':
            for key in ['geometry_constraint_violation_rate','boundary_element_accuracy','opening_host_accuracy','boundary_coverage']:row[key]=None
        geometry.append(row)
        ep=file.parent/'evaluation.json'
        if ep.exists():
            e=load(ep)
            for stage in ['initial','final','new']:coverage.append({**base,'stage':stage,**e[stage+'_coverage']['totals'],'exclusive_new_correct_area':e.get('exclusive_new_correct_area'),'oracle_space_f1':e['oracle']['space_f1']})
            diagnosis += [{**base,**x} for x in e['diagnosis']];localization += [{**base,**x} for x in e.get('localization',[])];bottlenecks.append({**base,**e.get('bottleneck',{})});groups += [{**base,**x} for x in e['separator_groups']];feedback += [{**base,**x} for x in e['feedback']]
        inf=file.parent/'inference.json'
        if ep.exists() and inf.exists():
            rr=load(inf)
            for level in rr['inference']['levels']:
                for op in level['operations']:operations.append({**base,'storey':level['storey'],'operation':op['operation'].split(':')[-1],'operation_id':op['operation'],'status':op['status'],'seconds':op['seconds'],'preconditions_satisfied':op['preconditions_satisfied'],'new_candidates':len(op['result'].get('added',[])),'path_depth':len(op['path'])})
            if r['method'].startswith('Intervention-'):
                original=file.parent.parent/'RAEK-V5/inference.json'
                if original.exists():
                    b=load(original);seq=lambda x:[op['operation'] for t in x['inference']['levels'] for op in t['operations']]
                    def wall_signature(value):
                        return sorted((round(c['z0'],5),round(c['z1'],5),tuple(sorted(tuple(round(v,5) for v in point) for point in [c['a'],c['b']]))) for c in value['candidates'] if c['id'] in set(value['selected']))
                    def spatial_signature(value):
                        from shapely.geometry import shape
                        return sorted((round(s['z0'],5),round(s['z1'],5),shape(s['polygon']).normalize().wkt) for s in value['state']['spaces'])
                    interventions.append({**base,'operation_sequence_changed':seq(rr)!=seq(b),'selected_ids_changed':rr['selected']!=b['selected'],'selected_geometry_changed':wall_signature(rr)!=wall_signature(b),'space_partition_changed':spatial_signature(rr)!=spatial_signature(b),'new_candidate_delta':rr['new_candidates']-b['new_candidates'],'space_f1_delta':r.get('metrics',{}).get('space_f1',0)-load(original.parent/'result.json').get('metrics',{}).get('space_f1',0)})
    f=write('geometry_cases',geometry);write('geometry_overall',grouped(f,['cohort','method'],METRICS));write('geometry_conditions',grouped(f,['cohort','condition','method'],METRICS));write('clean_preservation',grouped(f[f.variant=='clean'],['cohort','condition','method'],METRICS));write('failures',failures)
    strict=f[f.variant.ne('clean') & f.condition.isin(['H0','H3','H5','I4'])];write('geometry_strict_controls',grouped(strict,['cohort','method'],METRICS))
    pairs=[]
    for cohort in ['development','validation','historical','independent']:
        for base in ['Full-V4','Local-Routing','Without-Dependency','Without-Topology','Without-Refinement','Adaptive-Operations','Dependency-Reasoning']:
            for metric in ['space_f1','adjacency_f1','wall_surface_f1']:
                row=paired(f,'RAEK-V5',base,metric,cohort)
                if row:pairs.append(row)
    write('paired_building_bootstrap',pairs)
    for name,rows,keys,metrics in [
        ('candidate_coverage',coverage,['cohort','condition','method','stage'],['domain_coverage','within_domain_candidate_coverage','global_candidate_coverage','false_candidate_area','exclusive_new_correct_area','oracle_space_f1']),
        ('diagnosis',diagnosis,['cohort','method','information'],['agreement','observed_flag','reference_candidate_support']),
        ('localization',localization,['cohort','method'],['correct_storey_gap_flag','localized_recall','missing_wall_length','localized_missing_length']),
        ('bottleneck',bottlenecks,['cohort','method'],['correct']),
        ('separator_groups',groups,['cohort','condition','method'],['group_correct','selected_complete','critical_candidates','importance']),
        ('feedback',feedback,['cohort','condition','method'],['new_candidates','delta_space_f1','changed_selection']),
        ('operations',operations,['cohort','method','operation'],['seconds','new_candidates','preconditions_satisfied','path_depth']),
        ('interventions',interventions,['cohort','condition','method'],['operation_sequence_changed','selected_ids_changed','selected_geometry_changed','space_partition_changed','new_candidate_delta','space_f1_delta'])]:
        ff=write(name+'_cases',rows);write(name,grouped(ff,keys,metrics))
    critical=pd.DataFrame([r for r in groups if r['group_correct'] and r['critical_candidates']>0]);write('critical_separator_recovery',grouped(critical,['cohort','condition','method'],['selected_complete','critical_candidates']))
    shared=[]
    for file in (ROOT/'experiments/v5_r3/shared_pool').glob('*/results.json'):
        r=load(file);base={k:v for k,v in r.items() if k!='records'}
        for x in r['records']:shared.append({**base,'method':x['method'],**{k:v for k,v in x['metrics'].items() if k!='matching'},'hypotheses':x.get('hypotheses')})
    sf=write('shared_pool_cases',shared);write('shared_pool',grouped(sf,['cohort','condition','method'],METRICS+['hypotheses']))
    shared_pairs=[]
    if not sf.empty:
        for cohort in sf.cohort.unique():
            for base in ['FinalPool-Independent','FinalPool-Joint','SameWalls-CCR']:
                row=paired(sf,'FinalPool-Separator',base,'space_f1',cohort)
                if row:shared_pairs.append(row)
    write('shared_pool_paired_building_bootstrap',shared_pairs)
    energy=[]
    for file in (ROOT/'experiments/v5_r3/energy').glob('*/result.json'):
        r=load(file);row={k:r.get(k) for k in ['id','case_id','condition','variant','regime','method','status','seconds','error','authority']};row['cohort']='independent' if r['case_id'].startswith('independent') else 'historical_energy'
        row.update({k:r.get('performance',{}).get(k) for k in ['hours','heating_kwh','cooling_kwh','runtime_seconds','cache_hit','source_directory','fatal_errors']})
        row['measurement_reused']=bool(r.get('reuse') or r.get('performance',{}).get('cache_hit'))
        row['new_engine_invocation']=bool(r.get('performance',{}).get('simulation_executed') and not row['measurement_reused'])
        row['failure_stage']='completed' if r['status']=='ok' else 'comparison' if r.get('performance',{}).get('status')=='ok' else 'EnergyPlus' if r.get('performance',{}).get('source_directory') else 'export_or_reference'
        for channel,values in r.get('energy_comparison',{}).items():row.update({channel+'_'+k:v for k,v in values.items()})
        row.update(r.get('crosswalk',{}));energy.append(row)
    ef=write('energy_cases',energy)
    if not ef.empty:
        write('energy',grouped(ef,['cohort','regime','variant','condition','method'],[c for c in ef if c.startswith(('heating_','cooling_'))]+['runtime_seconds']))
        energy_pairs=[]
        for regime,g in ef[ef.status=='ok'].groupby('regime'):
            g=g.copy();g['id']=g.case_id+'__'+g.variant+'__'+g.condition
            for cohort in g.cohort.unique():
                for base in ['Full-V4','Local-Routing','Without-Dependency','Without-Topology','Without-Refinement','SameWalls-CCR']:
                    for metric in ['heating_building_relative_error','cooling_building_relative_error','heating_crosswalk_annual_zone_nmae','cooling_crosswalk_annual_zone_nmae']:
                        if metric in g:
                            row=paired(g,'RAEK-V5',base,metric,cohort)
                            if row:energy_pairs.append({**row,'regime':regime})
        write('energy_paired_building_bootstrap',energy_pairs)
    facts={'reconstruction_rows':len(f),'reconstruction_statuses':dict(collections.Counter(f.status)),'buildings_by_cohort':f.groupby('cohort').case_id.nunique().to_dict(),'energy_conditions':len(ef),'energy_statuses':dict(collections.Counter(ef.status)) if not ef.empty else {},'feedback_outcomes':{'improved':sum(r['delta_space_f1']>1e-8 for r in feedback),'worsened':sum(r['delta_space_f1']<-1e-8 for r in feedback),'unchanged':sum(abs(r['delta_space_f1'])<=1e-8 for r in feedback)},'intervention_changed_execution':sum(r['operation_sequence_changed'] for r in interventions),'intervention_changed_selection':sum(r['selected_ids_changed'] for r in interventions)}
    facts['intervention_changed_geometry']=sum(r['selected_geometry_changed'] for r in interventions);facts['intervention_changed_partition']=sum(r['space_partition_changed'] for r in interventions)
    facts['energy_stage_counts']=dict(collections.Counter(ef.failure_stage)) if not ef.empty else {}
    facts['energy_measurement_reuse_conditions']=int(ef.measurement_reused.sum()) if not ef.empty else 0
    facts['new_engine_invocations']=int(ef.new_engine_invocation.sum()) if not ef.empty else 0
    facts['raek_feedback_outcomes']={cohort:{'improved':sum(r['method']=='RAEK-V5' and r['cohort']==cohort and r['delta_space_f1']>1e-8 for r in feedback),'worsened':sum(r['method']=='RAEK-V5' and r['cohort']==cohort and r['delta_space_f1']<-1e-8 for r in feedback),'unchanged':sum(r['method']=='RAEK-V5' and r['cohort']==cohort and abs(r['delta_space_f1'])<=1e-8 for r in feedback)} for cohort in f.cohort.unique()}
    dump(ROOT/'results/v5/summary.json',facts);print(json.dumps(facts,indent=2))
    dump(ROOT/'results/v5/failure_audit.json',failure_traces)
    revision_rows=[]
    for row in geometry:
        old=ROOT/'experiments/v5/matrix'/row['id']/row['method']/'result.json'
        if row['method'] in ['RAEK-V5','Without-Dependency','Without-Topology','Without-Refinement','Scheduler-Forward','Repeated-Recovery'] and old.exists():
            r0=load(old);a=row.get('space_f1');b=r0.get('metrics',{}).get('space_f1');revision_rows.append({'id':row['id'],'case_id':row['case_id'],'method':row['method'],'r0_status':r0['status'],'r3_status':row['status'],'r0_space_f1':b,'r3_space_f1':a,'delta':a-b if a is not None and b is not None else None})
    write('revision_r0_r3_comparison',revision_rows)
    comparison=[]
    for row in geometry:
        old=ROOT/'experiments/v5_r2/matrix'/row['id']/row['method']/'result.json'
        if row.get('operation_count') is not None and old.exists():
            r2=load(old);a=row.get('space_f1');b=r2.get('metrics',{}).get('space_f1')
            comparison.append({'id':row['id'],'case_id':row['case_id'],'method':row['method'],'r2_status':r2['status'],'r3_status':row['status'],'r2_space_f1':b,'r3_space_f1':a,'space_f1_delta':a-b if a is not None and b is not None else None,'operation_count_delta':row['operation_count']-r2.get('operation_count',0),'new_candidate_delta':row['new_candidates']-r2.get('new_candidates',0)})
    write('revision_r2_r3_comparison',comparison)
if __name__=='__main__':main()
