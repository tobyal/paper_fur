"""Validate corrupted links from geometry alone, excluding stored target IDs."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump
from knowledge_baselines import geometric_score

def validate_geometry(kg):
    nodes={n['id']:n for n in kg['nodes']};violations=[]
    for e in kg['edges']:
        r=e['relation']
        if r not in ['hostedBy','inStorey','adjacentZone']:continue
        score=geometric_score(nodes[e['source']],nodes[e['target']],r)
        valid=score>=1.05 if r=='hostedBy' else score>=-.025 if r=='inStorey' else score>.05
        if not valid:violations.append(dict(e,geometry_score=score))
    return violations

rows=[]
for case in load(ROOT/'data/v2/knowledge/manifest.json'):
    folder=Path(case['folder']);validation=load(folder/'validation.json');damaged=load(folder/'corrupted_kg.json');clean=load(folder/'reference_kg.json')
    errors=validate_geometry(damaged);false=validate_geometry(clean);wrong={(e['source'],e['relation'],e['target']) for e in validation['injected']};detected={(e['source'],e['relation'],e['target']) for e in errors}
    tp=len(wrong&detected);fp=len(detected-wrong);fn=len(wrong-detected)
    result={'case_id':case['case_id'],'split':case['split'],'injected_links':len(wrong),'tp':tp,'fp':fp,'fn':fn,'clean_violations':len(false),
            'precision':tp/max(tp+fp,1),'recall':tp/max(tp+fn,1),'f1':2*tp/max(2*tp+fp+fn,1),
            'scope':'Retained geometry of reference-space module input; ignores node.surface, node.zone and original relation targets; random typed wrong links, not adversarial near-miss errors.'}
    dump(folder/'geometric_validation.json',{'result':result,'violations':errors,'clean_violations':false});rows.append(result)
dump(ROOT/'results/v2/geometric_relation_validation.json',rows)
