"""Alternative wall recovery mechanisms. All evidence is from observed surfaces."""
import copy
import numpy as np
from shapely.geometry import LineString,Point
from shapely.ops import unary_union
from fur.knowledge import repair,candidates_from_geometry
from fur.io import wall_line
from fur_v2.common.geometry import storeys,parts,candidate,add_walls,line_segments

def exterior_candidates(level):
    observed=unary_union(level["lines"])
    # Subtract exact collinear support to avoid endpoint expansion caused by a buffer.
    return [candidate(line,level,{"exterior":1.0,"source":"observed floor/ceiling union boundary"})
            for line in line_segments(level["footprint"].boundary.difference(observed)) if line.length>.04]

def extension_candidates(level,max_extension=8.,kinetic=False):
    lines=level["lines"]
    if not lines:return []
    footprint=level["footprint"]
    obstacles=lines+line_segments(footprint.boundary)
    events=[]
    for i,line in enumerate(lines):
        ends=np.array(line.coords);direction=(ends[-1]-ends[0])/line.length
        for endpoint,direction in [(ends[0],-direction),(ends[-1],direction)]:
            # Existing intersections terminate expansion at time zero.
            if any(j!=i and target.distance(Point(endpoint))<.02 for j,target in enumerate(lines)):continue
            ray=LineString([endpoint,endpoint+direction*max_extension])
            distances=[]
            for j,target in enumerate(obstacles):
                if j==i:continue
                intersection=ray.intersection(target)
                if intersection.is_empty:continue
                points=[intersection] if intersection.geom_type=="Point" else [Point(p) for p in getattr(intersection,"coords",[])] if intersection.geom_type=="LineString" else list(getattr(intersection,"geoms",[]))
                for point in points:
                    if point.geom_type!="Point":continue
                    distance=float((np.array(point.coords[0])-endpoint)@direction)
                    if .03<distance<=max_extension:distances.append(distance)
            if distances:
                distance=min(distances)
                addition=LineString([endpoint,endpoint+direction*distance])
                if addition.intersection(footprint.buffer(.02)).length>.98*addition.length:
                    events.append((distance,i,addition))
    # Kinetic variant processes earliest arrival first and stops against already
    # accepted event segments, rather than simultaneously extending every line.
    selected=[]
    for distance,i,line in sorted(events,key=lambda x:(x[0],x[1])):
        if kinetic:
            starts=np.array(line.coords[0]);direction=(np.array(line.coords[-1])-starts)/line.length
            stops=[]
            for old in selected:
                inter=line.intersection(LineString([old["a"],old["b"]]))
                if inter.geom_type=="Point":
                    d=np.linalg.norm(np.array(inter.coords[0])-starts)
                    if d>.03:stops.append(d)
            if stops:line=LineString([starts,starts+direction*min(stops)])
        selected.append(candidate(line,level,{"extension_event_time_m":line.length,"source_wall":i,"kinetic":kinetic}))
    return selected

def collinear_candidates(level,max_gap=3.):
    lines=level["lines"];output=[];observed=unary_union(lines)
    for i,a in enumerate(lines):
        av=np.array(a.coords);direction=(av[-1]-av[0])/a.length
        for b in lines[i+1:]:
            bv=np.array(b.coords);other=(bv[-1]-bv[0])/b.length
            if abs(direction@other)<.996:continue
            if max(abs(np.cross(direction,p-av[0])) for p in bv)>.025:continue
            pairs=[(np.linalg.norm(x-y),x,y) for x in av for y in bv]
            distance,x,y=min(pairs,key=lambda v:v[0])
            if not .03<distance<=max_gap:continue
            line=LineString([x,y])
            if line.intersection(observed).length>.02 or line.intersection(level["footprint"].buffer(.02)).length<.98*distance:continue
            output.append(candidate(line,level,{"collinear_continuation":1.,"source":"facing observed wall endpoints"}))
    return output

def belief_propagation(candidates,groups,iterations=30,damping=.4):
    n=len(candidates)
    unary=np.array([.15*c["length"]+1.0-.5*c["window_support"]-3*c["envelope_support"]-1.2*c["continuation_support"] for c in candidates])
    unary=np.stack([np.zeros(n),unary],axis=1)
    unary[[i for i,c in enumerate(candidates) if not c["eligible"]],1]=1e6
    factors=[(g["candidate_ids"],.35*np.sqrt(g["area"])*g["dual_support"]) for g in groups if g["candidate_ids"]]
    messages=[np.zeros((len(ids),2)) for ids,reward in factors]
    trace=[]
    for iteration in range(iterations):
        belief=unary.copy()
        for (ids,_),msg in zip(factors,messages):np.add.at(belief,ids,msg)
        updated=[]
        for (ids,reward),old in zip(factors,messages):
            incoming=belief[ids]-old;new=np.zeros_like(old)
            for k in range(len(ids)):
                others=np.delete(incoming,k,axis=0)
                baseline=np.min(others,axis=1).sum() if len(others) else 0.
                all_one=others[:,1].sum()-reward
                with_zero=min([others[j,0]+sum(min(others[l]) for l in range(len(others)) if l!=j) for j in range(len(others))],default=np.inf)
                new[k]=[baseline,min(all_one,with_zero)]
                new[k]-=new[k].min()
            updated.append(damping*old+(1-damping)*new)
        delta=max([float(np.max(np.abs(a-b))) for a,b in zip(messages,updated)],default=0.)
        trace.append({"iteration":iteration,"message_change":delta});messages=updated
        if delta<1e-6:break
    belief=unary.copy()
    for (ids,_),msg in zip(factors,messages):np.add.at(belief,ids,msg)
    selected=np.flatnonzero(belief[:,1]<belief[:,0]).tolist()
    return selected,{"algorithm":"damped min-sum binary factor graph","iterations":trace,"unary_costs":unary.tolist(),"beliefs":belief.tolist()}

def run(faces,method,params,workdir):
    if method=="none":return copy.deepcopy(faces),{"candidates":[],"selected":[],"added_wall_area":0.}
    if method in ["short_gap","v1_static","v1_milp"]:
        mode={"short_gap":"geometry","v1_static":"knowledge_static","v1_milp":"ours"}[method]
        # M1 is independent: prevent this V1 adapter from moving coordinates again.
        return repair(faces,mode,{**params,"snap_tolerance_m":0.})
    if method=="factor_graph":
        candidates,groups=candidates_from_geometry(faces)
        selected,audit=belief_propagation(candidates,groups,**params)
        return add_walls(faces,[candidates[i] for i in selected]),{**audit,"candidates":candidates,"selected":selected,"closure_groups":groups,
                    "added_wall_area":sum(candidates[i]["length"]*(candidates[i]["z1"]-candidates[i]["z0"]) for i in selected)}
    candidates=[]
    for level in storeys(faces):
        if method in ["exterior","conservative","gestalt"]:candidates+=exterior_candidates(level)
        if method=="conservative":candidates+=collinear_candidates(level,params.get("max_gap",3.))
        if method in ["gestalt","kinetic"]:
            ext=extension_candidates(level,params.get("max_extension",8.),kinetic=method=="kinetic")
            if method=="kinetic":
                # KELSE-style graph pruning on geometric rather than scanner
                # support: transparent surfaces and slab outline supply evidence.
                support=unary_union(level["lines"]+[wall_line(g) for g in level["glass"]]+line_segments(level["footprint"].boundary))
                all_lines=unary_union(level["lines"]+[LineString([c["a"],c["b"]]) for c in ext])
                for c in ext:
                    line=LineString([c["a"],c["b"]]);samples=[line.interpolate(float(t),normalized=True) for t in np.linspace(0,1,max(3,int(line.length/.25)))]
                    validity=1-np.mean([support.distance(p)<.03 for p in samples])
                    degrees=[sum(l.distance(Point(p))<.025 for l in parts(all_lines)) for p in [c["a"],c["b"]]]
                    energy=float(validity+.1*sum(abs(d-2) for d in degrees))
                    c["evidence"].update(validity_cost=float(validity),degree=degrees,pruning_energy=energy)
                    if energy<=params.get("pruning_threshold",1.25):candidates.append(c)
            else:candidates+=ext
    if method not in ["exterior","conservative","gestalt","kinetic"]:raise KeyError(method)
    output=add_walls(faces,candidates)
    return output,{"candidates":candidates,"selected":list(range(len(candidates))),"added_wall_area":sum(c["length"]*(c["z1"]-c["z0"]) for c in candidates),
                   "implementation":"independent B-rep mechanism adaptation; not full original point-cloud pipeline"}
