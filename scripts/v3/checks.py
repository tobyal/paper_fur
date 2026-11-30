#!/usr/bin/env python3
"""Mechanism and data-boundary checks before the historical run."""
import sys,ast
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np
from shapely.geometry import box,mapping,LineString
from fur.io import load,dump
from fur_v3.spatial_hypotheses import build,partition,spaces
from fur_v3.joint_reconstruction import optimize
from fur_v3.candidates import normalize,storeys
from fur_v3.knowledge_reasoning import correspondence

def main():
    checks=[]
    def check(name,value):
        if not value:raise AssertionError(name)
        checks.append({'check':name,'passed':True})
    protocol=load(ROOT/'configs/v3/protocol.json')
    c={'id':0,'a':[5.,0.],'b':[5.,10.],'z0':0.,'z1':3.,'length':10.,'dual_support':1.}
    floor=box(0,0,10,10);level={'z0':0.,'z1':3.,'footprint':mapping(floor),'observed_lines':[mapping(LineString([a,b])) for a,b in zip(list(floor.exterior.coords)[:-1],list(floor.exterior.coords)[1:])],'candidate_ids':[0],'initial_spaces':[],'initial_reliability':{}}
    arr=build(level,[c]);open_p=partition(arr,[]);closed_p=partition(arr,[0])
    check('Wall selection changes cell membership from one to two spaces',len(open_p['areas'])==1 and len(closed_p['areas'])==2)
    check('Atomic cells conserve footprint area',arr['coverage_error_m2']<1e-6)
    check('Auxiliary cuts never create an unsupported final boundary',open_p['auxiliary_cut_length']==0 and closed_p['auxiliary_cut_length']==0)
    strong,_=optimize(arr,[c],[.99],protocol);weak,_=optimize(arr,[c],[.01],protocol)
    check('Competing evidence produces different selected hypotheses',strong['selected']==[0] and weak['selected']==[])
    # Engineering closure penalty must influence selection on an isolated stub.
    stub={**c,'b':[5.,5.],'length':5.};arr2=build(level,[stub])
    relaxed,_=optimize(arr2,[stub],[.6],protocol,'GeometryCell');constrained,_=optimize(arr2,[stub],[.6],protocol,'GeometryRelations')
    check('Engineering nonseparation penalty changes a geometric hypothesis',relaxed['selected']==[0] and constrained['selected']==[])
    ref=[{'id':'wall','vertices':[[0,0,0],[10,0,0],[10,0,3],[0,0,3]]}]
    check('Boundary-element validator rejects a noncoplanar host',correspondence([[0,1,0],[10,1,0],[10,1,3],[0,1,3]],ref)[1]==0)
    check('Boundary-element validator recognizes a planar partial patch',abs(correspondence([[0,0,0],[5,0,0],[5,0,3],[0,0,3]],ref)[1]-1)<1e-8)
    faces=[]
    for z in [0,3]:faces.append({'id':str(z),'category':0,'normal':[0,0,1],'vertices':[[0,0,z],[10,0,z],[10,10,z],[0,10,z]],'holes':{'0':[[4,4,z],[6,4,z],[6,6,z],[4,6,z]]}})
    check('Observed courtyard holes survive footprint construction',abs(storeys(faces)[0]['footprint'].area-96)<1e-8)
    model=load(ROOT/'configs/v3/evidence_model.json');meta=load(ROOT/'data/processed/manifest.json');test={m['case_id'] for m in meta if m['split']=='test'}
    check('Training, validation and historical test buildings are disjoint',not (set(model['training_buildings'])&set(model['validation_buildings']) or test&set(model['training_buildings']+model['validation_buildings'])))
    check('All development and validation buildings are represented',len(model['training_buildings'])==44 and len(model['validation_buildings'])==13)
    for p in (ROOT/'src/fur_v3').glob('*.py'):
        if p.name=='evaluation.py':continue
        text=p.read_text();tree=ast.parse(text)
        imports=[n.module or '' for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
        check('Observed-only imports: '+p.name,not any('evaluate' in m or 'evaluation' in m or 'corrupt' in m or 'dataset' in m for m in imports) and 'ground_truth/' not in text)
    dump(ROOT/'results/v3/mechanism_checks.json',checks);print('passed',len(checks))

if __name__=='__main__':main()
