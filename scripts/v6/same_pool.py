"""E3: equal candidates, observed information, geometry and threshold grid."""
import argparse,copy
import numpy as np
from common import ROOT,load,dump,digest,run_workers,write_csv
from learn import calibration
from fur.io import read_geo
from fur_v4.recoverability import labels
from fur_v5_1.evidence import predict as ordinary
from fur_v5_1.cell_view import build,partition,spaces
from fur_v3.evaluation import measure
from fur.topology import relations
from fur_v2.common.geometry import add_walls
from fur_v6.evidence_semantics import EvidenceContext
from fur_v6.constrained_reasoning import predict,probabilities

METHODS=['Mixed-domain','Source-conditioned','Monotonic','Rule-based','Flat-Fusion','KG-conditioned','Without-Applicability','Without-Polarity','Without-Origin','Without-Contradiction']

def one(j):
    out=ROOT/'experiments/v6/same_pool'/j['id'];out.mkdir(parents=True,exist_ok=True);records=[];truth=load(ROOT/j['reference']);clean=read_geo(ROOT/j['clean']);obs=read_geo(ROOT/j['path']);kg=load(ROOT/'configs/v6/kg_evidence_model.json')
    for pool,p in [('initial',load(ROOT/j['preparation'])),('acquired',load(ROOT/'experiments/v6/learning'/j['id']/'acquired.json'))]:
        context=EvidenceContext(p['normalized_faces'],p['levels']);cs=p['candidates'];arr=[build(l,cs) for l in p['levels']];y=[int(v>=.9) for v in labels(cs,clean)];probabilities_by_method={}
        for method in METHODS:
            if method in ['Mixed-domain','Source-conditioned']:
                model=load(ROOT/'configs/v6/mixed_evidence_model.json') if method=='Mixed-domain' else load(ROOT/'configs/v6/model_families/Source-conditioned.json');ps=ordinary(cs,model)
            elif method=='Monotonic':model=load(ROOT/'configs/v6/semantic_families/Monotonic.json');ps=ordinary(cs,model)
            else:
                model=load(ROOT/'configs/v6/semantic_families'/ (method+'.json')) if method in ['Rule-based','Without-Polarity'] else kg;ps=predict(cs,model,context,flat=method=='Flat-Fusion',ablation=method if method.startswith('Without-') else None)
            probabilities_by_method[method]=ps
            for threshold in [.5,.6,.7]:
                ids=[i for i,v in enumerate(ps) if v>=threshold];ss=[s for li,a in enumerate(arr) for s in spaces(a,partition(a,ids)['labels'],f'pool{li}')];state={'spaces':ss,'adjacency':relations(ss),'faces':add_walls(p['normalized_faces'],[cs[i] for i in ids])};metric=measure(state,obs,clean,truth);metric.pop('matching',None)
                records.append({'id':j['id'],'case_id':j['case_id'],'domain':j['domain'],'variant':j['variant'],'condition':j['condition'],'method':method,'pool':pool,'threshold':threshold,'pool_sha256':digest(cs),'candidate_calibration':calibration(y,ps) if y else None,'metrics':metric})
        assert np.allclose(probabilities_by_method['Flat-Fusion'],probabilities_by_method['KG-conditioned'],rtol=0,atol=1e-10)
        dump(out/(pool+'_probabilities.json'),probabilities_by_method);context.graph.save(out/(pool+'_graph'))
    dump(out/'results.json',records)

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--one');a.add_argument('--workers',type=int,default=32);args=a.parse_args();js=[j for j in load(ROOT/'configs/v6/learning_inputs.json') if j['split']=='validation']
    if args.one:one(next(j for j in js if j['id']==args.one))
    else:
        run_workers(__file__,[j['id'] for j in js],args.workers);rows=[r for j in js for r in load(ROOT/'experiments/v6/same_pool'/j['id']/'results.json')];dump(ROOT/'results/v6/same_pool.json',rows);write_csv(ROOT/'results/v6/same_pool.csv',rows);print('SAME POOL',len(rows),flush=True)
