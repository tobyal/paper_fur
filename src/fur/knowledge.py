"""Observed-geometry repair candidates and engineering constraint selection.

No ground-truth, clean model, case label, or corruption record is accepted here.
Candidate wall variables are shared by every incident floor region. Binary region
closure variables require all missing boundary candidates. The MILP trades off
added wall length against supported closed regions and observed window hosting.
"""
from __future__ import annotations
import copy
import time
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import lil_matrix
from shapely.geometry import LineString
from shapely.ops import unary_union, polygonize
from .io import horizontal, vertical, plan, wall_line

def snap_geometry(faces, tolerance=.65):
    out = copy.deepcopy(faces)
    horizontal_faces = [f for f in faces if horizontal(f)]
    updates = []
    for i,f in enumerate(out):
        if f["category"] != 0 or not vertical(f):
            continue
        v = np.array(f["vertices"])
        relevant = [h for h in horizontal_faces if min(abs(h["vertices"][0][2]-v[:,2].min()),
                                                      abs(h["vertices"][0][2]-v[:,2].max())) < .03]
        if not relevant:
            continue
        anchor = np.concatenate([h["vertices"] for h in relevant])
        old = v.copy()
        for axis in [0,1]:
            values = np.unique(np.round(anchor[:,axis],6))
            for p in v:
                target = values[np.argmin(np.abs(values-p[axis]))]
                if abs(target-p[axis]) <= tolerance:
                    p[axis] = target
        # Reject degenerate or collapsed repairs.
        if np.linalg.norm(np.ptp(v[:,:2],axis=0)) < .20:
            continue
        f["vertices"] = v.tolist()
        if not np.allclose(old,v):
            updates.append({"surface":f["id"],"max_displacement_m":float(np.linalg.norm(v-old,axis=1).max()),
                            "evidence":"nearby observed horizontal-face coordinates"})
    return out, updates

def _parts(geom):
    if geom.is_empty:
        return []
    return [geom] if geom.geom_type == "LineString" else [g for g in getattr(geom,"geoms",[]) if g.geom_type=="LineString"]

def candidates_from_geometry(faces):
    hfaces = [f for f in faces if horizontal(f) and plan(f).area > 1]
    levels = sorted(set(round(f["vertices"][0][2],5) for f in hfaces))
    candidates, groups, by_key = [], [], {}
    all_walls = [wall_line(f) for f in faces if f["category"]==0 and vertical(f)]
    for z0,z1 in zip(levels[:-1],levels[1:]):
        if not 2.0 <= z1-z0 <= 12.0:
            continue
        low = [plan(f) for f in hfaces if abs(f["vertices"][0][2]-z0)<.03]
        high = [plan(f) for f in hfaces if abs(f["vertices"][0][2]-z1)<.03]
        low_union, high_union = unary_union(low), unary_union(high)
        walls = [wall_line(f) for f in faces if f["category"]==0 and vertical(f)
                 and min(np.max(np.array(f["vertices"])[:,2]),z1)-max(np.min(np.array(f["vertices"])[:,2]),z0)>.8*(z1-z0)]
        existing = unary_union(walls)
        start_index = len(candidates)
        glass = [wall_line(f) for f in faces if f["category"]==1 and vertical(f)
                 and z0 < np.mean(np.array(f["vertices"])[:,2]) < z1]
        seen_poly = set()
        for poly,opposite in [(p,high_union) for p in low]+[(p,low_union) for p in high]:
            key_poly = poly.normalize().wkb
            if key_poly in seen_poly:
                continue
            seen_poly.add(key_poly)
            dual = poly.intersection(opposite).area/max(poly.area,1e-9)
            if dual < .60:
                continue
            missing_ids = []
            rings = [poly.exterior]+list(poly.interiors)
            for ring in rings:
                coords = list(ring.coords)
                for a,b in zip(coords[:-1],coords[1:]):
                    edge = LineString([a,b])
                    # Exact difference after snapping; no geometry is read from a reference model.
                    missing = edge.difference(existing)
                    for part in _parts(missing):
                        if part.length < .04:
                            continue
                        endpoints = sorted(tuple(round(t,6) for t in p) for p in [part.coords[0],part.coords[-1]])
                        key = (z0,z1,*endpoints)
                        if key not in by_key:
                            host = sum(g.intersection(part.buffer(.025,cap_style=2)).length for g in glass)/max(part.length,.01)
                            envelope = max(part.intersection(low_union.boundary).length,
                                           part.intersection(high_union.boundary).length)/part.length
                            a2,b2=np.array(part.coords[0]),np.array(part.coords[-1])
                            direction=(b2-a2)/part.length
                            continuation=0.0
                            repeated=0.0
                            for w in all_walls:
                                wa,wb=np.array(w.coords[0]),np.array(w.coords[-1])
                                # Parallel, coplanar wall evidence, independent of floor seam IDs.
                                cross=np.abs((np.array([wa,wb])-a2)[:,0]*direction[1]-(np.array([wa,wb])-a2)[:,1]*direction[0])
                                if max(cross)<.025:
                                    repeated=max(repeated,w.intersection(part.buffer(.025,cap_style=2)).length/part.length)
                            for w in walls:
                                wa,wb=np.array(w.coords[0]),np.array(w.coords[-1])
                                cross=np.abs((np.array([wa,wb])-a2)[:,0]*direction[1]-(np.array([wa,wb])-a2)[:,1]*direction[0])
                                if max(cross)<.025 and w.distance(part)<.05:
                                    continuation=max(continuation,min(w.length/part.length,1.0))
                            eligible=bool(envelope>.95 or host>.1 or (continuation>.15 and part.length<=1.30) or repeated>.50)
                            by_key[key] = len(candidates)
                            candidates.append({"id":len(candidates),"a":list(endpoints[0]),"b":list(endpoints[1]),
                                               "z0":z0,"z1":z1,"length":float(part.length),
                                               "dual_support":float(dual),"window_support":float(min(host,1.0)),
                                               "envelope_support":float(envelope),"continuation_support":float(continuation),
                                               "repetition_support":float(min(repeated,1.0)),"eligible":eligible})
                        missing_ids.append(by_key[key])
        # Floor tessellation edges are not space boundaries. Regions are obtained
        # from the observed walls and independently supported repair candidates.
        active=[c for c in candidates[start_index:] if c["eligible"]]
        network=unary_union(walls+[LineString([c["a"],c["b"]]) for c in active])
        for poly in polygonize(network):
            if poly.area<1:
                continue
            support=min(poly.intersection(low_union).area,poly.intersection(high_union).area)/poly.area
            ids=[c["id"] for c in active if poly.boundary.intersection(LineString([c["a"],c["b"]])).length>.8*c["length"]]
            if ids and support>.95:
                groups.append({"id":len(groups),"candidate_ids":ids,"area":float(poly.area),
                               "dual_support":float(support),"z0":z0,"z1":z1})
    return candidates, groups

def repair(faces, mode="ours", config=None):
    config = config or {}
    start = time.perf_counter()
    repaired, moved = snap_geometry(faces, config.get("snap_tolerance_m",.65))
    candidate_start = time.perf_counter()
    candidates, groups = candidates_from_geometry(repaired)
    n, m = len(candidates), len(groups)
    selected, solver = [], {"status":"no_candidates", "success":True}
    if n:
        if mode == "geometry":
            selected = [c["id"] for c in candidates if c["eligible"] and c["length"] <= 1.30]
            solver = {"status":"short_gap_geometric_rule","success":True}
        elif mode == "knowledge_static":
            selected = [c["id"] for c in candidates if c["eligible"] and (c["dual_support"] >= .95 or c["window_support"] > .25)]
            solver = {"status":"independent_support_rules","success":True}
        else:
            host_weight = 0 if mode == "ours_no_host" else config.get("host_weight",.8)
            costs = np.array([.12*c["length"]+(1-c["dual_support"])*2-host_weight*c["window_support"]
                              for c in candidates] +
                             [-config.get("closure_weight",1.4)*np.sqrt(g["area"])*g["dual_support"] for g in groups])
            nr = sum(len(g["candidate_ids"]) for g in groups)
            matrix = lil_matrix((nr,n+m))
            row = 0
            for k,g in enumerate(groups):
                for j in g["candidate_ids"]:
                    matrix[row,j] = -1
                    matrix[row,n+k] = 1
                    row += 1
            upper=np.array([float(c["eligible"]) for c in candidates]+[1.0]*m)
            sol = milp(costs,integrality=np.ones(n+m),bounds=Bounds(np.zeros(n+m),upper),
                       constraints=LinearConstraint(matrix.tocsr(),-np.inf,np.zeros(nr)),
                       options={"time_limit":15.0,"mip_rel_gap":.001})
            solver = {"status":int(sol.status),"success":bool(sol.success),"message":str(sol.message),
                      "objective":None if sol.fun is None else float(sol.fun),
                      "mip_gap":float(getattr(sol,"mip_gap",0) or 0)}
            # A feasible incumbent is retained on a time limit; no fabricated repair on solver failure.
            if sol.x is not None:
                selected = np.flatnonzero(sol.x[:n]>.5).tolist()
    for j in selected:
        c = candidates[j]
        a,b = np.array(c["a"]),np.array(c["b"])
        tangent = (b-a)/np.linalg.norm(b-a)
        repaired.append({"id":f"inferred_{j}","category":0,
                         "normal":[float(tangent[1]),float(-tangent[0]),0.0],"holes":{},
                         "vertices":[[*a,c["z0"]],[*b,c["z0"]],[*b,c["z1"]],[*a,c["z1"]]]})
    complete = sum(set(g["candidate_ids"]).issubset(selected) for g in groups)
    audit = {"mode":mode,"coordinate_repairs":moved,"candidates":candidates,"closure_groups":groups,
             "selected":selected,"solver":solver,"closure_fraction":complete/m if m else 1.0,
             "added_wall_area":sum(candidates[j]["length"]*(candidates[j]["z1"]-candidates[j]["z0"]) for j in selected),
             "geometry_seconds":candidate_start-start,"constraint_seconds":time.perf_counter()-candidate_start}
    return repaired,audit
