#!/usr/bin/env python3
"""Compact measured tables; failed jobs remain explicit and penalized scores labeled."""
import sys,json,collections,argparse
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump

PHASES=['development','historical','learning_benchmark','raw_m3_benchmark']

def macro_table(frame,keys,metrics):
    if frame.empty:return pd.DataFrame()
    counts=frame.groupby(keys,dropna=False).agg(jobs=('status','size'),successes=('ok','sum'),buildings=('case_id','nunique')).reset_index()
    available=[m for m in metrics if m in frame]
    values=frame.groupby(keys+['case_id'],dropna=False)[available].mean().groupby(keys,dropna=False).mean().reset_index()
    return counts.merge(values,on=keys)

def save_table(name,frame):
    folder=ROOT/'results/v2/tables';folder.mkdir(parents=True,exist_ok=True);frame.to_csv(folder/(name+'.csv'),index=False)
    dump(folder/(name+'.json'),json.loads(frame.to_json(orient='records')))

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--final',action='store_true');a=parser.parse_args();records=[];registry=[]
    for phase in PHASES:
        manifest=ROOT/f'configs/v2/{phase}_manifest.json'
        planned=load(manifest) if manifest.exists() else []
        completed=[]
        for file in sorted((ROOT/'experiments/v2'/phase).glob('*/result.json')):
            result=load(file);job=result['job'];metrics=result.get('metrics',{});geometry=result.get('geometry_metrics',{})
            row={k:job.get(k) for k in ['case_id','split','variant','defect','location','severity','scope']}
            row.update(phase=phase,label=job['id'].split('__')[-1],status=result['status'],ok=int(result['status']=='ok'),seconds=result.get('wall_seconds'),result=str(file.relative_to(ROOT)),code_sha256=result.get('code_sha256'))
            row.update({m:job['config'].get(m,{}).get('method') for m in ['m1','m2','m3','m4']})
            row.update({k:v for k,v in metrics.items() if isinstance(v,(float,int)) or v is None});row.update(geometry)
            row['effective_space_f1']=metrics.get('space_f1',0.) if row['ok'] else 0.
            row['effective_adjacency_f1']=metrics.get('adjacency_f1',0.) if row['ok'] else 0.
            records.append(row);completed.append(result)
        registry.append({'experiment_id':phase,'planned':len(planned),'completed':len(completed),'status_counts':dict(collections.Counter(r['status'] for r in completed)),
                         'manifest':str(manifest.relative_to(ROOT)),'results':f'experiments/v2/{phase}'})
        if a.final and (not planned or len(completed)!=len(planned)):raise RuntimeError('Incomplete matrix '+phase)
    frame=pd.DataFrame(records);save_table('case_metrics',frame)
    common=['effective_space_f1','effective_adjacency_f1','area_relative_error','volume_relative_error','boundary_1lsb_area_f1','shared_2lsb_area_f1','seconds']
    save_table('m1',macro_table(frame[frame.label.str.startswith('M1_') & frame.defect.isin(['gaps','displacement'])],['split','m1'],common+['wall_surface_f1','wall_distance_mean_m','wall_direction_error_deg','connected_endpoint_fraction']))
    save_table('m2',macro_table(frame[frame.label.str.startswith('M2_') & (frame.defect=='missing')],['split','m2','location'],common+['missing_wall_recall','new_wall_precision','false_added_wall_area_m2']))
    save_table('m3_repaired',macro_table(frame[frame.label.str.startswith('M3_')],['split','m3'],common))
    save_table('m3_raw',macro_table(frame[frame.phase.isin(['learning_benchmark','raw_m3_benchmark'])],['split','m3','location'],common))
    save_table('joint',macro_table(frame[frame.label.str.startswith('joint_')],['split','m1','m2','m3'],common))
    save_table('failures',frame[frame.status!='ok'])
    boundary=ROOT/'results/v2/boundary_transform_results.json'
    if boundary.exists():
        rows=[]
        for r in load(boundary):rows.append({k:r.get(k) for k in ['case_id','split','method','input_scope','status','seconds']}|{k:v for k,v in r.get('metrics',{}).items() if isinstance(v,(int,float))}|r.get('audit',{}))
        save_table('m4_cases',pd.DataFrame(rows))
    kgrows=[]
    for file,method in [('ultra_results.json','ultra'),('knowledge_baselines.json',None)]:
        path=ROOT/'results/v2'/file
        if not path.exists():continue
        for r in load(path)['results']:
            for rel,metrics in r['relations'].items():kgrows.append({'case_id':r['case_id'],'split':r['split'],'method':method or r['method'],'relation':rel,**metrics})
    if kgrows:
        kf=pd.DataFrame(kgrows);save_table('m5_cases',kf)
        aggregated=kf.groupby(['split','method','relation']).agg(buildings=('case_id','nunique'),queries=('queries','sum'),mrr=('mrr','mean'),hits1=('hits1','mean'),hits10=('hits10','mean'),f1_top1=('f1_top1','mean')).reset_index();save_table('m5',aggregated)
    energy=ROOT/'results/v2/full_pipeline_results.json'
    if energy.exists():
        rows=[]
        for r in load(energy):
            base={k:r.get(k) for k in ['case_id','variant','pipeline_id','status','defect','location','seconds','comparison_error']}
            base['ok']=int(r.get('performance',{}).get('status')=='ok');base.update(r.get('zone_matching',{}))
            base.update({'geometry_'+k:v for k,v in r.get('geometry_metrics',{}).items() if isinstance(v,(float,int))})
            base['failure_stage']=r.get('failure_stage');base['boundary_error']=r.get('boundary_audit',{}).get('boundary_error')
            base['explicit_boundaries']=r.get('explicit_boundaries');base['window_patches']=r.get('window_patches')
            for channel,metrics in r.get('energy_comparison',{}).items():base.update({channel+'_'+k:v for k,v in metrics.items()})
            rows.append(base)
        ef=pd.DataFrame(rows);save_table('energy_cases',ef)
        numeric=[c for c in ef if c.startswith(('heating_','cooling_','geometry_')) or c.startswith('unmatched_')]
        aggregated=macro_table(ef,['pipeline_id'],numeric)
        successful=ef[ef.ok==1].groupby('pipeline_id').case_id.nunique().rename('successful_buildings')
        compared=ef[ef['heating_building_relative_error'].notna()].groupby('pipeline_id').agg(compared_conditions=('case_id','size'),compared_buildings=('case_id','nunique'))
        aggregated=aggregated.merge(successful,on='pipeline_id',how='left').merge(compared,on='pipeline_id',how='left')
        for column in ['successful_buildings','compared_conditions','compared_buildings']:aggregated[column]=aggregated[column].fillna(0).astype(int)
        save_table('energy',aggregated)
    for name in ['boundary_transform_results','ultra_results','native_export_results','legacy_energy_results','full_pipeline_results']:
        file=ROOT/f'results/v2/{name}.json';registry.append({'experiment_id':name,'available':file.exists(),'results':str(file.relative_to(ROOT))})
        if a.final and not file.exists():raise RuntimeError('Missing experiment result '+name)
        if a.final and name=='full_pipeline_results' and any(r['status']=='not_completed' for r in load(file)):raise RuntimeError('Unfinished energy conditions')
    dump(ROOT/'results/v2/experiment_registry.json',registry)
    counts={str(k):int(v) for k,v in frame.status.value_counts().items()}
    dump(ROOT/'results/v2/summary.json',{'complete':a.final,'formal_geometry_jobs':len(records),'status_counts':counts,'buildings':int(frame.case_id.nunique()),
        'matrix_registry':registry,'aggregation':'Geometry tables average conditions within each building, then buildings. Failure-penalized F1 uses zero for failed jobs; other metrics are conditional on successful outputs. KG tables average building-level metrics; query counts retained.'})
    print(json.dumps({'formal_jobs':len(records),'status':counts}),flush=True)

if __name__=='__main__':main()
