"""C3 fixed-envelope control triggered by actual V4 exterior additions."""
from common import *
from core import save
from path_models import inventory
from fur_final.structural import historical
from fur_final.recovery_path import fixed_context,groups,path,model

def main():
    jobs=load(CONFIG/'core_inputs.json');cases=load(CONFIG/'protocol.json')['C3']['buildings'];rows=[];tasks=[]
    for j in jobs:
        if j['case_id'] not in cases or j['variant']!='missing_interior_L3_S31':continue
        p,r,aa,prov=historical(j);added=[f for f in p['faces'] if f['id'].startswith('v3_exterior_')];row={'id':j['id'],'exterior_recovered_faces':len(added),'control_required':bool(added),'models':{}}
        for role in ['Observed-Partial','CCR-Full','Full-V4','Integrated-EGKR']:row['models'][role]=inventory(load(BASE/'core'/j['id']/role/'state.json'))
        row['models']['Reference']=inventory(load(BASE/'reference'/j['case_id']/'state.json'))
        if added:
            if j['condition']=='H3' and (BASE/'X5'/j['id']/'K3/state.json').exists():folder=BASE/'X5'/j['id']/'K3'
            else:
                folder=BASE/'envelope_controls'/j['id'];q,qa=fixed_context(p);ids=path(groups(p,r,aa))['K3'];ss,faces=model(q,qa,ids);save(folder,ss,faces,{'fixed_observed_envelope':True,'selected_actual_internal':ids,'source':prov})
            row['models']['FixedEnvelope-InternalRecovery']=inventory(load(folder/'state.json'))
            for regime in ['uniform','differential']:tasks.append({'id':'C3_control__'+j['id']+'__'+regime,'case_id':j['case_id'],'condition':j['condition'],'role':'FixedEnvelope-InternalRecovery','regime':regime,'study':'C3_controls','directory':str(folder.relative_to(ROOT)),'observation_path':j['path'],'reference_id':j['case_id']+'__Reference__'+regime})
        rows.append(row)
    dump(RESULTS/'C3_envelope_audit.json',rows);dump(CONFIG/'energy_plan_C3_controls.json',tasks);print('C3 envelope audit',len(rows),'controlled memberships',len(tasks),flush=True)

if __name__=='__main__':main()
