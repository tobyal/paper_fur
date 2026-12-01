"""Mechanism invariants and actual downstream smoke test before freeze."""
import copy,sys
from common import ROOT,load,dump,sha256,digest
from information_data import building,defect
from fur.io import write_geo
from fur_paper.information_intervention import FAMILIES,horizontal_expression
from fur_paper.paper_pipeline import prepare,rescore,select,run,MASKS
from fur_v5_1.engineering import assemble
from fur_v6.evidence_graph import aggregate
from simulation import export,design_option,simulate

def main():
    out=ROOT/'experiments/paper_validation/control_checks';out.mkdir(parents=True,exist_ok=True);faces,truth,meta=building(9151999,0);write_geo(out/'development_clean.geo',faces);obs,da=defect(faces,9151);model=load(ROOT/'configs/paper_validation/evidence_model.json');checks=[]
    def check(name,holds,**details):checks.append({'name':name,'passed':bool(holds),**details})
    for representation in ['merged','arbitrary']:
        transformed,audit=horizontal_expression(obs,representation);check(representation+'_coverage_normals_and_nonhorizontal',all(r['coverage_difference_m2']<1e-5 and abs(r['overlap_area_m2'])<1e-5 for r in audit['planes']) and audit['nonhorizontal_unchanged'],audit=audit)
    p=prepare(obs);base=rescore(p,model)
    for family in FAMILIES:
        allowed=set(FAMILIES)-{family};q=prepare(obs,allowed);sc=rescore(q,model);check('source_gate_'+family,all(x['family']!=family for x in q['queries']) and all(c['features'].get(k,0)==0 for c in q['candidates'] for k in MASKS[family]) and all(v.get(family,0)==0 for v in sc['vectors']),candidates=len(q['candidates']),operations=len(q['queries']))
    empty=rescore(p,model,[]);ids,ss,goals,_=select(p,empty,model);check('empty_access_does_not_fall_back_to_all_sources',not ids and all(not rr for rr in empty['records']))
    flat=rescore(p,model,flat=True);a,aspace,_,_=select(p,base,model);b,bspace,_,_=select(p,flat,model);check('flat_and_rdf_equal_information_then_reselection',a==b and digest(aspace)==digest(bspace) and max([abs(x-y) for x,y in zip(base['probabilities'],flat['probabilities'])]+[0])<1e-12)
    rr=next((r for r in base['records'] if r),[])
    if rr:check('duplicate_origin_idempotent',aggregate(rr,1.)==aggregate(rr+copy.deepcopy(rr),1.))
    input_before=digest(p);observed_hashes={digest(f) for f in p['normalized_faces']};result,g=run(p,model,out/'inference','Paper-RAEK');check('caller_observation_immutable',digest(p)==input_before and observed_hashes<={digest(f) for f in result['state']['faces']},input_before_sha256=input_before)
    check('common_semantic_geometry_acceptance',result['engineering']['semantic']['conforms'] and result['engineering']['geometry']['valid'])
    # Actual development solver execution; not included in frozen formal counts.
    state,audit,_=assemble(truth['spaces'],faces);idf,_=export(state,obs,out/'energy_smoke','differential');option=design_option(idf,'A_WallInsulation');performance=simulate(idf);dump(out/'energy_smoke/result.json',performance);check('actual_energyplus_option_and_differential_smoke',performance['status']=='ok',cache_hit=performance['cache_hit'],source_directory=performance['source_directory'],idf_sha256=sha256(idf),option=option)
    parent=load(ROOT/'configs/paper_validation/parent_assets.json');check('all_historical_source_and_config_bytes_unchanged',all(sha256(ROOT/k)==v for k,v in parent['files'].items()),files=len(parent['files']))
    dump(ROOT/'results/paper_validation/control_checks.json',{'checks':checks,'all_passed':all(r['passed'] for r in checks),'development_geometry_seed':9151999,'formal_test_data_generated':False,'development_geometry_sha256':sha256(out/'development_clean.geo')});print('CONTROL CHECKS',len(checks),'passed',sum(r['passed'] for r in checks),flush=True)
    assert all(r['passed'] for r in checks),[r for r in checks if not r['passed']]

if __name__=='__main__':main()
