"""Freeze all scientific choices before generating any new building."""
import datetime,subprocess,sys,importlib.util
from common import ROOT,load,dump,sha256
from fur.simulation import ENERGYPLUS,WEATHER,THERMAL
from fur_paper.applicability_domain import DEFAULT
from fur_paper.task_sufficiency import TOLERANCES
from information_data import SPEC
from energy import plan

def main():
    assert not (ROOT/'configs/paper_validation/method_freeze.json').exists(),'Do not overwrite a freeze'
    assert not (ROOT/'configs/paper_validation/independent_inputs.json').exists(),'Independent cohort already exists'
    parent=load(ROOT/'configs/paper_validation/parent_assets.json')
    for name,h in parent['files'].items():assert sha256(ROOT/name)==h,name
    for name in ['model_selection','e1_development','e2_development','e3_development','e4_diagnostics']:
        assert (ROOT/f'results/paper_validation/{name}.json').exists(),name
    e3=load(ROOT/'results/paper_validation/e3_development.json');assert all(r['status']=='ok' and r['update_consistent'] and r.get('knowledge_states_consistent') and r['active_model_state']=='Inferred' and r['unaffected_floors_preserved'] and r['affected_identification_recall']==1 for r in e3),'Resolve development E3 consistency bugs first; negative timing/recovery outcomes allowed'
    gate=load(ROOT/'results/paper_validation/control_checks.json');assert gate['all_passed']
    e2=load(ROOT/'results/paper_validation/e2_development.json');checked=0
    for case in e2:
        for row in case['rows']:
            enumeration=row['enumeration'];assert len(enumeration['subsets'])==16
            for policy in row['acquisition']:
                assert 'Reasoner.ready/execute/run' in policy['executor']
                assert not policy['executor_failures'] and policy['repeated_operations']==0
                expected=next(s for s in enumeration['subsets'] if set(s['sources'])==set(policy['sources']))
                assert policy['final']['accepted']==expected['accepted']
                assert policy['final']['supported_candidate_ids']==expected['supported_candidate_ids']
                assert max((abs(a-b) for a,b in zip(policy['final']['probabilities'],expected['probabilities'])),default=0)<1e-10
                if policy['strategy']=='Full-Evidence' and policy['budget']==4:assert policy['full_evidence_completed'] and policy['actual_operations']==4
                checked+=1
    dump(ROOT/'results/paper_validation/executable_gate.json',{'policies_checked':checked,'inherited_executor':True,'enumeration_acquisition_equal':True,'no_repeated_operations':True,'full_budget_four_completed':True})
    plan();protocol={'parent_commit':parent['parent_commit'],'purpose':'paper mechanism validation, not V7 optimization','observable_domains':DEFAULT,'generation':SPEC,'methods':['CCR-Full','GeometryEvidence','V4-Horizontal-Robust','Paper-RAEK'],'source_policy':'gated raw candidate generation plus features, hypotheses and operations; fixed-pool controls separate','support_threshold':.5,'conflict_tolerance':.02,'model':load(ROOT/'configs/paper_validation/evidence_model.json'),'E2':{'sources':4,'subsets':16,'goals_per_building':3,'goal_selection':'target-floor candidate closure groups, 1..8 pieces, smallest size then stable ID','query_budgets':[2,4]},'E3':{'fresh_cases':'first four new building IDs','events':6,'candidate_geometry':'fixed','assembly':'whole-building'},'E4':{'cases':'four previously touched development diagnostics','single_deletion_candidates_max':18,'area_match_relative':.15,'candidate_budget_fraction':.25,'no_new_topology_optimization':True},'E5':{'fresh_cases':['paper_test_00','paper_test_04','paper_test_08','paper_test_10'],'input':'actual R3','known_ambiguity_cases':['identifiability_00','identifiability_01'],'regimes':['uniform','differential'],'options':['Base','A_WallInsulation','B_RoofInsulation'],'tolerances':TOLERANCES,'hypotheses':'observed/partial, Paper reconstruction, fixed V4-supported alternative; duplicate geometry retained'},'statistics':{'unit':'building; all within-building corruptions paired','bootstrap_seed':9251,'bootstrap_replicates':5000,'CI':'paired building bootstrap two-sided 95%; no superiority requirement'},'thermal':THERMAL,'weather_sha256':sha256(WEATHER),'energyplus_sha256':sha256(ENERGYPLUS),'E6':load(ROOT/'configs/paper_validation/public_case_selection.json')}
    protocol['E2']['goal_selection']='all observed floors; candidate closure groups, 1..8 pieces, smallest size then stable ID; up to three automatic goals; separate evaluation-supplied true target control'
    protocol['E5']['finite_hypothesis_ranges']='Declared inference hypotheses only for fresh cases; Reference excluded and reported separately. Open/Partitioned controlled scenarios included for ambiguity. Annual and peak zone spans use volume-conserving common-reference accounting; no reference-zone re-simulation. Finite ranges are not confidence intervals or guaranteed error bounds.'
    dump(ROOT/'configs/paper_validation/protocol.json',protocol)
    files={}
    for folder in ['src/fur_paper','scripts/paper_validation','configs/paper_validation']:
        for p in sorted((ROOT/folder).glob('*')):
            if p.is_file() and p.suffix in ['.py','.json'] and p.name not in ['analyze.py','report.py','qualitative.py','verify_delivery.py']:
                files[str(p.relative_to(ROOT))]=sha256(p)
    dump(ROOT/'configs/paper_validation/method_freeze.json',{'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'parent_commit':parent['parent_commit'],'files':files,'no_independent_data_generated_yet':True,'scientific_changes_after_test_prohibited':True})
    print('FROZEN',len(files),'files',flush=True)

if __name__=='__main__':main()
