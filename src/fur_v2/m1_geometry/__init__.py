"""Independent geometry normalization, official cleansing and global regularization."""
import copy
import numpy as np
from scipy.cluster.hierarchy import fclusterdata
from fur.io import horizontal,vertical,wall_line
from fur.knowledge import snap_geometry

def regularize(faces,tolerance=.65,angle_degrees=5):
    out=copy.deepcopy(faces)
    changes=[]
    # Each normal-coordinate cluster shares one global offset. Observed slab
    # coordinates impose exact anchors; unsupported clusters use weighted LS.
    for axis in [0,1]:
        groups={}
        for i,f in enumerate(out):
            if f["category"]!=0 or not vertical(f):continue
            v=np.array(f["vertices"]);d=np.array(wall_line(f).coords);direction=d[1]-d[0]
            if abs(direction[axis])/max(np.linalg.norm(direction),1e-8)>np.sin(np.deg2rad(angle_degrees)):continue
            level=(round(v[:,2].min(),4),round(v[:,2].max(),4))
            groups.setdefault(level,[]).append((i,float(v[:,axis].mean()),wall_line(f).length))
        for (z0,z1),rows in groups.items():
            coords=np.array([r[1] for r in rows])
            labels=fclusterdata(coords[:,None],t=tolerance,criterion="distance",method="complete") if len(rows)>1 else np.ones(1)
            slabs=[f for f in faces if horizontal(f) and min(abs(f["vertices"][0][2]-z0),abs(f["vertices"][0][2]-z1))<.025]
            anchors=np.unique([p[axis] for f in slabs for p in f["vertices"]])
            for label in sorted(set(labels)):
                idx=np.flatnonzero(labels==label)
                value=float(np.average(coords[idx],weights=[rows[k][2] for k in idx]))
                if len(anchors):
                    nearest=anchors[np.argmin(np.abs(anchors-value))]
                    if abs(nearest-value)<=tolerance:value=float(nearest)
                for k in idx:
                    i=rows[k][0];v=np.array(out[i]["vertices"]);v[:,axis]=value
                    out[i]["vertices"]=v.tolist()
    # Endpoint constraints use the same observed horizontal anchors, after the
    # global plane consensus. This also handles tangential boundary gaps.
    out,_=snap_geometry(out,tolerance)
    for a,b in zip(faces,out):
        old,new=np.array(a["vertices"]),np.array(b["vertices"])
        if not np.allclose(old,new):changes.append({"surface":a["id"],"max_displacement_m":float(np.linalg.norm(old-new,axis=1).max())})
    return out,{"coordinate_repairs":changes,"mechanism":"length-weighted global parallel-plane consensus with observed horizontal-coordinate constraints","tolerance_m":tolerance}

def run(faces,method,params,workdir):
    if method=="identity":return copy.deepcopy(faces),{"coordinate_repairs":[]}
    if method in ["snap","adaptive"]:
        tol=params.get("tolerance_m",.65)
        if method=="adaptive":
            lengths=[wall_line(f).length for f in faces if f["category"]==0 and vertical(f)]
            tol=min(tol,max(.1,.04*float(np.median(lengths)))) if lengths else tol
        output,changes=snap_geometry(faces,tol)
        return output,{"coordinate_repairs":changes,"tolerance_m":tol}
    if method=="regularize":return regularize(faces,**params)
    if method=="moosas_cleanse":
        from fur_v2.m3_space.native import cleanse
        return cleanse(faces,workdir)
    raise KeyError(f"Unknown M1 method {method}")
