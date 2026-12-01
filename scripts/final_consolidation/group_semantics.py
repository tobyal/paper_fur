"""Audit what the already executed recovery groups actually represent."""
from common import *
from fur_final.structural import historical
from fur_final.recovery_path import groups,path

def main():
    records=[];models=load(RESULTS/'X5_models.json');cases=load(CONFIG/'protocol.json')['C3']['buildings']
    for job in load(CONFIG/'core_inputs.json'):
        if job['case_id'] not in cases or job['variant']!='missing_interior_L3_S31' or job['condition']!='H3':continue
        p,r,aa,_=historical(job);gg=groups(p,r,aa);flat=[i for g in gg for i in g];assert len(flat)==len(set(flat));states=path(gg)
        assert all(next(m for m in models if m['case_id']==job['case_id'] and m['state']==name)['selection']==ids for name,ids in states.items())
        hypotheses=[set(g['candidate_ids']) for a in aa for g in a['closure_groups'] if g['candidate_ids']]
        records.append({'case_id':job['case_id'],'groups':len(gg),'selected_internal_candidates':len(flat),'frozen_raw_closure_hypotheses':len(hypotheses),'fully_selected_raw_hypotheses':sum(h<=set(flat) for h in hypotheses),'partially_selected_raw_hypotheses':sum(bool(h&set(flat)) and not h<=set(flat) for h in hypotheses),'all_four_executed_path_selections_identical':True,'group_definition':'selected internal candidates linked by co-membership in frozen closure hypotheses; not a guarantee of independent polygon closure'})
    audit={'description_correction_only':True,'selection_geometry_order_IDF_energy_unchanged':True,'legacy_closure_groups_cost_field':'number of submitted selected-wall association components, not proven independently closed regions','records':records}
    dump(RESULTS/'recovery_group_semantics.json',audit)
    dump(CONFIG/'recovery_group_semantics.json',{'initial_wording':'complete frozen spatial closure groups','actual_executed_definition':records[0]['group_definition'],'correction_stage':'final documentation audit; no algorithm or path revision','prior_X5_config_preserved':True})
    print('RECOVERY GROUP SEMANTICS',len(records),flush=True)

if __name__=='__main__':main()
