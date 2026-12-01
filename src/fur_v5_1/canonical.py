"""One numerical interface, two directed boundaries; architectural spaces retained.

The bounded coordinate reconciliation is a thermal representation change, never
an inferred wall. All owners share one arrangement and one polygon decomposition.
"""
import copy, hashlib, json
from collections import defaultdict
import numpy as np
from shapely.geometry import shape, mapping, Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, transform
from shapely import constrained_delaunay_triangles
from fur.topology import space_record
from fur_v2.common.geometry import parts
from fur_v2.m4_topology import patch_relations
from fur_v2.m5_knowledge import build_kg, validate
from fur.simulation import make_windows

VERSION='canonical-interface-5.1.3'
TOLERANCE=.02

def line_segments(geometry):
    # Candidate-generation helpers discard lines <= .025m. A boundary builder
    # must not apply that acquisition threshold or it leaves thermal holes.
    return [LineString([a,b]) for g in parts(geometry,'LineString') for a,b in zip(g.coords,list(g.coords)[1:]) if a!=b]

def coordinate_map(values,tolerance=TOLERANCE,protected=()):
    """Bound cluster diameter, so transitive chains cannot move an entire wall."""
    groups=[]
    for value in sorted(set(round(float(v),9) for v in values)):
        if not groups or value-groups[-1][0]>tolerance:groups.append([value])
        else:groups[-1].append(value)
    protected=set(protected);result={}
    for g in groups:
        critical=sorted(protected.intersection(g));center=(g[0]+g[-1])/2
        if len(critical)<2:result.update({v:round(center,9) for v in g});continue
        anchors={v:center+(i-(len(critical)-1)/2)*.021 for i,v in enumerate(critical)}
        for v in g:result[v]=round(anchors[min(critical,key=lambda w:abs(w-v))],9)
    # Preserve ordering between nearby clusters after a protected narrow space
    # has been expanded. This is a shared, monotone map, not per-space repair.
    unique=sorted(set(result.values()));adjust={};last=None
    for value in unique:
        new=value if last is None else max(value,last+.012);adjust[value]=round(new,9);last=new
    return {v:adjust[w] for v,w in result.items()}

def thermal_spaces(spaces):
    xy=[p for s in spaces for ring in [shape(s['polygon']).exterior,*shape(s['polygon']).interiors] for p in ring.coords]
    protected=[set(),set()];maps=[coordinate_map(p[k] for p in xy) for k in (0,1)]
    # Do not erase tiny zones or disconnect a narrow connection. Protect their
    # coordinates and create a positive-width thermal representation instead.
    for iteration in range(4):
        changed=False
        for s in spaces:
            p=shape(s['polygon']);q=transform(lambda x,y,z=None:(maps[0][round(x,9)],maps[1][round(y,9)]),p).buffer(0)
            if q.is_empty or q.geom_type!='Polygon' or q.area<1e-8:
                for ring in [p.exterior,*p.interiors]:
                    for point in ring.coords:
                        for k in (0,1):
                            v=round(point[k],9)
                            if v not in protected[k]:protected[k].add(v);changed=True
        if not changed:break
        maps=[coordinate_map((p[k] for p in xy),protected=protected[k]) for k in (0,1)]
    out=[];audit=[]
    for s in spaces:
        p=shape(s['polygon'])
        def fn(x,y,z=None):return (maps[0][round(x,9)],maps[1][round(y,9)])
        mapped=transform(fn,p)
        q=mapped.buffer(0).simplify(1e-8,preserve_topology=True)
        if q.geom_type!='Polygon' or not q.is_valid or q.is_empty or q.area<1e-8:
            raise ValueError('Thermal reconciliation would collapse topology: '+s['id'])
        collapsed=[Polygon(r).area for r in p.interiors if transform(fn,Polygon(r)).buffer(0).area<1e-10]
        if any(a>TOLERANCE**2 for a in collapsed):
            raise ValueError('Thermal reconciliation would remove a substantive opening: '+s['id'])
        d=p.symmetric_difference(q).area
        out.append(space_record(s['id'],q,s['z0'],s['z1']))
        audit.append({'space':s['id'],'architectural_area_m2':p.area,'thermal_area_m2':q.area,
            'area_delta_m2':q.area-p.area,'symmetric_difference_m2':d,
            'volume_delta_m3':(q.area-p.area)*(s['z1']-s['z0']),
            'hausdorff_displacement_m':p.hausdorff_distance(q),'architectural_holes':len(p.interiors),
            'thermal_holes':len(q.interiors),'collapsed_numerical_hole_area_m2':sum(collapsed),
            'max_coordinate_adjustment_m':max(abs(v-w) for m in maps for v,w in m.items()),
            'zone_identity_preserved':True,'protected_coordinate_count':sum(map(len,protected))})
    return out,audit

def simple(poly):
    """Rectilinear strips conserve the entire patch; no area-based face deletion."""
    poly=orient(poly.simplify(1e-9,preserve_topology=True),1)
    rings=[poly.exterior,*poly.interiors]
    orthogonal=all(abs(a[0]-b[0])<1e-8 or abs(a[1]-b[1])<1e-8 for r in rings for a,b in zip(r.coords,list(r.coords)[1:]))
    if not poly.interiors and poly.convex_hull.area-poly.area<1e-8:return [poly]
    if orthogonal:
        xs=sorted({v[0] for r in rings for v in r.coords});ys=poly.bounds
        out=[p.simplify(1e-9) for a,b in zip(xs,xs[1:]) for p in parts(poly.intersection(box(a,ys[1]-1,b,ys[3]+1)),'Polygon') if p.area>0]
    else:out=list(constrained_delaunay_triangles(poly).geoms)
    if abs(sum(p.area for p in out)-poly.area)>1e-7:raise ValueError('Patch decomposition lost area')
    return [orient(p,1) for p in out]

def surfaces(spaces):
    polygons=[orient(shape(s['polygon']),1) for s in spaces];interfaces=[];boundaries=[]
    for i,a in enumerate(spaces):
        for j,b in enumerate(spaces[i+1:],i+1):
            if min(a['z1'],b['z1'])-max(a['z0'],b['z0'])>1e-6 and polygons[i].intersection(polygons[j]).area>1e-7:
                raise ValueError('Overlapping thermal volumes: '+a['id']+'/'+b['id'])
    lowest=min(s['z0'] for s in spaces)
    def add(vertices,owners):
        if len(owners)>2:raise ValueError('Nonmanifold interface')
        iid='Interface_'+str(len(interfaces));names=['Boundary_'+str(len(boundaries)+k) for k in range(len(owners))]
        interfaces.append({'id':iid,'type':'SharedInterface','canonical_geometry':vertices,'connects':[spaces[i]['id'] for i,_,_ in owners],
            'geometry_version':hashlib.sha256(json.dumps(vertices,sort_keys=True).encode()).hexdigest(),'builder':VERSION})
        for k,(i,typ,direction) in enumerate(owners):
            outside='Surface' if len(owners)==2 else 'Ground' if typ=='Floor' and abs(vertices[0][2]-lowest)<1e-6 else 'Outdoors'
            boundaries.append({'name':names[k],'zone':spaces[i]['id'],'type':'Ceiling' if typ=='Roof' and outside=='Surface' else typ,
                'vertices':copy.deepcopy(vertices if direction==1 else vertices[::-1]),'outside':outside,
                'outside_object':names[1-k] if len(owners)==2 else '', 'derived_from':iid})
    # Each horizontal intersection is computed exactly once for its two owners.
    for z in sorted({s[k] for s in spaces for k in ['z0','z1']}):
        tops=[i for i,s in enumerate(spaces) if abs(s['z1']-z)<1e-7];bottoms=[i for i,s in enumerate(spaces) if abs(s['z0']-z)<1e-7];covered=defaultdict(list)
        for i in tops:
            for j in bottoms:
                for p in parts(polygons[i].intersection(polygons[j]),'Polygon'):
                    if p.area==0:continue
                    covered[i].append(p);covered[j].append(p)
                    for q in simple(p):add([[x,y,z] for x,y in list(q.exterior.coords)[:-1]],[(i,'Roof',1),(j,'Floor',-1)])
        for i,typ,direction in [(i,'Roof',1) for i in tops]+[(i,'Floor',-1) for i in bottoms]:
            for p in parts(polygons[i].difference(unary_union(covered[i])),'Polygon'):
                if p.area==0:continue
                for q in simple(p):add([[x,y,z] for x,y in list(q.exterior.coords)[:-1]],[(i,typ,direction)])
    zs=sorted({s[k] for s in spaces for k in ['z0','z1']})
    for z0,z1 in zip(zs,zs[1:]):
        active=[i for i,s in enumerate(spaces) if s['z0']<=z0+1e-7 and s['z1']>=z1-1e-7]
        network=unary_union([polygons[i].boundary for i in active])
        for segment in line_segments(network):
            a,b=np.array(segment.coords)[[0,-1]];length=np.linalg.norm(b-a)
            if length<=1e-10:raise ValueError('Zero length interface')
            midpoint=(a+b)/2;left=np.array([-(b-a)[1],(b-a)[0]])/length
            owners=[]
            for i in active:
                if segment.intersection(polygons[i].boundary).length<length-1e-7:continue
                direction=1 if polygons[i].covers(Point(midpoint+left*min(1e-5,length*.01))) else -1
                owners.append((i,'Wall',direction))
            if owners:add([[*a,z0],[*b,z0],[*b,z1],[*a,z1]],owners)
    return interfaces,boundaries

def computational_checks(spaces,boundaries):
    by=defaultdict(list);lookup={b['name']:b for b in boundaries};pair_errors=[];minedge=float('inf')
    for b in boundaries:
        by[b['zone']].append(b);v=np.array(b['vertices']);minedge=min(minedge,float(np.linalg.norm(v-np.roll(v,1,axis=0),axis=1).min()))
        if b['outside']=='Surface':
            p=lookup[b['outside_object']]
            if p['vertices']!=b['vertices'][::-1] or p['outside_object']!=b['name']:pair_errors.append(b['name'])
    rows=[]
    for s in spaces:
        area_vector=np.zeros(3);vol=0.;surfacearea=0.
        for b in by[s['id']]:
            v=np.array(b['vertices']);cross=np.cross(v,np.roll(v,-1,axis=0)).sum(axis=0)/2;area_vector+=cross;surfacearea+=np.linalg.norm(cross)
            for k in range(1,len(v)-1):vol+=np.dot(v[0],np.cross(v[k],v[k+1]))/6
        p=shape(s['polygon']);expected=p.area*(s['z1']-s['z0']);area=2*p.area+p.length*(s['z1']-s['z0'])
        rows.append({'space':s['id'],'closure_vector_residual_m2':float(np.linalg.norm(area_vector)),
            'volume_m3':vol,'volume_residual_m3':vol-expected,'surface_area_residual_m2':surfacearea-area})
    valid=not pair_errors and minedge>=.01 and all(r['closure_vector_residual_m2']<1e-6 and abs(r['volume_residual_m3'])<1e-5 and abs(r['surface_area_residual_m2'])<1e-5 for r in rows)
    return {'valid':valid,'paired_geometry_errors':pair_errors,'min_edge_m':minedge,'spaces':rows,
        'criteria':'reciprocal reversed canonical geometry; edge >= 0.01m; closure 1e-6m2; volume/area residual 1e-5'}

def finish(architecture,faces):
    thermal,change=thermal_spaces(architecture);interfaces,boundaries=surfaces(thermal);windows,windowaudit=make_windows(boundaries,faces)
    lookup={b['name']:b for b in boundaries};flips=0
    for w in windows:
        a=np.asarray(w['vertices']);b=np.asarray(lookup[w['surface']]['vertices'])
        an=np.cross(a,np.roll(a,-1,axis=0)).sum(axis=0);bn=np.cross(b,np.roll(b,-1,axis=0)).sum(axis=0)
        if an@bn<0:w['vertices']=w['vertices'][::-1];flips+=1
    windowaudit['orientation_reconciled_to_host']=flips
    state={'spaces':thermal,'architectural_spaces':copy.deepcopy(architecture),'faces':faces,'boundaries':boundaries,'windows':windows,'adjacency':patch_relations(boundaries)}
    kg=build_kg(state);kg['nodes']+=interfaces
    for it in interfaces:
        for zone in it['connects']:kg['edges'].append({'source':it['id'],'relation':'connects','target':zone})
    for b in boundaries:kg['edges'].append({'source':b['name'],'relation':'derivedFrom','target':b['derived_from']})
    state['knowledge']=kg
    audit={'builder':VERSION,'numerical_reconciliation_only':True,'coordinate_cluster_diameter_m':TOLERANCE,
        'architectural_geometry_unchanged':True,'space_changes':change,'interfaces':len(interfaces),'boundary_sides':len(boundaries),
        'geometry':computational_checks(thermal,boundaries),'windows':windowaudit,'semantic':validate(kg)[0]}
    return state,audit
