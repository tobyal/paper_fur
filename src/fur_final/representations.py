"""Physical co-planar fragmentation with an explicit fragment/origin map."""
import copy
import numpy as np
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
from fur_v3.knowledge_reasoning import plane

def fragmented(faces):
    out=[];audit=[];origins={}
    for f in faces:
        if f['category']!=0:
            out.append(copy.deepcopy(f));origins[f['id']]=f['id'];continue
        basis=plane(f['vertices'])
        if basis is None:out.append(copy.deepcopy(f));origins[f['id']]=f['id'];continue
        a,u,w,n=basis
        def project(v):
            q=np.asarray(v)-a;return np.c_[q@u,q@w]
        p=Polygon(project(f['vertices']),[project(h) for h in f.get('holes',{}).values()]);assert p.is_valid
        x0,y0,x1,y1=p.bounds;mid=(x0+x1)/2;pieces=[]
        for region in [box(x0-1,y0-1,mid,y1+1),box(mid,y0-1,x1+1,y1+1)]:
            q=p.intersection(region)
            pieces.extend([q] if q.geom_type=='Polygon' else [v for v in getattr(q,'geoms',[]) if v.geom_type=='Polygon'])
        pieces=[q for q in pieces if q.area>1e-8];union=unary_union(pieces)
        delta=p.symmetric_difference(union).area;overlap=sum(q.area for q in pieces)-union.area;assert delta<1e-7 and abs(overlap)<1e-7
        ids=[]
        def lift(coords):return [(a+x*u+y*w).tolist() for x,y in list(coords)[:-1]]
        for i,q in enumerate(pieces):
            ff=copy.deepcopy(f);ff['id']=f['id']+'__fragment_'+str(i);ff['vertices']=lift(q.exterior.coords);ff['holes']={str(k):lift(r.coords) for k,r in enumerate(q.interiors)}
            v=np.asarray(ff['vertices']);normal=np.cross(v,np.roll(v,-1,axis=0)).sum(axis=0)
            if normal@np.asarray(f['normal'])<0:ff['vertices'].reverse()
            out.append(ff);origins[ff['id']]=f['id'];ids.append(ff['id'])
        audit.append({'origin':f['id'],'fragments':ids,'coverage_difference_m2':delta,'overlap_m2':overlap,'normal_preserved':True,'holes_preserved':True})
    assert [f for f in out if f['category']==1]==[f for f in faces if f['category']==1]
    return out,{'mode':'physical co-planar fragmentation','fragment_origin_map':origins,'physical_origin_count':len(faces),'output_fragment_count':len(out),'surfaces':audit,'windows_unchanged':True}
