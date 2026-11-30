#!/usr/bin/env python3
import sys,subprocess,time,traceback,json,argparse,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur_v2.m4_topology import run as m4
from fur_v2.m5_knowledge import run as m5
from fur_v2.m6_transformation import run as m6
from fur_v2.m7_simulation import run as m7
from fur_v2.evaluation.energy import compare
from fur.evaluate import evaluate

def reference_case(case,metadata):
    out=ROOT/'experiments/v2/reference_energy'/case;out.mkdir(parents=True,exist_ok=True)
    if (out/'result.json').exists() and load(out/'result.json').get('status')=='ok':return load(out/'result.json')
    row=metadata[case];truth=load(ROOT/row['truth_path']);faces=read_geo(ROOT/row['clean_path'])
    state,_=m4(truth['spaces'],faces,'projection',{},out);state['faces']=faces
    graph,_=m5(state,'shacl',{},out);state.update(graph)
    bem,_=m6(state,'kg',{},out);state.update(bem)
    energy,_=m7(state,'energyplus',{},out);state.update(energy)
    record={'case_id':case,'status':state['performance']['status'],'state':state,'source':'independent original IDF zones; uniform V1 thermal settings'}
    dump(out/'result.json',record);return record

def summarize_energy(reuse_comparisons=False):
    cases=load(ROOT/'configs/v2/energy_cohort.json')['case_ids'];references={c:load(ROOT/'experiments/v2/reference_energy'/c/'result.json') for c in cases};rows=[]
    from fur_v2.evaluation import energy as evaluation
    original_arrays=evaluation.zone_arrays;reference_directories={r['state']['performance']['source_directory'] for r in references.values() if r['status']=='ok'};reference_cache={}
    def arrays(directory,spaces):
        if str(directory) not in reference_directories:return original_arrays(directory,spaces)
        key=(str(directory),tuple(s['id'] for s in spaces))
        if key not in reference_cache:reference_cache[key]=original_arrays(directory,spaces)
        return reference_cache[key]
    evaluation.zone_arrays=arrays
    for job in load(ROOT/'configs/v2/full_pipeline.json'):
        folder=ROOT/'experiments/v2/full_pipeline'/job['id'];file=folder/'result.json'
        row={'case_id':job['case_id'],'variant':job['variant'],'defect':job['defect'],'location':job['location'],'pipeline_id':job['pipeline_id'],'directory':str(folder)}
        if not file.exists():row['status']='not_completed';rows.append(row);continue
        result=load(file);row['status']=result['status'];row['geometry_metrics']=result.get('metrics',{});row['performance']=result.get('performance',{})
        row['error']=result.get('error');row['seconds']=result.get('wall_seconds');row['stages']=result.get('stages')
        # Preserve completed upstream measurements even when a downstream export
        # rejects the model; reference data enters this evaluation layer only.
        completed_stages=[m for m in ['m1','m2','m3','m4','m5','m6','m7'] if (folder/(m+'.json')).exists()]
        row['completed_stages']=completed_stages
        row['failure_stage']='m7' if result['status']=='simulation_failed' else next((m for m in ['m1','m2','m3','m4','m5','m6','m7'] if m not in completed_stages),None) if result['status']!='ok' else None
        if (folder/'m4.json').exists():
            stage=load(folder/'m4.json');row['boundary_audit']=stage['audit']
            row['explicit_boundaries']=len(stage['payload']['boundaries']);row['window_patches']=len(stage['payload']['windows'])
            if not row['geometry_metrics']:
                row['geometry_metrics']=evaluate(stage['payload'],load(ROOT/job['reference']))
                row['geometry_metrics_scope']='completed M4 output before downstream failure'
        if (folder/'m5.json').exists():
            audit=load(folder/'m5.json')['audit'];row['knowledge_audit']={'conforms':audit.get('conforms'),'violation_count':len(audit.get('violations',[])),
                'feedback_added_count':len(audit.get('feedback_added',[])),'feedback_removed_count':len(audit.get('feedback_removed',[])),
                'after_repair_conforms':audit.get('after_repair',{}).get('conforms')}
        if result['status']=='ok' and result.get('performance',{}).get('status')=='ok':
            try:
                if references[job['case_id']]['status']!='ok':raise ValueError('Reference simulation unavailable; predicted simulation is retained without error comparison')
                pipeline=load(folder/'pipeline.json');state=pipeline['state'];ref=references[job['case_id']]['state']
                saved=folder/'energy_comparison.json'
                if reuse_comparisons and saved.exists():
                    comparison=load(saved)
                    assert comparison['crosswalk']['prediction_ids']==[s['id'] for s in state['spaces']]
                    assert comparison['crosswalk']['reference_ids']==[s['id'] for s in ref['spaces']]
                    for channel in ['heating','cooling']:
                        values=comparison['building_and_zone'][channel]
                        assert math.isclose(values['predicted_kwh'],state['performance'][channel+'_kwh'],rel_tol=1e-9,abs_tol=1e-5)
                        assert math.isclose(values['reference_kwh'],ref['performance'][channel+'_kwh'],rel_tol=1e-9,abs_tol=1e-5)
                    row['comparison_reused_from_immutable_condition']=True
                else:comparison=compare(state['spaces'],ref['spaces'],state['performance']['source_directory'],ref['performance']['source_directory'])
                dump(folder/'energy_comparison.json',comparison);row['energy_comparison']=comparison['building_and_zone'];row['zone_matching']={k:comparison[k] for k in ['unmatched_reference_count','unmatched_prediction_count']}
                row['zone_matching'].update({k:comparison['crosswalk'][k] for k in ['split_reference_zones','merged_prediction_zones','uncovered_reference_zones','unmatched_prediction_zones']})
            except Exception as error:row.update(comparison_error=str(error),comparison_traceback=traceback.format_exc())
        rows.append(row)
    dump(ROOT/'results/v2/full_pipeline_results.json',rows)
    evaluation.zone_arrays=original_arrays
    print(json.dumps({'energy_conditions':len(rows),'actual_success':sum(r.get('performance',{}).get('status')=='ok' for r in rows),'comparisons':sum('energy_comparison' in r for r in rows)}),flush=True)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--summarize-only',action='store_true');parser.add_argument('--reuse-comparisons',action='store_true',help='Reuse existing comparisons only for unchanged, immutable condition outputs; verify zone IDs and building totals.');parser.add_argument('--workers',type=int,default=12);args=parser.parse_args()
    if args.summarize_only:summarize_energy(args.reuse_comparisons);return
    metadata={r['case_id']:r for r in load(ROOT/'data/processed/manifest.json')}
    for case in load(ROOT/'configs/v2/energy_cohort.json')['case_ids']:
        try:result=reference_case(case,metadata)
        except Exception as error:
            result={'case_id':case,'status':'failed','error':str(error),'traceback':traceback.format_exc()};dump(ROOT/'experiments/v2/reference_energy'/case/'result.json',result)
        print('reference',case,result['status'],flush=True)
    command=[sys.executable,str(ROOT/'scripts/v2/run_matrix.py'),'--manifest',str(ROOT/'configs/v2/full_pipeline.json'),'--workers',str(args.workers),'--timeout','1200','--resume']
    subprocess.run(command,cwd=ROOT,check=True);summarize_energy()

if __name__=='__main__':main()
