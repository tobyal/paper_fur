"""Reference-only evaluation; never imported by reconstruction modules."""
import numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union
from fur.io import vertical,wall_line

def wall_groups(faces):
    levels={}
    for f in faces:
        if f['category']!=0 or not vertical(f):continue
        v=np.asarray(f['vertices']);z=(round(v[:,2].min(),3),round(v[:,2].max(),3))
        levels.setdefault(z,[]).append(wall_line(f))
    return levels

def geometry_metrics(predicted,observed,clean,tolerance=.03):
    pg,og,tg=map(wall_groups,[predicted,observed,clean])
    total_pred=total_truth=matched_pred=matched_truth=added=missing=recovered=false_added=0.
    distances=[];angles=[];connected=ends=0
    for z in sorted(set(pg)|set(og)|set(tg)):
        h=z[1]-z[0];pl=pg.get(z,[]);ol=og.get(z,[]);tl=tg.get(z,[])
        p,o,t=map(unary_union,[pl,ol,tl]);pb,tb,ob=[g.buffer(tolerance,cap_style=2) for g in [p,t,o]]
        total_pred+=p.length*h;total_truth+=t.length*h
        matched_pred+=p.intersection(tb).length*h;matched_truth+=t.intersection(pb).length*h
        new=p.difference(ob);lost=t.difference(ob)
        added+=new.length*h;missing+=lost.length*h
        recovered+=lost.intersection(pb).length*h;false_added+=new.difference(tb).length*h
        for i,line in enumerate(pl):
            for endpoint in [line.coords[0],line.coords[-1]]:
                ends+=1;connected+=any(j!=i and other.distance(Point(endpoint))<tolerance for j,other in enumerate(pl))
            if tl:
                target=min(tl,key=lambda other:other.distance(line.interpolate(.5,normalized=True)))
                for fraction in np.linspace(0,1,5):distances.append(t.distance(line.interpolate(float(fraction),normalized=True)))
                a=np.diff(np.asarray(line.coords)[[0,-1]],axis=0)[0];b=np.diff(np.asarray(target.coords)[[0,-1]],axis=0)[0]
                angles.append(float(np.degrees(np.arccos(np.clip(abs(a@b)/(np.linalg.norm(a)*np.linalg.norm(b)),0,1)))))
    return {'wall_precision':matched_pred/max(total_pred,1e-12),'wall_recall':matched_truth/max(total_truth,1e-12),
            'wall_surface_f1':(matched_pred+matched_truth)/max(total_pred+total_truth,1e-12),
            'wall_distance_mean_m':float(np.mean(distances)) if distances else None,
            'wall_direction_error_deg':float(np.mean(angles)) if angles else None,
            'connected_endpoint_fraction':connected/max(ends,1),'added_wall_area_m2':added,
            'missing_wall_area_m2':missing,'recovered_missing_wall_area_m2':recovered,
            'missing_wall_recall':recovered/missing if missing>1e-6 else None,
            'false_added_wall_area_m2':false_added,'new_wall_precision':1-false_added/added if added>1e-6 else None,
            'evaluation_tolerance_m':tolerance}
