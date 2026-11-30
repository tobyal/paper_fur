import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump
from fur_v2.m5_knowledge import validate,uri
summaries=[]
for case in load(ROOT/'data/v2/knowledge/manifest.json'):
    folder=Path(case['folder']);previous=load(folder/'validation.json');record=previous['summary'];kg=load(folder/'corrupted_kg.json')
    reference=load(folder/'reference_kg.json');base,_=validate(kg,False);geo,_=validate(kg,True);clean,_=validate(reference,True)
    heads={e['source'] for e in previous['injected']};base_focus={v['focus'] for v in base['violations']};geo_focus={v['focus'] for v in geo['violations']}
    detected=lambda bad:sum(h in bad or str(uri(h)) in bad for h in heads)
    record.update(shacl_detected_heads=detected(base_focus),geometry_shacl_detected_heads=detected(geo_focus),shacl_violations=len(base['violations']),geometry_shacl_violations=len(geo['violations']),
                  clean_graph_violations=len(clean['violations']),clean_graph_conforms=clean['conforms'],geometry_false_positive_heads=len([x for x in geo_focus if x not in heads and x not in {str(uri(h)) for h in heads}]))
    dump(folder/'validation.json',{'summary':record,'shacl':base,'geometry_shacl':geo,'complete_graph':clean,'injected':previous['injected']});summaries.append(record)
dump(ROOT/'results/v2/knowledge_dataset_audit.json',summaries)
