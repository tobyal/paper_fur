import sys,json,collections
from pathlib import Path
import numpy as np
from shapely.geometry import shape,Polygon
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump

def geometric_score(head,tail,relation):
    if relation=='inStorey':return -abs(head['z0']-tail['elevation'])
    if relation=='adjacentZone':
        a,b=shape(head['polygon']),shape(tail['polygon']);dz=min(head['z1'],tail['z1'])-max(head['z0'],tail['z0'])
        if dz>.05:return a.boundary.intersection(b.boundary).length*dz
        if min(abs(head['z1']-tail['z0']),abs(tail['z1']-head['z0']))<.025:return a.intersection(b).area
        return -1.
    a,b=np.asarray(head['vertices']),np.asarray(tail['vertices']);normal=np.cross(b[1]-b[0],b[2]-b[0]);normal/=np.linalg.norm(normal)
    distance=np.max(np.abs((a-b[0])@normal));axis=int(np.argmax(np.abs(normal)));keep=[k for k in range(3) if k!=axis]
    p,q=Polygon(a[:,keep]).buffer(0),Polygon(b[:,keep]).buffer(0)
    n=np.cross(a[1]-a[0],a[2]-a[0]);n/=np.linalg.norm(n)
    return p.intersection(q).area/max(p.area,1e-8)-distance/.025+.1*float(n@normal)

def main():
    summaries=[]
    for case in load(ROOT/'data/v2/knowledge/manifest.json'):
        folder=Path(case['folder']);graph=load(folder/'observed_graph.json');queries=load(folder/'queries.json');nodes={n['id']:n for n in load(folder/'reference_kg.json')['nodes']}
        degree=collections.Counter((e['relation'],e['target']) for e in graph['edges'])
        for method in ['observed_relation_degree','geometry_conditional']:
            predictions=[]
            for q in queries:
                candidates=q['candidates'];scores=np.array([degree[(q['relation'],t)] if method=='observed_relation_degree' else geometric_score(nodes[q['source']],nodes[t],q['relation']) for t in candidates],float)
                target=candidates.index(q['target']);valid=np.array([t not in q['other_true_tails'] for t in candidates]);score=scores[target]
                rank=1+float(np.sum((scores>score+1e-9)&valid))+.5*float(np.sum((abs(scores-score)<=1e-9)&valid)-1)
                best=max((i for i,t in enumerate(candidates) if t not in q['other_true_tails']),key=lambda i:(scores[i],-i))
                predictions.append({'source':q['source'],'relation':q['relation'],'target':q['target'],'candidates':candidates,'scores':scores.tolist(),'filtered_rank':rank,'correct_top1':candidates[best]==q['target']})
            result={'case_id':case['case_id'],'split':case['split'],'method':method,'relations':{}}
            for relation in sorted({p['relation'] for p in predictions}):
                group=[p for p in predictions if p['relation']==relation];ranks=np.array([p['filtered_rank'] for p in group]);accuracy=float(np.mean([p['correct_top1'] for p in group]))
                result['relations'][relation]={'queries':len(group),'mrr':float(np.mean(1/ranks)),'hits1':float(np.mean(ranks<=1)),'hits3':float(np.mean(ranks<=3)),'hits10':float(np.mean(ranks<=10)),
                                               'precision_top1':accuracy,'recall_top1':accuracy,'f1_top1':accuracy}
            dump(ROOT/'experiments/v2/knowledge_baselines'/case['case_id']/f'{method}.json',{'result':result,'predictions':predictions});summaries.append(result)
    dump(ROOT/'results/v2/knowledge_baselines.json',{'results':summaries,'geometry_baseline_scope':'uses retained reference geometry in the isolated KG task; conditional upper-bound baseline, not a graph-only comparison; edges and assigned host labels excluded from scoring'})

if __name__=='__main__':main()
