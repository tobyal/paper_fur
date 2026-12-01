"""Controlled observation equivalence and cumulative real-evidence additions.

These are mechanism diagnostics, not the post-freeze independent cohort.
"""
import sys,copy,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from shapely.geometry import box,LineString
from shapely.ops import unary_union
from fur.io import dump,write_geo,read_geo,sha256
from fur.topology import space_record,relations
from fur_v4.information import polygon_faces
from fur_v2.common.geometry import add_walls,line_segments
from fur_v5_1.candidates import prepare

def walls(lines,z0,z1):return add_walls([],[{'a':list(l.coords[0]),'b':list(l.coords[-1]),'z0':z0,'z1':z1} for l in lines])

def clean(foot,x,partitioned):
    _,_,w,d=foot.bounds;ss=[];faces=[]
    for li in range(2):
        rooms=[box(0,0,x,d),box(x,0,w,d)] if partitioned else [foot];z0=li*3.2;z1=z0+3.2
        for ri,p in enumerate(rooms):ss.append(space_record(f'reference_{li}_{ri}',p,z0,z1));faces+=polygon_faces(p,z0,1,f'f_{li}_{ri}')+polygon_faces(p,z1,-1,f'c_{li}_{ri}')
        faces+=walls(line_segments(unary_union([p.boundary for p in rooms])),z0,z1)
    return faces,{'spaces':ss,'adjacency':relations(ss)}

if __name__=='__main__':
    jobs=[];proof=[]
    for index,(width,depth,ratio) in enumerate([(24.,18.,.44),(28.,20.,.53),(26.,22.,.62)]):
        family=f'identifiability_{index:02}';out=ROOT/'data/v5_1/identifiability'/family;out.mkdir(parents=True,exist_ok=True);foot=box(0,0,width,depth);x=round(width*ratio,3)
        a,ta=clean(foot,x,False);b,tb=clean(foot,x,True)
        opening={'id':'opening','category':1,'normal':[1.,0.,0.],'vertices':[[x,depth/2-.6,.5],[x,depth/2+.6,.5],[x,depth/2+.6,2.5],[x,depth/2-.6,2.5]],'holes':{}}
        b.append(opening)
        for name,faces,truth in [('open',a,ta),('partitioned',b,tb)]:write_geo(out/(name+'_clean.geo'),faces,anonymize=True);dump(out/(name+'_reference.json'),truth)
        stage=copy.deepcopy(a)
        for si,label in enumerate(['equivalent_observation','connection','horizontal_seams','cross_storey','opening']):
            if si==1:stage+=walls([LineString([(x,0),(x,depth*.2)]),LineString([(x,depth*.8),(x,depth)])],0,3.2)
            if si==2:
                from fur.io import horizontal
                stage=[f for f in stage if not (horizontal(f) and (abs(f['vertices'][0][2])<.01 or (abs(f['vertices'][0][2]-3.2)<.01 and f['normal'][2]<0)))]
                for ri,p in enumerate([box(0,0,x,depth),box(x,0,width,depth)]):stage+=polygon_faces(p,0,1,f'floor_{ri}')+polygon_faces(p,3.2,-1,f'ceiling_{ri}')
            if si==3:stage+=walls([LineString([(x,0),(x,depth)])],3.2,6.4)
            if si==4:stage.append(copy.deepcopy(opening))
            observed=out/f'observed_{si}.geo';write_geo(observed,stage,anonymize=True);prep=ROOT/'experiments/v5_1/prepared'/family/f'stage_{si}'/'prepared.json';p=prepare(read_geo(observed),prep.parent);p['input_sha256']=sha256(observed);dump(prep,p)
            for truth in (['open','partitioned'] if si==0 else ['partitioned']):
                identifier=family+f'__stage_{si}__'+truth
                jobs.append({'id':identifier,'case_id':family,'cohort':'identifiability','split':'mechanism','condition':label,'variant':truth,'stage':si,
                    'path':str(observed.relative_to(ROOT)),'preparation':str(prep.relative_to(ROOT)),'reference':str((out/(truth+'_reference.json')).relative_to(ROOT)),'clean':str((out/(truth+'_clean.geo')).relative_to(ROOT))})
            if si==0:proof.append({'case_id':family,'observed_file_sha256':sha256(observed),'prepared_file_sha256':sha256(prep),'two_references_share_one_identical_observed_and_prepared_file':True,'surface_identifiers_anonymized':True,'different_reference_space_counts':[len(ta['spaces']),len(tb['spaces'])]})
        print(family,flush=True)
    dump(ROOT/'configs/v5_1/identifiability_inputs.json',jobs);dump(ROOT/'results/v5_1/identifiability_input_equivalence.json',proof)
