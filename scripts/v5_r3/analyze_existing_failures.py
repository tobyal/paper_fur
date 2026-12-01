"""Read-only post-hoc diagnosis of archived V5 results. No inference or simulation.

Reads compact tables, archived JSON traces, IDFs and eplusout.err. Writes only
results/v5/analysis_existing_failures.json; never changes frozen inputs/results.
"""
from pathlib import Path
from collections import Counter, defaultdict
import hashlib, json, re, subprocess, datetime
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {}


def read(path):
    path = ROOT / path
    data = path.read_bytes()
    SOURCES[str(path.relative_to(ROOT))] = hashlib.sha256(data).hexdigest()
    return data.decode('utf-8', errors='replace')


def load(path):
    return json.loads(read(path))


def frame(name):
    from io import StringIO
    return pd.read_csv(StringIO(read('results/v5/tables/' + name + '.csv')))


def records(df):
    return json.loads(df.to_json(orient='records'))


def surfaces(path):
    objects = {}
    for raw in re.sub(r'!.*', '', read(path)).split(';'):
        fields = [s.strip() for s in raw.split(',')]
        if fields[0].upper() != 'BUILDINGSURFACE:DETAILED':
            continue
        n = int(fields[11])
        vertices = np.asarray(list(map(float, fields[12:])), dtype=float).reshape(n, 3)
        objects[fields[1].upper()] = dict(name=fields[1], type=fields[2],
            zone=fields[4], outside=fields[6], pair=fields[7].upper(), vertices=vertices)
    return objects


def shape_metrics(surface):
    v = surface['vertices']
    lengths = np.linalg.norm(v - np.roll(v, -1, axis=0), axis=1)
    area = np.linalg.norm(np.cross(v, np.roll(v, -1, axis=0)).sum(axis=0)) / 2
    _, _, axes = np.linalg.svd(v - v.mean(axis=0), full_matrices=False)
    residual = float(np.max(np.abs((v - v.mean(axis=0)) @ axes[-1])))
    return dict(vertices=len(v), min_edge_m=float(lengths.min()),
        edges_below_1cm=int((lengths < .01).sum()), area_m2=float(area),
        best_fit_plane_residual_m=residual)


def main():
    result = dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        analyzed_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        scope='post-hoc static analysis; no reconstruction, model inference, fitting, export or EnergyPlus invocation')
    g=frame('geometry_overall'); cases=frame('geometry_cases'); e=frame('energy_cases')
    keep=['Full-V4','RAEK-V5','Without-Dependency','Without-Topology','Without-Refinement',
          'Adaptive-Operations','Dependency-Reasoning','GeometryEvidence','Local-Routing']
    cols=['cohort','method','space_f1_building_macro','missing_wall_recall_building_macro',
          'new_wall_precision_building_macro','false_added_wall_area_m2_building_macro',
          'split_reference_spaces_building_macro','merged_prediction_spaces_building_macro','new_candidates']
    result['method_comparison']=records(g[g.cohort.isin(['historical','independent'])&g.method.isin(keep)][cols])
    selected=cases[cases.cohort.eq('independent')&cases.method.isin(['Full-V4','RAEK-V5'])]
    result['condition_comparison']=records(selected.groupby(['condition','variant','method'])[
        ['space_f1','false_added_wall_area_m2','missing_wall_recall']].mean().reset_index())
    pair=selected.pivot(index=['id','case_id','condition','variant'],columns='method',values='space_f1')
    pair['delta']=pair['RAEK-V5']-pair['Full-V4']
    result['independent_paired_outcomes']=dict(Counter('worse' if d < -1e-10 else 'better' if d>1e-10 else 'same' for d in pair.delta))
    result['worst_cases']=records(pair.sort_values('delta').head(12).reset_index())
    result['paired_building_intervals']=records(frame('paired_building_bootstrap').query("cohort in ['historical','independent'] and metric == 'space_f1'"))
    result['energy_status']=records(e.groupby(['cohort','method','status']).size().rename('conditions').reset_index())

    energy_rows=[];examples=[];cache={}
    for row in e[e.cohort.eq('independent')].to_dict('records'):
        directory=Path(row['source_directory']);err=read(directory/'eplusout.err')
        categories={
            'non_planar': 'is non-planar' in err,
            'vertex_size_mismatch': 'Vertex size mismatch' in err,
            'degenerate_surfaces': bool(re.search(r'There are \d+ degenerate surfaces',err)),
            'invalid_dot_product': 'Invalid dot product' in err,
            'terminated_before_simulation': 'Program exited before simulations began' in err,
        }
        fatal=[line.strip() for line in err.splitlines() if '**  Fatal  **' in line]
        record={k:row[k] for k in ['id','case_id','variant','condition','regime','method','status']}
        record.update(categories, fatal=fatal, source_directory=str(directory.relative_to(ROOT)))
        if row['method'] in ['RAEK-V5','Full-V4','Local-Routing','Reference']:
            if directory not in cache:
                ss=surfaces(directory/'in.idf');metrics={name:shape_metrics(s) for name,s in ss.items()}
                badnames=re.findall(r'CheckConvexity: Surface="([^"]+)" is non-planar',err)
                mismatch=re.findall(r'Vertex size mismatch between base surface :([^ ]+) and outside boundary surface: ([^\s]+)',err)
                cache[directory]=dict(surface_count=len(ss),
                    short_edge_surfaces=sum(m['edges_below_1cm']>0 for m in metrics.values()),
                    min_edge_m=min(m['min_edge_m'] for m in metrics.values()),
                    input_non_planar_surfaces=sum(m['best_fit_plane_residual_m']>1e-7 for m in metrics.values()),
                    raw_pair_vertex_count_mismatches=sum(len(s['vertices'])!=len(ss[s['pair']]['vertices']) for s in ss.values() if s['outside']=='Surface'),
                    reported_nonplanar_surfaces=len(badnames),
                    reported_nonplanar_but_input_planar=sum(metrics[n]['best_fit_plane_residual_m']<=1e-7 for n in badnames),
                    reported_mismatch_directed_pairs=len(mismatch),
                    reported_mismatch_but_input_same_vertices=sum(sorted(map(tuple,ss[a]['vertices']))==sorted(map(tuple,ss[b]['vertices'])) for a,b in mismatch))
                if row['id'] in ['uniform__independent_bsp_01__clean__H0__RAEK-V5','uniform__independent_bsp_06__missing_interior_L3_S51__H0__RAEK-V5']:
                    names=['SURFACE_104','SURFACE_128'] if 'bsp_01' in row['id'] else ['SURFACE_178','SURFACE_312','SURFACE_594']
                    examples.append(dict(id=row['id'],source=str(directory.relative_to(ROOT)),
                        surfaces=[dict(name=n,**metrics[n],input_vertices=ss[n]['vertices'].tolist(),outside=ss[n]['outside'],pair=ss[n]['pair']) for n in names],
                        log_excerpt=[line for line in err.splitlines() if any(n in line for n in names) or 'vertex sizes are' in line][:16]))
            record.update(cache[directory])
        energy_rows.append(record)
    result['energy_log_and_idf_checks']=energy_rows
    result['idf_examples']=examples
    print('Completed existing energy-log and IDF inspection',flush=True)

    counts=Counter(); source_totals=defaultdict(lambda:Counter()); trace_examples=[]; rows=[]
    model=load('configs/v4/models/Horizontal-Robust.json')
    for job in load('configs/v5/independent_inputs.json'):
        folder=Path('experiments/v5_r3/matrix')/job['id']/'RAEK-V5'
        inference=load(folder/'inference.json');evaluation=load(folder/'evaluation.json')
        labels=evaluation['candidate_labels']
        for t in inference['inference']['levels']:
            counts['levels']+=1;counts['mode_'+t['hypotheses']['mode']]+=1
            info=t['diagnosis']['information'];clean_support=info['spatial']['coverage']>.995 and not info['wall']['dangling_endpoints'] and not info['opening']['unhosted']
            counts['clean_support_levels']+=bool(clean_support)
            init=set(t['initial_candidates']);chosen=set(t['selected']);mapping=t['candidate_global_ids']
            source_by_id={c['id']:c for c in t['candidates']}
            clean_zero_continuity=[]
            for op in t['operations']:
                rr=op['result']
                if rr.get('source')=='continuity' and not info['wall']['dangling_endpoints']:
                    counts['zero_availability_continuity_calls']+=1
                    if rr.get('added'):counts['zero_availability_continuity_calls_with_additions']+=1
                    clean_zero_continuity.append(dict(operation=op['operation'],added=rr.get('added',[])))
            for c in t['candidates']:
                if c['id'] in init:continue
                label=labels[int(mapping[str(c['id'])])];area=c['length']*(c['z1']-c['z0']);source=c['provenance']['operation']
                agg=source_totals[source];agg['generated_candidates']+=1;agg['candidate_surface_area_sum']+=area;agg['supported_surface_area_sum']+=area*label
                if c['id'] in chosen:
                    agg['selected_candidates']+=1;agg['selected_surface_area_sum']+=area;agg['selected_supported_area_sum']+=area*label
                    agg['selected_with_label_below_0_1']+=label<.1
                if job['id']=='independent_bsp_03__clean__H0' and t['storey']==0 and c['id']==183:
                    features=c['features'];x=np.array([features[f] for f in model['features']]);contributions=(x-np.array(model['mean']))/np.array(model['scale'])*np.array(model['coef'])
                    trace_examples.append(dict(case=job['id'],storey=0,candidate=c,reference_wall_coverage_label=label,
                        recorded_probability=t['probabilities'][c['id']],selected=c['id'] in chosen,
                        classifier_intercept=model['intercept'],logit_feature_contributions=dict(zip(model['features'],map(float,contributions)))))
            rows.append(dict(case=job['id'],variant=job['variant'],condition=job['condition'],storey=t['storey'],
                mode=t['hypotheses']['mode'],initial_candidates=len(init),final_candidates=len(t['final_candidates']),
                clean_support=bool(clean_support),spaces=len(t['before_refinement']['spaces']),hypotheses=t['hypotheses']['evaluated_hypotheses'],
                hypothesis_budget_hit=t['hypotheses']['evaluated_hypotheses']>=192,
                zero_availability_continuity_calls=clean_zero_continuity,
                feedback_rounds=len(t['feedback'])))
            if job['id']=='independent_bsp_03__clean__H0':
                trace_examples.append(dict(case=job['id'],storey=t['storey'],mode=t['hypotheses']['mode'],
                    spatial_coverage=info['spatial']['coverage'],dangling_endpoints=info['wall']['dangling_endpoints'],unhosted=info['opening']['unhosted'],
                    operation_summary=[dict(operation=o['operation'],status=o['status'],source=o['result'].get('source'),added=len(o['result'].get('added',[]))) for o in t['operations'] if 'source' in o['result']]))
    result['raek_independent_trace_counts']=dict(counts)
    result['new_candidate_source_totals']={k:dict(v) for k,v in source_totals.items()}
    result['candidate_sum_metric_note']='Candidate surface sums can overlap; coverage labels are archived evaluation labels, not inference inputs; not a union-area precision or independent observations.'
    result['raek_level_diagnostics']=rows;result['trace_examples']=trace_examples
    result['source_sha256']=SOURCES
    output=ROOT/'results/v5/analysis_existing_failures.json'
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(output,flush=True)
    print('Trace counts',dict(counts),flush=True)


if __name__=='__main__':
    main()
