"""Explicit boundary patches and alternative engineering relation builders."""
from collections import defaultdict
from pathlib import Path
import numpy as np
from shapely.geometry import shape,LineString
from shapely.strtree import STRtree
from fur.topology import relations
from fur.simulation import make_surfaces,make_windows

def surface_area(vertices):
    v=np.asarray(vertices,float)
    return float(np.linalg.norm(np.cross(v,np.roll(v,-1,axis=0)).sum(axis=0))/2)

def patch_relations(surfaces):
    lookup={s['name']:s for s in surfaces};pairs=defaultdict(float)
    for s in surfaces:
        if s['outside']!='Surface':continue
        t=lookup[s['outside_object']]
        if s['zone']>=t['zone']:continue
        pairs[(s['zone'],t['zone'],'wall' if s['type']=='Wall' else 'slab')]+=surface_area(s['vertices'])
    return [dict(source=a,target=b,kind=k,area=v) for (a,b,k),v in sorted(pairs.items())]

def grc_relations(spaces,tolerance=.025):
    """Indexed geometric relationship classification, an independent adaptation."""
    polys=[shape(s['polygon']) for s in spaces];tree=STRtree(polys);edges=[];tested=0
    for i,p in enumerate(polys):
        a=spaces[i]
        for j in sorted(tree.query(p.buffer(tolerance))):
            j=int(j)
            if j<=i:continue
            tested+=1;b=spaces[j];q=polys[j]
            dz=min(a['z1'],b['z1'])-max(a['z0'],b['z0'])
            length=min(p.boundary.intersection(q.boundary.buffer(tolerance,cap_style=2)).length,
                       q.boundary.intersection(p.boundary.buffer(tolerance,cap_style=2)).length)
            if dz>.05 and length>.1 and p.intersection(q).area<.05:
                # Reject isolated vertex contacts whose buffered support is O(tolerance).
                length=max(0,length-2*tolerance)
                edges.append(dict(source=a['id'],target=b['id'],kind='wall',area=length*dz))
            elif min(abs(a['z1']-b['z0']),abs(b['z1']-a['z0']))<tolerance:
                area=p.intersection(q).area
                if area>.05:edges.append(dict(source=a['id'],target=b['id'],kind='slab',area=area))
    return edges,{'candidate_pairs':tested,'tolerance_m':tolerance,'mechanism':'STRtree screening and tolerant 2D/height relationship classification'}

def native_relations(path,spaces):
    from rdflib import Graph,Namespace,RDF
    bot=Namespace('https://w3id.org/bot#');geo=Namespace('http://www.opengis.net/ont/geosparql#')
    from shapely import wkt
    g=Graph().parse(path);valid={s['id'] for s in spaces};owners=defaultdict(set);records={}
    for interface in g.subjects(RDF.type,bot.Interface):
        objects=list(g.objects(interface,bot.interfaceOf))
        zones=[str(o).split('/')[-1][6:] for o in objects if str(o).split('/')[-1].startswith('Space_')]
        elements=[o for o in objects if str(o).split('/')[-1].startswith('element_')]
        for element in elements:
            owners[element].update(z for z in zones if z in valid)
    output=defaultdict(float);missing=0
    for element,zones in owners.items():
        if len(zones)!=2:continue
        text=next(g.objects(element,geo.asWKT),None)
        if text is None:
            for node in g.objects(element,geo.hasGeometry):
                text=next(g.objects(node,geo.asWKT),None)
                if text is not None:break
        if text is None:
            moosas=Namespace('https://moosas#')
            for face in g.objects(element,moosas.hasFace):
                for node in g.objects(face,geo.hasGeometry):
                    text=next(g.objects(node,geo.asWKT),None)
                    if text is not None:break
        if text is None:missing+=1;continue
        geometry=wkt.loads(str(text));v=np.array(geometry.exterior.coords)[:-1]
        kind='slab' if np.ptp(v[:,2])<.025 else 'wall'
        a,b=sorted(zones);output[(a,b,kind)]+=surface_area(v)
    return [dict(source=a,target=b,kind=k,area=area) for (a,b,k),area in output.items()],{'native_shared_elements':sum(len(z)==2 for z in owners.values()),'missing_element_geometry':missing,'native_triples':len(g)}

def run(spaces,faces,method,params,workdir,native_model=None):
    audit={}
    try:
        boundaries=make_surfaces(spaces);windows,window_audit=make_windows(boundaries,faces)
        audit.update(window_audit)
    except ValueError as error:
        boundaries=[];windows=[];audit['boundary_error']=str(error)
    if method=='v1':edges=relations(spaces)
    elif method=='projection':edges=patch_relations(boundaries)
    elif method=='grc':edges,extra=grc_relations(spaces,**params);audit.update(extra)
    elif method=='native':
        if not native_model:raise ValueError('Native M4 requires the official M3 model TTL')
        edges,extra=native_relations(native_model,spaces);audit.update(extra)
    else:raise KeyError(method)
    # Native/GRC adjacency is retained independently; paired patches retain
    # geometric provenance instead of pretending the relation algorithm built them.
    return {'spaces':spaces,'adjacency':edges,'boundaries':boundaries,'windows':windows},dict(audit,boundary_builder='explicit projection/intersection and exact patch pairing',relation_builder=method)
