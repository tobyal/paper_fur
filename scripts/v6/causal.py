"""Paired factor replacements on development/validation only, not causal slogans."""
import sys,argparse,copy,traceback
import numpy as np
from shapely.geometry import shape,Point
from shapely.ops import unary_union
from common import ROOT,load,dump,digest,run_workers,write_csv
from fur.io import read_geo,horizontal,wall_line
from fur_v3.candidates import line,coverage,horizontal_polygon,FEATURES
from fur_v5_1.candidates import node_pool
from fur_v5_1.evidence import predict
from fur_v5_1.cell_view import build,partition,spaces
from fur_v4.exterior import prepare_variant
from fur_v2.common.geometry import add_walls
from fur_v2.m3_space.native import reconstruct
from fur_v3.evaluation import measure
from fur.topology import relations

def original_protocol(cs,p):
    """Exact V3/V4 generate() feature equations evaluated on the same geometry."""
    result=copy.deepcopy(cs);levels=p['levels'];faces=p['faces'];slabs=[f for f in faces if horizontal(f) and horizontal_polygon(f).area>1]
    for c in result:
        li=next(i for i,l in enumerate(levels) if abs(l['z0']-c['z0'])<.025 and abs(l['z1']-c['z1'])<.025);l=levels[li];g=line(c);foot=shape(l['footprint']);obs=unary_union([shape(w) for w in l['observed_lines']]);neighbors=[i for i in [li-1,li+1] if 0<=i<len(levels)];adj=unary_union([shape(w) for i in neighbors for w in levels[i]['observed_lines']]);initial=l['initial_spaces']
        low=unary_union([horizontal_polygon(f).boundary for f in slabs if abs(f['vertices'][0][2]-c['z0'])<.025]);high=unary_union([horizontal_polygon(f).boundary for f in slabs if abs(f['vertices'][0][2]-c['z1'])<.025]);ends=[Point(c['a']),Point(c['b'])];d=(np.array(c['b'])-c['a'])/g.length;cont=0.
        for raw in l['observed_lines']:
            w=shape(raw);wd=np.array(w.coords[-1])-w.coords[0]
            if abs(d@wd/max(w.length,1e-12))>.999 and w.distance(g)<.03:cont=max(cont,min(1.,w.length/g.length))
        parent=[s for s in initial if shape(s['polygon']).buffer(.01).covers(g.interpolate(.5,normalized=True))];rel=max([coverage(shape(s['polygon']).boundary,obs) for s in parent],default=0.);split=float(any(all(shape(s['polygon']).boundary.distance(e)<.03 for e in ends) and coverage(g,shape(s['polygon']).boundary)<.1 for s in parent));glass=unary_union([wall_line(f) for f in faces if f['category']==1 and c['z0']<np.mean(np.array(f['vertices'])[:,2])<c['z1']]);floor,ceiling=coverage(g,low),coverage(g,high)
        v=[np.log1p(g.length),g.length/max(np.sqrt(foot.area),1),floor,ceiling,min(floor,ceiling),sum(obs.distance(e)<.03 or foot.boundary.distance(e)<.03 for e in ends)/2,cont,coverage(g,adj),.5*(coverage(obs,adj)+coverage(adj,obs)) if neighbors else 0.,coverage(g,glass),coverage(g,unary_union([shape(s['polygon']).boundary for s in initial])),rel,split,float(max(abs(d)))]
        c['features']=dict(zip(FEATURES,map(float,v)))
    return result

def tasks():
    js=load(ROOT/'configs/v6/learning_inputs.json')
    return [j for j in js if j['split']=='validation' and j['condition'] in ['H0','H3'] and (j['variant']!='clean' or j['condition']=='H0')]

def one(j):
    out=ROOT/'experiments/v6/causal'/j['id'];out.mkdir(parents=True,exist_ok=True);p=load(ROOT/j['preparation']);models={'Frozen-V4':load(ROOT/'configs/v4/models/Horizontal-Robust.json'),'Frozen-V5.1':load(ROOT/'configs/v5_1/evidence_model.json'),'Mixed-strong':load(ROOT/'configs/v6/mixed_evidence_model.json')};versions={'Common':p};rows=[]
    if j['domain']=='original':
        old=load(ROOT/'experiments/v4/prepared'/j['id']/'prepared.json')
        for version in ['Original-pool','Original-initial']:
            q=copy.deepcopy(p);allcs=[]
            for l in q['levels']:
                if version=='Original-initial':
                    l['initial_spaces']=[s for s in old['initial_spaces'] if abs(s['z0']-l['z0'])<.025 and abs(s['z1']-l['z1'])<.025];obs=unary_union([shape(w) for w in l['observed_lines']]);l['initial_reliability']={s['id']:coverage(shape(s['polygon']).boundary,obs) for s in l['initial_spaces']}
                cs=node_pool(l,old['candidates'] if version=='Original-pool' else p['candidates'],p['normalized_faces'],q['levels']);l['candidate_ids']=list(range(len(allcs),len(allcs)+len(cs)));allcs+=cs
            for i,c in enumerate(allcs):c['id']=i
            q['candidates']=allcs;versions[version]=q
        versions['EvidenceAware-envelope']=prepare_variant(p,out/'envelope','EvidenceAware')
    for version,q in versions.items():
        dump(out/(version+'.json'),q);arr=[build(l,q['candidates']) for l in q['levels']]
        for modelname,m in models.items():
            views=['original_protocol','adapted_common'] if modelname=='Frozen-V4' else ['common']
            for featureview in views:
                cs=original_protocol(q['candidates'],q) if featureview=='original_protocol' else q['candidates'];prob=predict(cs,m);ids=[i for i,v in enumerate(prob) if v>=m['threshold']];faces=add_walls(q['faces'],[cs[i] for i in ids]);ss=[s for li,a in enumerate(arr) for s in spaces(a,partition(a,ids)['labels'],f'causal{li}')]
                for engine in ['Cell','CCR']:
                    r={'id':j['id'],'case_id':j['case_id'],'domain':j['domain'],'variant':j['variant'],'condition':j['condition'],'factor':version,'model':modelname,'feature_protocol':featureview,'engine':engine,'pool_sha256':digest(q['candidates']),'selected_geometry_sha256':digest(faces),'selected_count':len(ids)}
                    try:
                        if engine=='CCR':ss,_=reconstruct(faces,'ccr',{},out/(version+'_'+modelname+'_'+featureview+'_ccr'))
                        metric=measure({'spaces':ss,'adjacency':relations(ss),'faces':faces},read_geo(ROOT/j['path']),read_geo(ROOT/j['clean']),load(ROOT/j['reference']));metric.pop('matching',None);r.update(status='ok',**metric)
                    except Exception as exc:r.update(status='failed',space_f1=0.,error=repr(exc))
                    rows.append(r)
    dump(out/'results.json',rows)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--workers',type=int,default=36);a=p.parse_args();js=tasks()
    if a.one:one(next(j for j in js if j['id']==a.one))
    else:
        dump(ROOT/'configs/v6/causal_plan.json',{'inputs':js,'scope':'validation paired replacement only; selected geometry identical between CCR and Cell'})
        run_workers(__file__,[j['id'] for j in js],a.workers)
        rows=[r for j in js for r in load(ROOT/'experiments/v6/causal'/j['id']/'results.json')];dump(ROOT/'results/v6/causal_diagnostics.json',rows);write_csv(ROOT/'results/v6/causal_diagnostics.csv',rows)
