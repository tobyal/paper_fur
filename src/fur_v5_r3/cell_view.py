"""Shared atomic arrangement and wall-dependent cell membership."""
from collections import defaultdict
import numpy as np
from shapely import set_precision
from shapely.geometry import shape, mapping, LineString
from shapely.ops import unary_union, polygonize
from shapely.strtree import STRtree
from fur.topology import space_record
from fur_v2.common.geometry import parts,line_segments
from fur_v3.candidates import line,coverage

def build(level, candidates):
    footprint=set_precision(shape(level['footprint']),1e-5)
    observed=[set_precision(shape(g),1e-5) for g in level['observed_lines']]
    candidate_lines=[set_precision(line(candidates[i]),1e-5) for i in level['candidate_ids']]
    finite=observed+candidate_lines
    # Infinite extensions are auxiliary arrangement edges, never inferred walls.
    span=2*np.linalg.norm(np.array(footprint.bounds[2:])-footprint.bounds[:2])+1
    aux=[]
    for g in finite:
        if g.length<.04:continue
        a,b=np.array(g.coords)[[0,-1]];d=(b-a)/g.length
        aux+=line_segments(set_precision(LineString([a-d*span,b+d*span]),1e-5).intersection(footprint))
    network=unary_union([footprint.boundary]+finite+aux)
    cells=[set_precision(p,1e-5) for p in polygonize(network) if p.area>1e-7 and footprint.covers(p.representative_point())]
    # V5 numerical compatibility: precision reduction may collapse a tiny polygon.
    cells=[p for p in cells if not p.is_empty and p.area>1e-7]
    cells=sorted(cells,key=lambda p:(round(p.centroid.x,5),round(p.centroid.y,5),p.area))
    tree=STRtree(cells);obs=unary_union(observed);edges=[]
    for i,p in enumerate(cells):
        for j in sorted(tree.query(p)):
            j=int(j)
            if j<=i:continue
            shared=p.boundary.intersection(cells[j].boundary)
            if shared.length<=1e-6:continue
            for segment in line_segments(shared):
                ids=[k for k,g in zip(level['candidate_ids'],candidate_lines) if coverage(segment,g,1e-5)>.98]
                supported=coverage(segment,obs,1e-5)>.98
                edges.append({'a':i,'b':j,'length':segment.length,'observed':supported,'candidate_ids':ids,
                              'kind':'observed' if supported else 'candidate' if ids else 'auxiliary','geometry':mapping(segment)})
    parents=[]
    for p in cells:
        matches=[s['id'] for s in level['initial_spaces'] if shape(s['polygon']).buffer(1e-5).covers(p.representative_point())]
        parents.append(matches[0] if matches else None)
    closure=[]
    for p in polygonize(unary_union([footprint.boundary]+finite)):
        if p.area<.1 or not footprint.covers(p.representative_point()):continue
        ids=[k for k,g in zip(level['candidate_ids'],candidate_lines) if coverage(g,p.boundary,1e-5)>.98]
        if ids:closure.append({'candidate_ids':ids,'area':p.area,'dual_support':float(np.mean([candidates[i]['dual_support'] for i in ids]))})
    return {'z0':level['z0'],'z1':level['z1'],'footprint':mapping(footprint),'candidate_ids':level['candidate_ids'],
            'cells':[mapping(p) for p in cells],'areas':[p.area for p in cells],'perimeters':[p.length for p in cells],
            'parents':parents,'initial_reliability':level['initial_reliability'],'edges':edges,'closure_groups':closure,
            'coverage_error_m2':abs(sum(p.area for p in cells)-footprint.area)}

def partition(arrangement, selected):
    n=len(arrangement['cells']);parent=list(range(n))
    def find(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    selected=set(selected)
    for e in arrangement['edges']:
        if e['observed'] or any(c in selected for c in e['candidate_ids']):continue
        a,b=find(e['a']),find(e['b'])
        if a!=b:parent[max(a,b)]=min(a,b)
    labels=[find(i) for i in range(n)];areas=defaultdict(float);perimeters=defaultdict(float)
    for i,l in enumerate(labels):areas[l]+=arrangement['areas'][i];perimeters[l]+=arrangement['perimeters'][i]
    realized=defaultdict(float);blocked_but_connected=0.;aux_cut=0.
    for e in arrangement['edges']:
        if labels[e['a']]==labels[e['b']]:
            perimeters[labels[e['a']]]-=2*e['length']
            if not e['observed'] and any(c in selected for c in e['candidate_ids']):blocked_but_connected+=e['length']
        else:
            for c in e['candidate_ids']:
                if c in selected:realized[c]+=e['length']
            if not e['observed'] and not any(c in selected for c in e['candidate_ids']):aux_cut+=e['length']
    preservation=0.
    parent_groups=defaultdict(set)
    for p,l in zip(arrangement['parents'],labels):
        if p is not None:parent_groups[p].add(l)
    for p,groups in parent_groups.items():preservation+=max(0,len(groups)-1)*arrangement['initial_reliability'].get(p,0.)
    return {'labels':labels,'areas':dict(areas),'perimeters':dict(perimeters),'realized':dict(realized),
            'dangling_length':blocked_but_connected,'auxiliary_cut_length':aux_cut,'preservation_splits':preservation}

def spaces(arrangement, labels, prefix):
    groups=defaultdict(list)
    for g,l in zip(arrangement['cells'],labels):groups[l].append(shape(g))
    out=[]
    for l,polys in sorted(groups.items()):
        for j,p in enumerate(parts(unary_union(polys),'Polygon')):
            if p.area>1e-6:out.append(space_record(f'{prefix}_{l}_{j}',p,arrangement['z0'],arrangement['z1']))
    return out
