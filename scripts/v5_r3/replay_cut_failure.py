"""Replay the actual R2 cut invariant failure from its saved computational graph."""
import sys,networkx as nx
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
if __name__=='__main__':
    source=ROOT/'experiments/v5_r2/matrix/independent_bsp_02__missing_interior_L3_S51__H3/Intervention-Remove-Cross/inference.json'
    r=load(source);t=next(t for t in r['inference']['levels'] if t['storey']==2);group=next(g for g in t['topology']['groups'] if g['id']=='L2:separator:4');a,b=group['source_cells'];out=[]
    for mode in ['original_float','fixed_integer']:
        graph=nx.Graph();graph.add_nodes_from(range(len(t['arrangement']['cells'])))
        for e in t['topology']['edges']:
            c=e['capacity'] if mode=='original_float' else max(1,int(round(e['capacity']*1000000)));u,v=e['a'],e['b']
            if graph.has_edge(u,v):graph[u][v]['capacity']+=c
            else:graph.add_edge(u,v,capacity=c)
        value,(left,right)=nx.minimum_cut(graph,a,b,capacity='capacity')
        crossing=[(u,v,graph[u][v]['capacity']) for u in left for v in graph.neighbors(u) if v in right];total=sum(c for _,_,c in crossing)
        out.append({'mode':mode,'returned_value':value,'partition_capacity':total,'difference':total-value,'crossing_edges':crossing})
    assert abs(out[0]['difference'])>1e-6 and out[1]['difference']==0
    result={'source':str(source.relative_to(ROOT)),'source_sha256':sha256(source),'networkx_version':nx.__version__,'source_cells':[a,b],'checks':out,'interpretation':'same saved graph and seed; integer capacity representation restores an exact valid cut certificate'}
    dump(ROOT/'results/v5/r2_cut_replay.json',result);print(result)
