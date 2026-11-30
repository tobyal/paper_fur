#!/usr/bin/env python3
"""Compact, auditable tables from server-resident condition artifacts."""
import sys,json,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np
import pandas as pd
from fur.io import load,dump
from analysis_helpers import feedback_changes

METRICS=['space_f1','mean_matched_iou','wall_surface_f1','missing_wall_recall','false_added_wall_area_m2',
         'adjacency_f1','boundary_1lsb_area_f1','shared_2lsb_area_f1','boundary_element_accuracy','opening_host_accuracy',
         'aligned_graph_similarity','geometry_constraint_violation_rate','area_relative_error','volume_relative_error',
         'split_reference_spaces','merged_prediction_spaces','omitted_reference_spaces']

def write_table(name,frame):
    folder=ROOT/'results/v3/tables';folder.mkdir(parents=True,exist_ok=True)
    frame.to_csv(folder/(name+'.csv'),index=False)
    dump(folder/(name+'.json'),json.loads(frame.to_json(orient='records')))

def grouped(frame,by,metrics):
    records=[]
    for keys,group in frame.groupby(by,dropna=False,sort=True):
        if not isinstance(keys,tuple):keys=(keys,)
        record=dict(zip(by,keys));record['conditions']=len(group);record['buildings']=group.case_id.nunique() if 'case_id' in group else None
        if 'status' in group:record['ok']=int((group.status=='ok').sum());record['failures']=int((group.status!='ok').sum())
        for metric in metrics:
            if metric in group:
                x=pd.to_numeric(group[metric],errors='coerce').dropna();record[metric]=float(x.mean()) if len(x) else None;record[metric+'_n']=len(x)
        if 'space_f1' in group:record['space_f1_failure_as_zero']=float(group.space_f1.fillna(0).mean())
        records.append(record)
    return pd.DataFrame(records)

def main():
    inputs={j['id']:j for j in load(ROOT/'configs/v3/inputs.json')};records=[];pools=[];selections=[];uncertainty=[]
    model=load(ROOT/'configs/v3/evidence_model.json')
    write_table('evidence_coefficients',pd.DataFrame({'feature':model['features'],'coefficient_standardized':model['coef'],'training_mean':model['mean'],'training_scale':model['scale']}))
    for folder in sorted((ROOT/'experiments/v3/matrix').iterdir()):
        if not folder.is_dir() or folder.name not in inputs:continue
        job=inputs[folder.name];base={k:job[k] for k in ['id','case_id','variant','split','defect','location','severity']}
        for file in sorted(folder.glob('*/result.json')):
            r=load(file);m=r.get('metrics',{});record={**base,'method':r['method'],'status':r['status'],**{k:v for k,v in m.items() if k!='matching'}}
            for k in ['inference_seconds','preparation_seconds','arrangement_seconds','candidate_count','cell_count','hypothesis_count','feedback_changed_levels','wall_seconds','peak_rss_mb','error','boundary_error']:
                record[k]=r.get(k)
            source=r.get('reuse') or {};record['original_v1_pipeline_seconds']=source.get('original_pipeline_seconds');record['reuse_kind']=source.get('kind');records.append(record)
            if r['method']=='GEKR' and (folder/'GEKR/inference.json').exists():
                inferred=load(folder/'GEKR/inference.json');prepared=load(ROOT/'experiments/v3/prepared'/job['id']/'prepared.json')
                record['provisional_choice_changed_levels']=record.get('feedback_changed_levels')
                record['feedback_changed_levels']=len(feedback_changes(inferred['inference']['levels'],prepared['candidates']))
        if (folder/'candidate_comparison.json').exists():
            comparison=load(folder/'candidate_comparison.json')
            for r in comparison['pools']:pools.append({**base,**r})
            for r in comparison['selection']:selections.append({**base,'method':r['method'],'seconds':r['seconds'],'selected_count':len(r['selected']),**{k:v for k,v in r['metrics'].items() if k!='matching'}})
            prep=load(ROOT/'experiments/v3/prepared'/job['id']/'prepared.json');p=np.asarray(comparison['probabilities']);y=np.asarray(comparison['labels'])>=.9
            weights=np.array([c['length']*(c['z1']-c['z0']) for c in prep['candidates']]);ambiguous=(p>=.35)&(p<=.65)
            for i,(prob,label,w) in enumerate(zip(p,y,weights)):
                uncertainty.append({**base,'candidate_id':i,'probability':float(prob),'label':int(label),'area':w,'uncertain':bool(ambiguous[i])})
    frame=pd.DataFrame(records);write_table('case_metrics',frame)
    for name,subset,by in [('overall',frame,['split','method']),('defects',frame,['split','defect','location','severity','method']),
                           ('core_all',frame,['method']),('ablation',frame[(frame['variant']=='clean')|((frame.defect=='missing')&(frame.severity==3))],['split','method'])]:
        write_table(name,grouped(subset,by,METRICS+['inference_seconds','preparation_seconds','arrangement_seconds','candidate_count','cell_count','hypothesis_count','feedback_changed_levels','peak_rss_mb','original_v1_pipeline_seconds']))
    if pools:
        pf=pd.DataFrame(pools);write_table('candidate_pool_cases',pf)
        write_table('candidate_pools',grouped(pf,['split','pool'],['candidates','pool_area_m2','false_candidate_area_m2','candidate_coverage','missing_interior_area_m2','covered_missing_interior_area_m2']))
    if selections:
        sf=pd.DataFrame(selections);write_table('candidate_selection_cases',sf)
        write_table('candidate_selection',grouped(sf,['split','method'],METRICS+['new_wall_precision','wall_precision','wall_recall','seconds','selected_count']))
    if uncertainty:
        uf=pd.DataFrame(uncertainty);calibration=[];totals=[]
        for split,g in uf.groupby('split'):
            w=g.area.to_numpy();p=g.probability.to_numpy();y=g.label.to_numpy();amb=g.uncertain.to_numpy();den=max(w.sum(),1e-12)
            totals.append({'split':split,'candidates':len(g),'uncertain_count':int(amb.sum()),'uncertain_area_fraction':float(w[amb].sum()/den),
                           'brier_area_weighted':float((w*(p-y)**2).sum()/den),'confident_error_area_fraction':float(w[(~amb)&((p>=.5)!=y)].sum()/den)})
            for lo in np.arange(0,1,.1):
                mask=(p>=lo)&(p<lo+.1 if lo<.9 else p<=1)
                if mask.any():calibration.append({'split':split,'bin_start':float(lo),'candidates':int(mask.sum()),'area':float(w[mask].sum()),'mean_probability':float(np.average(p[mask],weights=w[mask])),'positive_fraction':float(np.average(y[mask],weights=w[mask]))})
        write_table('uncertainty',pd.DataFrame(totals));write_table('calibration',pd.DataFrame(calibration))
    # Paired building bootstrap: conditions stay clustered within their building.
    paired=[];rng=np.random.default_rng(31);test=frame[frame.split=='test']
    for baseline in ['CCR-Full','Geometry','Ours-V1','V2-C','V2-F','GeometryEvidence','GeometryCell','GeometryRelations','NoPreservation','NoFeedback']:
        for metric in ['space_f1','wall_surface_f1','adjacency_f1','area_relative_error']:
            a=test[test.method=='GEKR'][['id','case_id',metric]];b=test[test.method==baseline][['id',metric]]
            pair=a.merge(b,on='id',suffixes=('_v3','_base')).dropna();d=pair.assign(delta=pair[metric+'_v3']-pair[metric+'_base']).groupby('case_id').delta.mean().to_numpy()
            if len(d):
                boot=np.array([rng.choice(d,size=len(d),replace=True).mean() for _ in range(2000)])
                paired.append({'baseline':baseline,'metric':metric,'paired_conditions':len(pair),'buildings':len(d),'mean_building_delta':float(d.mean()),'ci_low':float(np.quantile(boot,.025)),'ci_high':float(np.quantile(boot,.975))})
    write_table('paired_building_bootstrap',pd.DataFrame(paired))
    energy=[]
    for file in sorted((ROOT/'experiments/v3/energy').glob('*/result.json')):
        r=load(file);e={k:r.get(k) for k in ['id','case_id','variant','regime','method','status','error','seconds']};performance=r.get('performance',{})
        for k in ['hours','heating_kwh','cooling_kwh','runtime_seconds','warnings','severe_errors','fatal_errors','source_directory','cache_hit']:e[k]=performance.get(k)
        for channel,values in r.get('energy_comparison',{}).items():
            for key,value in values.items():e[channel+'_'+key]=value
        e.update(r.get('crosswalk',{}));energy.append(e)
    if energy:
        ef=pd.DataFrame(energy);write_table('energy_cases',ef)
        cols=[c for c in ef if c.startswith(('heating_','cooling_')) or c in ['seconds','runtime_seconds','split_reference_zones','merged_prediction_zones','uncovered_reference_zones']]
        write_table('energy',grouped(ef,['regime','method'],cols))
        energy_paired=[]
        for regime in ['uniform','differential']:
            group=ef[(ef.regime==regime)&(ef.status=='ok')]
            for baseline in ['Ours-V1','V2-C','V2-F']:
                for metric in ['heating_building_relative_error','heating_crosswalk_annual_zone_nmae','cooling_building_relative_error','cooling_crosswalk_annual_zone_nmae']:
                    a=group[group.method=='GEKR'][['case_id','variant',metric]];b=group[group.method==baseline][['case_id','variant',metric]]
                    pair=a.merge(b,on=['case_id','variant'],suffixes=('_v3','_base')).dropna();d=pair.assign(delta=pair[metric+'_v3']-pair[metric+'_base']).groupby('case_id').delta.mean().to_numpy()
                    if len(d):
                        boot=np.array([rng.choice(d,size=len(d),replace=True).mean() for _ in range(2000)])
                        energy_paired.append({'regime':regime,'baseline':baseline,'metric':metric,'paired_conditions':len(pair),'buildings':len(d),'mean_building_delta':float(d.mean()),'ci_low':float(np.quantile(boot,.025)),'ci_high':float(np.quantile(boot,.975))})
        write_table('energy_paired_bootstrap',pd.DataFrame(energy_paired))
    failures=[{k:r.get(k) for k in ['id','case_id','variant','method','status','error','boundary_error']} for r in records if r['status']!='ok']
    dump(ROOT/'results/v3/failures.json',failures)
    dump(ROOT/'results/v3/summary.json',{'geometry_results':len(records),'geometry_status':dict(collections.Counter(r['status'] for r in records)),
        'conditions_with_results':len({r['id'] for r in records}),'pool_conditions':len({r['id'] for r in pools}),
        'energy_conditions':len(energy),'energy_status':dict(collections.Counter(r['status'] for r in energy))})
    print(load(ROOT/'results/v3/summary.json'))

if __name__=='__main__':main()
