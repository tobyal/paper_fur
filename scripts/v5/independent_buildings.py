"""New controlled BSP/room-merging buildings; generation is gated by method freeze.

This generator does not import the historical parametric building generator.
Independent seeds are never materialized during development or model selection.
"""
import sys,copy,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np
from shapely.geometry import box,LineString
from shapely.ops import unary_union,split
from fur.io import dump,write_geo,sha256
from fur.topology import space_record,relations
from fur_v2.common.geometry import parts,line_segments,add_walls
from fur_v4.information import polygon_faces,transform,fraction
from fur_v3.candidates import coverage,line
from prepare import prepare,CONDITIONS

def build(seed,index):
    rng=np.random.default_rng(seed);width=float(rng.integers(20,35));depth=float(rng.integers(16,29));foot=box(0,0,width,depth);kind=['L','U','courtyard','open_rectangle'][index%4]
    if kind=='L':foot=foot.difference(box(width*.58,depth*.55,width+1,depth+1))
    if kind=='U':foot=foot.difference(box(width*.33,depth*.45,width*.65,depth+1))
    if kind=='courtyard':foot=foot.difference(box(width*.4,depth*.35,width*.6,depth*.6))
    faces=[];spaces=[];interior_ids=[];room_counts=[];height=3.2;floors=3+index%2
    for li in range(floors):
        rooms=[foot];target=4+int(rng.integers(0,5))+li%2
        for attempt in range(target-1):
            chosen=max(range(len(rooms)),key=lambda k:rooms[k].area);poly=rooms.pop(chosen);x0,y0,x1,y1=poly.bounds;axis=int(rng.integers(0,2));ratio=float(rng.uniform(.3,.7))
            cutter=LineString([(x0+(x1-x0)*ratio,-100),(x0+(x1-x0)*ratio,100)]) if axis==0 else LineString([(-100,y0+(y1-y0)*ratio),(100,y0+(y1-y0)*ratio)])
            divided=parts(split(poly,cutter),'Polygon');rooms+=divided if divided and min(p.area for p in divided)>8 else [poly]
        # Independently merge adjoining rooms to introduce open-plan spaces.
        if li%2==1 and len(rooms)>3:
            pairs=[(i,j) for i,a in enumerate(rooms) for j,b in enumerate(rooms) if i<j and a.boundary.intersection(b.boundary).length>1]
            if pairs:
                i,j=pairs[int(rng.integers(len(pairs)))];merged=rooms[i].union(rooms[j]);rooms=[r for k,r in enumerate(rooms) if k not in [i,j]]+[merged]
        z0,z1=round(li*height,5),round((li+1)*height,5);room_counts.append(len(rooms))
        for ri,p in enumerate(rooms):
            spaces.append(space_record(f'ind_{index:02}_{li}_{ri}',p,z0,z1));faces+=polygon_faces(p,z0,1,f'floor_{li}_{ri}');faces+=polygon_faces(p,z1,-1,f'ceiling_{li}_{ri}')
        walls=line_segments(unary_union([p.boundary for p in rooms]));candidates=[{'a':list(w.coords[0]),'b':list(w.coords[-1]),'z0':z0,'z1':z1} for w in walls];generated=add_walls([],candidates)
        for wi,(w,f) in enumerate(zip(walls,generated)):
            f['id']=f'wall_{li}_{wi}';inside=coverage(w,foot.boundary)<.1
            if inside:interior_ids.append(f['id'])
            elif w.length>3 and wi%2==0:
                a,b=np.asarray(w.coords)[[0,-1]];a,b=a+.2*(b-a),a+.8*(b-a);vertices=[[*a,z0+1],[*b,z0+1],[*b,z0+2.4],[*a,z0+2.4]];f['holes']={'window':vertices}
                faces.append({'id':f'window_{li}_{wi}','category':1,'normal':f['normal'],'vertices':vertices,'holes':{}})
            faces.append(f)
    reference={'spaces':spaces,'adjacency':relations(spaces)}
    return faces,reference,{'seed':seed,'mechanism':'recursive orthogonal BSP with independent floor partitions and random neighboring-room merging','contour':kind,'storeys':floors,'room_counts':room_counts,'interior_wall_ids':interior_ids,'public_real_building':False}

if __name__=='__main__':
    freeze=ROOT/'configs/v5/frozen_protocol.json';assert freeze.exists(),'Independent generation only after method freeze'
    jobs=[];inventory=[]
    for i in range(12):
        case=f'independent_bsp_{i+1:02}';out=ROOT/'data/v5/independent'/case;out.mkdir(parents=True,exist_ok=True)
        faces,truth,meta=build(91001+i*101,i);write_geo(out/'clean.geo',faces);dump(out/'reference.json',truth);dump(out/'generation.json',meta)
        inventory.append({'case_id':case,'clean_sha256':sha256(out/'clean.geo'),'reference_sha256':sha256(out/'reference.json'),'metadata':meta})
        for variant in ['clean','missing_interior_L3_S51']:
            base=copy.deepcopy(faces)
            if variant!='clean':base=[f for f in base if f['id'] not in meta['interior_wall_ids'] or fraction(f['id'],51,'independent_removal')>=.35]
            for condition in CONDITIONS:
                identifier=case+'__'+variant+'__'+condition;observed,audit=transform(base,condition,51);path=out/identifier/'observed.geo';write_geo(path,observed);dump(path.parent/'corruption_audit.json',audit)
                job={'id':identifier,'case_id':case,'split':'independent','cohort':'independent','variant':variant,'condition':condition,'path':str(path.relative_to(ROOT)),'clean':str((out/'clean.geo').relative_to(ROOT)),'reference':str((out/'reference.json').relative_to(ROOT)),'preparation':f'experiments/v5/prepared/{identifier}/prepared.json','defect':'missing' if variant!='clean' else 'clean','location':'interior','severity':3 if variant!='clean' else 0}
                prepare(job);jobs.append(job);print(identifier,flush=True)
    assert len({x['clean_sha256'] for x in inventory})==len(inventory)
    dump(ROOT/'configs/v5/independent_inputs.json',jobs);dump(ROOT/'results/v5/independent_inventory.json',{'method_freeze_sha256':sha256(freeze),'buildings':inventory,'conditions':len(jobs)})
