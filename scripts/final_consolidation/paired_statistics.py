"""Descriptive building-paired statistics; never treat conditions as buildings."""
import collections
import numpy as np
from common import *

SEED=20261202
def summarize(key,records):
    valid=[r for r in records if r['delta'] is not None];values=np.asarray([r['delta'] for r in valid],float);n=len(values)
    rng=np.random.default_rng(SEED)
    interval=np.quantile(values[rng.integers(0,n,size=(10000,n))].mean(axis=1),[.025,.975]).tolist() if n>1 else None
    return {**key,'planned_buildings':len(records),'effective_buildings':n,'undefined_buildings':[r['case_id'] for r in records if r['delta'] is None],
            'mean_paired_difference':float(values.mean()) if n else None,'sd_paired_difference':float(values.std(ddof=1)) if n>1 else None,
            'percentile_bootstrap_95':interval,'building_pairs':records}

def pair(case,a,b,**extra):return {'case_id':case,'first':a,'second':b,'delta':a-b if a is not None and b is not None else None,**extra}

def main():
    out=[];core=load(RESULTS/'C1_cases.json')
    for variant in sorted({r['variant'] for r in core}):
        rr=[r for r in core if r['variant']==variant]
        for baseline in ['CCR-Full','GeometryEvidence','Full-V4']:
            for metric in ['space_f1','adjacency_f1','missing_wall_recall','false_added_wall_area_m2']:
                grouped=collections.defaultdict(list)
                for r in rr:
                    by={m['method']:m for m in r['methods']};a=by['Integrated-EGKR']['metrics'].get(metric);b=by[baseline]['metrics'].get(metric)
                    grouped[r['case_id']].append(pair(r['case_id'],a,b,condition=r['condition']))
                records=[]
                for case,items in sorted(grouped.items()):
                    valid=[i for i in items if i['delta'] is not None]
                    records.append(pair(case,float(np.mean([i['first'] for i in valid])) if valid else None,float(np.mean([i['second'] for i in valid])) if valid else None,conditions=items))
                out.append(summarize({'study':'C1','variant':variant,'comparison':'Integrated-EGKR minus '+baseline,'metric':metric,'aggregation':'equal average of eligible H0/H3 paired values within each building before resampling'},records))
    x1=load(RESULTS/'X1_historical.json')
    for expression in ['Room','Merged','Arbitrary','Fragmented']:
        for guard in ['Support','Conflict','Both']:
            for metric in ['false_added_wall_area_m2','missing_wall_recall','space_f1']:
                records=[]
                for c in x1:
                    rows=[r for r in c.get('rows',[]) if r['expression']==expression];by={r['guard']:r for r in rows}
                    records.append(pair(c['id'].split('__')[0],by.get(guard,{}).get('metrics',{}).get(metric),by.get('Statistical-only',{}).get('metrics',{}).get(metric)))
                out.append(summarize({'study':'X1','expression':expression,'comparison':guard+' minus Statistical-only','metric':metric},records))
    x2=load(RESULTS/'X2_historical.json')
    for first,second in [('R1','R2'),('R3','R4'),('R1','R3'),('R2','R4')]:
        for metric in ['candidate_coverage','missing_wall_recall','space_f1','adjacency_f1']:
            records=[]
            def value(r):return r.get('candidate_coverage',{}).get('candidate_coverage') if metric=='candidate_coverage' else r.get('metrics',{}).get(metric)
            for c in x2:
                by={r['condition']:r for r in c.get('rows',[])};records.append(pair(c['id'].split('__')[0],value(by.get(first,{})),value(by.get(second,{}))))
            out.append(summarize({'study':'X2','comparison':first+' minus '+second,'metric':metric},records))
    payload={'seed':SEED,'bootstrap_draws':10000,'resampling_unit':'whole building paired difference','interval':'unadjusted descriptive percentile 95%; no multiple-comparison or fresh-population significance claim','historical_data_previously_touched':True,'small_C3_X3_X4_X5_sets':'descriptive mechanism records, no inflated independent sample count','results':out}
    dump(RESULTS/'building_paired_statistics.json',payload);csvfile(RESULTS/'building_paired_statistics.csv',[{k:v for k,v in r.items() if k!='building_pairs'} for r in out]);print('BUILDING PAIRED STATISTICS',len(out),flush=True)

if __name__=='__main__':main()
