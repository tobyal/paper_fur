"""Actual kernel regression in V6 output paths; never overwrite old results."""
import sys,datetime
from common import ROOT,load,dump,sha256,digest
from fur.evaluate import evaluate
from fur.topology import relations
from fur_v5_1.cell_view import build,partition,spaces
from fur_v5_1.engineering import assemble
from fur_v5_r3.knowledge_graph import engineering_view

if __name__=='__main__':
    frozen=load(ROOT/'configs/v5_1/method_freeze.json');changed=[p for p,h in frozen['files'].items() if sha256(ROOT/p)!=h];assert not changed,changed
    jobs=load(ROOT/'configs/v5_1/existing_inputs.json')+load(ROOT/'configs/v5_1/validation_inputs.json');rows=[]
    for j in jobs:
        if j['variant']!='clean' or j['condition']!='H0' or not j['case_id'].startswith(('independent','v51_validation')):continue
        p=load(ROOT/j['preparation']);ss=[];small=0
        for i,lev in enumerate(p['levels']):
            arrangement=build(lev,p['candidates']);part=partition(arrangement,[]);ss+=spaces(arrangement,part['labels'],f'g1_{i}');small+=sum(v<.01 for v in part['areas'].values())
        metric=evaluate({'spaces':ss,'adjacency':relations(ss)},load(ROOT/j['reference']));state,audit,g=assemble(ss,p['normalized_faces']);readback=engineering_view(g)
        r={'input':j['id'],'space_f1':metric['space_f1'],'tiny_spaces':small,'geometry_valid':audit['geometry']['valid'],'semantic_valid':audit['semantic']['conforms'],'RDF_roundtrip_spaces':digest(readback['spaces'])==digest(state['spaces'])};rows.append(r)
        assert r['space_f1']>.999 and not small and r['geometry_valid'] and r['semantic_valid'] and r['RDF_roundtrip_spaces'],r
    prior=load(ROOT/'results/v5_1/delivery_verification.json');assert not prior['issues']
    dump(ROOT/'results/v6/gate1.json',{'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'frozen_files_checked':len(frozen['files']),'changed':changed,'actual_regression':rows,'prior_R1_transaction_audit':prior['successful_run_invariants'],'prior_transaction_audit_reused_not_new':True})
    dump(ROOT/'configs/v6/parent_freeze.json',{'base_commit':'e1daed55d5bb96aa88b50bf053d904efda72841e','files':frozen['files'],'parent_freeze_sha256':sha256(ROOT/'configs/v5_1/method_freeze.json')})
    print('GATE1 PASS',len(rows),flush=True)
