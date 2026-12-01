"""Final integrity audit; no model selection and no inference changes."""
import collections,datetime
from shapely.geometry import shape,LineString
from common import ROOT,load,dump,digest,sha256
from fur_v5_1.candidates import features
from fur_v6.evidence_semantics import EvidenceContext
from fur_v6.constrained_reasoning import predict
from fur_v6.selective_revision import geometry_id

def strict_condition_audit():
    js=load(ROOT/'configs/v5_1/identifiability_inputs.json');model=load(ROOT/'configs/v6/kg_evidence_model.json');rows=[]
    for case in sorted({j['case_id'] for j in js}):
        a=load(ROOT/next(j['preparation'] for j in js if j['case_id']==case and j['stage']==1));p=load(ROOT/next(j['preparation'] for j in js if j['case_id']==case and j['stage']==3));l=a['levels'][0];foot=shape(l['footprint']);interior=[shape(w) for w in l['observed_lines'] if shape(w).intersection(foot.boundary.buffer(.03)).length<shape(w).length*.5];anchor=max(interior,key=lambda g:g.length);x=anchor.coords[0][0];_,y0,_,y1=foot.bounds;target=LineString([(x,y0+(y1-y0)*.2),(x,y0+(y1-y0)*.8)]);context=EvidenceContext(p['normalized_faces'],p['levels']);c=features(target,p['levels'][0],context.faces,context.levels,['fixed_observed_anchor']);before=predict([c],model,context)[0];n,_=context.register(c);cross=next(r for r in context.graph.records([n]) if r['family']=='cross');condition=context.graph.targets(cross['evidence_node'],'applicableWhen')[0];affected=context.graph.change_condition(condition,False);after=predict([c],model,context)[0];assert after<before-1e-12 and n in affected;context.graph.save(ROOT/'experiments/v6/additional_audit'/case);rows.append({'case_id':case,'before':before,'after':after,'strict_decrease':True,'affected':affected,'recomputed_wall_state':context.graph.state(n),'duplicate_aliases_present':False,'purpose':'isolated applicability intervention independent of preceding duplicate test; post-freeze audit only'})
    return rows

def main():
    freeze=load(ROOT/'configs/v6/method_freeze.json');parent=load(ROOT/'configs/v5_1/method_freeze.json');changed=[name for f in [freeze,parent] for name,h in f['files'].items() if sha256(ROOT/name)!=h];assert not changed,changed;matrices={};transactions=[]
    for suite in ['independent','diagnostic','ablations','identifiability']:
        plan=load(ROOT/f'configs/v6/{suite}_plan.json')['tasks'];rows=load(ROOT/f'results/v6/{suite}_matrix.json');expected={(r['input_id'],r['method']) for r in plan};actual={(r['id'],r['method']) for r in rows};assert len(expected)==len(rows) and expected==actual,(suite,len(plan),len(rows));matrices[suite]={'planned':len(plan),'records':len(rows),'statuses':dict(collections.Counter(r['status'] for r in rows))}
        for r in rows:
            assert (ROOT/r['inference_directory']/'result.json').exists()
            if r['method']=='V6-Selective' and r['status']=='ok':transactions+=load(ROOT/r['inference_directory']/'inference.json')['transactions']
    assert all(t['rollback_exact'] and t['observed_geometry_unchanged'] and t['unaffected_storeys_unchanged'] for t in transactions)
    plan=load(ROOT/'configs/v6/energy_plan.json')['tasks'];rows=load(ROOT/'results/v6/energy_matrix.json');assert len(plan)==len(rows)==740;assert {r['id'] for r in plan}=={r['id'] for r in rows};energy={'planned':len(plan),'records':len(rows),'solver_success':sum(r['solver_status']=='ok' for r in rows),'new_solver_executions':sum(r.get('performance',{}).get('simulation_executed',False) and not r['cache_hit'] for r in rows),'exact_cache_reuses':sum(r['cache_hit'] for r in rows),'statuses':dict(collections.Counter(r['status'] for r in rows))}
    # Truth-equivalent observations must not produce reference-dependent inference.
    identical=[];ir=load(ROOT/'results/v6/identifiability_matrix.json')
    for case in [f'identifiability_{i:02}' for i in range(3)]:
        for method in ['Frozen-V5.1','V6-Direct','V6-Selective']:
            pairs=[r for r in ir if r['case_id']==case and '__stage_0__' in r['id'] and r['method']==method];assert len(pairs)==2 and all(r['status']=='ok' for r in pairs);states=[load(ROOT/r['inference_directory']/'inference.json') for r in pairs];values=[geometry_id(s['state']['architectural_spaces'],[s['candidates'][i] for i in s['selected']]) for s in states];assert values[0]==values[1];identical.append({'case_id':case,'method':method,'same_observation_different_truth_same_structure':True})
    test=load(ROOT/'results/v6/test_inventory.json');assert test['freeze_sha256']==sha256(ROOT/'configs/v6/method_freeze.json');js=load(ROOT/'configs/v6/test_inputs.json');assert len(js)==128 and len({j['case_id'] for j in js})==16
    for j in js:assert load(ROOT/j['preparation'])['input_sha256']==sha256(ROOT/j['path'])
    prior={}
    for name in ['independent','known']:
        p=ROOT/f'results/v5_1/{name}_matrix.json'
        if p.exists():prior.update({r['id']:r for r in load(p) if r['method']=='RAEK-V5.1' and r['status']=='ok'})
    reproduction=[]
    for r in load(ROOT/'results/v6/diagnostic_matrix.json'):
        if r['method']=='Frozen-V5.1' and r['id'] in prior and r['status']=='ok':reproduction.append({'input':r['id'],'differences':{k:r['metrics'][k]-prior[r['id']]['metrics'][k] for k in ['space_f1','wall_surface_f1','adjacency_f1']}})
    result={'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'frozen_files_verified':len(freeze['files']),'parent_files_verified':len(parent['files']),'changed_frozen_files':changed,'matrices':matrices,'energy':energy,'actual_selective_transactions':len(transactions),'transaction_invariants_passed':True,'reference_equivalence_checks':identical,'strict_isolated_condition_interventions':strict_condition_audit(),'frozen_v51_overlap_reproduction':reproduction,'independent_inputs':128,'independent_buildings':16,'test_freeze_provenance_valid':True,'raw_data_local_sync':False};dump(ROOT/'results/v6/delivery_audit.json',result);print('DELIVERY AUDIT',matrices,energy,flush=True)

if __name__=='__main__':main()
