"""Read-only integrity, denominator, provenance and actual-solver audits."""
import argparse,collections,concurrent.futures,datetime,importlib.metadata,json,platform,re,sqlite3,subprocess
from pathlib import Path
import pandas as pd
import numpy as np
from common import ROOT,load,dump,sha256,reference_quality,digest
from fur.simulation import ENERGYPLUS,WEATHER

def solver_audit(folder):
    folder=Path(folder);r=load(folder/'simulation_result.json');assert r['simulation_executed']
    assert sha256(folder/'in.idf')==r['idf_sha256']
    assert r['weather_sha256']==sha256(WEATHER) and r['engine_sha256']==sha256(ENERGYPLUS)
    row={'directory':str(folder.relative_to(ROOT)),'status':r['status'],'idf_sha256':r['idf_sha256'],'weather_sha256':r['weather_sha256'],'engine_sha256':r['engine_sha256']}
    if r['status']=='ok':
        assert sha256(folder/'zone_hourly.csv.gz')==r['zone_hourly_sha256']
        cached=ROOT/'results/paper_validation/compact/unique_solver_audit.json'
        if cached.exists():
            old=next((v for v in load(cached) if v['directory']==row['directory']),None)
            if old and old.get('annual_hourly_conservation') and old['idf_sha256']==r['idf_sha256'] and old.get('hourly_sha256')==r['zone_hourly_sha256'] and old.get('sql_sha256')==sha256(folder/'eplusout.sql'):
                return dict(old,audit_reused_after_content_hash_verification=True)
        with sqlite3.connect(folder/'eplusout.sql') as db:
            q=pd.read_sql_query("""SELECT d.KeyValue,d.Name,COUNT(*) AS n,SUM(r.Value)/3.6e6 AS energy,MAX(r.Value)/3.6e6 AS peak
            FROM ReportData r JOIN ReportDataDictionary d USING(ReportDataDictionaryIndex)
            JOIN Time t USING(TimeIndex) JOIN EnvironmentPeriods e USING(EnvironmentPeriodIndex)
            WHERE COALESCE(t.WarmupFlag,0)=0 AND e.EnvironmentType=3 AND d.ReportingFrequency='Hourly'
            AND d.Name IN ('Zone Ideal Loads Supply Air Total Heating Energy','Zone Ideal Loads Supply Air Total Cooling Energy')
            GROUP BY d.KeyValue,d.Name""",db)
        assert len(q)>0 and (q.n==8760).all(),str(folder)
        a=pd.read_csv(folder/'zone_annual.csv');merged=q.merge(a,on=['KeyValue','Name']);assert len(merged)==len(a)==len(q)
        assert np.allclose(merged.energy,merged['sum'],rtol=1e-9,atol=1e-6)
        assert np.allclose(merged.peak,merged['max'],rtol=1e-9,atol=1e-6)
        errors={}
        for label,variable in [('heating','Heating'),('cooling','Cooling')]:
            value=float(q[q.Name.str.contains(variable)].energy.sum());error=abs(value-r[label+'_kwh']);assert error<=max(1e-5,abs(value)*1e-8);errors[label]=error
        row.update(zones=len(q)//2,hours_per_zone=8760,annual_hourly_conservation=True,building_zone_errors_kwh=errors,sql_sha256=sha256(folder/'eplusout.sql'),hourly_sha256=r['zone_hourly_sha256'],audited_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    return row

def provenance():
    from energy import graph_from
    from fur_v6.evidence_graph import key
    rows=[];public_traces=[]
    for name in ['task_models','public_models']:
        for m in load(ROOT/f'results/paper_validation/{name}.json'):
            if m['status']!='ok':
                if name=='public_models':public_traces.append({'case_id':m['case_id'],'condition':m['condition'],'status':m['status'],'error':m.get('error'),'goals':[]})
                continue
            folder=ROOT/m['directory'];g=graph_from(folder/'graph');s=load(folder/'state.json');boundaries=['engineering:'+b['name'] for b in s['boundaries']];missing=[n for n in boundaries if not g.targets(n,'derivedFrom')]
            row={'case_id':m['case_id'],'role':m['role'],'spaces':len(s['spaces']),'boundaries':len(boundaries),'boundaries_with_origin':len(boundaries)-len(missing),'missing_origin':missing,'graph_sha256':sha256(folder/'graph/knowledge.ttl'),'state_sha256':sha256(folder/'state.json')}
            assert not missing,row
            if m['role']=='Reconstructed' or name=='public_models':
                model_deps=set(g.targets('engineering_model','dependsOn'));assert set(boundaries)<=model_deps
                row['model_depends_on_all_boundaries']=True
            rows.append(row)
            if name=='public_models':
                path=ROOT/'experiments/paper_validation/public'/m['case_id']/m['condition']/'inference/inference.json';r=load(path);examples=[]
                window_corners=[]
                for w in s['windows']:
                    if len(w['vertices'])<=4:continue
                    v=np.asarray(w['vertices'],float);previous=v-np.roll(v,1,axis=0);following=np.roll(v,-1,axis=0)-v
                    count=int(sum(np.linalg.norm(np.cross(a,b))>1e-8*max(np.linalg.norm(a)*np.linalg.norm(b),1) for a,b in zip(previous,following)))
                    window_corners.append((len(v),count))
                for accepted in [True,False]:
                    goal=next((v for v in r['goals'] if v['accepted']==accepted),None)
                    if goal is None:continue
                    candidates=[]
                    for i in goal['candidate_ids'][:4]:
                        c=r['candidates'][i];wall='wall:'+key(c);records=[]
                        for group in g.targets(wall,'dependsOn'):
                            for eid in g.targets(group,'consistsOf'):
                                record=g.get(eid,'record')
                                if record:records.append({'family':record['family'],'origin':record['origin'],'applicable':record['applicable'],'polarity':record['polarity'],'observation_count':len(record['observations']),'observation_examples':record['observations'][:3],'evidence_node':eid})
                        candidates.append({'candidate_index':i,'wall_node':wall,'current_state':g.state(wall),'selected':i in r['selected'],'a':c['a'],'b':c['b'],'z0':c['z0'],'z1':c['z1'],'probability':r['probabilities'][i],'support_vector':r['vectors'][i],'records':records})
                    examples.append({'goal_id':goal['id'],'floor':goal['floor'],'accepted':goal['accepted'],'candidate_count':len(goal['candidate_ids']),'displayed_candidates':candidates})
                public_traces.append({'case_id':m['case_id'],'condition':m['condition'],'status':'ok','inference_path':str(path.relative_to(ROOT)),'selection':'first verified and first unresolved goal in stored order, without reference truth; at most four candidate details per goal','all_goals':len(r['goals']),'verified_goals':sum(v['accepted'] for v in r['goals']),'engineering_spaces':len(s['spaces']),'engineering_boundaries':len(boundaries),'window_vertex_counts':dict(collections.Counter(len(w['vertices']) for w in s['windows'])),'more_than_four_vertex_corner_counts':[{'stored_vertices':k[0],'noncollinear_corners':k[1],'windows':v} for k,v in sorted(collections.Counter(window_corners).items())],'corner_diagnostic':'Post-hoc inspection of saved engineering geometry only: cross-product norm > 1e-8 * max(adjacent-edge norm product,1); not a repaired export or new solver run','boundary_origin_complete':not missing,'goals':examples})
    dump(ROOT/'results/paper_validation/compact/public_knowledge_traces.json',public_traces)
    return rows

def envelope_audit():
    from fur_paper.dependency_update import canonical_signature
    rows=[]
    def area(vertices):
        a=np.asarray(vertices,float);return float(np.linalg.norm(np.cross(a,np.roll(a,-1,axis=0)).sum(axis=0))*.5)
    for m in load(ROOT/'results/paper_validation/task_models.json'):
        if m['status']!='ok':continue
        s=load(ROOT/m['directory']/'state.json');values=collections.defaultdict(float)
        for b in s['boundaries']:
            if b['outside']!='Surface':values[b['type']+'_'+b['outside']]+=area(b['vertices'])
        values['windows']=sum(area(w['vertices']) for w in s['windows'])
        rows.append({'case_id':m['case_id'],'role':m['role'],'areas_m2':dict(values),'canonical_geometry_signature':canonical_signature(s)})
    for case in {r['case_id'] for r in rows}:
        rr=[r['areas_m2'] for r in rows if r['case_id']==case]
        for k in set().union(*(r.keys() for r in rr)):
            values=[r.get(k,0) for r in rr];assert max(values)-min(values)<1e-6,(case,k,values)
    dump(ROOT/'results/paper_validation/compact/envelope_and_geometry_audit.json',rows);return {'model_records':len(rows),'common_exterior_and_window_areas_verified':True,'absolute_area_tolerance_m2':1e-6,'no_window_ambiguity_scenarios':['identifiability_00','identifiability_01']}

def main():
    parent=load(ROOT/'configs/paper_validation/parent_assets.json');freeze=load(ROOT/'configs/paper_validation/method_freeze.json')
    for inventory in [parent,freeze]:
        for name,h in inventory['files'].items():assert sha256(ROOT/name)==h,name
    matrix={};inputs={};e2audits=[];updates=[]
    for cohort,ninputs,nrows,ncases in [('development',36,160,4),('independent',120,528,12)]:
        js=load(ROOT/f'configs/paper_validation/{cohort}_inputs.json');rs=load(ROOT/f'results/paper_validation/e1_{cohort}.json');assert len(js)==ninputs and len(rs)==nrows
        expected={(j['id'],m) for j in js for m in ['CCR-Full','GeometryEvidence','V4-Horizontal-Robust','Paper-RAEK']+(['FixedPool-Paper'] if j['mechanism']=='access' else [])};assert expected=={(r['id'],r['method']) for r in rs}
        for j in js:assert sha256(ROOT/j['path'])==j['observed_sha256']
        for case in {j['case_id'] for j in js}:
            access=[j['observed_sha256'] for j in js if j['case_id']==case and j['mechanism']=='access'];assert len(access)==4 and len(set(access))==1
        for identifier in {r['id'] for r in rs}:
            denominators=[r['metrics']['missing_global_m2'] for r in rs if r['id']==identifier and r['status']=='ok'];assert max(denominators,default=0)-min(denominators,default=0)<1e-6
        for r in rs:
            if r['status']=='ok':
                for k in ['missing_recovery','separation_recovery','candidate_coverage_global']:
                    v=r['metrics'].get(k);assert v is None or -1e-7<=v<=1+1e-7,(r['id'],k,v)
        matrix[cohort]={'inputs':len(js),'buildings':len({j['case_id'] for j in js}),'method_records':len(rs),'statuses':dict(collections.Counter(r['status'] for r in rs)),'fixed_denominators_equal':True,'all_observed_hashes_unchanged':True,'same_access_inputs':True}
        inputs[cohort]=js
        cases=load(ROOT/f'results/paper_validation/e2_{cohort}.json');assert len(cases)==ncases
        policies=0;goals=0
        for c in cases:
            for r in c['rows']:
                goals+=1;subsets=r['enumeration']['subsets'];assert len(subsets)==16 and len(r['acquisition'])==8
                successful=[set(t['sources']) for t in subsets if t['accepted']];minimal=[s for s in successful if not any(t<s for t in successful)];assert {tuple(sorted(x)) for x in minimal}=={tuple(sorted(x)) for x in r['enumeration']['minimal_support_sets']}
                for p in r['acquisition']:
                    policies+=1;assert not p['executor_failures'] and not p['repeated_operations'];assert 'Reasoner.ready/execute/run' in p['executor']
                    expected=next(x for x in subsets if set(x['sources'])==set(p['sources']));assert p['final']['accepted']==expected['accepted'];assert np.allclose(p['final']['probabilities'],expected['probabilities'],atol=1e-10,rtol=0)
                    if p['strategy']=='Full-Evidence' and p['budget']==4:assert p['full_evidence_completed'] and p['actual_operations']==4
        e2audits.append({'cohort':cohort,'cases':len(cases),'goals':goals,'subsets':goals*16,'policies':policies,'subset_acquisition_consistent':True,'minimal_sets_complete':True,'actual_inherited_executor':True,'repeated_operations':0})
        events=load(ROOT/f'results/paper_validation/e3_{cohort}.json');assert len(events)==24
        for r in events:
            if r['status']=='ok':assert r['update_consistent'] and r['knowledge_states_consistent'] and r['idf_equal'] and r['unaffected_floors_preserved'] and r['affected_identification_recall']==1 and r['active_model_state']=='Inferred'
        updates.append({'cohort':cohort,'events':len(events),'statuses':dict(collections.Counter(r['status'] for r in events)),'consistent':sum(r.get('update_consistent',False) for r in events),'knowledge_consistent':sum(r.get('knowledge_states_consistent',False) for r in events),'idf_consistent':sum(r.get('idf_equal',False) for r in events)})
    new=load(ROOT/'results/paper_validation/new_building_inventory.json');assert new['freeze_sha256']==sha256(ROOT/'configs/paper_validation/method_freeze.json') and new['generated_after_freeze'];assert len(set(new['geometry_sha256']))==12
    for j in {j['case_id']:j for j in inputs['independent']}.values():assert reference_quality(load(ROOT/j['reference']))['valid']
    tasks=load(ROOT/'configs/paper_validation/energy_plan.json')['tasks'];execution=load(ROOT/'results/paper_validation/energy_execution.json');assert len(tasks)==len(execution)==148 and {r['id'] for r in tasks}=={r['id'] for r in execution}
    sources=set()
    for r in execution:
        if r['solver_status']=='not_run':assert r['status']=='conversion_failed';continue
        perf=r['performance'];assert perf['simulation_executed'];assert r['idf_sha256']==perf['idf_sha256'];assert sha256(ROOT/r['raw_directory']/'model.idf')==r['idf_sha256'];sources.add(perf['source_directory'])
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:solvers=list(pool.map(solver_audit,sorted(sources)))
    dump(ROOT/'results/paper_validation/compact/unique_solver_audit.json',solvers)
    energy={'planned':148,'statuses':dict(collections.Counter(r['status'] for r in execution)),'new_solver_executions':sum(r['solver_status']!='not_run' and not r['cache_hit'] for r in execution),'exact_reused_memberships':sum(r['cache_hit'] for r in execution),'unique_solver_signatures':len(solvers),'unique_successful_annual_sql':sum(r['status']=='ok' for r in solvers),'new_plus_reused_equals_executed':True}
    assert energy['new_solver_executions']+energy['exact_reused_memberships']==sum(r['solver_status']!='not_run' for r in execution)
    public=load(ROOT/'results/paper_validation/public_case_audit.json');selection=load(ROOT/'configs/paper_validation/public_case_selection.json');assert len(public)==15 and selection['audit_sha256']==sha256(ROOT/'results/paper_validation/public_case_audit.json');models=load(ROOT/'results/paper_validation/public_models.json');assert len(models)==8 and {r['case_id'] for r in models}==set(selection['selected'])
    runtime=load(ROOT/'configs/paper_validation/public_runtime_revision.json');assert runtime['adapter_sha256']==sha256(ROOT/'scripts/paper_validation/public_runtime.py');assert runtime['original_module_sha256']==sha256(ROOT/'src/fur_v6/evidence_semantics.py');assert runtime['method_freeze_sha256']==sha256(ROOT/'configs/paper_validation/method_freeze.json');assert all(r['record_values_and_order_identical'] for r in runtime['equivalence_checks'])
    parallel=load(ROOT/'configs/paper_validation/public_parallel_revision.json');assert parallel['adapter_sha256']==sha256(ROOT/'scripts/paper_validation/public_parallel.py');assert parallel['frozen_module_sha256']==sha256(ROOT/'src/fur_v6/evidence_semantics.py');assert parallel['method_freeze_sha256']==sha256(ROOT/'configs/paper_validation/method_freeze.json')
    runtime_run=load(ROOT/'experiments/paper_validation/public/public_10/parallel_runtime_execution.json');assert runtime_run['revision_sha256']==sha256(ROOT/'configs/paper_validation/public_parallel_revision.json') and runtime_run['adapter_sha256']==parallel['adapter_sha256'];assert runtime_run['original_evidence_function_used']
    for i,batch in enumerate(runtime_run['original_query_batches']):
        path=ROOT/'experiments/paper_validation/public/public_10/parallel_evidence'/str(i)/'records.json'
        assert sha256(path)==batch['records_sha256'] and len(load(path))==batch['candidate_queries']
        assert batch['record_values_and_order_retained'] and all(r['serial_and_cached_records_equal'] for r in batch['serial_identity_checks'])
    observations=[]
    for case in ['identifiability_00','identifiability_01']:
        rows=[r for r in load(ROOT/'results/paper_validation/task_models.json') if r['case_id']==case and r['status']=='ok'];assert len(rows)==3;assert len({r['observation_path'] for r in rows})==1
        observations.append({'case_id':case,'shared_observation_sha256':sha256(ROOT/rows[0]['observation_path']),'one_inference_for_both_declared_structures':True})
    version={name:importlib.metadata.version(name) for name in ['numpy','scipy','shapely','pandas','rdflib','eppy','matplotlib','scikit-learn']}
    result={'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'parent_commit':parent['parent_commit'],'parent_files_verified':len(parent['files']),'frozen_files_verified':len(freeze['files']),'changed_frozen_files':[],'new_inputs_generated_after_freeze':True,'reference_valid_new_buildings':12,'e1':matrix,'e2':e2audits,'e3':updates,'energy':energy,'public_cases_audited':15,'public_cases_preselected':selection['selected'],'public_model_statuses':dict(collections.Counter(r['status'] for r in models)),'same_observation_checks':observations,'provenance':provenance(),'python':platform.python_version(),'packages':version,'platform':platform.platform(),'energyplus_version':subprocess.check_output([str(ENERGYPLUS),'--version'],text=True).strip(),'energyplus_sha256':sha256(ENERGYPLUS),'weather_sha256':sha256(WEATHER),'raw_data_local_sync':False}
    result['post_freeze_public_runtime_revision']={'scope':'public_10 only','revision_sha256':sha256(ROOT/'configs/paper_validation/public_parallel_revision.json'),'unchanged_frozen_source':True,'final_geometric_queries':'original frozen EvidenceContext.evidence in independent processes; exact context cache','superseded_short_circuit_equivalent_queries_checked':sum(r['candidate_queries'] for r in runtime['equivalence_checks']),'execution':runtime_run}
    result['e5_envelope_and_apertures']=envelope_audit()
    dump(ROOT/'results/paper_validation/delivery_audit.json',result)
    inventory=[]
    for folder in ['data/paper_validation','experiments/paper_validation']:
        root=ROOT/folder;files=[p for p in root.rglob('*') if p.is_file()];inventory.append({'server_directory':str(root),'files':len(files),'bytes':sum(p.stat().st_size for p in files),'copied_to_local_or_git':False})
    dump(ROOT/'results/paper_validation/server_inventory.json',{'host':'ubuntuA6000','root':str(ROOT),'raw_roots':inventory,'lookup':{'E1':'experiments/paper_validation/e1/<input>/<method>','E2':'experiments/paper_validation/e2/<input>/<goal_scope>/<strategy_budget>','E3':'experiments/paper_validation/e3/<input>/<event>/<before/full/incremental/flat_then_revision>','E4':'experiments/paper_validation/e4','models':'experiments/paper_validation/engineering_models/<case>/<role>','public':'experiments/paper_validation/public/<case>/<condition>','energy':'experiments/paper_validation/energy/<task>','solver_outputs':'experiments/paper_validation/energy_cache/<exact-content-signature>','preserved_development_drafts':'experiments/paper_validation/revisions'},'individual_checksums':'Input SHA in manifests, graph/state hashes in delivery_audit, exact IDF/weather/engine and SQL/hourly SHA in compact/unique_solver_audit.json'})
    print('DELIVERY AUDIT',energy,flush=True)

def manifest():
    expected_reports={'APPLICABILITY_DOMAIN','METHOD_INTEGRATION','INFORMATION_RECOVERABILITY','EXECUTABLE_KNOWLEDGE_REASONING','TASK_SUFFICIENCY','REAL_BUILDING_VALIDATION','CONTRIBUTION_EVIDENCE_INDEX','EXPERIMENT_REPORT'}
    reports=list((ROOT/'reports/paper_validation').glob('*.md'));assert {p.stem for p in reports}==expected_reports
    figures=list((ROOT/'figures/paper_validation').glob('*.png'));assert len(figures)==8
    links=0
    for p in reports:
        for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if target.startswith(('https://','http://','#')):continue
            destination=(p.parent/target.split('#',1)[0]).resolve()
            assert destination.is_relative_to(ROOT) and (destination.exists() or destination==ROOT/'results/paper_validation/delivery_manifest.json'),(str(p),target)
            links+=1
    files=[]
    for folder in ['src/fur_paper','scripts/paper_validation','configs/paper_validation','references/paper_validation','reports/paper_validation','figures/paper_validation','results/paper_validation/compact']:
        files += [p for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ['.pyc','.upload']]
    for name in ['README.md','results/paper_validation/.gitignore','results/paper_validation/new_building_inventory.json','results/paper_validation/executable_gate.json','results/paper_validation/delivery_audit.json','results/paper_validation/server_inventory.json']:
        if (ROOT/name).exists():files.append(ROOT/name)
    forbidden={'.geo','.ttl','.idf','.sql','.gz','.epw','.skp'};assert not any(p.suffix.lower() in forbidden for p in files)
    result={'files':{str(p.relative_to(ROOT)):sha256(p) for p in sorted(set(files))},'bytes':sum(p.stat().st_size for p in set(files)),'raw_files_included':False,'self_excluded':True,'reports_verified':len(reports),'qualitative_figures_verified':len(figures),'relative_report_links_verified':links}
    dump(ROOT/'results/paper_validation/delivery_manifest.json',result);print('MANIFEST',len(result['files']),result['bytes'],flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--manifest',action='store_true');a=ap.parse_args();(manifest if a.manifest else main)()
