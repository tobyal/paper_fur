#!/usr/bin/env python3
"""Official zero-shot ULTRA, with all masked queries evaluated after scoring."""
import sys,os,json,time,hashlib,collections,copy
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'third_party/v2/ULTRA'))
import torch
from torch_geometric.data import Data
from ultra.models import Ultra
from ultra.tasks import build_relation_graph

def read(path):return json.loads(Path(path).read_text())
def write(path,obj):Path(path).parent.mkdir(parents=True,exist_ok=True);Path(path).write_text(json.dumps(obj,indent=2))

def main():
    torch.set_num_threads(1);torch.manual_seed(31)
    params=dict(input_dim=64,hidden_dims=[64]*6,message_func='distmult',aggregate_func='sum',short_cut=True,layer_norm=True)
    model=Ultra(dict(params,**{'class':'RelNBFNet'}),dict(params,**{'class':'EntityNBFNet'})).cuda().eval()
    checkpoint=ROOT/'third_party/v2/ULTRA/ckpts/ultra_3g.pth';saved=torch.load(checkpoint,map_location='cpu');model.load_state_dict(saved.get('model',saved),strict=True)
    manifest=read(ROOT/'data/v2/knowledge/manifest.json');summaries=[]
    for case in manifest:
        folder=Path(case['folder']);raw=read(folder/'observed_graph.json');queries=read(folder/'queries.json')
        entities={n['id']:i for i,n in enumerate(raw['nodes'])};relations={r:i for i,r in enumerate(raw['relation_types'])};nrel=len(relations)
        triples=[(entities[e['source']],entities[e['target']],relations[e['relation']]) for e in raw['edges']]
        triples+= [(t,h,r+nrel) for h,t,r in list(triples)]
        array=torch.tensor(triples,dtype=torch.long);data=Data(edge_index=array[:,:2].T,edge_type=array[:,2],num_nodes=len(entities),num_relations=2*nrel)
        data=build_relation_graph(data).cuda();predictions=[];started=time.perf_counter()
        with torch.no_grad():
            for q in queries:
                candidate=q['candidates'];batch=torch.tensor([[[entities[q['source']],entities[t],relations[q['relation']]] for t in candidate]],device='cuda')
                scores=model(data,batch)[0].cpu().numpy()
                # Reference labels only enter metrics after forward returns.
                target=candidate.index(q['target']);other=set(q['other_true_tails']);valid=np.array([t not in other for t in candidate]);score=scores[target]
                rank=1+float(np.sum((scores>score)&valid))+.5*float(np.sum((scores==score)&valid)-1)
                best=max((i for i,t in enumerate(candidate) if t not in other),key=lambda i:(scores[i],-i))
                predictions.append({'source':q['source'],'relation':q['relation'],'target':q['target'],'candidates':candidate,'scores':scores.tolist(),
                    'filtered_rank':rank,'top1':candidate[best],'correct_top1':candidate[best]==q['target']})
        grouped={}
        for relation in sorted({p['relation'] for p in predictions}):
            group=[p for p in predictions if p['relation']==relation];ranks=np.array([p['filtered_rank'] for p in group]);accuracy=float(np.mean([p['correct_top1'] for p in group]))
            grouped[relation]={'queries':len(group),'mrr':float(np.mean(1/ranks)),'hits1':float(np.mean(ranks<=1)), 'hits3':float(np.mean(ranks<=3)),'hits10':float(np.mean(ranks<=10)),
                              'precision_top1':accuracy,'recall_top1':accuracy,'f1_top1':accuracy}
        summary={'case_id':case['case_id'],'split':case['split'],'seconds':time.perf_counter()-started,'relations':grouped,'status':'ok'}
        output=ROOT/'experiments/v2/ultra'/case['case_id'];write(output/'predictions.json',predictions);write(output/'result.json',summary);summaries.append(summary)
        print(json.dumps(summary),flush=True)
    write(ROOT/'results/v2/ultra_results.json',{'results':summaries,'checkpoint':str(checkpoint),'checkpoint_sha256':hashlib.sha256(checkpoint.read_bytes()).hexdigest(),
          'strict_checkpoint_load':True,'fine_tuning':False,'geometry_features_used':False,'target_inverse_and_paired_boundary_aliases_withheld':True,'environment':torch.__version__})

if __name__=='__main__':main()
