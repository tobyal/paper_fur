#!/usr/bin/env python3
"""Final completeness, inference provenance and real SQL-output audits."""
import sys,collections,concurrent.futures,sqlite3,math,hashlib,subprocess,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np,pandas as pd
from shapely.geometry import shape
from shapely.ops import unary_union
from fur.io import load,dump,sha256,idf_objects,write_geo
from fur_v2.pipelines.runner import code_digest
from fur.simulation import WEATHER,ENERGYPLUS
from analysis_helpers import feedback_changes,no_feedback_choice,engineering_signatures

def geometry(job):
    folder=ROOT/'experiments/v3/matrix'/job['id'];checks=[];full=job['variant']=='clean' or (job['defect']=='missing' and job['severity']==3)
    methods=['CCR-Full','Geometry','Ours-V1','V2-C','V2-F','GeometryEvidence','GEKR']+(['GeometryCell','GeometryRelations','NoPreservation','NoFeedback','ExteriorCell'] if full else [])
    absent=[m for m in methods if not (folder/m/'result.json').exists()]
    if absent:return {'id':job['id'],'passed':False,'missing_methods':absent}
    if not (folder/'candidate_comparison.json').exists():return {'id':job['id'],'passed':False,'missing':'candidate comparison'}
    prep=load(ROOT/'experiments/v3/prepared'/job['id']/'prepared.json');r=load(folder/'GEKR/inference.json');arrs=load(folder/'arrangements.json');state=r['state']
    checks.append(prep['input_sha256']==sha256(ROOT/job['path']))
    checks.append(state['faces'][:len(prep['faces'])]==prep['faces'])
    actual={int(f['id'].split('_')[-1]) for f in state['faces'] if f['id'].startswith('v3_candidate_')};checks.append(actual==set(r['selected']))
    area_errors=[];overlap_area=0.
    for arr in arrs:
        polys=[shape(s['polygon']) for s in state['spaces'] if abs(s['z0']-arr['z0'])<.01 and abs(s['z1']-arr['z1'])<.01]
        footprint=shape(arr['footprint']);union=unary_union(polys);area_errors.append(footprint.symmetric_difference(union).area)
        overlap_area+=max(0.,sum(p.area for p in polys)-union.area)
    checks.append(max(area_errors,default=0)<.001 and overlap_area<.001)
    traces=r['inference']['levels'];changes=feedback_changes(traces,prep['candidates'])
    before=load(folder/'GEKR/before_feedback/state.json')
    bn,be=engineering_signatures(before['knowledge']);an,ae=engineering_signatures(state['knowledge'])
    graph_delta={'scope':'first-stage best to final; physical relations only; IDs aligned by geometry, boundary owner and type',
                 'before_node_signatures':bn,'after_node_signatures':an,'added_edges':sorted(ae-be),'removed_edges':sorted(be-ae),
                 'added_nodes':sorted(set(an.values())-set(bn.values())),'removed_nodes':sorted(set(bn.values())-set(an.values()))}
    dump(folder/'GEKR/engineering_graph_delta.json',graph_delta);write_geo(folder/'GEKR/reconstruction.geo',state['faces'])
    if full:
        control=load(folder/'NoFeedback/inference.json')
        counterfactual=sorted(i for t in traces for i in no_feedback_choice(t,prep['candidates']))
        checks.append(counterfactual==sorted(control['selected']))
    checks.append(all(t['evaluated_hypotheses']<=t['budget'] for t in traces))
    checks.append(all(set(t['selected'])<=set(a['candidate_ids']) for t,a in zip(traces,arrs)))
    return {'id':job['id'],'passed':all(checks),'checks':len(checks),'max_footprint_error_m2':max(area_errors,default=0.),'overlap_area_m2':overlap_area,
            'methods':len(methods),'feedback_changes':changes,'input_sha256':prep['input_sha256'],
            'shacl_conforms':r['engineering']['knowledge']['shacl']['conforms'],
            'before_feedback_violations':load(folder/'GEKR/before_feedback/audit.json')['knowledge']['geometry_constraint_violations'],
            'after_feedback_violations':r['engineering']['knowledge']['geometry_constraint_violations'],
            'graph_added_edges':len(graph_delta['added_edges']),'graph_removed_edges':len(graph_delta['removed_edges']),
            'graph_added_nodes':len(graph_delta['added_nodes']),'graph_removed_nodes':len(graph_delta['removed_nodes']),
            'before_spaces':len(before['spaces']),'after_spaces':len(state['spaces'])}

def sql_audit(directory):
    folder=Path(directory);record=load(folder/'simulation_result.json')
    with sqlite3.connect(folder/'eplusout.sql') as con:
        frame=pd.read_sql_query('''SELECT d.Name,d.KeyValue,COUNT(*) AS hours,SUM(r.Value)/3600000.0 AS kwh
        FROM ReportData r JOIN ReportDataDictionary d USING(ReportDataDictionaryIndex)
        JOIN Time t USING(TimeIndex) JOIN EnvironmentPeriods e USING(EnvironmentPeriodIndex)
        WHERE COALESCE(t.WarmupFlag,0)=0 AND e.EnvironmentType=3 AND d.ReportingFrequency='Hourly'
        AND d.Name IN ('Zone Ideal Loads Supply Air Total Heating Energy','Zone Ideal Loads Supply Air Total Cooling Energy')
        GROUP BY d.Name,d.KeyValue''',con)
    hourly=pd.read_csv(folder/'hourly.csv');totals=frame.groupby('Name').kwh.sum().to_dict()
    checks={'zone_hours':len(frame)>0 and bool((frame.hours==8760).all()),'building_hours':len(hourly)==8760,
            'actual_success':record['status']=='ok' and 'EnergyPlus Completed Successfully' in (folder/'eplusout.err').read_text(errors='replace'),
            'idf_digest':sha256(folder/'in.idf')==record['idf_sha256'],'weather_digest':sha256(WEATHER)==record['weather_sha256'],
            'engine_digest':sha256(ENERGYPLUS)==record['engine_sha256']}
    for channel,name in [('heating','Zone Ideal Loads Supply Air Total Heating Energy'),('cooling','Zone Ideal Loads Supply Air Total Cooling Energy')]:
        checks[channel+'_conservation']=math.isclose(totals.get(name,0.),record[channel+'_kwh'],rel_tol=1e-9,abs_tol=1e-5) and math.isclose(hourly[channel+'_kwh'].sum(),record[channel+'_kwh'],rel_tol=1e-9,abs_tol=1e-5)
    return {'directory':directory,'passed':all(checks.values()),'checks':checks,'zone_output_series':len(frame),'sql_bytes':(folder/'eplusout.sql').stat().st_size}

def main():
    checks=[]
    def check(name,passed,detail=None):checks.append({'check':name,'passed':bool(passed),'detail':detail})
    frozen=load(ROOT/'configs/v3/frozen_protocol.json')
    check('V1/V2 inference digest unchanged',code_digest()==frozen['v2_sha256'])
    check('V3 frozen inference/model/config hashes unchanged',all(sha256(ROOT/p)==h for p,h in frozen['files'].items()))
    jobs=[j for j in load(ROOT/'configs/v3/inputs.json') if j['core']]
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:geom=list(pool.map(geometry,jobs))
    dump(ROOT/'results/v3/geometry_audit.json',geom);check('All core methods, candidates and geometry invariants',all(r['passed'] for r in geom),{'conditions':len(geom),'methods':sum(r.get('methods',0) for r in geom)})
    graph_rows=[{k:r.get(k) for k in ['id','graph_added_edges','graph_removed_edges','graph_added_nodes','graph_removed_nodes','before_spaces','after_spaces','before_feedback_violations','after_feedback_violations']} for r in geom]
    dump(ROOT/'results/v3/graph_changes.json',graph_rows);pd.DataFrame(graph_rows).to_csv(ROOT/'results/v3/graph_changes.csv',index=False)
    planned=load(ROOT/'configs/v3/energy_jobs.json');energy=[];missing=[];comparison_checks=[]
    for j in planned:
        out=ROOT/'experiments/v3/energy'/j['id'];file=out/'result.json'
        if not file.exists():missing.append(j['id']);continue
        r=load(file);energy.append(r)
        if r.get('performance',{}).get('status')=='ok' and j['method']!='Reference':
            comparison=load(out/'comparison.json');valid=True
            for channel,values in comparison['building_and_zone'].items():
                rows=[z for z in comparison['zone_metrics'] if z['channel']==channel]
                valid &= math.isclose(sum(z['crosswalk_predicted_kwh'] for z in rows)+values['unmapped_predicted_kwh'],values['predicted_kwh'],rel_tol=1e-9,abs_tol=1e-5)
                valid &= math.isclose(values['predicted_kwh'],r['performance'][channel+'_kwh'],rel_tol=1e-9,abs_tol=1e-5)
            if (out/'operating_regions.json').exists():
                region=load(out/'operating_regions.json');valid &= all(abs(sum(z['region_weights'])-1)<1e-6 for z in region['zones'])
            objects=idf_objects(out/'model.idf');valid &= len(objects['ZONE'])==len(r['spaces'])
            comparison_checks.append({'id':j['id'],'passed':bool(valid)})
    check('All planned energy conditions have measured status',not missing,{'planned':len(planned),'missing':missing})
    by={(r['regime'],r['case_id'],r['variant'],r['method']):r for r in energy};ce=[]
    for key,r in by.items():
        if key[-1]!='V2-C':continue
        other=by.get((*key[:-1],'V2-E'))
        if other and r.get('export_audit') and other.get('export_audit'):
            ce.append({'regime':key[0],'case_id':key[1],'variant':key[2],'idf_identical':r['export_audit']['idf_sha256']==other['export_audit']['idf_sha256']})
    dump(ROOT/'results/v3/v2_ce_comparison.json',ce)
    check('C/E export identity comparison completed',len(ce)==29,{'pairs':len(ce),'identical':sum(c['idf_identical'] for c in ce)})
    directories=sorted({r['performance']['source_directory'] for r in energy if r.get('performance',{}).get('status')=='ok'})
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:sql=list(pool.map(sql_audit,directories))
    dump(ROOT/'results/v3/sql_audit.json',sql);dump(ROOT/'results/v3/crosswalk_audit.json',comparison_checks)
    check('Actual SQL annual outputs and conservation',all(r['passed'] for r in sql),{'unique_successful_runs':len(sql)})
    check('Energy crosswalk conservation and programme weights',all(r['passed'] for r in comparison_checks),{'prediction_comparisons':len(comparison_checks)})
    model=load(ROOT/'configs/v3/evidence_model.json');meta=load(ROOT/'data/processed/manifest.json');test={m['case_id'] for m in meta if m['split']=='test'}
    check('Building-disjoint training and historical evaluation',not test.intersection(model['training_buildings']+model['validation_buildings']))
    inventory={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'host':'ubuntuA6000','root':str(ROOT),
        'raw_locations':['data/v3','experiments/v3/prepared','experiments/v3/matrix','experiments/v3/energy','experiments/v3/energy_cache'],
        'raw_data_policy':'server only; key code, summaries, figures and reports in Git; no full V3 local mirror',
        'freeze_sha256':frozen['v3_sha256'],'input_conditions':[{'id':r['id'],'sha256':r.get('input_sha256')} for r in geom],
        'geometry_status':dict(collections.Counter(load(p)['status'] for p in (ROOT/'experiments/v3/matrix').glob('*/*/result.json'))),
        'energy_status':dict(collections.Counter(r['status'] for r in energy)),
        'python_version':sys.version,'dependencies':subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True).splitlines()}
    dump(ROOT/'results/v3/server_inventory.json',inventory);dump(ROOT/'results/v3/final_audit.json',checks)
    print('audit',sum(c['passed'] for c in checks),'/',len(checks))
    for c in checks:
        if not c['passed']:print(c)
    if not all(c['passed'] for c in checks):raise SystemExit(1)

if __name__=='__main__':main()
