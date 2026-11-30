#!/usr/bin/env python3
"""Meaningful information-isolation and geometry checks before historical runs."""
import sys,ast,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np
from shapely.geometry import Polygon,shape
from shapely.ops import unary_union
from fur.io import load,dump,read_geo,sha256,horizontal
from fur_v4.information import transform,polygon_faces,plane_summary
from fur_v3.candidates import horizontal_polygon
from fur_v3.spatial_hypotheses import build,partition,spaces
from fur_v4.reasoning import rescore

def main():
    results=[]
    def check(name,passed,detail=None):results.append({'check':name,'passed':bool(passed),'detail':detail})
    a=polygon_faces(Polygon([(0,0),(2,0),(2,4),(0,4)]),0,1,'a');b=polygon_faces(Polygon([(2,0),(4,0),(4,4),(2,4)]),0,1,'b')
    merged,audit=transform(a+b,'H3');check('H3 removes a known internal seam without changing area',len(merged)==1 and abs(horizontal_polygon(merged[0]).area-16)<1e-9 and audit['after'][0]['internal_seam_length_m']<1e-6)
    courtyard=Polygon([(0,0),(10,0),(10,10),(0,10)],holes=[[(4,4),(6,4),(6,6),(4,6)]])
    output,audit=transform(polygon_faces(courtyard,0,1,'courtyard'),'H3');check('Horizontal merging preserves courtyard holes',len(horizontal_polygon(output[0]).interiors)==1 and abs(horizontal_polygon(output[0]).area-96)<1e-9)
    neg=polygon_faces(Polygon([(0,0),(4,0),(4,4),(0,4)]),0,-1,'negative');out,_=transform(a+b+neg,'H1');check('H1 retains the unselected normal group',all(f in out for f in neg))
    h0,_=transform(a+b+neg,'H0');check('H0 is identity',h0==a+b+neg)
    data=load(ROOT/'configs/v4/inputs.json');audits=[]
    for j in data:
        audits.append((j,load(ROOT/'data/v4/geometry_audits'/(j['id']+'.json'))))
    controlled=[(j,a) for j,a in audits if j['condition'] in ['H0','H1','H2','H3']]
    check('All real H0-H3 interventions preserve horizontal coverage and nonhorizontal geometry',all(a['nonhorizontal_unchanged'] and max((r['symmetric_difference_m2'] for r in a['plane_differences']),default=0)<1e-5 for j,a in controlled),{'conditions':len(controlled)})
    check('All prepared inputs match actual observed files',all(load(ROOT/'experiments/v4/prepared'/j['id']/'prepared.json')['input_sha256']==sha256(ROOT/j['path']) for j in data),{'inputs':len(data)})
    h3=[a for j,a in audits if j['condition']=='H3'];check('H3 internal horizontal seams are removed',max((r['internal_seam_length_m'] for a in h3 for r in a['after']),default=0)<1e-4)
    frozen=load(ROOT/'configs/v3/frozen_protocol.json');check('V3 frozen inference/model/protocol are unchanged',all(sha256(ROOT/p)==h for p,h in frozen['files'].items()))
    from fur_v2.pipelines.runner import code_digest
    check('V1/V2 inference digest unchanged',code_digest()==frozen['v2_sha256'])
    metadata=load(ROOT/'data/processed/manifest.json');test={r['case_id'] for r in metadata if r['split']=='test'};models=[load(p) for p in (ROOT/'configs/v4/models').glob('*.json')]
    check('Historical buildings never enter adaptation fitting or selection',all(not test.intersection(m.get('training_buildings',[])+m.get('validation_buildings',[])) for m in models))
    check('All logistic models have finite parameters',all(all(np.isfinite(m[k]).all() for k in ['mean','scale','coef']) and np.isfinite(m['intercept']) for m in models if 'coef' in m))
    inference=['information.py','evidence.py','reasoning.py','exterior.py','simulation.py'];forbidden=['ground_truth','evaluation_labels','fur_v4.recoverability','fur_v3.evaluation']
    check('Inference modules do not import reference evaluation or load ground truth',all(not any(term in (ROOT/'src/fur_v4'/f).read_text() for term in forbidden) for f in inference))
    dump(ROOT/'results/v4/mechanism_checks.json',results)
    for r in results:print(r['check'],r['passed'],flush=True)
    assert all(r['passed'] for r in results)
if __name__=='__main__':main()
