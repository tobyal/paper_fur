"""Observed-only, storey-scoped noding and evidence for initial/dynamic candidates."""
import copy,math
import numpy as np
from shapely import set_precision
from shapely.geometry import shape,mapping,LineString,Point
from shapely.ops import unary_union
from fur.io import horizontal,vertical,wall_line
from fur_v2.common.geometry import line_segments
from fur_v3.candidates import generate,normalize,line,coverage,horizontal_polygon,FEATURES
from fur_v5_r3.geometry import feature_candidate,diagnose,domain_check

SOURCE_FAMILIES={'horizontal':['v1_horizontal','horizontal'],'connection':['wall_extension','collinear_gap','continuity','topology'],
 'cross':['adjacent_storey','cross'],'opening':['opening_host','opening'],'ccr':['initial_ccr']}
EXTRA=['source_'+s for s in SOURCE_FAMILIES]+['target_connection','target_partition','target_engineering','target_domain','target_overlap','anchor_connection','actual_continuity','cross_reliable','preservation_conflict','independent_support_families']

def features(g,level,faces,all_levels,sources,proofs=(),target=None):
    c=feature_candidate(g,level,faces,all_levels,'unified','common_noding');c['sources']=sorted(set(sources));f=c['features']
    connected=[]
    for proof in proofs:
        if 'endpoint' in proof:connected.append(min(Point(proof['endpoint']).distance(Point(p)) for p in [c['a'],c['b']])<.03)
    families={'horizontal':max(f['floor_seam'],f['ceiling_seam']), 'connection':f['continuation']*f['endpoint_support'],
        'cross':f['repetition']*float(f['layout_similarity']>=.7), 'opening':f['opening_support']}
    typ=target.get('type') if target else ('GeometricConnection' if f['continuation']>.01 else 'EngineeringRelation' if f['opening_support']>.01 else 'StructuralHypothesis')
    for family,ss in SOURCE_FAMILIES.items():f['source_'+family]=float(any(s in ss for s in sources))
    f.update(target_connection=float(typ=='GeometricConnection'),target_partition=float(typ in ['StructuralHypothesis','SpatialSeparation']),
        target_engineering=float(typ=='EngineeringRelation'),target_domain=float(typ=='DomainCompatibility'),
        target_overlap=coverage(g,shape(target['region']),.03) if target else 1.,anchor_connection=float(any(connected)) if connected else f['continuation']*f['endpoint_support'],
        actual_continuity=f['continuation']*f['endpoint_support'],cross_reliable=families['cross'],
        preservation_conflict=f['ccr_reliability']*f['potential_split'],independent_support_families=float(sum(v>.8 for v in families.values())))
    c.update(evidence_families=families,correlation_policy='floor/ceiling seams form one horizontal evidence family; repeated views are not independent votes',
        target_type=typ,proofs=list(proofs),provenance={'kind':'observed_geometry_candidate','feature_pipeline':'V5.1 unified after clipping/noding','domain_version':level.get('domain_version',0)})
    return c

def node_pool(level,candidates,faces,all_levels,raw=(),target=None,storey_dedup=True):
    """Every source passes the same clipping, noding, and feature recomputation."""
    foot=set_precision(shape(level['footprint']),.001);obs=unary_union([set_precision(shape(g),.001) for g in level['observed_lines']]);source=[]
    for c in candidates:
        if abs(c['z0']-level['z0'])<.02 and abs(c['z1']-level['z1'])<.02:
            source.append((line(c),c['sources'],c.get('proofs',[])))
    existing=unary_union([line(c) for c in candidates if not storey_dedup or (abs(c['z0']-level['z0'])<.02 and abs(c['z1']-level['z1'])<.02)])
    for g,s,proof in raw:
        for p in line_segments(set_precision(g,.001).intersection(foot).difference(set_precision(existing,.001))):
            if p.length>.04:source.append((p,[s],[proof]))
    clipped=[]
    for g,s,proof in source:
        for p in line_segments(set_precision(g,.001).intersection(foot).difference(obs)):
            if p.length>.04 and coverage(p,foot.boundary)<.95 and coverage(p,obs,.001)<.98:clipped.append((p,s,proof))
    out=[]
    for piece in line_segments(unary_union([p for p,_,_ in clipped])):
        if piece.length<=.04:continue
        matches=[(s,p) for g,s,p in clipped if coverage(piece,g,1e-5)>.98]
        if not matches:continue
        c=features(piece,level,faces,all_levels,[s for ss,_ in matches for s in ss],[p for _,pp in matches for p in pp],target);out.append(c)
    return out

def query_raw(level,faces,all_levels,kind,target,all_anchors=False):
    foot=shape(level['footprint']);region=shape(target['region']);obs=[shape(g) for g in level['observed_lines']];network=unary_union(obs+[foot.boundary]);raw=[]
    if kind in ['continuity','topology']:
        anchors=target.get('anchors',[])
        for w in obs:
            a,b=np.asarray(w.coords)[[0,-1]];d=(b-a)/max(w.length,1e-9)
            for endpoint,direction in [(a,-d),(b,d)]:
                if not all_anchors and not any(Point(endpoint).distance(Point(p))<.04 for p in anchors):continue
                ray=LineString([endpoint,endpoint+direction*(2*math.sqrt(foot.area)+1)])
                hits=ray.intersection(network);coords=[]
                def collect(g):
                    if g.geom_type=='Point':coords.append(np.array(g.coords[0]))
                    elif g.geom_type=='LineString':coords.extend(np.array(g.coords)[[0,-1]])
                    else:
                        for part in getattr(g,'geoms',[]):collect(part)
                collect(hits)
                choices=[q for q in coords if (q-endpoint)@direction>.04]
                if choices:
                    q=min(choices,key=lambda q:np.linalg.norm(q-endpoint));raw.append((LineString([endpoint,q]),kind,{'anchor':mapping(w),'endpoint':endpoint.tolist()}))
    elif kind=='horizontal':
        for f in faces:
            if horizontal(f) and min(abs(f['vertices'][0][2]-level['z0']),abs(f['vertices'][0][2]-level['z1']))<.025:
                raw += [(w,kind,{'surface':f['id'],'family':'horizontal'}) for w in line_segments(horizontal_polygon(f).boundary)]
    elif kind=='cross':
        own=unary_union(obs)
        for li,other in enumerate(all_levels):
            if abs(other['z0']-level['z0'])<.02:continue
            walls=unary_union([shape(g) for g in other['observed_lines']]);sim=.5*(coverage(own,walls)+coverage(walls,own))
            if sim>=.7:
                raw += [(shape(g),kind,{'storey':li,'layout_similarity':sim,'family':'cross'}) for g in other['observed_lines']]
    elif kind=='opening':
        for f in faces:
            if f['category']==1 and vertical(f) and level['z0']<np.mean(np.array(f['vertices'])[:,2])<level['z1']:
                g=wall_line(f);a,b=np.array(g.coords)[[0,-1]];d=(b-a)/g.length;raw.append((LineString([a-d*2,b+d*2]),kind,{'opening':f['id']}))
    return [(g.intersection(region.buffer(.03)),kind,proof) for g,kind,proof in raw if g.intersects(region.buffer(.03))]

def prepare(faces,out):
    from fur_v2.m3_space.native import reconstruct
    norm,na=normalize(faces);out.mkdir(parents=True,exist_ok=True)
    try:initial,ca=reconstruct(norm,'ccr',{},out)
    except Exception as exc:initial=[];ca={'error':repr(exc)}
    old,levels=generate(norm,initial);allcs=[]
    for l in levels:
        new=node_pool(l,old,norm,levels);l['candidate_ids']=list(range(len(allcs),len(allcs)+len(new)));allcs+=new
    for i,c in enumerate(allcs):c['id']=i
    return {'normalized_faces':norm,'faces':norm,'initial_spaces':initial,'candidates':allcs,'levels':levels,'normalization':na,'ccr':ca,'preparation_version':'5.1 observed CCR; no automatic wall addition'}
