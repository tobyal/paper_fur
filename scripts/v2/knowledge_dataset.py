#!/usr/bin/env python3
"""Building-disjoint relation masking; graph-only queries contain no geometry labels."""
import sys,json,random,hashlib,copy,collections,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur_v2.m4_topology import run as topology
from fur_v2.m5_knowledge import build_kg,validate,uri

def key(e):return (e['source'],e['relation'],e['target'])

def main():
    manifest=[r for r in load(ROOT/'data/processed/manifest.json') if r['core']];registry=[];summaries=[]
    for row in manifest:
        folder=ROOT/'data/v2/knowledge'/row['case_id'];folder.mkdir(parents=True,exist_ok=True)
        ref=load(ROOT/row['truth_path']);faces=read_geo(ROOT/row['clean_path']);state,audit=topology(ref['spaces'],faces,'projection',{},folder)
        kg=build_kg(state);dump(folder/'reference_kg.json',kg)
        rng=random.Random(int(hashlib.sha256(row['case_id'].encode()).hexdigest()[:8],16)+31)
        nodes={n['id']:n for n in kg['nodes']};edges=kg['edges'];truth=set(map(key,edges));targets=[]
        for relation in ['adjacentZone','inStorey','hostedBy']:
            options=[e for e in edges if e['relation']==relation and (relation!='adjacentZone' or e['source']<e['target'])]
            rng.shuffle(options);targets+=options[:min(24,max(1,round(.2*len(options))))]
        hidden=set(map(key,targets))
        hidden|={(b,r,a) for a,r,b in list(hidden) if r=='adjacentZone'}
        # Withhold deterministic alternative paired-boundary encodings of each
        # target adjacency, as well as its explicit reciprocal edge.
        adjhidden={frozenset((a,b)) for a,r,b in hidden if r=='adjacentZone'}
        for e in edges:
            if e['relation']=='pairedWith' and frozenset((nodes[e['source']].get('zone'),nodes[e['target']].get('zone'))) in adjhidden:hidden.add(key(e))
        observed=[e for e in edges if key(e) not in hidden];queries=[]
        for e in targets:
            relation=e['relation'];typ={'adjacentZone':'Space','inStorey':'Storey','hostedBy':'Boundary'}[relation]
            candidate_ids=[n['id'] for n in nodes.values() if n['type']==typ and n['id']!=e['source'] and (relation!='hostedBy' or n.get('surface_type')=='Wall')]
            candidate_ids=sorted(set(candidate_ids)|{e['target']})
            # Filter other true tails only at evaluation; the model never sees
            # target labels or filtering masks.
            queries.append(dict(e,candidates=candidate_ids,other_true_tails=[t for h,r,t in truth if h==e['source'] and r==relation and t!=e['target']]))
        graph={'case_id':row['case_id'],'split':row['split'],'nodes':[{'id':n['id'],'type':n['type']} for n in kg['nodes']],
               'edges':observed,'relation_types':sorted({e['relation'] for e in edges}),
               'masked_targets':len(targets),'hidden_companion_edges':len(hidden),'seed':31}
        dump(folder/'observed_graph.json',graph);dump(folder/'queries.json',queries)
        # Wrong typed links make cardinality-only SHACL insufficient; geometry
        # checking is evaluated separately and explicitly uses retained geometry.
        corrupted=copy.deepcopy(kg);wrong=[]
        for e in targets:
            if e['relation']=='adjacentZone':continue
            q=next(q for q in queries if key(q)==key(e));bad=[t for t in q['candidates'] if (e['source'],e['relation'],t) not in truth]
            if not bad:continue
            replacement=dict(e,target=rng.choice(bad));corrupted['edges'].remove(e);corrupted['edges'].append(replacement);wrong.append(replacement)
        base,_=validate(corrupted,geometric=False);geo,_=validate(corrupted,geometric=True)
        base_bad={v['focus'] for v in base['violations']};geo_bad={v['focus'] for v in geo['violations']}
        wrong_heads={e['source'] for e in wrong}
        detected=lambda bad:sum(h in bad or str(uri(h)) in bad for h in wrong_heads)
        summary={'case_id':row['case_id'],'split':row['split'],'nodes':len(nodes),'observed_edges':len(observed),'queries':len(queries),
                 'wrong_relation_heads':len(wrong_heads),'shacl_detected_heads':detected(base_bad),'geometry_shacl_detected_heads':detected(geo_bad),
                 'shacl_violations':len(base['violations']),'geometry_shacl_violations':len(geo['violations']),
                 'truth_provenance':'spaces/adjacency: original author IDF; wall patches/hosts: geometric construction from reference spaces and clean B-rep, not independent hand labels'}
        dump(folder/'corrupted_kg.json',corrupted);dump(folder/'validation.json',{'summary':summary,'shacl':base,'geometry_shacl':geo,'injected':wrong})
        summaries.append(summary);registry.append({'case_id':row['case_id'],'split':row['split'],'folder':str(folder)})
        print(json.dumps(summary),flush=True)
    dump(ROOT/'data/v2/knowledge/manifest.json',registry);dump(ROOT/'results/v2/knowledge_dataset_audit.json',summaries)

if __name__=='__main__':main()
