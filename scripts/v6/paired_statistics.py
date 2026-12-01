"""Building paired statistics; conditions never become independent buildings."""
import collections,numpy as np

def paired(rows,method,baseline,key,margin=.01,error=False):
    def value(r):
        if r.get('status')!='ok':return 0. if not error else None
        v=r
        for k in key.split('.'):
            if not isinstance(v,dict):return None
            v=v.get(k)
        return v
    aa={r['id']:r for r in rows if r['method']==method};bb={r['id']:r for r in rows if r['method']==baseline};d=collections.defaultdict(list);failures=0
    for ident in sorted(aa.keys()&bb.keys()):
        a,b=value(aa[ident]),value(bb[ident])
        if a is None or b is None:failures+=1;continue
        d[aa[ident]['case_id']].append(a-b)
    values=np.array([np.mean(d[k]) for k in sorted(d)]);rng=np.random.default_rng(6151)
    if not len(values):return {'buildings':0,'unavailable_pairs':failures,'noninferior':False}
    boot=np.mean(rng.choice(values,(5000,len(values)),replace=True),axis=1);lo,hi=np.quantile(boot,[.025,.975]);one=float(np.quantile(boot,.95 if error else .05))
    return {'method':method,'baseline':baseline,'metric':key,'mean_difference':float(values.mean()),'ci95':[float(lo),float(hi)],'one_sided_95_bound':one,'margin':margin,'noninferior':bool(one<=margin if error else one>=-margin),'buildings':len(values),'paired_inputs':sum(map(len,d.values())),'unavailable_pairs':failures,'building_differences':dict(zip(sorted(d),map(float,values))),'bootstrap_replicates':5000,'seed':6151}

def macro(rows,path,failed_zero=True):
    values=collections.defaultdict(list)
    for r in rows:
        if r.get('status','ok')!='ok' and failed_zero:v=0.
        else:
            v=r
            for k in path.split('.'):v=v.get(k) if isinstance(v,dict) else None
        if isinstance(v,(int,float)):values[r['case_id']].append(v)
    return float(np.mean([np.mean(v) for v in values.values()])) if values else None
