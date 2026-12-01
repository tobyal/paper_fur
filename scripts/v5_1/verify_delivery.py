"""Final reproducibility/completeness audit; failures count as recorded outcomes."""
import sys,subprocess,collections,datetime,ast
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load,dump,sha256
from experiment import identity
from run_matrix import inputs
from energy_matrix import ENERGY_ROOT

if __name__=='__main__':
    issues=[];record={'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    for name,path in [('parent_R3','configs/v5/frozen_protocol_r3.json'),('method_V51','configs/v5_1/method_freeze.json')]:
        frozen=load(ROOT/path);changed=[p for p,h in frozen['files'].items() if not (ROOT/p).exists() or sha256(ROOT/p)!=h];record[name]={'checked_files':len(frozen['files']),'changed':changed};issues+=changed
    tracked=subprocess.check_output(['git','diff','--name-only','--diff-filter=MDRT','48d8534472efe9575c263c3a1d1f8fa8d80513f8'],cwd=ROOT,text=True).splitlines();legacy=[p for p in tracked if not any(p.startswith(d+'/v5_1/') for d in ['src','scripts','configs','references','results','reports'])];record['previous_tracked_files_changed']=legacy;issues+=legacy
    js=inputs();suites={}
    for suite in ['known','independent','mechanisms','identifiability','b0_diagnostic']:
        plan=load(ROOT/f'configs/v5_1/{suite}_plan.json')['tasks'];rows=load(ROOT/f'results/v5_1/{suite}_matrix.json');expected={(r['input_id'],r['method'],r['intervention']) for r in plan};actual={(r['id'],r['method'],r['intervention']) for r in rows}
        bad=[]
        for r in rows:
            signature,out=identity(js[r['id']],r['method'],r['configuration'],ROOT/'experiments/v5_1/matrix',r['intervention'])
            if r['signature']!=signature:bad.append(r['id']+'/'+r['method'])
        suites[suite]={'planned':len(plan),'recorded':len(rows),'statuses':dict(collections.Counter(r['status'] for r in rows)),'missing':list(expected-actual),'extra':list(actual-expected),'signature_mismatches':bad};issues+=list(expected-actual)+list(actual-expected)+bad
    record['suites']=suites;energy=load(ROOT/'results/v5_1/energy_matrix.json');plan=load(ROOT/'configs/v5_1/energy_plan.json')['tasks'];expected={t['id'] for t in plan};actual={r['id'] for r in energy};issues+=list(expected-actual)+list(actual-expected)
    record['energy']={'planned':len(plan),'recorded':len(energy),'statuses':dict(collections.Counter(r['status'] for r in energy)),'solver_statuses':dict(collections.Counter(r['solver_status'] for r in energy)),'new_launches':sum(r.get('performance',{}).get('simulation_executed',False) and not r['cache_hit'] for r in energy),'exact_cache_hits':sum(r['cache_hit'] for r in energy)}
    for r in energy:
        if r['idf_exported']:
            p=ENERGY_ROOT/r['id']/'entity_idf_mapping.json';mapping=load(p)
            if mapping['idf_sha256']!=r['idf_sha256']:issues.append('IDF mapping hash '+r['id'])
        if r['solver_status']=='ok' and not r['performance'].get('simulation_executed'):issues.append('Unmeasured solver success '+r['id'])
        if r['comparison_status']=='ok' and r['solver_status']!='ok':issues.append('Invalid successful comparison '+r['id'])
    inv=load(ROOT/'results/v5_1/mechanism_audit.json')['invariants'];critical=['operation_budget_violations','hypothesis_budget_violations','missing_H0_competitor','invalid_cut_certificates','existence_topology_bonus_violations','acquisition_invalidations','rollback_integrity_failures','unaffected_geometry_failures','observation_preservation_failures','temporary_formal_state_mutations','rejected_transaction_invalidations','missing_transaction_RDF_links'];record['successful_run_invariants']={k:inv.get(k,0) for k in critical}
    type_errors=[r for r in load(ROOT/'results/v5_1/mechanism_audit.json')['operation_failures'] if 'TypeError(' in r['error']];record['callback_type_errors']=type_errors;issues+=type_errors
    for k in critical:
        if inv.get(k,0):issues.append('Successful-run invariant '+k+': '+str(inv[k]))
    imports=[]
    for p in (ROOT/'src/fur_v5_1').glob('*.py'):
        tree=ast.parse(p.read_text())
        for node in ast.walk(tree):
            if isinstance(node,ast.ImportFrom) and node.module and ('evaluation' in node.module or node.module.endswith('evaluate')):imports.append(str(p.relative_to(ROOT))+':'+node.module)
    record['inference_reference_evaluator_imports']=imports;issues+=imports
    shared=load(ROOT/'results/v5_1/shared_pool.json');pools=collections.defaultdict(set)
    for r in shared:pools[r['input']].add(r['pool_sha256'])
    record['shared_pool_inputs']=len(pools);record['shared_pool_mismatches']=[k for k,v in pools.items() if len(v)!=1];issues+=record['shared_pool_mismatches']
    record['split_leakage']=load(ROOT/'results/v5_1/split_audit.json')['new_split_leakage'];issues+=record['split_leakage'];record['issues']=issues
    for name in ['FOUNDATION_DIAGNOSTICS.md','METHODS_AND_REPRODUCIBILITY.md','EXPERIMENT_REPORT_V5_1.md']:
        if not (ROOT/'reports/v5_1'/name).exists():issues.append('Missing report '+name)
    dump(ROOT/'results/v5_1/delivery_verification.json',record);print('VERIFICATION',record,flush=True);assert not issues,'Inspect delivery_verification.json'
