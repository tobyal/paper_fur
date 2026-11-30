#!/usr/bin/env python3
"""Final completeness, immutable provenance, geometry and actual EnergyPlus audit."""
import sys,math,datetime,subprocess,concurrent.futures,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.append(str(ROOT/'scripts/v3'))
import pandas as pd
from shapely.geometry import shape
from shapely.ops import unary_union
from fur.io import load,dump,sha256,write_geo,idf_objects
from fur_v3.knowledge_reasoning import finish,to_rdf
from run_matrix import strict,MAIN,ABLATIONS,from_selection
from analysis_helpers import engineering_signatures
import importlib.util
spec=importlib.util.spec_from_file_location('v3_sql_audit',ROOT/'scripts/v3/audit.py');v3audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(v3audit)

def geometry(j):
    folder=ROOT/'experiments/v4/matrix'/j['id'];checks={};baseline=(j['condition'] in ['H0','H3','H4','I4'] and j['variant'] in ['clean','missing_interior_L3_S31']) or j['condition']=='H0'
    methods=MAIN+(ABLATIONS if strict(j) else [])+['High-Confidence','Conservative']+(['CCR-Full','V2-C'] if baseline else [])
    checks['planned_methods']=all((folder/m/'result.json').exists() for m in methods);checks['candidate_evaluation']=(folder/'candidate_evaluation.json').exists();checks['completed_condition']=(folder/'status.json').exists()
    records=[load(folder/m/'result.json') for m in methods if (folder/m/'result.json').exists()]
    checks['success_has_measured_inference']=all((folder/r['method']/'inference.json').exists() and 'space_f1' in r.get('metrics',{}) for r in records if r['status']=='ok')
    checks['failure_is_recorded']=all(bool(r.get('error')) or r['status']=='empty_or_boundary_failed' for r in records if r['status']!='ok')
    for label,names in [('frozen',['GeometryEvidence','Classifier-Cell','GEKR-V3']),('adapted',['V4-Evidence','V4-Classifier-Cell','GEKR-Adapted','GEKR-V4'])]:
        predictions=[load(folder/name/'inference.json').get('probabilities') for name in names if (folder/name/'inference.json').exists()]
        checks[label+'_controls_share_exact_candidate_probabilities']=bool(predictions) and all(p==predictions[0] for p in predictions)
    prep=load(ROOT/'experiments/v4/prepared'/j['id']/'prepared.json');checks['input_sha256']=prep['input_sha256']==sha256(ROOT/j['path']);row={**{k:j[k] for k in ['id','case_id','split','condition','variant']},'methods':len(methods),'status_counts':dict(collections.Counter(r['status'] for r in records))}
    full=folder/'Full-V4';file=full/'inference.json'
    if file.exists() and load(full/'result.json')['status']=='ok':
        r=load(file);state=r['state'];actual_prep=load(full/'prepared.json') if (full/'prepared.json').exists() else prep
        arrs=load(full/'arrangements.json') if (full/'arrangements.json').exists() else load(folder/'arrangements.json')
        checks['normalized_observations_preserved']=state['faces'][:len(actual_prep['normalized_faces'])]==actual_prep['normalized_faces']
        selected={int(f['id'].split('_')[-1]) for f in state['faces'] if f['id'].startswith('v3_candidate_')};checks['selected_candidates']=selected==set(r['selected'])
        errors=[];overlap=0.
        for a in arrs:
            polygons=[shape(s['polygon']) for s in state['spaces'] if abs(s['z0']-a['z0'])<.01 and abs(s['z1']-a['z1'])<.01];union=unary_union(polygons)
            errors.append(union.symmetric_difference(shape(a['footprint'])).area);overlap+=max(0.,sum(p.area for p in polygons)-union.area)
        checks['full_v4_footprint_conservation']=max(errors,default=0)<.001 and overlap<.001
        row.update(max_footprint_error_m2=max(errors,default=0),overlap_area_m2=overlap)
        write_geo(full/'reconstruction.geo',state['faces'])
        # Extended provenance serialization leaves the measured inference and IDF inputs untouched.
        graph=state['knowledge'];dump(full/'engineering_knowledge.json',graph);to_rdf(graph).serialize(full/'knowledge.ttl',format='turtle')
        context=load(full/'information_to_engineering.json');dump(full/'knowledge_provenance.json',{'engineering_graph':str((full/'engineering_knowledge.json').relative_to(ROOT)),
            'information_context':context,'relationship':'available evidence -> candidate reliability -> chosen hypothesis -> engineering entities -> entity_idf_mapping.json in each energy condition'})
        if (folder/'GEKR-V3/inference.json').exists():
            old=load(folder/'GEKR-V3/inference.json');bn,be=engineering_signatures(old['state']['knowledge']);an,ae=engineering_signatures(graph)
            delta={'scope':'Frozen GEKR-V3 to Full-V4 on same input; includes adapted classifier and exterior policy, not isolated feedback',
                   'added_nodes':sorted(set(an.values())-set(bn.values())),'removed_nodes':sorted(set(bn.values())-set(an.values())),
                   'added_edges':sorted(ae-be),'removed_edges':sorted(be-ae)};dump(full/'version_graph_delta.json',delta)
            row.update(version_graph_added_nodes=len(delta['added_nodes']),version_graph_removed_nodes=len(delta['removed_nodes']),version_graph_added_edges=len(delta['added_edges']),version_graph_removed_edges=len(delta['removed_edges']))
    diagnostic=folder/'constraint_diagnostics.json'
    if strict(j):
        checks['fixed_hypothesis_counterfactuals']=diagnostic.exists()
        if diagnostic.exists():
            d=load(diagnostic);before=next(r for r in d['counterfactuals'] if r['method']=='NoFeedback-FixedPool');after=next(r for r in d['counterfactuals'] if r['method']=='Feedback-FixedPool');changed=sorted(before['selected'])!=sorted(after['selected']);row['controlled_feedback_changed']=changed
            row['feedback_space_f1_delta']=after['metrics']['space_f1']-before['metrics']['space_f1'];row['feedback_adjacency_f1_delta']=after['metrics']['adjacency_f1']-before['metrics']['adjacency_f1']
            if changed:
                arr=load(folder/'arrangements.json');state=from_selection(prep,arr,before['selected']);out=folder/'controlled_feedback_before';out.mkdir(exist_ok=True)
                before_state,audit=finish(state['spaces'],state['faces'],out);dump(out/'state.json',before_state);dump(out/'audit.json',audit)
                actual=load(folder/'GEKR-V3/inference.json');bn,be=engineering_signatures(before_state['knowledge']);an,ae=engineering_signatures(actual['state']['knowledge'])
                dump(out/'graph_delta.json',{'scope':'same exact feedback-eligible hypothesis pool and tie rule','added_edges':sorted(ae-be),'removed_edges':sorted(be-ae),'added_nodes':sorted(set(an.values())-set(bn.values())),'removed_nodes':sorted(set(bn.values())-set(an.values()))})
                row.update(feedback_graph_added_edges=len(ae-be),feedback_graph_removed_edges=len(be-ae),before_geometry_violations=audit['knowledge']['geometry_constraint_violations'],after_geometry_violations=actual['engineering']['knowledge']['geometry_constraint_violations'])
    row.update(checks=checks,passed=all(checks.values()));return row

def main():
    checks=[]
    def check(name,passed,detail=None):checks.append({'check':name,'passed':bool(passed),'detail':detail})
    frozen=load(ROOT/'configs/v4/frozen_protocol.json');check('All frozen V1-V4 inference, data protocol and model hashes unchanged',all(sha256(ROOT/p)==h for p,h in frozen['files'].items()))
    check('Mechanism and information-isolation checks passed',all(r['passed'] for r in load(ROOT/'results/v4/mechanism_checks.json')))
    jobs=[j for j in load(ROOT/'configs/v4/inputs.json') if j['formal']]
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:geom=list(pool.map(geometry,jobs))
    dump(ROOT/'results/v4/geometry_audit.json',geom);check('Every planned geometry method and invariant audited',all(r['passed'] for r in geom),{'conditions':len(geom),'method_results':sum(r['methods'] for r in geom)})
    graphrows=[{k:v for k,v in r.items() if k not in ['checks','status_counts']} for r in geom];pd.DataFrame(graphrows).to_csv(ROOT/'results/v4/graph_changes.csv',index=False)
    planned=load(ROOT/'configs/v4/energy_jobs.json')+load(ROOT/'configs/v4/hypothesis_energy_jobs.json');energy=[];missing=[];crosswalk=[]
    for j in planned:
        out=ROOT/'experiments/v4/energy'/j['id'];file=out/'result.json'
        if not file.exists():missing.append(j['id']);continue
        r=load(file);energy.append(r)
        if r['status']=='ok' and j['method']!='Reference':
            c=load(out/'comparison.json');valid=True
            for channel,v in c['building_and_zone'].items():
                z=[x for x in c['zone_metrics'] if x['channel']==channel];valid &= math.isclose(sum(x['crosswalk_predicted_kwh'] for x in z)+v['unmapped_predicted_kwh'],v['predicted_kwh'],rel_tol=1e-9,abs_tol=1e-5)
                valid &= math.isclose(v['predicted_kwh'],r['performance'][channel+'_kwh'],rel_tol=1e-9,abs_tol=1e-5)
            if (out/'operating_regions.json').exists():valid &= all(abs(sum(z['region_weights'])-1)<1e-6 for z in load(out/'operating_regions.json')['zones'])
            valid &= len(idf_objects(out/'model.idf')['ZONE'])==len(r['spaces']);valid &= sha256(r['geometry_source'])==r['geometry_sha256'];valid &= sha256(out/'model.idf')==r['export_audit']['idf_sha256']
            crosswalk.append({'id':j['id'],'passed':bool(valid)})
    check('All planned real energy conditions have recorded outcomes',not missing,{'planned':len(planned),'missing':missing,'status':dict(collections.Counter(r['status'] for r in energy))})
    directories=sorted({r['performance']['source_directory'] for r in energy if r['status']=='ok'})
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:sql=list(pool.map(v3audit.sql_audit,directories))
    dump(ROOT/'results/v4/sql_audit.json',sql);dump(ROOT/'results/v4/crosswalk_audit.json',crosswalk)
    check('Real EnergyPlus SQL, 8760-hour series and energy conservation',all(r['passed'] for r in sql),{'unique_successful_runs':len(sql)})
    check('Prediction crosswalk, programme weights and IDF/geometry provenance',all(r['passed'] for r in crosswalk),{'comparisons':len(crosswalk)})
    from exterior_trials import jobs as exjobs
    check('All predeclared exterior trials have recorded outcomes',all((ROOT/'experiments/v4/exterior'/j['id']/'result.json').exists() for j in exjobs()),{'conditions':len(exjobs())})
    inventory={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'root':str(ROOT),'host':'ubuntuA6000','freeze_sha256':frozen['sha256'],
               'raw_locations':['data/v4/observations','data/v4/geometry_audits','experiments/v4/prepared','experiments/v4/training_samples.json','experiments/v4/development','experiments/v4/matrix','experiments/v4/exterior','experiments/v4/hypotheses','experiments/v4/energy','experiments/v4/energy_cache'],
               'raw_policy':'All raw observations, candidates, predictions, hypotheses, graphs, IDF, SQL and hourly outputs remain on server; Git/local delivery contain key code, configurations, models, compact metrics, figures and reports only.',
               'geometry_status':dict(sum((collections.Counter(r['status_counts']) for r in geom),collections.Counter())),
               'energy_status':dict(collections.Counter(r['status'] for r in energy)),'python':sys.version,'dependencies':subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True).splitlines()}
    dump(ROOT/'results/v4/server_inventory.json',inventory);dump(ROOT/'results/v4/final_audit.json',checks)
    for r in checks:print(r,flush=True)
    assert all(r['passed'] for r in checks),'Incomplete or inconsistent final artifacts'
if __name__=='__main__':main()
