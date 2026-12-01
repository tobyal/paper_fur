"""Read-only audits of immutable inputs, RDF, actual IDFs and annual SQL."""
import collections,concurrent.futures,datetime,sqlite3,platform,importlib.metadata,subprocess,re
import pandas as pd
import numpy as np
from shapely.geometry import shape
from common import *
from fur.simulation import ENERGYPLUS,WEATHER
from fur_final.structural import historical,architectural

def solver_audit(folder):
    folder=Path(folder);r=load(folder/'simulation_result.json');assert r['simulation_executed'];assert sha256(folder/'in.idf')==r['idf_sha256'];assert r['weather_sha256']==sha256(WEATHER) and r['engine_sha256']==sha256(ENERGYPLUS)
    row={'directory':str(folder.relative_to(ROOT)),'status':r['status'],'idf_sha256':r['idf_sha256'],'weather_sha256':r['weather_sha256'],'engine_sha256':r['engine_sha256']}
    if r['status']=='ok':
        hh=sha256(folder/'zone_hourly.csv.gz');assert hh==r['zone_hourly_sha256'];sqlhash=sha256(folder/'eplusout.sql')
        for path in [RESULTS/'unique_solver_audit.json',ROOT/'results/paper_validation/compact/unique_solver_audit.json']:
            if path.exists():
                old=next((x for x in load(path) if x['directory']==row['directory'] and x.get('sql_sha256')==sqlhash and x.get('hourly_sha256')==hh and x.get('annual_hourly_conservation')),None)
                if old:return dict(old,audit_reused_after_hash_check=True)
        with sqlite3.connect(folder/'eplusout.sql') as db:
            q=pd.read_sql_query("""SELECT d.KeyValue,d.Name,COUNT(*) AS n,SUM(r.Value)/3.6e6 AS energy,MAX(r.Value)/3.6e6 AS peak FROM ReportData r JOIN ReportDataDictionary d USING(ReportDataDictionaryIndex) JOIN Time t USING(TimeIndex) JOIN EnvironmentPeriods e USING(EnvironmentPeriodIndex) WHERE COALESCE(t.WarmupFlag,0)=0 AND e.EnvironmentType=3 AND d.ReportingFrequency='Hourly' AND d.Name IN ('Zone Ideal Loads Supply Air Total Heating Energy','Zone Ideal Loads Supply Air Total Cooling Energy') GROUP BY d.KeyValue,d.Name""",db)
        assert len(q)>0 and (q.n==8760).all();a=pd.read_csv(folder/'zone_annual.csv');merged=q.merge(a,on=['KeyValue','Name']);assert len(merged)==len(a)==len(q);assert np.allclose(merged.energy,merged['sum'],rtol=1e-9,atol=1e-6);assert np.allclose(merged.peak,merged['max'],rtol=1e-9,atol=1e-6)
        errors={}
        for label in ['heating','cooling']:
            value=float(q[q.Name.str.contains(label.title())].energy.sum());error=abs(value-r[label+'_kwh']);assert error<=max(1e-5,abs(value)*1e-8);errors[label]=error
        row.update(zones=len(q)//2,hours_per_zone=8760,annual_hourly_conservation=True,sql_sha256=sqlhash,hourly_sha256=hh,building_zone_errors_kwh=errors)
    return row

def main():
    original=[]
    for name in ['configs/v4/frozen_protocol.json','configs/paper_validation/method_freeze.json','configs/paper_validation/parent_assets.json']:
        frozen=load(ROOT/name)
        for p,h in frozen['files'].items():assert sha256(ROOT/p)==h,p
        original.append({'manifest':name,'files':len(frozen['files']),'unchanged':True})
    jobs=load(CONFIG/'core_inputs.json');rows=[]
    for j in jobs:
        p,r,a,prov=historical(j);ss=architectural(p,a,r['selected']);signature=lambda values:sorted((x['z0'],x['z1'],shape(x['polygon']).normalize().wkt) for x in values)
        equality=signature(ss)==signature(r['state']['spaces']);assert equality;rows.append({'id':j['id'],'raw_architecture_matches_old_state':equality,'raw_count':len(ss),'old_count':len(r['state']['spaces'])})
    dump(RESULTS/'C1_independent_architectural_check.json',rows)
    c1=load(RESULTS/'C1_cases.json');assert {r['id'] for r in c1}=={j['id'] for j in jobs}
    assert all(r['status']=='ok' and all(r['checks'].values()) for r in c1)
    c2=load(RESULTS/'C2_knowledge_checks.json');interventions=[i for r in c2 for i in r['interventions']]
    assert len(interventions)==9 and all(i['actual_failure'] and i['restored_idf_equal'] for i in interventions)
    assert all(q['rows']>0 for r in c2 for q in r['queries'].values())
    x2=load(RESULTS/'X2_historical.json');assert len(x2)==11 and all(r['status']=='ok' and len(r['rows'])==4 and all(x['target_observed_unchanged'] for x in r['rows']) for r in x2)
    executions=[];studies={}
    for study in ['C3','C3_controls','C5','X4','X5']:
        plan=load(CONFIG/('energy_plan_'+study+'.json'));rs=load(RESULTS/(study+'_energy_execution.json'));assert {r['id'] for r in rs}=={r['id'] for r in plan};executions+=rs;studies[study]={'memberships':len(rs),'statuses':dict(collections.Counter(r['status'] for r in rs))}
        for r in rs:
            if r['solver_status']=='not_run':assert r['status']=='conversion_failed';continue
            assert r['performance']['simulation_executed'] and r['idf_sha256']==r['performance']['idf_sha256'];assert sha256(ROOT/r['raw_directory']/'model.idf')==r['idf_sha256']
    sources=sorted({r['performance']['source_directory'] for r in executions if r['solver_status']!='not_run'})
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:solvers=list(pool.map(solver_audit,sources))
    dump(RESULTS/'unique_solver_audit.json',solvers)
    pairs=[]
    c3=load(RESULTS/'C3_energy_execution.json')
    for r in c3:
        if r['role']=='Integrated-EGKR':
            other=next(x for x in c3 if x['case_id']==r['case_id'] and x['condition']==r['condition'] and x['regime']==r['regime'] and x['role']=='Full-V4');eq=r.get('idf_sha256')==other.get('idf_sha256');assert eq;pairs.append({'id':r['id'],'Full_V4_IDF_equal':eq,'source_equal':r['performance']['source_directory']==other['performance']['source_directory']})
    dump(RESULTS/'C3_IDF_equivalence.json',pairs)
    controls=load(RESULTS/'C3_fixed_envelope_comparison.json');assert len(controls)==32 and all(r['actual_idf_equal'] and r['fixed_envelope_sufficient'] and r['delta']==0 for r in controls)
    x1=load(RESULTS/'X1_historical.json')
    for record in x1:
        if record['status']!='ok':continue
        for expression in ['Room','Merged','Arbitrary','Fragmented']:
            rr=[r for r in record['rows'] if r['expression']==expression];assert len(rr)==4 and len({r['pool_digest'] for r in rr})==len({r['probabilities_digest'] for r in rr})==1;assert all(r['flat_rdf_equal'] for r in rr)
    revisions=load(RESULTS/'X3_revisions.json');assert len(revisions)==9 and all(r['status']=='ok' and r['full_dependency_idf_equal'] and r['physically_unaffected_denominator']>0 and all(o['stale_dependency_edges']==0 for o in r['outputs'].values()) for r in revisions)
    packages={n:importlib.metadata.version(n) for n in ['numpy','scipy','shapely','pandas','rdflib','eppy','matplotlib']}
    payload={'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'frozen_assets':original,'C1_original_architectural_equivalence':len(rows),'C1_all_assertion_checks':all(all(r['checks'].values()) for r in load(RESULTS/'C1_cases.json')),'studies':studies,'task_memberships':len(executions),'new_execution_memberships':sum(r['solver_status']!='not_run' and not r['cache_hit'] for r in executions),'exact_reuse_memberships':sum(r['cache_hit'] for r in executions),'unique_actual_sources':len(solvers),'unique_new_actual_sources':sum(s['directory'].startswith('experiments/final_consolidation/') for s in solvers),'actual_solver_successes':sum(s['status']=='ok' for s in solvers),'annual_sql_verified':sum(s.get('annual_hourly_conservation',False) for s in solvers),'C3_IDF_equal_pairs':len(pairs),'packages':packages,'python':platform.python_version(),'engine_version':subprocess.check_output([str(ENERGYPLUS),'--version'],text=True).strip(),'engine_sha256':sha256(ENERGYPLUS),'weather_sha256':sha256(WEATHER),'raw_data_synced_to_local':False}
    dump(RESULTS/'delivery_audit.json',payload);print('VERIFIED',payload['task_memberships'],'memberships',len(solvers),'unique actual sources',flush=True)

if __name__=='__main__':
    if '--solvers-only' in sys.argv:
        completed=[load(p) for p in (BASE/'energy').glob('*/result.json')];sources=sorted({r['performance']['source_directory'] for r in completed if r['solver_status']!='not_run'})
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(solver_audit,sources))
        dump(RESULTS/'unique_solver_audit.json',rows);print('COMPLETED SOLVER AUDIT',len(rows),'sources; not final membership completion',flush=True)
    else:main()
