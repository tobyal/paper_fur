"""Candidate generation accepts observed surfaces only; no reference-data access."""
import copy, hashlib
import numpy as np
from shapely import set_precision
from shapely.geometry import LineString, Point, Polygon, shape, mapping
from shapely.ops import unary_union
from fur.io import horizontal, vertical, plan, wall_line
from fur.knowledge import snap_geometry, candidates_from_geometry
from fur_v2.common.geometry import storeys as inherited_storeys, add_walls, line_segments
from fur_v2.m2_recovery import exterior_candidates, extension_candidates, collinear_candidates

FEATURES = ['log_length','relative_length','floor_seam','ceiling_seam','dual_seam',
            'endpoint_support','continuation','repetition','layout_similarity',
            'opening_support','ccr_boundary','ccr_reliability','potential_split','axis_alignment']

def line(c): return LineString([c['a'],c['b']])
def horizontal_polygon(f):
    return Polygon(np.asarray(f['vertices'])[:,:2],holes=[np.asarray(v)[:,:2] for v in f.get('holes',{}).values()]).buffer(0)

def storeys(faces):
    levels=inherited_storeys(faces)
    slabs=[f for f in faces if horizontal(f) and horizontal_polygon(f).area>1]
    for level in levels:
        low=unary_union([horizontal_polygon(f) for f in slabs if abs(f['vertices'][0][2]-level['z0'])<.025])
        high=unary_union([horizontal_polygon(f) for f in slabs if abs(f['vertices'][0][2]-level['z1'])<.025])
        level['footprint']=low.intersection(high).buffer(0)
        level['horizontal_disagreement_area']=low.symmetric_difference(high).area
    return [l for l in levels if l['footprint'].area>1]
def coverage(a,b,tol=.025):
    return min(1.,a.intersection(b.buffer(tol,cap_style=2)).length/max(a.length,1e-12)) if not b.is_empty else 0.

def normalize(faces, tolerance=.65):
    out,audit=snap_geometry(faces,tolerance)
    for old,new in zip(faces,out):
        ov=np.asarray(old['vertices'],float);nv=np.asarray(new['vertices'],float)
        if vertical(old) and np.max(np.abs(ov-nv))>1e-9 and old.get('holes'):
            base=wall_line(old);a,b=np.asarray(base.coords)[[0,-1]]
            d=b-a; t=((ov[:,:2]-a)@d)/(d@d)
            # Affine mapping in the original wall plane keeps holes attached.
            coeff=np.linalg.lstsq(np.c_[np.ones(len(t)),t,ov[:,2]],nv,rcond=None)[0]
            new['holes']={k:(np.c_[np.ones(len(v)),(np.asarray(v)[:,:2]-a)@d/(d@d),np.asarray(v)[:,2]]@coeff).tolist() for k,v in old['holes'].items()}
        normal=np.cross(nv,np.roll(nv,-1,axis=0)).sum(axis=0)
        norm=np.linalg.norm(normal)
        if norm>1e-12:
            normal/=norm
            if normal@np.asarray(old['normal'])<0:normal=-normal
            new['normal']=normal.tolist()
    return out,{'snap':audit,'normal_and_hole_update':True,'tolerance_m':tolerance}

def exterior(faces):
    levels=storeys(faces);cs=[c for level in levels for c in exterior_candidates(level)]
    result=add_walls(faces,cs)
    for f in result[len(faces):]:f['id']=f['id'].replace('v2_inferred_','v3_exterior_')
    return result,{'candidates':cs,'footprint_rule':'intersection of observed floor/ceiling unions; holes retained',
                  'level_areas':[{'z0':l['z0'],'z1':l['z1'],'area':l['footprint'].area,'horizontal_disagreement_area':l['horizontal_disagreement_area']} for l in levels]}

def generate(faces, initial_spaces):
    """Union and node all sources, including ineligible V1 proposals (high recall)."""
    levels=storeys(faces);v1,_=candidates_from_geometry(faces);all_candidates=[];level_records=[]
    slabs=[f for f in faces if horizontal(f) and plan(f).area>1]
    for li,level in enumerate(levels):
        z0,z1=level['z0'],level['z1'];foot=set_precision(level['footprint'],1e-6)
        observed=unary_union([set_precision(l,1e-6) for l in level['lines']])
        raw=[]
        def add(g,source):
            for part in line_segments(g.intersection(foot).difference(observed)):
                if part.length>.04 and coverage(part,foot.boundary)<.95:raw.append((set_precision(part,1e-6),source))
        for c in v1:
            if abs(c['z0']-z0)<.02 and abs(c['z1']-z1)<.02:add(line(c),'v1_horizontal')
        for c in extension_candidates(level, max_extension=max(8.,np.sqrt(foot.area))):add(line(c),'wall_extension')
        for c in collinear_candidates(level,max_gap=max(3.,.3*np.sqrt(foot.area))):add(line(c),'collinear_gap')
        neighboring=[j for j in [li-1,li+1] if 0<=j<len(levels)]
        for j in neighboring:
            for w in levels[j]['lines']:add(w,'adjacent_storey')
        for g in level['glass']:add(wall_line(g),'opening_host')
        initial=[s for s in initial_spaces if abs(s['z0']-z0)<.025 and abs(s['z1']-z1)<.025]
        for s in initial:
            add(shape(s['polygon']).boundary,'initial_ccr')
        low=unary_union([horizontal_polygon(f).boundary for f in slabs if abs(f['vertices'][0][2]-z0)<.025])
        high=unary_union([horizontal_polygon(f).boundary for f in slabs if abs(f['vertices'][0][2]-z1)<.025])
        adjacent=unary_union([w for j in neighboring for w in levels[j]['lines']])
        layout=.5*(coverage(observed,adjacent)+coverage(adjacent,observed)) if neighboring else 0.
        glazing=unary_union([wall_line(g) for g in level['glass']])
        ccr=unary_union([shape(s['polygon']).boundary for s in initial])
        reliability={s['id']:coverage(shape(s['polygon']).boundary,observed) for s in initial}
        # Nodes at intersections and source endpoints make shared candidate pieces explicit.
        nodes=line_segments(unary_union([g for g,_ in raw]))
        indices=[]
        for piece in nodes:
            if piece.length<=.04:continue
            sources=sorted({source for g,source in raw if coverage(piece,g,1e-5)>.98})
            if not sources:continue
            a,b=sorted([list(piece.coords[0]),list(piece.coords[-1])]);piece=LineString([a,b])
            ends=[Point(a),Point(b)];endpoint=sum(observed.distance(p)<.03 or foot.boundary.distance(p)<.03 for p in ends)/2
            direction=(np.array(b)-a)/piece.length
            continuation=0.
            for w in level['lines']:
                wd=np.array(w.coords[-1])-w.coords[0]
                if abs(direction@wd/max(w.length,1e-12))>.999 and w.distance(piece)<.03:
                    continuation=max(continuation,min(1.,w.length/piece.length))
            parent=[s for s in initial if shape(s['polygon']).buffer(.01).covers(piece.interpolate(.5,normalized=True))]
            rel=max([reliability[s['id']] for s in parent],default=0.)
            split=float(any(all(shape(s['polygon']).boundary.distance(p)<.03 for p in ends) and coverage(piece,shape(s['polygon']).boundary)<.1 for s in parent))
            floor,ceiling=coverage(piece,low),coverage(piece,high)
            features=[np.log1p(piece.length),piece.length/max(np.sqrt(foot.area),1),floor,ceiling,min(floor,ceiling),
                      endpoint,continuation,coverage(piece,adjacent),layout,coverage(piece,glazing),coverage(piece,ccr),rel,split,float(np.max(np.abs(direction)))]
            idx=len(all_candidates);indices.append(idx)
            all_candidates.append({'id':idx,'a':a,'b':b,'z0':z0,'z1':z1,'length':piece.length,
                'sources':sources,'features':dict(zip(FEATURES,map(float,features))),
                'initial_space_ids':[s['id'] for s in parent],
                'dual_support':min(floor,ceiling),'window_support':coverage(piece,glazing),'envelope_support':0.,
                'continuation_support':continuation,'repetition_support':coverage(piece,adjacent),'eligible':True})
        level_records.append({'z0':z0,'z1':z1,'footprint':mapping(foot),'observed_lines':[mapping(w) for w in level['lines']],
                              'candidate_ids':indices,'initial_spaces':initial,'initial_reliability':reliability})
    return all_candidates,level_records
