"""R2 completeness, typed RDF authority, disjoint splits and actual SQL audits."""
import sys,os,platform,ast,math,datetime,collections,concurrent.futures,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from rdflib import Graph,RDF
from fur.io import load,dump,sha256
from fur_v5_r2.knowledge_graph import KnowledgeGraph,K,engineering_view
from run_matrix import jobs,strict,BASELINES,CORE,CONTROLS

def graph_check(file):
    file=Path(file);r=load(file);folder=file.parent/'final_graph';g=KnowledgeGraph(load(folder/'knowledge.json')['scope']);g.rdf.parse(folder/'knowledge.ttl',format='turtle');g.geometry=load(folder/'geometry_registry.json')
    operations=set(g.rdf.subjects(RDF.type,K.RecoveryOperation));products={t for op in operations for t in g.rdf.objects(op,K.produces)};assert not operations&products,str(file)
    executions=set(g.rdf.subjects(RDF.type,K.OperationExecution));assert len(executions)==r['operation_count'],str(file)
    assert all(len(list(g.rdf.objects(e,K.operation)))==1 and len(list(g.rdf.objects(e,K.result)))==1 for e in executions)
    view=engineering_view(g);same=all(view[k]==r['state'][k] for k in ['spaces','boundaries','windows']);assert same,str(file)
    stats=collections.Counter()
    for t in r['inference']['levels']:
        assert t['spent']<=t['budget']+1e-9 and t['hypotheses']['evaluated_hypotheses']<=192
        assert all(o['preconditions_satisfied'] for o in t['operations'])
        assert all(gap['evidence']['kind']=='supported_geometric_query_only' for gap in t['topology']['gaps'])
        stats['operations']+=len(t['operations']);stats['new_candidate_operations']+=sum(bool(o['result'].get('added')) for o in t['operations']);stats['invalidations']+=sum(u['to']=='Invalidated' for u in t['updates']);stats['refinements']+=len(t['feedback'])
    return {'path':str(file.parent.relative_to(ROOT)),'method':file.parent.name,'runner_method':r['method'],'rdf_geometry_matches':same,'typed_operation_output_disjoint':True,'execution_nodes':len(executions),'trace_counts':dict(stats)}

def main():
    freeze=load(ROOT/'configs/v5/frozen_protocol_r2.json');original=load(ROOT/'configs/v5/frozen_protocol.json');v4=load(ROOT/'configs/v4/frozen_protocol.json')
    for label,record in [('R2',freeze),('R0',original),('V4',v4)]:
        bad=[p for p,h in record['files'].items() if sha256(ROOT/p)!=h];assert not bad,(label,bad)
    missing=[];states=collections.Counter();files=[];expected=0;split=collections.defaultdict(set);digests=collections.defaultdict(set)
    for job in jobs():
        split[job['case_id']].add(job['cohort']);digests[sha256(ROOT/job['clean'])].add(job['cohort'])
        for method in BASELINES+['Building-Routing','Local-Routing','Oracle-Routing']+CORE+(CONTROLS if strict(job) else []):
            expected+=1;folder=ROOT/'experiments/v5_r2/matrix'/job['id']/method
            if not (folder/'result.json').exists():missing.append((job['id'],method));continue
            row=load(folder/'result.json');states[row['status']]+=1
            if (folder/'final_graph/knowledge.ttl').exists():files.append(folder/'inference.json')
    assert not missing,missing;assert all(len(s)==1 for s in split.values()) and all(len(s)==1 for s in digests.values())
    with concurrent.futures.ProcessPoolExecutor(max_workers=24) as pool:graphs=list(pool.map(graph_check,files))
    trace=collections.Counter()
    for row in graphs:
        if row['method']=='RAEK-V5':trace.update(row['trace_counts'])
    shared_jobs=[j for j in jobs() if strict(j)];shared_records=0
    for job in shared_jobs:
        row=load(ROOT/'experiments/v5_r2/shared_pool'/job['id']/'results.json');assert {x['method'] for x in row['records']}=={'FinalPool-Independent','FinalPool-Joint','FinalPool-Separator','SameWalls-CCR'};shared_records+=len(row['records'])
    prohibited=[]
    for file in (ROOT/'src/fur_v5_r2').glob('*.py'):
        if file.name=='evaluation.py':continue
        for node in ast.walk(ast.parse(file.read_text())):
            if isinstance(node,ast.ImportFrom) and any(s in (node.module or '') for s in ['evaluation','information','independent_buildings']):prohibited.append((file.name,node.module))
    assert not prohibited,prohibited
    sys.path.insert(0,str(ROOT/'scripts/v3'));spec=importlib.util.spec_from_file_location('sql_audit_v3',ROOT/'scripts/v3/audit.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    directories=set();energy_status=collections.Counter();crosswalk=[]
    for job in load(ROOT/'configs/v5/energy_jobs.json'):
        folder=ROOT/'experiments/v5_r2/energy'/job['id'];row=load(folder/'result.json');energy_status[row['status']]+=1;performance=row.get('performance',{})
        if performance.get('status')=='ok':directories.add(performance['source_directory'])
        if row['status']!='ok':continue
        assert performance.get('status')=='ok'
        if row['method']=='Reference':continue
        comparison=load(folder/'comparison.json');checks=[]
        for channel,v in comparison['building_and_zone'].items():
            records=[z for z in comparison['zone_metrics'] if z['channel']==channel];checks += [math.isclose(sum(z['crosswalk_predicted_kwh'] for z in records)+v['unmapped_predicted_kwh'],v['predicted_kwh'],rel_tol=1e-9,abs_tol=1e-5),math.isclose(v['predicted_kwh'],performance[channel+'_kwh'],rel_tol=1e-9,abs_tol=1e-5)]
        assert all(checks),job['id'];crosswalk.append({'id':job['id'],'passed':True})
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:sql=list(pool.map(module.sql_audit,sorted(directories)))
    assert all(r['passed'] for r in sql)
    independent=load(ROOT/'results/v5/independent_inventory.json');assert independent['method_freeze_sha256']==sha256(ROOT/'configs/v5/frozen_protocol.json');freeze_time=datetime.datetime.fromisoformat(original['created_utc']).timestamp();data_checks=[]
    for building in independent['buildings']:
        folder=ROOT/'data/v5/independent'/building['case_id'];assert sha256(folder/'clean.geo')==building['clean_sha256'] and sha256(folder/'reference.json')==building['reference_sha256'] and (folder/'clean.geo').stat().st_mtime>=freeze_time;data_checks.append(building['case_id'])
    result={'status':'passed','revision':'R2','freeze_sha256':sha256(ROOT/'configs/v5/frozen_protocol_r2.json'),'original_freeze_sha256':sha256(ROOT/'configs/v5/frozen_protocol.json'),'frozen_files':len(freeze['files']),'parent_frozen_files_unchanged':len(v4['files']),'original_v5_frozen_files_unchanged':len(original['files']),'expected_reconstructions':expected,'actual_reconstructions':sum(states.values()),'missing':missing,'reconstruction_statuses':dict(states),'rdf_view_checks':graphs,'trace_counts':dict(trace),'typed_graph_checks':len(graphs),'shared_pool_conditions':len(shared_jobs),'shared_pool_records':shared_records,'prohibited_inference_imports':prohibited,'crosswalk_checks':crosswalk,'energy_statuses':dict(energy_status),'unique_sql_audits':sql,'independent_buildings':len(data_checks),'building_and_duplicate_cohorts_disjoint':True,'independent_data_generated_after_original_freeze':True,'R2_corrected_after_independent_data_inspection':True}
    raw_dirs=['data/v5','experiments/v5','experiments/v5_r2'];raw=[]
    for name in raw_dirs:
        sizes=[p.stat().st_size for p in (ROOT/name).rglob('*') if p.is_file()];raw.append({'path':name,'files':len(sizes),'bytes':sum(sizes)})
    dump(ROOT/'results/v5/server_inventory.json',{'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'host':'ubuntuA6000','root':str(ROOT),'locations':raw,'revision':'R2','frozen_protocol':result['freeze_sha256'],'raw_data_local_sync':False,'python_version':sys.version,'platform':platform.platform(),'logical_cpus':os.cpu_count(),'resource_notes':'shared host; main reconstruction queue 48 workers, supplemental independent queue 16 at nice 10; OMP/OPENBLAS 1; later energy queue 24 workers; wall costs are not controlled isolated benchmarks','raw_policy':'all original R0 and corrected R2 geometries, graphs, IDFs, SQL and hourly outputs remain on server'})
    dump(ROOT/'results/v5/final_audit.json',result);print({k:v for k,v in result.items() if k not in ['rdf_view_checks','crosswalk_checks','unique_sql_audits']})
if __name__=='__main__':main()
