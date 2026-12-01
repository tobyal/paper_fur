"""Finite validation selection; never opens independent test results."""
from common import ROOT,load,dump,digest
from paired_statistics import paired,macro

if __name__=='__main__':
    source=ROOT/'results/v6/revalidation_matrix.json' if (ROOT/'results/v6/revalidation_matrix.json').exists() else ROOT/'results/v6/validation_matrix.json';rows=load(source);configs={digest(r['configuration']):r['configuration'] for r in rows if r['method']=='V6-Selective'};options=[]
    for config in configs.values():
        # Cached frozen records carry their original configuration. Match by
        # input/method; candidate methods must match the intended threshold.
        js=sorted({r['id'] for r in rows});rr=[]
        for ident in js:
            for method in ['Frozen-V5.1','Mixed-domain-V5.1','V6-Direct','V6-Selective']:
                hits=[r for r in rows if r['id']==ident and r['method']==method and (method in ['Frozen-V5.1','Mixed-domain-V5.1'] or method=='V6-Direct' and r['configuration']['kg_threshold']==config['kg_threshold'] or r['configuration']==config)];assert hits,(ident,method,config);rr.append(hits[0])
        domains={}
        for domain in sorted({r['domain'] for r in rr}):
            subset=[r for r in rr if r['domain']==domain and r.get('reference_geometry_valid',True)];clean=[r for r in subset if r['variant']=='clean' and r['condition']=='H0'];checks=[paired(subset,'V6-Selective','Frozen-V5.1','metrics.'+k) for k in ['space_f1','wall_surface_f1','adjacency_f1']];cl=paired(clean,'V6-Selective','Frozen-V5.1','metrics.space_f1');domains[domain]={'noninferiority':checks,'clean_preservation':cl,'selective_space_f1':macro([r for r in subset if r['method']=='V6-Selective'],'metrics.space_f1'),'direct_space_f1':macro([r for r in subset if r['method']=='V6-Direct'],'metrics.space_f1'),'baseline_space_f1':macro([r for r in subset if r['method']=='Frozen-V5.1'],'metrics.space_f1')}
        valid=all(r['status']=='ok' for r in rr);gate=valid and all(x['noninferior'] for d in domains.values() for x in d['noninferiority']+[d['clean_preservation']]);score=min(d['selective_space_f1']-d['baseline_space_f1'] for d in domains.values());options.append({'configuration':config,'domains':domains,'all_inference_completed':valid,'noninferiority_gate':gate,'worst_domain_change':score,'mean_domain_space_f1':sum(d['selective_space_f1'] for d in domains.values())/len(domains)})
    passing=[r for r in options if r['noninferiority_gate']];best=max(passing or options,key=lambda r:(r['worst_domain_change'],r['mean_domain_space_f1'],r['configuration']['kg_threshold']));dump(ROOT/'configs/v6/protocol.json',best['configuration']);dump(ROOT/'results/v6/method_selection.json',{'selection_rule':'among all-successful candidates passing paired per-domain .01 noninferiority for Space/Wall/Adjacency and clean preservation, maximize worst-domain Space change, then mean domain Space, then higher threshold; if none pass retain best as failed-gate diagnostic only','options':options,'selected':best,'gate_passed':bool(passing),'test_data_accessed':False});print('SELECTION',best,flush=True)
