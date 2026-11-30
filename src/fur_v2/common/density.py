"""Deterministic surface-sampled point clouds; no scan trajectory is claimed."""
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import triangulate
from fur_v2.common.geometry import storeys

def sample_floor(faces,level,seed=31,point_budget=250000):
    triangles=[];areas=[]
    for f in faces:
        v=np.asarray(f['vertices'],float)
        if v[:,2].max()<level['z0']-.025 or v[:,2].min()>level['z1']+.025:continue
        normal=np.asarray(f['normal']);axis=int(np.argmax(np.abs(normal)));keep=[a for a in range(3) if a!=axis]
        polygon=Polygon(v[:,keep]).buffer(0)
        if polygon.is_empty:continue
        for tri in triangulate(polygon):
            if not polygon.covers(tri.representative_point()):continue
            xy=np.asarray(tri.exterior.coords)[:3];xyz=np.zeros((3,3));xyz[:,keep]=xy
            xyz[:,axis]=(normal@v[0]-xyz[:,keep]@normal[keep])/normal[axis]
            area=np.linalg.norm(np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0]))/2
            if area>1e-8:triangles.append(xyz);areas.append(area)
    if not triangles:raise ValueError('No observed surfaces for density input')
    rng=np.random.default_rng(seed);area=np.array(areas);idx=rng.choice(len(triangles),point_budget,p=area/area.sum());tri=np.asarray(triangles)[idx]
    u=rng.random((point_budget,2));u[:,0]=np.sqrt(u[:,0])
    points=(1-u[:,0,None])*tri[:,0]+u[:,0,None]*(1-u[:,1,None])*tri[:,1]+u[:,0,None]*u[:,1,None]*tri[:,2]
    points=points[(points[:,2]>=level['z0']-.01)&(points[:,2]<=level['z1']+.01)]
    lo=points.min(axis=0);hi=points.max(axis=0);span=hi-lo;lo-=.1*span;hi+=.1*span
    # Same per-axis normalization and maximum-count normalization as the
    # official Structured3D density preprocessor. World coordinates invert it.
    pixels=np.clip(np.rint((points[:,:2]-lo[:2])/(hi[:2]-lo[:2])*256),0,255).astype(int)
    density=np.zeros((256,256),np.float32);np.add.at(density,(pixels[:,1],pixels[:,0]),1);density/=max(density.max(),1)
    return points.astype(np.float32),density,{'min_coords':lo.tolist(),'max_coords':hi.tolist(),'image_res':[256,256],
        'z0':level['z0'],'z1':level['z1'],'seed':seed,'requested_points':point_budget,'retained_points':len(points),
        'sampling':'area-weighted uniform triangle sampling of observed B-rep; synthetic points, no scan visibility'}
