"""Freeze only after the actual validation and mechanism audits."""
import ast,datetime,platform,importlib.metadata,subprocess
from common import ROOT,load,dump,sha256,digest
from fur.io import read_geo
from data import SPEC,geometry_hash

def audit():
    parent=load(ROOT/'configs/v5_1/method_freeze.json');parent_checks={p:sha256(ROOT/p)==h for p,h in parent['files'].items()};assert all(parent_checks.values())
    js=load(ROOT/'configs/v6/learning_inputs.json');groups={}
    for j in {j['case_id']:j for j in js}.values():groups.setdefault(geometry_hash(ROOT/j['clean']),[]).append({'case_id':j['case_id'],'split':j['split']})
    leaks=[g for g in groups.values() if len({r['split'] for r in g})>1];assert not leaks,leaks
    imports=[]
    for p in (ROOT/'src/fur_v6').glob('*.py'):
        tree=ast.parse(p.read_text())
        for n in ast.walk(tree):
            if isinstance(n,ast.ImportFrom) and n.module and any(k in n.module for k in ['evaluation','recoverability','learn','experiment']):imports.append([str(p),n.module])
    assert not imports,imports
    interventions=load(ROOT/'results/v6/evidence_interventions.json');assert interventions['passed'];selection=load(ROOT/'results/v6/method_selection.json');e4=load(ROOT/'results/v6/e4.json');e5=load(ROOT/'results/v6/e5.json');same=load(ROOT/'results/v6/same_pool.json');poolchecks=[]
    for ident in sorted({r['id'] for r in e5}):
        rr=[r for r in e5 if r['id']==ident and r['method'].startswith('Same-Hypothesis')];assert len(rr)==2;poolchecks.append(all(a['hypothesis_set_sha256']==b['hypothesis_set_sha256'] for a,b in zip(rr[0]['trace'],rr[1]['trace'])))
    assert all(poolchecks);assert all(not r['formal_changed'] for r in e4 if r['method'] in ['KG-Evidence-Update','Feature-Recalculation'])
    transactions=[]
    for r in load(ROOT/'results/v6/revalidation_matrix.json'):
        if r['method']=='V6-Selective':
            assert r['status']=='ok';transactions+=load(ROOT/r['inference_directory']/'inference.json')['transactions']
    assert all(t['rollback_exact'] and t['observed_geometry_unchanged'] and t['unaffected_storeys_unchanged'] for t in transactions)
    assert load(ROOT/'results/v6/generator_energy_smoke.json')['solver']['status']=='ok'
    result={'parent_unchanged':parent_checks,'exact_duplicate_source_groups':[g for g in groups.values() if len(g)>1],'cross_split_exact_duplicates':leaks,'inference_imports_reference_modules':imports,'e2_checks':len(interventions['interventions']),'e2_passed':True,'e3_rows':len(same),'e4_rows':len(e4),'e5_rows':len(e5),'same_hypothesis_sets':all(poolchecks),'actual_revalidation_transactions_checked':len(transactions),'transaction_invariants_passed':True,'development_energy_smoke_passed':True,'gate1':load(ROOT/'results/v6/gate1.json'),'gate2_and_3_validation':selection['gate_passed'],'test_generated':(ROOT/'configs/v6/test_inputs.json').exists()};dump(ROOT/'results/v6/pre_freeze_audit.json',result);return result

if __name__=='__main__':
    result=audit();assert result['gate2_and_3_validation'],'Validation noninferiority gate failed: diagnose before expanding';assert not result['test_generated'];target=ROOT/'configs/v6/method_freeze.json';assert not target.exists()
    files=list((ROOT/'src/fur_v6').glob('*.py'))+[p for p in (ROOT/'scripts/v6').glob('*.py') if p.stem not in ['analyze','qualitative','write_report','verify_delivery']]+[ROOT/'configs/v6'/n for n in ['protocol.json','development_protocol.json','kg_evidence_model.json','mixed_evidence_model.json','evaluation_cache_parent.json']]+list((ROOT/'configs/v6/semantic_families').glob('*.json'))
    record={'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'parent_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'branch':'research/v6','files':{str(p.relative_to(ROOT)):sha256(p) for p in files},'parent_freeze_sha256':sha256(ROOT/'configs/v5_1/method_freeze.json'),'audit_sha256':sha256(ROOT/'results/v6/pre_freeze_audit.json'),'selection_sha256':sha256(ROOT/'results/v6/method_selection.json'),'new_test_generated':False,'test_specification':SPEC,'python':platform.python_version(),'packages':{n:importlib.metadata.version(n) for n in ['numpy','scipy','shapely','networkx','rdflib','scikit-learn','pandas','eppy','pyshacl']},'noninferiority_margins':load(ROOT/'configs/v6/development_protocol.json')['noninferiority']};dump(target,record);print('FROZEN',record['timestamp_utc'],len(record['files']),flush=True)
