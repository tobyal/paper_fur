#!/usr/bin/env python3
"""Measured condition means, building macro means, paired statistics and failure counts."""
import sys,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np,pandas as pd
from fur.io import load,dump,read_geo

OUT=ROOT/'results/v4/tables';OUT.mkdir(parents=True,exist_ok=True)
GEOMETRY=['space_f1','space_precision','space_recall','mean_matched_iou','wall_surface_f1','new_wall_precision','missing_wall_recall','false_added_wall_area_m2','adjacency_f1','boundary_1lsb_area_f1','shared_2lsb_area_f1','boundary_element_accuracy','opening_host_accuracy','aligned_graph_similarity','geometry_constraint_violation_rate','area_relative_error','volume_relative_error','split_reference_spaces','merged_prediction_spaces','omitted_reference_spaces','inference_seconds','wall_seconds','peak_rss_mb','candidate_count','cell_count','hypothesis_count','v4_changed_levels']

def write(name,rows,json_also=False):
    f=rows if isinstance(rows,pd.DataFrame) else pd.DataFrame(rows);f.to_csv(OUT/(name+'.csv'),index=False)
    if json_also:dump(OUT/(name+'.json'),__import__('json').loads(f.to_json(orient='records')))
    return f

def grouped(f,by,metrics):
    rows=[]
    if f.empty:return pd.DataFrame()
    for keys,g in f.groupby(by,dropna=False,sort=True):
        if not isinstance(keys,tuple):keys=(keys,)
        r=dict(zip(by,keys));r.update(conditions=len(g),buildings=g.case_id.nunique())
        if 'status' in g:r.update(ok=int((g.status=='ok').sum()),failed=int((g.status!='ok').sum()))
        for m in metrics:
            if m not in g:continue
            values=pd.to_numeric(g[m],errors='coerce');r[m]=float(values.mean()) if values.notna().any() else None;r[m+'_n']=int(values.notna().sum())
            bg=pd.DataFrame({'case_id':g.case_id,'value':values}).groupby('case_id').value.mean().dropna();r[m+'_building_macro']=float(bg.mean()) if len(bg) else None;r[m+'_buildings_n']=len(bg)
        if 'space_f1' in g:
            v=pd.to_numeric(g.space_f1,errors='coerce').fillna(0)
            if 'status' in g:v=v.where(g.status=='ok',0)
            r['space_f1_failure_as_zero']=float(v.mean())
        rows.append(r)
    return pd.DataFrame(rows)

def bootstrap(f,method,baseline,metric,by,scope):
    needed=list(dict.fromkeys(by+['case_id',metric]));a=f[f.method==method][needed];b=f[f.method==baseline][by+[metric]];pairs=a.merge(b,on=by,suffixes=('_new','_base')).dropna(subset=[metric+'_new',metric+'_base'])
    delta=pairs.assign(delta=pairs[metric+'_new']-pairs[metric+'_base']).groupby('case_id').delta.mean().to_numpy()
    if not len(delta):return None
    rng=np.random.default_rng(41);samples=np.array([rng.choice(delta,size=len(delta),replace=True).mean() for _ in range(2000)])
    return {'scope':scope,'method':method,'baseline':baseline,'metric':metric,'paired_conditions':len(pairs),'buildings':len(delta),'mean_building_delta':float(delta.mean()),'ci_low':float(np.quantile(samples,.025)),'ci_high':float(np.quantile(samples,.975))}

def main():
    inputs={j['id']:j for j in load(ROOT/'configs/v4/inputs.json') if j['formal']};rows=[];pools=[];overlaps=[];oracles=[];classification=[];feature_spatial=[];calibration=[];risk=[];pr=[];terms=[];counter=[];information=[];fixed=[]
    for identifier,j in inputs.items():
        folder=ROOT/'experiments/v4/matrix'/identifier;base={k:j[k] for k in ['id','case_id','split','variant','condition','defect','location','severity']}
        for file in sorted(folder.glob('*/result.json')):
            r=load(file);record={**base,'method':r['method'],'status':r['status'],**{k:v for k,v in r.get('metrics',{}).items() if k!='matching'},
                **{k:r.get(k) for k in ['candidate_count','cell_count','hypothesis_count','inference_seconds','wall_seconds','peak_rss_mb','v4_changed_levels','error']},
                'geometry_available':'space_f1' in r.get('metrics',{}),'engineering_complete':r['status']=='ok'}
            if r['status']=='empty_or_boundary_failed':
                inference=load(file.parent/'inference.json');record['error']=inference.get('engineering',{}).get('topology',{}).get('boundary_error','Empty spaces or missing engineering boundaries')
                record['failure_stage']='space reconstruction or engineering boundary conversion'
                # Retain spatial scores, but an empty boundary graph cannot earn
                # a vacuous perfect boundary coverage / zero violation rate.
                for key in ['boundary_coverage','uncovered_boundaries','geometry_constraint_violation_rate','boundary_element_accuracy']:record[key]=None
            rows.append(record)
        if (folder/'recoverability.json').exists():
            r=load(folder/'recoverability.json');pools += [{**base,**x} for x in r['sources']];overlaps += [{**base,**x} for x in r['overlaps']];fixed.append({**base,**r.get('fixed_exterior_geometry_metrics',{})})
        if (folder/'candidate_evaluation.json').exists():
            r=load(folder/'candidate_evaluation.json')
            for x in r['oracles']:oracles.append({**base,'method':x['method'],**{k:v for k,v in x['metrics'].items() if k!='matching'}})
            for x in r['classification']:
                common={**base,'model':x['model']};area=sum(b['area_m2'] for b in x['calibration'])
                ece=sum(b['area_m2']*abs(b['mean_probability']-b['positive_fraction']) for b in x['calibration'])/area if area else None
                classification.append({**common,**x['metrics'],'area_ece':ece})
                calibration += [{**common,**v} for v in x['calibration']];risk += [{**common,**v} for v in x['risk_coverage']];pr += [{**common,**v} for v in x['precision_recall']]
            for x in r['feature_spatial']:feature_spatial.append({**base,'model':x['model'],**{k:v for k,v in x['metrics'].items() if k!='matching'}})
        if (folder/'constraint_diagnostics.json').exists():
            r=load(folder/'constraint_diagnostics.json');terms += [{**base,**x} for x in r['terms']]
            counter += [{**base,**{k:v for k,v in x.items() if k not in ['selected','metrics']},**x['metrics']} for x in r['counterfactuals']]
        audit=load(ROOT/'data/v4/geometry_audits'/(identifier+'.json'))
        information.append({**base,'horizontal_faces_before':sum(r['faces'] for r in audit['before']),'horizontal_faces_after':sum(r['faces'] for r in audit['after']),
            'seams_before_m':sum(r['internal_seam_length_m'] for r in audit['before']),'seams_after_m':sum(r['internal_seam_length_m'] for r in audit['after']),
            'horizontal_area_before_m2':sum(r['union_area_m2'] for r in audit['before']),'horizontal_area_after_m2':sum(r['union_area_m2'] for r in audit['after']),
            'symmetric_difference_m2':sum(r['symmetric_difference_m2'] for r in audit['plane_differences']),'nonhorizontal_unchanged':audit['nonhorizontal_unchanged'],'explicit_information_changes':len(audit['changes'])})
    frame=write('geometry_cases',rows);write('geometry_overall',grouped(frame,['split','condition','method'],GEOMETRY),True);write('geometry_by_defect',grouped(frame,['split','condition','variant','method'],GEOMETRY),True)
    write('geometry_core',grouped(frame,['split','method'],GEOMETRY),True);write('clean_preservation',grouped(frame[frame.variant=='clean'],['split','condition','method'],GEOMETRY),True)
    pool=write('candidate_pool_cases',pools);write('candidate_pools',grouped(pool,['split','condition','source'],['coverage','exclusive_coverage','candidates','candidate_area_m2','false_candidate_area_m2','missing_wall_area_m2','covered_wall_area_m2']),True)
    overlap=write('source_overlap_cases',overlaps);write('source_overlaps',grouped(overlap,['split','condition','source_a','source_b'],['shared_covered_area_m2']),True)
    oracle=write('oracle_cases',oracles);write('oracles',grouped(oracle,['split','condition','method'],GEOMETRY),True);write('fixed_exterior_cases',fixed)
    clf=write('classifier_cases',classification);write('classifiers',grouped(clf,['split','condition','model'],[c for c in clf if c.startswith(('area_','count_','high_confidence','probability_08','low_confidence','ambiguous'))]+['candidates','labelled','excluded_partial']),True)
    fs=write('feature_spatial_cases',feature_spatial);write('feature_spatial',grouped(fs,['split','condition','model'],GEOMETRY),True)
    for name,data,by,metrics in [('calibration',calibration,['split','condition','model','bin_start'],['count','area_m2','mean_probability','positive_fraction']),
                                ('risk_coverage',risk,['split','condition','model','margin'],['accepted_count','count_coverage','area_coverage','area_risk']),
                                ('precision_recall',pr,['split','condition','model','threshold'],['precision','recall','f1','brier','accuracy'])]:
        write(name,grouped(pd.DataFrame(data),by,metrics),True)
    term=write('constraint_term_cases',terms);write('constraint_terms',grouped(term,['split','condition','term'],['n','minimum','maximum','mean','std','nonzero']),True)
    cf=write('constraint_counterfactual_cases',counter);write('constraint_counterfactuals',grouped(cf,['split','condition','method'],['space_f1','adjacency_f1','area_relative_error','changed_from_control','changed_from_full']),True)
    info=write('information_cases',information);write('information',grouped(info,['split','condition'],[c for c in info if c.startswith(('horizontal_','seams_','symmetric_'))]+['nonhorizontal_unchanged','explicit_information_changes']),True)
    paired=[];test=frame[frame.split=='test']
    for condition in ['all']+sorted(test.condition.unique()):
        f=test if condition=='all' else test[test.condition==condition]
        for method,baseline in [('GEKR-V3','GeometryEvidence'),('GEKR-V3','Classifier-Cell'),('GEKR-Adapted','V4-Classifier-Cell'),('GEKR-V4','GEKR-Adapted'),('Full-V4','GEKR-V3'),('Full-V4','GEKR-V4')]:
            for metric in ['space_f1','wall_surface_f1','adjacency_f1']:
                r=bootstrap(f,method,baseline,metric,['id'],'historical '+condition)
                if r:paired.append(r)
    write('paired_building_bootstrap',paired,True)
    energy=[]
    for file in sorted((ROOT/'experiments/v4/energy').glob('*/result.json')):
        r=load(file);p=r.get('performance',{});record={k:r.get(k) for k in ['id','regime','condition','variant','case_id','method','experiment','status','seconds','error']}
        record.update({k:p.get(k) for k in ['hours','heating_kwh','cooling_kwh','runtime_seconds','source_directory','cache_hit','warnings','severe_errors','fatal_errors']})
        if r['status']!='ok' and p.get('source_directory'):
            err=Path(p['source_directory'])/'eplusout.err'
            if err.exists():
                relevant=[line.strip() for line in err.read_text(errors='replace').splitlines() if '** Severe' in line or '**  Fatal' in line]
                record['error']=' | '.join(relevant[:3]+relevant[-2:])[:1400]
            record['failure_stage']='EnergyPlus execution'
        elif r['status']!='ok':record['failure_stage']='geometry lookup or KG export or process timeout'
        for channel,values in r.get('energy_comparison',{}).items():record.update({channel+'_'+k:v for k,v in values.items()})
        record.update(r.get('crosswalk',{}));energy.append(record)
    if energy:
        ef=write('energy_cases',energy);expanded=[]
        for r in energy:
            for scope in (r['experiment'] or 'unknown').split(';'):expanded.append({**r,'experiment':scope})
        e=pd.DataFrame(expanded);metrics=[c for c in e if c.startswith(('heating_','cooling_'))]+['runtime_seconds','split_reference_zones','merged_prediction_zones','uncovered_reference_zones']
        write('energy',grouped(e,['experiment','regime','condition','method'],metrics),True)
        ep=[]
        for experiment,g in e[e.status=='ok'].groupby('experiment'):
            for regime,gr in g.groupby('regime'):
                for method,baseline in [('GEKR-V3','GeometryEvidence'),('GEKR-V3','Classifier-Cell'),('GEKR-V3','NoFeedback'),('Full-V4','GEKR-V3'),('Full-V4','V4-Evidence')]:
                    for metric in ['heating_building_relative_error','cooling_building_relative_error','heating_crosswalk_annual_zone_nmae','cooling_crosswalk_annual_zone_nmae']:
                        if metric not in gr:continue
                        r=bootstrap(gr,method,baseline,metric,['case_id','variant','condition'],experiment+' '+regime)
                        if r:ep.append(r)
        write('energy_paired_bootstrap',ep,True)
        diagnostic=ROOT/'results/v4/hypothesis_diagnostics.json'
        if diagnostic.exists():
            h=pd.DataFrame([{**{k:r[k] for k in ['case_id','rank','storey','z0','energy_gap','score']},'method':'Hypothesis-'+str(r['rank']),
                             'space_f1':r['metrics']['space_f1'],'adjacency_f1':r['metrics']['adjacency_f1']} for r in load(diagnostic)])
            if not h.empty:
                hf=ef[ef.experiment=='hypotheses'].merge(h,on=['case_id','method']);write('hypothesis_energy_cases',hf)
                ranges=[]
                for (case,regime),group in hf.groupby(['case_id','regime']):
                    valid=group[group.status=='ok'];row={'case_id':case,'regime':regime,'hypotheses':len(group),'ok':len(valid),'failed':len(group)-len(valid)}
                    for channel in ['heating','cooling']:
                        values=valid[channel+'_kwh'];row.update({channel+'_minimum_kwh':values.min() if len(values) else None,channel+'_maximum_kwh':values.max() if len(values) else None,
                                                               channel+'_range_kwh':values.max()-values.min() if len(values) else None})
                    ranges.append(row)
                write('hypothesis_energy_ranges',ranges,True)
    exterior=[]
    for file in sorted((ROOT/'experiments/v4/exterior').glob('*/result.json')):
        r=load(file);j=inputs[r['id']]
        for x in r['rows']:
            fixed_file=file.parent/x['policy']/'fixed_exterior_metrics.json';prepared=file.parent/x['policy']/'prepared.json';fixed_metrics={}
            if prepared.exists():
                if fixed_file.exists():fixed_metrics=load(fixed_file)
                else:
                    from fur_v2.evaluation.geometry import geometry_metrics
                    fixed_metrics=geometry_metrics(load(prepared)['faces'],read_geo(ROOT/j['path']),read_geo(ROOT/j['clean']));dump(fixed_file,fixed_metrics)
            exterior.append({**{k:r[k] for k in ['id','case_id','split','condition','variant']},'method':x['policy'],'status':x['status'],**{k:v for k,v in x.get('metrics',{}).items() if k!='matching'},**{'fixed_'+k:v for k,v in fixed_metrics.items()}})
    ex=write('exterior_cases',exterior);write('exterior',grouped(ex,['split','condition','variant','method'],GEOMETRY+['fixed_false_added_wall_area_m2','fixed_new_wall_precision','fixed_missing_wall_recall','fixed_wall_surface_f1']),True)
    dump(ROOT/'results/v4/summary.json',{'planned_conditions':len(inputs),'geometry_conditions':frame.id.nunique(),'geometry_results':len(frame),'geometry_status':dict(collections.Counter(frame.status)),
        'candidate_conditions':oracle.id.nunique(),'oracle_results':len(oracle),'classifier_case_results':len(clf),'feature_spatial_results':len(fs),'constraint_conditions':cf.id.nunique(),
        'energy_conditions':len(energy),'energy_status':dict(collections.Counter(r['status'] for r in energy)),'exterior_conditions':ex.id.nunique(),'exterior_status':dict(collections.Counter(ex.status))})
    dump(ROOT/'results/v4/failures.json',{'geometry':[r for r in rows if r['status']!='ok'],'energy':[r for r in energy if r['status']!='ok']});print(load(ROOT/'results/v4/summary.json'),flush=True)
if __name__=='__main__':main()
