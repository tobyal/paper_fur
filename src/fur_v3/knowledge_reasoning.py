"""Geometry-backed engineering relations, provenance and executable validation."""
import numpy as np
from shapely.geometry import Polygon,shape
from shapely.ops import unary_union
from fur.io import vertical,horizontal
from fur_v2.m4_topology import run as topology,surface_area
from fur_v2.m5_knowledge import build_kg,validate,to_rdf

def plane(vertices):
    v=np.asarray(vertices,float);normal=np.cross(v,np.roll(v,-1,axis=0)).sum(axis=0);norm=np.linalg.norm(normal)
    if norm<1e-10:return None
    n=normal/norm;u=v[1]-v[0];u/=max(np.linalg.norm(u),1e-12);w=np.cross(n,u)
    return v[0],u,w,n

class SurfaceIndex:
    """Vectorized coplanarity screening; final planar intersections stay exact."""
    def __init__(self,faces):
        self.faces=list(faces)
        self.vertices=np.concatenate([np.asarray(f['vertices'],float) for f in self.faces]) if self.faces else np.empty((0,3))
        self.starts=np.cumsum([0]+[len(f['vertices']) for f in self.faces[:-1]]) if self.faces else np.array([],int)
    def coplanar(self,a,n,tolerance):
        if not self.faces:return []
        distances=np.maximum.reduceat(np.abs((self.vertices-a)@n),self.starts)
        return [self.faces[int(i)] for i in np.flatnonzero(distances<=tolerance)]

def correspondence(vertices,faces,tolerance=.03):
    """Planar intersection, independent of IDs and existing KG assignments."""
    basis=plane(vertices)
    if basis is None:return [],0.
    a,u,w,n=basis;v=np.asarray(vertices);poly=Polygon(np.c_[(v-a)@u,(v-a)@w]).buffer(0)
    links=[];pieces=[]
    candidates=faces.coplanar(a,n,tolerance) if isinstance(faces,SurfaceIndex) else faces
    for f in candidates:
        q=np.asarray(f['vertices']);
        if np.max(np.abs((q-a)@n))>tolerance:continue
        projected=Polygon(np.c_[(q-a)@u,(q-a)@w],holes=[np.c_[(np.array(r)-a)@u,(np.array(r)-a)@w] for r in f.get('holes',{}).values()]).buffer(0)
        inter=poly.intersection(projected)
        if inter.area>1e-6:
            pieces.append(inter);links.append({'element':f['id'],'area':inter.area,'fraction':inter.area/max(poly.area,1e-12)})
    return links,min(1.,unary_union(pieces).area/max(poly.area,1e-12)) if pieces else 0.

def enrich(state,faces,workdir,candidates=(),arrangements=(),traces=(),probabilities=()):
    kg=build_kg(state);nodes=kg['nodes'];edges=kg['edges'];opaque=[f for f in faces if f['category']==0];openings=[f for f in faces if f['category']==1]
    for f in faces:
        inferred=f['id'].startswith(('v3_','v2_inferred_'))
        typ='Opening' if f['category']==1 else ('InferredWall' if inferred else 'ObservedWall') if vertical(f) else 'Slab'
        nodes.append({'id':'element:'+f['id'],'type':typ,'vertices':f['vertices'],'provenance':'inferred' if inferred else 'observed'})
    boundary_links=[];boundary_missing=0.;total_boundary=0.
    opaque_index=SurfaceIndex(opaque);host_index=SurfaceIndex([{**f,'holes':{}} for f in opaque if vertical(f)]);opening_index=SurfaceIndex(openings)
    for b in state['boundaries']:
        links,cov=correspondence(b['vertices'],opaque_index);area=surface_area(b['vertices']);total_boundary+=area;boundary_missing+=(1-cov)*area
        boundary_links.append({'boundary':b['name'],'coverage':cov,'area':area,'links':links})
        for link in links:edges.append({'source':b['name'],'relation':'correspondsTo','target':'element:'+link['element'],'area':link['area']})
    host_links=[]
    for f in openings:
        links,cov=correspondence(f['vertices'],host_index)
        host_links.append({'opening':f['id'],'coverage':cov,'links':links})
        for link in links:edges.append({'source':'element:'+f['id'],'relation':'hostedByElement','target':'element:'+link['element'],'area':link['area']})
    for w in state['windows']:
        links,_=correspondence(w['vertices'],opening_index)
        for link in links:edges.append({'source':w['name'],'relation':'derivedFrom','target':'element:'+link['element']})
    for c,p in zip(candidates,probabilities):
        cid='candidate:'+str(c['id']);eid='evidence:'+str(c['id'])
        nodes.extend([{'id':cid,'type':'CandidateWall','probability':p,'vertices':[[*c['a'],c['z0']],[*c['b'],c['z0']],[*c['b'],c['z1']],[*c['a'],c['z1']]]},
                      {'id':eid,'type':'Evidence','features':c['features'],'sources':c['sources']}])
        edges.append({'source':cid,'relation':'supportedBy','target':eid})
        inferred='element:v3_candidate_'+str(c['id'])
        if any(n['id']==inferred for n in nodes):edges.append({'source':inferred,'relation':'derivedFrom','target':cid})
    for level_index,(arr,trace) in enumerate(zip(arrangements,traces)):
        chosen=set(trace['selected']);chosen_id=None
        for hidx,h in enumerate(trace['hypotheses']):
            hid=f'hypothesis:{level_index}:{hidx}'
            nodes.append({'id':hid,'type':'SpatialHypothesis','score':h['score'],'selected':h['selected'],'chosen':set(h['selected'])==chosen})
            if set(h['selected'])==chosen:chosen_id=hid
        for hidx,h in enumerate(trace['hypotheses']):
            if set(h['selected'])!=chosen:edges.append({'source':f'hypothesis:{level_index}:{hidx}','relation':'conflictsWith','target':chosen_id})
        selected_h=next(h for h in trace['hypotheses'] if set(h['selected'])==chosen)
        space_ids=[s for s in state['spaces'] if abs(s['z0']-arr['z0'])<1e-5 and abs(s['z1']-arr['z1'])<1e-5]
        for i,geom in enumerate(arr['cells']):
            cell_id=f'cell:{level_index}:{i}';nodes.append({'id':cell_id,'type':'AtomicCell','polygon':geom})
            point=shape(geom).representative_point()
            for s in space_ids:
                if shape(s['polygon']).covers(point):edges.append({'source':cell_id,'relation':'belongsToSpace','target':s['id']});break
            edges.append({'source':cell_id,'relation':'derivedFrom','target':chosen_id})
        for e in arr['edges']:
            if selected_h['labels'][e['a']]==selected_h['labels'][e['b']]:continue
            for c in e['candidate_ids']:
                if c in chosen:
                    for cell in [e['a'],e['b']]:edges.append({'source':'candidate:'+str(c),'relation':'separates','target':f'cell:{level_index}:{cell}'})
        for f in faces:
            if not f['id'].startswith(('v3_','v2_inferred_')) and vertical(f) and abs(min(v[2] for v in f['vertices'])-arr['z0'])<.025:
                edges.append({'source':chosen_id,'relation':'preserves','target':'element:'+f['id']})
    kg['schema']='EngineeringKnowledge/3';kg['provenance']='observed geometry, candidate evidence and selected cell hypotheses; no reference input'
    validation,text=validate(kg)
    missing_boundaries=sum(r['coverage']<.99 for r in boundary_links);missing_hosts=sum(r['coverage']<.9 for r in host_links)
    checks=len(boundary_links)+len(host_links)
    audit={'shacl':validation,'boundary_element_links':boundary_links,'opening_host_links':host_links,
           'boundary_uncovered_area_m2':boundary_missing,'boundary_coverage':1-boundary_missing/max(total_boundary,1e-12),
           'uncovered_boundaries':missing_boundaries,'unhosted_openings':missing_hosts,
           'geometry_constraint_checks':checks,'geometry_constraint_violations':missing_boundaries+missing_hosts,
           'geometry_constraint_violation_rate':(missing_boundaries+missing_hosts)/max(checks,1),
           'node_count':len(nodes),'edge_count':len(edges)}
    if workdir:
        to_rdf(kg).serialize(workdir/'knowledge.ttl',format='turtle');(workdir/'validation.txt').write_text(text)
    return kg,audit

def finish(spaces,faces,workdir,**extra):
    state,audit=topology(spaces,faces,'projection',{},workdir)
    state['faces']=faces
    kg,ka=enrich(state,faces,workdir,**extra);state['knowledge']=kg
    return state,{'topology':audit,'knowledge':ka}
