"""Scoped C5 adapters. Original modules remain byte-for-byte frozen."""
import inspect,contextlib,copy
import numpy as np
from shapely.geometry import Polygon

def simplify_vertices(vertices,tolerance=1e-9):
    v=np.asarray(vertices,float);keep=list(range(len(v)))
    while len(keep)>3:
        removed=False
        for k,i in enumerate(keep):
            a,b,c=v[keep[k-1]],v[i],v[keep[(k+1)%len(keep)]]
            if np.linalg.norm(np.cross(b-a,c-b))<=tolerance*max(1.,np.linalg.norm(b-a)*np.linalg.norm(c-b)) and np.dot(b-a,c-b)>=-tolerance:
                keep.pop(k);removed=True;break
        if not removed:break
    normal=np.cross(v,np.roll(v,-1,axis=0)).sum(axis=0);axis=int(np.argmax(np.abs(normal)))
    p=Polygon(np.delete(v,axis,axis=1));q=Polygon(np.delete(v[keep],axis,axis=1))
    assert p.is_valid and q.is_valid and p.symmetric_difference(q).area<1e-8
    return v[keep].tolist()

@contextlib.contextmanager
def adapters(empty_intersections=True,window_vertices=True):
    changes=[];audit=[]
    if empty_intersections:
        import fur_v5_1.candidates as candidates
        import fur_paper.paper_pipeline as paper
        original=candidates.query_raw;source=inspect.getsource(original)
        needle='def collect(g):\n'
        assert source.count(needle)==1
        source=source.replace(needle,needle+"                    if g.is_empty:return\n")
        scope=dict(original.__globals__);exec(compile(source,'<final-empty-intersection-adapter>','exec'),scope);fixed=scope['query_raw']
        for module in [candidates,paper]:changes.append((module,'query_raw',module.query_raw));module.query_raw=fixed
    if window_vertices:
        import fur.simulation as thermal
        original_set=thermal._set_vertices
        def setter(obj,vertices):
            vv=vertices
            if str(obj.key).upper()=='FENESTRATIONSURFACE:DETAILED' and len(vertices)>4:
                vv=simplify_vertices(vertices)
                audit.append({'name':obj.Name,'before':len(vertices),'after':len(vv),'geometry_preserved':True})
                if len(vv)>4:raise ValueError('Genuinely complex fenestration needs explicit legal decomposition; not silently dropped')
            return original_set(obj,vv)
        changes.append((thermal,'_set_vertices',thermal._set_vertices));thermal._set_vertices=setter
    try:yield audit
    finally:
        for obj,name,value in reversed(changes):setattr(obj,name,value)
