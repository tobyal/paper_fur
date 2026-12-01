"""Reanalyse immutable real measurements, retaining source paths and hashes."""
from common import *
import collections,statistics

def main():
    source=ROOT/'results/v4/tables/energy_cases.csv'
    with source.open(encoding='utf-8-sig') as f:allrows=list(csv.DictReader(f))
    cases=load(CONFIG/'protocol.json')['C3']['buildings'];rows=[r for r in allrows if r['case_id'] in cases and r['condition']=='H3' and r['variant']=='missing_interior_L3_S31' and r['method'] in ['CCR-Full','Full-V4']]
    pairs=[]
    for case in cases:
        for regime in ['uniform','differential']:
            cc=next(r for r in rows if r['case_id']==case and r['regime']==regime and r['method']=='CCR-Full');vv=next(r for r in rows if r['case_id']==case and r['regime']==regime and r['method']=='Full-V4')
            for ch in ['heating','cooling']:
                a=float(cc[ch+'_crosswalk_annual_zone_nmae']);b=float(vv[ch+'_crosswalk_annual_zone_nmae'])
                pairs.append({'case_id':case,'regime':regime,'channel':ch,'metric':'crosswalk_annual_zone_nmae','threshold':.10,'CCR_error':a,'V4_error':b,'transition':('S' if a<=.10 else 'I')+'->'+('S' if b<=.10 else 'I'),'building_CCR_error':float(cc[ch+'_building_relative_error']),'building_V4_error':float(vv[ch+'_building_relative_error']),'CCR_source':cc['source_directory'],'V4_source':vv['source_directory'],'source_status':[cc['status'],vv['status']]})
    dump(RESULTS/'C3_historical_audit.json',{'source':str(source.relative_to(ROOT)),'sha256':sha256(source),'pairs':pairs,'transitions':dict(collections.Counter(p['transition'] for p in pairs)),'independent_buildings':3,'task_channel_memberships':12,'preexisting_unique_audit':load(ROOT/'results/paper_validation/v4_unique_simulation_audit.json')})
    csvfile(RESULTS/'C3_historical_pairs.csv',pairs)
    c=load(ROOT/'results/paper_validation/task_comparisons.json');ambiguity=[r for r in c if r['study']=='E5B' and r['role']=='Reconstructed' and r['option']=='Base'];raw=load(ROOT/'results/paper_validation/energy_execution.json');execution=[r for r in raw if r['study']=='E5B' and r['option']=='Base']
    rows=[]
    for case in ['identifiability_00','identifiability_01']:
        base=ROOT/'data/v5_1/identifiability'/case
        obs=list(base.glob('observed*.geo'));hashes={str(p.relative_to(ROOT)):sha256(p) for p in obs}
        rows.append({'case_id':case,'observation_hashes':hashes,'identical':len(set(hashes.values()))==1,'hypotheses':['Reference-Open','Reference-Partitioned'],'scope':'fixed finite physical alternatives; not a confidence interval or exhaustive truth coverage'})
    values={regime:{metric:statistics.mean(r['metrics']['cooling'][metric] for r in ambiguity if r['regime']==regime and r['reference_role']=='Reference-Partitioned') for metric in ['building_relative_error','crosswalk_annual_zone_nmae']} for regime in ['uniform','differential']}
    dump(RESULTS/'C4_reused_evidence.json',{'source_sha256':{p:sha256(ROOT/p) for p in ['results/paper_validation/task_comparisons.json','results/paper_validation/e1_independent.json','results/paper_validation/energy_execution.json']},'identifiability':rows,'comparisons':ambiguity,'executions':execution,'cooling_means':values,'candidate_recovery_source':'results/paper_validation/e1_independent.json','distinction':'Paper R3 candidate coverage does not establish recovery; equal observations admit different hidden structures independently of classifier performance'})
    print('HISTORICAL TRANSITIONS',collections.Counter(p['transition'] for p in pairs),'AMBIGUITY',values,flush=True)

if __name__=='__main__':main()
