"""Geometry-preserving horizontal expressions and explicit evidence access views.

No truth arguments. Controlled wall deletion is an evaluation-side operation.
"""
import copy
from collections import defaultdict
import numpy as np
from shapely.geometry import box
from shapely.ops import unary_union
from fur.io import horizontal,vertical,wall_line
from fur_v3.candidates import horizontal_polygon,storeys,coverage
from fur_v4.information import polygon_faces
from fur_v5_1.engineering import digest

FAMILIES=('horizontal','cross','connection','opening')

def horizontal_expression(faces,mode='room',seed=9151):
    if mode=='room':return copy.deepcopy(faces),{'mode':mode,'identity':True}
    assert mode in ('merged','arbitrary')
    groups=defaultdict(list);out=[];audit=[];rng=np.random.default_rng(seed)
    for f in faces:
        if horizontal(f):groups[(round(f['vertices'][0][2],5),1 if f['normal'][2]>=0 else -1)].append(f)
        else:out.append(copy.deepcopy(f))
    # Preserve normal groups, including opposite faces on shared storey heights.
    for (z,sign),fs in sorted(groups.items()):
        union=unary_union([horizontal_polygon(f) for f in fs]);pieces=[union]
        if mode=='arbitrary':
            x0,y0,x1,y1=union.bounds
            xs=[x0,*sorted(x0+(x1-x0)*rng.uniform(.15,.85,2)),x1]
            ys=[y0,y0+(y1-y0)*rng.uniform(.3,.7),y1]
            pieces=[union.intersection(box(a,c,b,d)) for a,b in zip(xs,xs[1:]) for c,d in zip(ys,ys[1:])]
        generated=[f for i,p in enumerate(pieces) for f in polygon_faces(p,z,sign,f'expr_{z}_{sign}_{i}')]
        polys=[horizontal_polygon(f) for f in generated];new=unary_union(polys)
        delta=union.symmetric_difference(new).area;overlap=sum(p.area for p in polys)-new.area
        assert delta<1e-5 and abs(overlap)<1e-5
        assert all(p.is_valid and p.area>1e-8 for p in polys)
        out+=generated;audit.append({'z':z,'normal':sign,'original_patches':len(fs),'new_patches':len(generated),'coverage_difference_m2':delta,'overlap_area_m2':overlap})
    unchanged=[f for f in out if not horizontal(f)]==[f for f in faces if not horizontal(f)]
    assert unchanged
    return out,{'mode':mode,'seed':seed,'planes':audit,'nonhorizontal_unchanged':unchanged,'partition_uses_truth_or_predictions':False}

def access_view(faces,allowed):
    """Computational acquisition view; original physical model is never replaced.

    Cross-storey access is enforced by the caller's level list, connection by
    query dispatch and feature mask. Coverage surfaces remain available.
    """
    out=copy.deepcopy(faces)
    if 'horizontal' not in allowed:out,_=horizontal_expression(out,'merged')
    if 'opening' not in allowed:
        out=[f for f in out if f['category']!=1]
        for f in out:
            if vertical(f):f['holes']={}
    return out

def remove_remote_internal_walls(faces,target_floor):
    """Observed-only cross-source intervention, preserving target and envelopes."""
    levels=storeys(faces);target=levels[target_floor];out=[];removed=[]
    for f in faces:
        drop=False
        if f['category']==0 and vertical(f):
            z0=min(v[2] for v in f['vertices']);z1=max(v[2] for v in f['vertices'])
            for i,l in enumerate(levels):
                if i==target_floor or abs(l['z0']-z0)>.025 or abs(l['z1']-z1)>.025:continue
                if coverage(wall_line(f),l['footprint'].boundary)<.1:drop=True
        (removed if drop else out).append(copy.deepcopy(f))
    target_before=[f for f in faces if vertical(f) and target['z0']<np.mean(np.asarray(f['vertices'])[:,2])<target['z1']]
    target_after=[f for f in out if vertical(f) and target['z0']<np.mean(np.asarray(f['vertices'])[:,2])<target['z1']]
    assert target_before==target_after
    after=storeys(out);assert len(after)==len(levels)
    assert all(a['footprint'].symmetric_difference(b['footprint']).area<1e-6 for a,b in zip(levels,after))
    return out,{'removed_face_ids':[f['id'] for f in removed],'target_floor_unchanged':True,'all_floor_domains_unchanged':True,'remote_physical_internal_walls_changed':True,'horizontal_faces_unchanged':True}
