"""Observed-only diagnostics, semantic domain checks and new candidate queries."""
import copy, math
import numpy as np
from shapely import set_precision
from shapely.geometry import Point, LineString, Polygon, shape, mapping
from shapely.ops import unary_union
from fur.io import horizontal, vertical, wall_line
from fur_v2.common.geometry import line_segments, parts, add_walls
from fur_v2.m2_recovery import exterior_candidates
from fur_v3.candidates import coverage, line, horizontal_polygon, FEATURES

def diagnose(level, faces, all_levels, initial_spaces):
    z0,z1=level['z0'],level['z1'];foot=shape(level['footprint']);obs=unary_union([shape(g) for g in level['observed_lines']])
    slabs=[f for f in faces if horizontal(f)]
    low=[horizontal_polygon(f) for f in slabs if abs(f['vertices'][0][2]-z0)<.025]
    high=[horizontal_polygon(f) for f in slabs if abs(f['vertices'][0][2]-z1)<.025]
    lo,hi=unary_union(low),unary_union(high)
    seam=unary_union([g.boundary for g in low+high]).difference(foot.boundary.buffer(.03))
    neighbors=[l for l in all_levels if l is not level and (abs(l['z1']-z0)<.025 or abs(l['z0']-z1)<.025)]
    adj=unary_union([shape(g) for l in neighbors for g in l['observed_lines']])
    glass=[f for f in faces if f['category']==1 and vertical(f) and z0<np.mean(np.asarray(f['vertices'])[:,2])<z1]
    unhosted=[f['id'] for f in glass if coverage(wall_line(f),obs)<.9]
    lines=[shape(g) for g in level['observed_lines']];dangling=[]
    for i,g in enumerate(lines):
        other=unary_union(lines[:i]+lines[i+1:]+[foot.boundary])
        for p in [g.coords[0],g.coords[-1]]:
            if other.distance(Point(p))>.04:dangling.append(list(p))
    initial=[s for s in initial_spaces if abs(s['z0']-z0)<.025]
    domain=unary_union([shape(s['polygon']) for s in initial]);spatial_coverage=domain.intersection(foot).area/max(foot.area,1e-9)
    holes=[]
    for side,g,other in [('floor',lo,hi),('ceiling',hi,lo)]:
        for poly in parts(g,'Polygon'):
            for ring in poly.interiors:
                h=Polygon(ring);cover=other.intersection(h).area/max(h.area,1e-9);wall=coverage(h.boundary,obs)
                holes.append({'side':side,'polygon':mapping(h),'area':h.area,'opposite_coverage':cover,'wall_support':wall,
                              'meaning':'local_gap_supported' if cover>.95 and wall<.2 and h.area<.15*max(g.area,1) else 'courtyard_or_unresolved'})
    entities={
       'horizontal':{'state':'Observed' if seam.length>.1 else 'Unresolved','seam_length':seam.length,'top_bottom_iou':lo.intersection(hi).area/max(lo.union(hi).area,1e-9),'holes':holes},
       'wall':{'state':'Conflicting' if dangling else 'Observed','dangling_endpoints':dangling,'length':obs.length},
       'cross_storey':{'state':'Supported' if not adj.is_empty else 'Unresolved','layout_similarity':.5*(coverage(obs,adj)+coverage(adj,obs))},
       'opening':{'state':'Unresolved' if unhosted else 'Observed','count':len(glass),'unhosted':unhosted},
       'spatial':{'state':'Conflicting' if spatial_coverage<.98 else 'Supported','initial_space_count':len(initial),'coverage':spatial_coverage},
       'topological':{'state':'Unresolved' if dangling or seam.length<.1 else 'Supported'},
       'engineering':{'state':'Unresolved','reason':'requires actual boundary and host validation'}}
    return {'z0':z0,'z1':z1,'region':mapping(foot),'information':entities,'source':'observed geometry only; absence of a seam does not establish absence of a wall'}

def domain_check(level,diagnosis):
    level=copy.deepcopy(level);foot=shape(level['footprint']);added=[]
    for h in diagnosis['information']['horizontal']['holes']:
        if h['meaning']=='local_gap_supported':
            poly=shape(h['polygon']);gain=poly.difference(foot).area
            if gain>1e-5:foot=foot.union(poly);added.append({'polygon':h['polygon'],'area':gain,'evidence':h})
    level['footprint']=mapping(foot.buffer(0));return level,added

def envelope(level,faces,diagnosis):
    foot=shape(level['footprint']);obs=unary_union([shape(g) for g in level['observed_lines']]);glass=[wall_line(f) for f in faces if f['category']==1 and vertical(f) and level['z0']<np.mean(np.asarray(f['vertices'])[:,2])<level['z1']]
    proposal_level={**level,'footprint':foot,'lines':[shape(g) for g in level['observed_lines']]};selected=[];records=[]
    for c in exterior_candidates(proposal_level):
        g=line(c);ends=sum(obs.distance(Point(p))<.03 for p in [c['a'],c['b']]);opening=coverage(g,unary_union(glass))
        hole=any(coverage(g,shape(h['polygon']).boundary)>.9 for h in diagnosis['information']['horizontal']['holes'])
        # Paired endpoints are stronger than the V4 single-endpoint enclosure rule.
        accept=(ends==2 or opening>=.5) and not hole
        records.append({'candidate':c,'endpoint_count':ends,'opening_support':opening,'hole_boundary':hole,'accepted':accept})
        if accept:selected.append(c)
    return selected,records

def feature_candidate(g,level,faces,all_levels,source,operation):
    a,b=sorted([list(g.coords[0]),list(g.coords[-1])]);g=LineString([a,b]);foot=shape(level['footprint']);obs=unary_union([shape(q) for q in level['observed_lines']]);z0,z1=level['z0'],level['z1']
    slabs=[f for f in faces if horizontal(f)];low=unary_union([horizontal_polygon(f).boundary for f in slabs if abs(f['vertices'][0][2]-z0)<.025]);high=unary_union([horizontal_polygon(f).boundary for f in slabs if abs(f['vertices'][0][2]-z1)<.025])
    neighbors=[l for l in all_levels if abs(l['z1']-z0)<.025 or abs(l['z0']-z1)<.025]
    adj=unary_union([shape(w) for l in neighbors for w in l['observed_lines']]);glass=unary_union([wall_line(f) for f in faces if f['category']==1 and vertical(f) and z0<np.mean(np.asarray(f['vertices'])[:,2])<z1])
    direction=(np.array(b)-a)/g.length;cont=0.
    for raw in level['observed_lines']:
        w=shape(raw);wd=np.asarray(w.coords[-1])-w.coords[0]
        if abs(direction@wd/max(w.length,1e-9))>.999 and w.distance(g)<.03:cont=max(cont,min(1.,w.length/g.length))
    initial=level['initial_spaces'];ccr=unary_union([shape(s['polygon']).boundary for s in initial]);parent=[s for s in initial if shape(s['polygon']).buffer(.01).covers(g.interpolate(.5,normalized=True))]
    endpoint=sum(obs.distance(Point(p))<.03 or foot.boundary.distance(Point(p))<.03 for p in [a,b])/2
    split=float(any(all(shape(s['polygon']).boundary.distance(Point(p))<.03 for p in [a,b]) and coverage(g,shape(s['polygon']).boundary)<.1 for s in parent))
    floor,ceiling=coverage(g,low),coverage(g,high);repeat=coverage(g,adj)
    features=[np.log1p(g.length),g.length/max(np.sqrt(foot.area),1),floor,ceiling,min(floor,ceiling),endpoint,cont,repeat,.5*(coverage(obs,adj)+coverage(adj,obs)),coverage(g,glass),coverage(g,ccr),max([level['initial_reliability'].get(s['id'],0) for s in parent],default=0),split,float(np.max(np.abs(direction)))]
    return {'a':a,'b':b,'z0':z0,'z1':z1,'length':g.length,'sources':[source],'features':dict(zip(FEATURES,map(float,features))),'initial_space_ids':[s['id'] for s in parent],
            'dual_support':min(floor,ceiling),'window_support':coverage(g,glass),'continuation_support':cont,'repetition_support':repeat,'envelope_support':0.,'eligible':True,'provenance':{'kind':'inferred_candidate','operation':operation,'evidence_source':source}}

def query(context,kind,focus=None):
    """Candidates extend beyond the initial V4 pool; union subtraction is explicit."""
    level=context.level;foot=shape(level['footprint']);obs=unary_union([shape(g) for g in level['observed_lines']]);raw=[];sources=[]
    if kind=='cross':
        for j,other in enumerate(context.all_levels):
            distance=abs(other['z0']-level['z0'])/max(level['z1']-level['z0'],1)
            if not 1.5<distance<=4.1:continue
            otherobs=unary_union([shape(g) for g in other['observed_lines']]);similarity=.5*(coverage(obs,otherobs)+coverage(otherobs,obs))
            if similarity<context.config['cross_layout_min']:continue
            for w in other['observed_lines']:raw.append(shape(w));sources.append({'storey':j,'similarity':similarity})
    elif kind in ['continuity','topology']:
        selected=set(focus or []);anchors=[shape(g) for g in level['observed_lines']]
        if kind=='topology':anchors += [line(context.candidates[i]) for i in selected]
        network=unary_union(anchors+[foot.boundary]);span=2*math.sqrt(foot.area)+1
        for w in anchors:
            a,b=np.asarray(w.coords)[[0,-1]];d=(b-a)/max(w.length,1e-9)
            for endpoint,direction in [(a,-d),(b,d)]:
                ray=LineString([endpoint,endpoint+direction*span]);intersections=ray.intersection(network)
                coords=[]
                def collect(g):
                    if g.geom_type=='Point':coords.append(np.array(g.coords[0]))
                    elif g.geom_type=='LineString':coords.extend(np.asarray(g.coords)[[0,-1]])
                    else:
                        for part in getattr(g,'geoms',[]):collect(part)
                collect(intersections)
                choices=[q for q in coords if .04<np.linalg.norm(q-endpoint)<=context.config['extension_factor']*math.sqrt(foot.area) and (q-endpoint)@direction>.03]
                if choices:
                    q=min(choices,key=lambda q:np.linalg.norm(q-endpoint));raw.append(LineString([endpoint,q]));sources.append({'anchor':mapping(w),'endpoint':endpoint.tolist()})
    elif kind=='opening':
        for f in context.faces:
            if f['category']==1 and vertical(f) and level['z0']<np.mean(np.asarray(f['vertices'])[:,2])<level['z1']:
                w=wall_line(f);a,b=np.asarray(w.coords)[[0,-1]];d=(b-a)/max(w.length,1e-9);raw.append(LineString([a-d*context.config['opening_extension'],b+d*context.config['opening_extension']]));sources.append({'opening_id':f['id']})
    elif kind=='horizontal':
        for f in context.faces:
            if horizontal(f) and min(abs(f['vertices'][0][2]-level['z0']),abs(f['vertices'][0][2]-level['z1']))<.025:
                for g in line_segments(horizontal_polygon(f).boundary):raw.append(g);sources.append({'surface':f['id']})
    existing=unary_union([obs]+[line(c) for c in context.candidates]);added=[]
    for g,proof in zip(raw,sources):
        novel=g.intersection(foot).difference(existing.buffer(1e-6,cap_style=2))
        for piece in line_segments(novel):
            if piece.length<=.06 or coverage(piece,foot.boundary)>.95:continue
            targets=getattr(context,'target_geometries',None)
            if targets and coverage(piece,unary_union(targets),.04)<.25:continue
            c=feature_candidate(piece,level,context.faces,context.all_levels,'v5_'+kind,kind)
            # Distant-floor evidence is recorded separately, never masquerades as adjacent-floor evidence.
            c['provenance']['evidence']=proof
            c['id']=len(context.candidates);context.candidates.append(c);level['candidate_ids'].append(c['id']);added.append(c['id'])
            existing=unary_union([existing,piece])
    return {'added':added,'queried_geometries':len(raw),'source':kind}
