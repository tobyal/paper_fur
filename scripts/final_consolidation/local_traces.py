"""Small actual geometry/knowledge/performance correspondences, not wall causality."""
from shapely.geometry import shape
from common import *
from fur_final.structural import historical
from fur_v6.evidence_graph import key
from fur_v3.candidates import line

def main():
    jobs=load(CONFIG/'core_inputs.json');cases=load(CONFIG/'protocol.json')['C3']['buildings'];comparisons=load(RESULTS/'C3_comparisons.json');rows=[]
    for case in cases:
        j=next(j for j in jobs if j['case_id']==case and j['condition']=='H3' and j['variant']=='missing_interior_L3_S31');p,r,aa,_=historical(j);middle=len(p['levels'])//2;l=p['levels'][middle];ids=[i for i in r['selected'] if i in l['candidate_ids']];i=(ids or r['selected'])[0];c=p['candidates'][i];g=graph_from(BASE/'core'/j['id']/'Integrated-EGKR/graph');wall='wall:'+key(c)
        evidence=[]
        for group in g.targets(wall,'validatedBy')+g.targets(wall,'dependsOn'):
            for e in g.targets(group,'consistsOf'):
                rr=g.get(e,'record')
                if rr:evidence.append({k:rr[k] for k in ['family','observations','origin','conditions','applicable','polarity','reliability']})
        architectural=g.sources(wall,'dependsOn');physical=g.sources(wall,'dependsOn');reference=load(BASE/'reference'/case/'state.json');region=line(c).buffer(.05,cap_style=2);refzones=[s['id'] for s in reference['spaces'] if abs(s['z0']-c['z0'])<.025 and shape(s['polygon']).intersects(region)]
        perf=[]
        for rr in comparisons:
            if rr['case_id']!=case or rr['condition']!='H3' or rr['role'] not in ['Observed-Partial','CCR-Full','Integrated-EGKR'] or rr['status']!='ok':continue
            for z in rr['zone_metrics']:
                if z['reference_zone'] in refzones:perf.append({'role':rr['role'],'regime':rr['regime'],**z})
        rows.append({'case_id':case,'input':j['id'],'selection':'first selected candidate on predeclared middle observed storey; no error-based selection','candidate':i,'wall_assertion':wall,'geometry':{k:c[k] for k in ['a','b','z0','z1']},'A_actual_features':c['features'],'A_probability':r['probabilities'][i],'A_exact_source_association':'unknown in original V4; B associations below were computed later','B_posthoc_observation_evidence':evidence,'current_graph_dependents':architectural,'reference_crosswalk_zones_for_evaluation_only':refzones,'actual_zone_energy_correspondence':perf,'causal_scope':'these zones adjoin the selected recovered region, but the full model changes multiple structures; no individual-wall causal attribution'})
    dump(RESULTS/'C3_local_knowledge_performance_traces.json',rows);print('LOCAL TRACES',len(rows),flush=True)

if __name__=='__main__':main()
