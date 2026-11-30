"""Geometry-only adapters. No reference-data loader is imported in inference."""
from __future__ import annotations
import copy,hashlib,json
import numpy as np
from shapely.geometry import Polygon,LineString,Point,shape,mapping
from shapely.ops import unary_union,polygonize
from fur.io import horizontal,vertical,plan,wall_line

def parts(g,kind="LineString"):
    if g.is_empty:return []
    if g.geom_type==kind:return [g]
    return [p for child in getattr(g,"geoms",[]) for p in parts(child,kind)]

def storeys(faces):
    slabs=[f for f in faces if horizontal(f) and plan(f).area>1]
    levels=sorted({round(f["vertices"][0][2],5) for f in slabs})
    output=[]
    for z0,z1 in zip(levels[:-1],levels[1:]):
        if not 2<=z1-z0<=12:continue
        low=unary_union([plan(f) for f in slabs if abs(f["vertices"][0][2]-z0)<.025])
        high=unary_union([plan(f) for f in slabs if abs(f["vertices"][0][2]-z1)<.025])
        footprint=low.intersection(high).buffer(0)
        if footprint.area<1:continue
        walls=[f for f in faces if f["category"]==0 and vertical(f) and
               min(np.max(np.array(f["vertices"])[:,2]),z1)-max(np.min(np.array(f["vertices"])[:,2]),z0)>.8*(z1-z0)]
        glass=[f for f in faces if f["category"]==1 and vertical(f) and z0<np.mean(np.array(f["vertices"])[:,2])<z1]
        output.append({"z0":z0,"z1":z1,"footprint":footprint,"walls":walls,"lines":[wall_line(f) for f in walls],"glass":glass})
    return output

def candidate(line,level,evidence):
    a,b=map(list,[line.coords[0],line.coords[-1]])
    a,b=sorted([a,b])
    return {"a":a,"b":b,"z0":level["z0"],"z1":level["z1"],"length":line.length,"evidence":evidence}

def add_walls(faces,candidates):
    out=copy.deepcopy(faces)
    seen=set()
    for c in candidates:
        a,b=np.array(c["a"]),np.array(c["b"])
        if np.linalg.norm(b-a)<.025:continue
        key=(c["z0"],c["z1"],*sorted(tuple(np.round(p,6)) for p in [a,b]))
        if key in seen:continue
        seen.add(key)
        tangent=(b-a)/np.linalg.norm(b-a)
        identifier=hashlib.sha256(repr(key).encode()).hexdigest()[:14]
        out.append({"id":"v2_inferred_"+identifier,"category":0,"normal":[float(tangent[1]),float(-tangent[0]),0.],"holes":{},
                    "vertices":[[*a,c["z0"]],[*b,c["z0"]],[*b,c["z1"]],[*a,c["z1"]]]})
    return out

def line_segments(g):
    result=[]
    for line in parts(g):
        p=list(line.coords)
        result.extend(LineString([a,b]) for a,b in zip(p[:-1],p[1:]) if np.linalg.norm(np.array(a)-np.array(b))>.025)
    return result

def canonical_spaces(spaces):
    records=[]
    for s in spaces:
        poly=shape(s["polygon"]).normalize()
        records.append((round(s["z0"],5),round(s["z1"],5),poly.wkt))
    return sorted(records)
