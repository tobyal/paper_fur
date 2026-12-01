"""Compact measured summaries, building statistics and evaluation-only oracles."""
import collections,copy,numpy as np
from shapely.ops import unary_union
from common import ROOT,load,dump,write_csv
from paired_statistics import paired,macro
from fur.io import read_geo
from fur_v2.evaluation.geometry import wall_groups
from fur_v3.candidates import line

METRICS=['space_f1','wall_surface_f1','adjacency_f1','mean_matched_iou','false_added_wall_area_m2','missing_wall_recall','boundary_1lsb_area_f1','shared_2lsb_area_f1','boundary_element_accuracy','opening_host_accuracy','split_reference_spaces','merged_prediction_spaces']

def grouped(rows,keys,metric_paths):
    groups=collections.defaultdict(list)
    for r in rows:groups[tuple(r.get(k) for k in keys)].append(r)
    zero_on_failure={'metrics.space_f1','metrics.wall_surface_f1','metrics.adjacency_f1','space_f1','wall_surface_f1','adjacency_f1'}
    return [{**dict(zip(keys,values)),'planned':len(rr),'buildings':len({r['case_id'] for r in rr}),'successful':sum(r.get('status','ok')=='ok' for r in rr),**{path:macro(rr,path,failed_zero=path in zero_on_failure) for path in metric_paths}} for values,rr in sorted(groups.items(),key=lambda x:str(x[0]))]

def revision_analysis(rows,suite):
    proposals=[];oracle=[];diffs=[];replays=[];physical_removals=[];jobs={}
    for name in ['configs/v6/learning_inputs.json','configs/v6/test_inputs.json','configs/v5_1/existing_inputs.json','configs/v5_1/test_inputs.json','configs/v5_1/identifiability_inputs.json']:
        if (ROOT/name).exists():jobs.update({j['id']:j for j in load(ROOT/name)})
    by={(r['id'],r['method']):r for r in rows}
    for r in rows:
        if r['method']!='V6-Selective' or r['status']!='ok':continue
        base=by.get((r['id'],'Frozen-V5.1'));direct=by.get((r['id'],'V6-Direct'));mixed=by.get((r['id'],'Mixed-domain-V5.1'));choices=[x for x in [base,direct,mixed,r] if x and x['status']=='ok' and x.get('metrics',{}).get('space_f1') is not None]
        if not choices:continue
        best=max(choices,key=lambda x:(x['metrics']['space_f1'],x['metrics']['wall_surface_f1']));pareto=[x['method'] for x in choices if not any(all(y['metrics'][k]>=x['metrics'][k]-1e-12 for k in ['space_f1','wall_surface_f1','adjacency_f1']) and any(y['metrics'][k]>x['metrics'][k]+1e-12 for k in ['space_f1','wall_surface_f1','adjacency_f1']) for y in choices)]
        oracle.append({'id':r['id'],'case_id':r['case_id'],'domain':r.get('domain'),'variant':r['variant'],'condition':r['condition'],'method':'Oracle-evaluation-only','status':'ok','chosen_method':best['method'],'metrics':best['metrics'],'pareto_methods':pareto,'policy':'whole-building lexicographic Space F1 then Wall F1; Pareto alternatives retained; never read by inference'})
        if base and base.get('metrics',{}).get('space_f1') is not None:diffs.append({'id':r['id'],'case_id':r['case_id'],'space_delta':r['metrics']['space_f1']-base['metrics']['space_f1'],'wall_delta':r['metrics']['wall_surface_f1']-base['metrics']['wall_surface_f1'],'commits':r.get('commits'),'retracted_walls':r.get('retracted_walls'),'classification':'improved' if r['metrics']['space_f1']>base['metrics']['space_f1']+1e-9 else 'degraded' if r['metrics']['space_f1']<base['metrics']['space_f1']-1e-9 else 'unchanged'})
        path=ROOT/r['inference_directory']/'proposal_evaluation.json'
        if not path.exists():continue
        pp=load(path);infer=load(ROOT/r['inference_directory']/'inference.json');tx={t['floor']:t for t in infer['transactions']};truth_lines={z:unary_union(gs) for z,gs in wall_groups(read_geo(ROOT/jobs[r['id']]['clean'])).items()} if r['id'] in jobs else {}
        for t in tx.values():
            if t['decision']!='Commit':continue
            true_area=false_area=0.
            for z,truth in truth_lines.items():
                before=unary_union([line(c) for c in t['walls_before'] if abs(c['z0']-z[0])<.025 and abs(c['z1']-z[1])<.025]);after=unary_union([line(c) for c in t['walls_after'] if abs(c['z0']-z[0])<.025 and abs(c['z1']-z[1])<.025]);removed=before.difference(after.buffer(.001,cap_style=2));true_area+=removed.intersection(truth.buffer(.03,cap_style=2)).length*(z[1]-z[0]);false_area+=removed.difference(truth.buffer(.03,cap_style=2)).length*(z[1]-z[0])
            physical_removals.append({'id':r['id'],'case_id':r['case_id'],'floor':t['floor'],'chosen':t['chosen'],'removed_true_wall_area_m2':true_area,'removed_false_inferred_wall_area_m2':false_area,'evaluation_only':True,'physical_union_difference_not_candidate_piece_count':True})
        for p in pp:
            if 'Hbase' in p.get('aliases',[]):continue
            proposals.append({'id':r['id'],'case_id':r['case_id'],**p,'space_wall_tradeoff':p['space_f1_delta']*p['wall_f1_delta']< -1e-15});h=next(h for h in tx[p['floor']]['alternatives'] if h['name']==p['hypothesis'])
            for policy,accepted in [('Always-Replace',True),('Necessary-Checks-Only',h['valid']),('Score-Only',h.get('gain_over_base',0)>.1),('V6-Selective',h['decision']=='Commit')]:replays.append({'id':r['id'],'case_id':r['case_id'],'floor':p['floor'],'hypothesis':p['hypothesis'],'before_sha256':p['same_before_sha256'],'policy':policy,'accepted':bool(accepted),'quality':p['quality'],'space_delta':p['space_f1_delta'],'wall_delta':p['wall_f1_delta'],'diagnostic_not_new_trajectory':True})
    proposal_summary=[]
    for policy in sorted({r['policy'] for r in replays}):
        for quality in ['beneficial','harmful','neutral']:
            rr=[r for r in replays if r['policy']==policy and r['quality']==quality];proposal_summary.append({'policy':policy,'quality':quality,'proposals':len(rr),'accepted':sum(r['accepted'] for r in rr),'acceptance_rate':sum(r['accepted'] for r in rr)/len(rr) if rr else None})
    dump(ROOT/f'results/v6/compact/{suite}_oracle.json',oracle);dump(ROOT/f'results/v6/compact/{suite}_revision.json',{'changes':diffs,'proposals':proposals,'physical_removals':physical_removals,'same_proposal_acceptance_replay':replays,'proposal_summary':proposal_summary,'unit_caution':'proposal rates are descriptive; proposals/floors are not independent buildings'});return oracle,proposal_summary

def main():
    out=ROOT/'results/v6/compact';out.mkdir(parents=True,exist_ok=True);bad={r['case_id'] for r in load(ROOT/'results/v6/reference_audit.json') if not r['reference_valid']};summary={}
    for suite in ['validation','independent','diagnostic','ablations','identifiability']:
        path=ROOT/f'results/v6/{suite}_matrix.json'
        if suite=='validation' and (ROOT/'results/v6/revalidation_matrix.json').exists():path=ROOT/'results/v6/revalidation_matrix.json'
        if not path.exists():continue
        rows=load(path);config=load(ROOT/'configs/v6/protocol.json');dedup={}
        for r in rows:
            if suite=='validation' and r['method'] not in ['Frozen-V5.1','Mixed-domain-V5.1'] and not (r['method']=='V6-Direct' and r['configuration']['kg_threshold']==config['kg_threshold']) and r['configuration']!=config:continue
            dedup[(r['id'],r['method'])]=r
        rows=list(dedup.values())
        for r in rows:
            r['pipeline_inference_seconds']=sum(dedup.get((r['id'],m),{}).get('inference_seconds',0.) for m in ['Frozen-V5.1','Mixed-domain-V5.1','V6-Direct','V6-Selective']) if r['method']=='V6-Selective' else r.get('inference_seconds')
        compact=[{k:v for k,v in r.items() if k not in ['traceback']} for r in rows];write_csv(out/(suite+'_cases.csv'),compact);dump(out/(suite+'_cases.json'),compact);scorable=[r for r in rows if r['case_id'] not in bad];oracle,prop=revision_analysis(scorable,suite);rr=scorable+oracle
        comparisons=[]
        for method in sorted({r['method'] for r in rr}-{'Frozen-V5.1'}):
            if any(r['method']=='Frozen-V5.1' for r in rr):comparisons += [paired(rr,method,'Frozen-V5.1','metrics.'+key) for key in ['space_f1','wall_surface_f1','adjacency_f1']]
        clean=[r for r in rr if r['variant']=='clean' and r['condition']=='H0'];summary[suite]={'planned':len(rows),'successful_inference':sum(r['status']=='ok' for r in rows),'reference_invalid_records':sum(r['case_id'] in bad for r in rows),'all_failures':[r for r in compact if r['status']!='ok'],'methods':grouped(rr,['method'],['metrics.'+m for m in METRICS]+['seconds','inference_seconds','pipeline_inference_seconds','operation_count','hypothesis_count','evidence_queries']),'by_domain':grouped(rr,['domain','method'],['metrics.'+m for m in METRICS]),'by_cohort':grouped(rr,['cohort','method'],['metrics.'+m for m in METRICS]),'by_condition':grouped(rr,['condition','variant','method'],['metrics.'+m for m in METRICS]),'clean':grouped(clean,['method'],['metrics.'+m for m in METRICS]),'paired':comparisons,'proposal_summary':prop}
    for name,keys,paths in [('same_pool',['domain','pool','threshold','method'],['metrics.'+k for k in METRICS]+['candidate_calibration.brier','candidate_calibration.ECE','candidate_calibration.AP']),('e4',['domain','condition','method'],['metrics.'+k for k in METRICS]+['mean_absolute_confidence_change','new_evidence']),('e5',['domain','method'],['metrics.'+k for k in METRICS]),('causal_diagnostics',['domain','factor','model','feature_protocol','engine'],METRICS)]:
        rows=load(ROOT/f'results/v6/{name}.json');valid=[r for r in rows if r['case_id'] not in bad];summary[name]=grouped(valid,keys,paths);cs=[{**{k:r.get(k) for k in ['id','case_id','domain','condition','variant','method','model','pool','threshold','factor','feature_protocol','engine','status','pool_sha256','selected_geometry_sha256','formal_changed','confidence_change_count','new_evidence','mean_absolute_confidence_change'] if k in r},**{k:r.get('metrics',r).get(k) for k in METRICS},**({'candidate_calibration':r['candidate_calibration']} if 'candidate_calibration' in r else {}),'reference_geometry_valid':r['case_id'] not in bad} for r in rows];write_csv(out/(name+'_cases.csv'),cs);dump(out/(name+'_summary.json'),summary[name])
    ep=ROOT/'results/v6/energy_matrix.json'
    if ep.exists():
        rows=load(ep);write_csv(out/'energy_cases.csv',[{k:v for k,v in r.items() if k not in ['traceback','export_audit','performance']} for r in rows]);energy=[]
        for (regime,method) in sorted({(r['regime'],r['method']) for r in rows}):
            rr=[r for r in rows if r['regime']==regime and r['method']==method];energy.append({'regime':regime,'method':method,'planned':len(rr),'semantic_valid':sum(r['semantic_valid'] for r in rr),'geometry_valid':sum(r['geometry_valid'] for r in rr),'idf_exported':sum(r['idf_exported'] for r in rr),'solver_success':sum(r['solver_status']=='ok' for r in rr),'comparisons':sum(r['comparison_status']=='ok' for r in rr),'cache_hits':sum(r['cache_hit'] for r in rr),**{channel+'.'+key:macro(rr,'energy_comparison.'+channel+'.'+key,False) for channel in ['heating','cooling'] for key in ['building_relative_error','crosswalk_annual_zone_nmae','crosswalk_hourly_zone_mae_kwh','crosswalk_hourly_zone_rmse_kwh','building_peak_hourly_kw_relative_error','crosswalk_peak_zone_mae_kw']}})
        ps=[]
        for regime in ['uniform','differential']:
            rr=[{**r,'id':r['input_id']} for r in rows if r['regime']==regime and r['method']!='Reference']
            for method in sorted({r['method'] for r in rr}-{'Frozen-V5.1'}):
                for channel in ['heating','cooling']:ps.append({'regime':regime,**paired(rr,method,'Frozen-V5.1','energy_comparison.'+channel+'.crosswalk_annual_zone_nmae',error=True)})
        summary['energy']={'planned':len(rows),'solver_success':sum(r['solver_status']=='ok' for r in rows),'statuses':dict(collections.Counter(r['status'] for r in rows)),'table':energy,'paired':ps,'failures':[r for r in rows if r['status']!='ok']};dump(out/'energy_summary.json',summary['energy'])
    if 'independent' in summary:
        rr=load(ROOT/'results/v6/independent_matrix.json');summary['independent']['strong_baseline_paired']=[paired(rr,'V6-Selective',base,'metrics.'+key) for base in ['Repaired-Full-V4','Repaired-RAEK-V5'] for key in ['space_f1','wall_surface_f1','adjacency_f1']]
        summary['independent']['domain_paired']=[{'domain':d,**paired([r for r in rr if r['domain']==d],'V6-Selective','Frozen-V5.1','metrics.'+key)} for d in ['bsp','corridor'] for key in ['space_f1','wall_surface_f1','adjacency_f1']]
    mechanism_pairs=[]
    for name,method,baseline in [('e4','KG-Update-Then-Revision','Fixed-Evidence'),('e5','Same-Hypothesis-KG','Same-Hypothesis-Candidate-Joint'),('same_pool','KG-conditioned','Mixed-domain'),('same_pool','KG-conditioned','Flat-Fusion')]:
        rr=[{**r,'status':r.get('status','ok')} for r in load(ROOT/f'results/v6/{name}.json') if r['case_id'] not in bad]
        if name=='same_pool':rr=[r for r in rr if r['pool']=='acquired' and r['threshold']==load(ROOT/'configs/v6/protocol.json')['kg_threshold']]
        for d in ['original','bsp']:
            for key in ['space_f1','wall_surface_f1','adjacency_f1']:mechanism_pairs.append({'experiment':name,'domain':d,**paired([r for r in rr if r['domain']==d],method,baseline,'metrics.'+key)})
    summary['mechanism_paired']=mechanism_pairs;dump(out/'mechanism_paired.json',mechanism_pairs)
    dump(ROOT/'results/v6/summary.json',summary);dump(out/'summary.json',summary);print('SUMMARY',list(summary),flush=True)

if __name__=='__main__':main()
