"""Frozen provenance, complete run accounting, RDF/BEM authority and real SQL audit."""
import sys,json,collections,importlib.util,ast,math,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
from fur_v5.simulation import read_final_graph
from run_matrix import jobs,strict,BASELINES,CORE,CONTROLS

def main():
    freeze=load(ROOT/'configs/v5/frozen_protocol.json');mismatches=[p for p,h in freeze['files'].items() if sha256(ROOT/p)!=h];assert not mismatches,mismatches
    v4=load(ROOT/'configs/v4/frozen_protocol.json');parent_changes=[p for p,h in v4['files'].items() if sha256(ROOT/p)!=h];assert not parent_changes,parent_changes
    expected=actual=0;missing=[];states=collections.Counter();kg_checks=[];trace_counts=collections.Counter();revised_graphs=0
    for job in jobs():
        methods=BASELINES+['Building-Routing','Local-Routing','Oracle-Routing']+CORE+(CONTROLS if strict(job) else [])
        for method in methods:
            expected+=1;folder=ROOT/'experiments/v5/matrix'/job['id']/method
            if not (folder/'result.json').exists():missing.append((job['id'],method));continue
            actual+=1;r=load(folder/'result.json');states[r['status']]+=1
            if (folder/'final_graph/knowledge.ttl').exists():
                revision=load(folder/'final_graph_provenance_r1/revision.json');assert revision['bem_geometry_unchanged'] and revision['non_execution_triples_unchanged'];assert revision['original_rdf_sha256']==sha256(folder/'final_graph/knowledge.ttl');revised_graphs+=1
        folder=ROOT/'experiments/v5/matrix'/job['id']/'RAEK-V5'
        if (folder/'inference.json').exists():
            r=load(folder/'inference.json')
            if r['state'].get('boundaries') and not r.get('rdf_bem_view_error'):
                view=read_final_graph(folder/'final_graph_provenance_r1');same=all(view[k]==r['state'][k] for k in ['spaces','boundaries','windows']);assert same,job['id'];kg_checks.append({'id':job['id'],'rdf_geometry_matches':same,'provenance_export':'R1'})
            for t in r['inference']['levels']:
                assert t['spent']<=t['budget']+1e-9;trace_counts['operations']+=len(t['operations']);trace_counts['new_candidate_operations']+=sum(bool(op['result'].get('added')) for op in t['operations'])
                assert all(op['preconditions_satisfied'] for op in t['operations'])
                for gap in t['topology']['gaps']:assert gap['evidence'] and gap['evidence']['kind']=='supported_geometric_query_only'
                trace_counts['invalidations']+=sum(u['to']=='Invalidated' for u in t['updates'])
                trace_counts['refinements']+=len(t['feedback'])
    # Inference imports cannot reach the reference evaluator or corruption generator.
    prohibited=[]
    for file in (ROOT/'src/fur_v5').glob('*.py'):
        if file.name=='evaluation.py':continue
        for node in ast.walk(ast.parse(file.read_text())):
            if isinstance(node,ast.ImportFrom) and any(s in (node.module or '') for s in ['evaluation','information','independent_buildings']):prohibited.append((file.name,node.module))
    assert not prohibited,prohibited
    shared_jobs=[j for j in jobs() if strict(j)];missing_shared=[];shared_records=0
    for job in shared_jobs:
        file=ROOT/'experiments/v5/shared_pool'/job['id']/'results.json'
        if not file.exists():missing_shared.append(job['id']);continue
        records=load(file)['records'];assert {r['method'] for r in records}=={'FinalPool-Independent','FinalPool-Joint','FinalPool-Separator','SameWalls-CCR'};shared_records+=len(records)
    assert not missing_shared,missing_shared
    sys.path.insert(0,str(ROOT/'scripts/v3'))
    spec=importlib.util.spec_from_file_location('v3_sql_audit',ROOT/'scripts/v3/audit.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    sql=[];seen=set();energy_status=collections.Counter();crosswalk_checks=[]
    for file in (ROOT/'experiments/v5/energy').glob('*/result.json'):
        r=load(file);energy_status[r['status']]+=1;p=r.get('performance',{});directory=p.get('source_directory')
        if r['status']=='ok' and directory and directory not in seen:
            seen.add(directory);sql.append(module.sql_audit(directory))
        if r['status']=='ok' and r['method']!='Reference':
            comparison=load(file.parent/'comparison.json');valid=True
            for channel,values in comparison['building_and_zone'].items():
                rows=[z for z in comparison['zone_metrics'] if z['channel']==channel]
                valid &= math.isclose(sum(z['crosswalk_predicted_kwh'] for z in rows)+values['unmapped_predicted_kwh'],values['predicted_kwh'],rel_tol=1e-9,abs_tol=1e-5)
                valid &= math.isclose(values['predicted_kwh'],p[channel+'_kwh'],rel_tol=1e-9,abs_tol=1e-5)
            crosswalk_checks.append({'id':r['id'],'passed':bool(valid)})
    assert all(row['passed'] for row in sql),'Real SQL audit failed'
    assert all(row['passed'] for row in crosswalk_checks),'Zone crosswalk conservation failed'
    energy_plan=load(ROOT/'configs/v5/energy_jobs.json');missing_energy=[j['id'] for j in energy_plan if not (ROOT/'experiments/v5/energy'/j['id']/'result.json').exists()]
    assert not missing_energy,missing_energy
    inventory=load(ROOT/'results/v5/independent_inventory.json');assert inventory['method_freeze_sha256']==sha256(ROOT/'configs/v5/frozen_protocol.json')
    freeze_time=datetime.datetime.fromisoformat(freeze['created_utc']).timestamp()
    independent_provenance=[]
    for building in inventory['buildings']:
        folder=ROOT/'data/v5/independent'/building['case_id'];checks={'clean_digest':sha256(folder/'clean.geo')==building['clean_sha256'],'reference_digest':sha256(folder/'reference.json')==building['reference_sha256'],'generated_after_method_freeze':(folder/'clean.geo').stat().st_mtime>=freeze_time}
        assert all(checks.values()),building['case_id'];independent_provenance.append({'case_id':building['case_id'],**checks})
    provenance=load(ROOT/'results/v5/provenance_revision.json');assert provenance['graphs']==revised_graphs and provenance['status']=='passed'
    splits=collections.defaultdict(set);digests=collections.defaultdict(set)
    for job in jobs():splits[job['case_id']].add(job['cohort']);digests[sha256(ROOT/job['clean'])].add(job['cohort'])
    assert all(len(x)==1 for x in splits.values()) and all(len(x)==1 for x in digests.values()),'Building/duplicate crossed evaluation cohorts'
    result={'status':'passed' if not missing else 'incomplete','freeze_sha256':sha256(ROOT/'configs/v5/frozen_protocol.json'),'frozen_files':len(freeze['files']),'parent_frozen_files_unchanged':len(v4['files']),'expected_reconstructions':expected,'actual_reconstructions':actual,'missing':missing,'reconstruction_statuses':dict(states),'rdf_view_checks':kg_checks,'trace_counts':dict(trace_counts),'prohibited_inference_imports':prohibited,'shared_pool_conditions':len(shared_jobs),'shared_pool_records':shared_records,'crosswalk_checks':crosswalk_checks,'energy_statuses':dict(energy_status),'unique_sql_audits':sql,'independent_buildings':len(inventory['buildings']),'building_and_duplicate_cohorts_disjoint':True}
    result['provenance_export_revision']={'revision':'R1','graphs':revised_graphs,'originals_preserved':True,'geometry_unchanged':True}
    result['independent_data_provenance']=independent_provenance
    raw_dirs=['data/v5','experiments/v5/prepared','experiments/v5/development','experiments/v5/confirmation_final_rdf','experiments/v5/matrix','experiments/v5/shared_pool','experiments/v5/energy','experiments/v5/energy_cache']
    raw=[]
    for name in raw_dirs:
        sizes=[p.stat().st_size for p in (ROOT/name).rglob('*') if p.is_file()];raw.append({'path':name,'files':len(sizes),'bytes':sum(sizes)})
    dump(ROOT/'results/v5/server_inventory.json',{'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'host':'ubuntuA6000','root':str(ROOT),'freeze_sha256':result['freeze_sha256'],'locations':raw,'policy':'raw geometry, RDF, full traces, IDF, SQL and hourly outputs remain on server','python_version':sys.version,'key_delivery':'results/v5/key_files_manifest.json'})
    dump(ROOT/'results/v5/final_audit.json',result);print(json.dumps({k:v for k,v in result.items() if k not in ['rdf_view_checks','unique_sql_audits']},indent=2));assert not missing
if __name__=='__main__':main()
