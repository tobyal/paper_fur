"""Controlled observed-geometry interventions. No reference model is accepted."""
import copy,hashlib
from collections import defaultdict
import numpy as np
from shapely.geometry import Polygon,box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from fur.io import horizontal,vertical,wall_line
from fur_v2.common.geometry import parts
from fur_v3.candidates import horizontal_polygon,coverage

CONDITIONS={
 'H0':'Original observed geometry',
 'H1':'Merge positive-normal horizontal patches at each height; shared-height scope retained',
 'H2':'Merge negative-normal horizontal patches at each height; shared-height scope retained',
 'H3':'Merge all coplanar horizontal patches, independent of normal sign',
 'H4':'Remove a deterministic interior horizontal patch at every third height',
 'H5':'H3 plus H4 plus deterministic 20% opaque wall deletion',
 'I1':'Remove deterministic 50% of glazing faces; opaque wall holes retained',
 'I2':'Remove deterministic 50% of opaque walls on odd-index observed storeys',
 'I3':'Shorten deterministic 25% of opaque walls by 20% at each end',
 'I4':'H3 plus I1, I2 and I3',
}

def fraction(identifier,seed,tag):
    return int(hashlib.sha256(f'{seed}:{tag}:{identifier}'.encode()).hexdigest()[:12],16)/16**12

def planes(faces):
    d=defaultdict(list)
    for f in faces:
        if horizontal(f):d[round(float(f['vertices'][0][2]),5)].append(f)
    return d

def plane_summary(faces):
    out=[]
    for z,fs in sorted(planes(faces).items()):
        polys=[horizontal_polygon(f) for f in fs];u=unary_union(polys)
        seams=unary_union([p.boundary for p in polys]).difference(u.boundary.buffer(1e-7))
        out.append({'z':z,'faces':len(fs),'positive_faces':sum(f['normal'][2]>=0 for f in fs),
                    'negative_faces':sum(f['normal'][2]<0 for f in fs),'union_area_m2':u.area,
                    'internal_seam_length_m':seams.length,'holes':sum(len(p.interiors) for p in parts(u,'Polygon'))})
    return out

def polygon_faces(geometry,z,sign,prefix):
    result=[]
    for i,p in enumerate(parts(geometry,'Polygon')):
        if p.area<1e-8:continue
        p=orient(p.simplify(1e-8,preserve_topology=True),sign=sign)
        result.append({'id':f'{prefix}_{i}','category':0,'normal':[0.,0.,float(sign)],
                       'vertices':[[float(x),float(y),z] for x,y in list(p.exterior.coords)[:-1]],
                       'holes':{str(j):[[float(x),float(y),z] for x,y in list(r.coords)[:-1]] for j,r in enumerate(p.interiors)}})
    return result

def merge(faces,which):
    result=[];groups=defaultdict(list)
    for f in faces:
        selected=horizontal(f) and (which=='all' or (f['normal'][2]>=0)==(which=='positive'))
        if selected:groups[round(float(f['vertices'][0][2]),5)].append(f)
        else:result.append(copy.deepcopy(f))
    for z,fs in sorted(groups.items()):
        sign=-1 if which=='negative' else 1
        result+=polygon_faces(unary_union([horizontal_polygon(f) for f in fs]),z,sign,f'v4_merge_{which}_{z}')
    return result

def horizontal_loss(faces):
    groups=planes(faces);masks={};audit=[]
    for i,(z,fs) in enumerate(sorted(groups.items())):
        if i%3!=1 and not (len(groups)<3 and i==0):continue
        u=unary_union([horizontal_polygon(f) for f in fs]);inside=u.buffer(-.2)
        if inside.is_empty:continue
        point=inside.representative_point();x0,y0,x1,y1=u.bounds
        half=min(.12*np.sqrt(u.area),.12*(x1-x0),.12*(y1-y0))
        mask=box(point.x-half,point.y-half,point.x+half,point.y+half).intersection(inside)
        masks[z]=mask;audit.append({'z':z,'removed_area_m2':mask.area,'mask_wkt':mask.wkt})
    result=[]
    for f in faces:
        z=round(float(f['vertices'][0][2]),5)
        if horizontal(f) and z in masks:
            result+=polygon_faces(horizontal_polygon(f).difference(masks[z]),z,1 if f['normal'][2]>=0 else -1,'v4_cut_'+f['id'])
        else:result.append(copy.deepcopy(f))
    return result,audit

def vertical_loss(faces,kind,seed):
    zs=sorted(planes(faces));result=[];changes=[]
    for f in faces:
        remove=False;shorten=False
        if kind=='I1':remove=f['category']==1 and fraction(f['id'],seed,kind)<.5
        elif f['category']==0 and vertical(f):
            z=float(np.min(np.asarray(f['vertices'])[:,2]));li=max(0,int(np.searchsorted(zs,z+.02)-1))
            if kind=='I2':remove=li%2==1 and fraction(f['id'],seed,kind)<.5
            if kind=='H5':remove=fraction(f['id'],seed,kind)<.2
            if kind=='I3':shorten=fraction(f['id'],seed,kind)<.25
        if remove:changes.append({'id':f['id'],'action':'removed','kind':kind});continue
        new=copy.deepcopy(f)
        if shorten:
            a,b=np.asarray(wall_line(f).coords)[[0,-1]];d=b-a;d=d/max(np.linalg.norm(d),1e-12);mid=(a+b)/2
            def shrink(v):
                p=np.asarray(v,float);t=(p[:,:2]-mid)@d;p[:,:2]-=.4*t[:,None]*d;return p.tolist()
            new['vertices']=shrink(f['vertices']);new['holes']={k:shrink(v) for k,v in f.get('holes',{}).items()}
            changes.append({'id':f['id'],'action':'shortened_to_60_percent','kind':kind})
        result.append(new)
    return result,changes

def transform(faces,condition,seed=31):
    assert condition in CONDITIONS
    result=copy.deepcopy(faces);changes=[]
    if condition in ['H1','H2','H3','H5','I4']:result=merge(result,{'H1':'positive','H2':'negative'}.get(condition,'all'))
    if condition in ['H4','H5']:
        result,change=horizontal_loss(result);changes+=change
    for kind in (['I1','I2','I3'] if condition=='I4' else [condition] if condition in ['I1','I2','I3','H5'] else []):
        result,change=vertical_loss(result,kind,seed);changes+=change
    before=planes(faces);after=planes(result);differences=[]
    for z in sorted(set(before)|set(after)):
        a=unary_union([horizontal_polygon(f) for f in before.get(z,[])]);b=unary_union([horizontal_polygon(f) for f in after.get(z,[])])
        differences.append({'z':z,'symmetric_difference_m2':a.symmetric_difference(b).area,'area_change_m2':b.area-a.area})
    nonhorizontal_unchanged=[f for f in faces if not horizontal(f)]==[f for f in result if not horizontal(f)]
    if condition in ['H0','H1','H2','H3']:
        assert nonhorizontal_unchanged
        assert max((r['symmetric_difference_m2'] for r in differences),default=0)<1e-5
    return result,{'condition':condition,'definition':CONDITIONS[condition],'seed':seed,'before':plane_summary(faces),'after':plane_summary(result),
                   'plane_differences':differences,'changes':changes,'nonhorizontal_unchanged':nonhorizontal_unchanged,
                   'orientation_caveat':'V3 uses both normal signs at each elevation; shared slabs may contribute to two adjacent storeys. H1/H2 are observable orientation groups, not independent semantic floor/ceiling labels.'}
