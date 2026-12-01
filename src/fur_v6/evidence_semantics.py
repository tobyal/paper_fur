"""Observation-grounded applicability; no truth, defect labels or split access."""
import math,copy
import numpy as np
from shapely.geometry import shape,mapping,Point,LineString
from shapely.ops import unary_union
from fur.io import horizontal,vertical,wall_line
from fur_v3.candidates import line,coverage,horizontal_polygon
from fur_v5_1.engineering import digest
from .evidence_graph import EvidenceGraph,key,aggregate,FAMILIES

CONTEXT=['log_length','relative_length','axis_alignment','log_footprint_area','small_scale']
EVIDENCE_FEATURES=[f+'_'+s for f in FAMILIES for s in ['small','large']]

def scale_context(c,levels):
    l=next(l for l in levels if abs(l['z0']-c['z0'])<.025 and abs(l['z1']-c['z1'])<.025);logarea=math.log(max(shape(l['footprint']).area,1.));small=1/(1+math.exp(max(-30,min(30,2*(logarea-7.)))))
    return {'log_footprint_area':logarea,'small_scale':small}

def conditional_channels(vector,context):
    return {f+'_'+s:vector[f]*(context['small_scale'] if s=='small' else 1-context['small_scale']) for f in FAMILIES for s in ['small','large']}

class EvidenceContext:
    def __init__(self,faces,levels,graph=None):
        self.faces=copy.deepcopy(faces);self.levels=copy.deepcopy(levels);self.graph=graph or EvidenceGraph(digest(faces)[:16]);self.walls=[];self.openings=[];self.slabs=[];self.cache={};self.events=[];self.queries=0
        for f in faces:
            geom={'vertices':f['vertices'],'holes':f.get('holes',{})};origin=digest([f['category'],sorted(f['vertices']),f.get('holes',{})])[:24]
            n=self.graph.observation(f['id'],geom,origin,f['category'])
            if horizontal(f):self.slabs.append((f,horizontal_polygon(f),n))
            elif vertical(f):
                r=(f,wall_line(f),n)
                if f['category']==0:self.walls.append(r)
                elif f['category']==1:self.openings.append(r)
        self.horizontal=[]
        for z in sorted({round(f['vertices'][0][2],3) for f,p,n in self.slabs}):
            patches=[(f,p,n) for f,p,n in self.slabs if abs(f['vertices'][0][2]-z)<.025];seen=set()
            for i,(fa,pa,na) in enumerate(patches):
                for fb,pb,nb in patches[i+1:]:
                    if pa.symmetric_difference(pb).area<1e-7:continue
                    shared=pa.boundary.intersection(pb.boundary)
                    if shared.length<.04 or pa.intersection(pb).area>.01:continue
                    h=digest([z,mapping(shared)])[:24]
                    if h in seen:continue
                    seen.add(h);self.horizontal.append((z,shared,[na,nb],h))

    def evidence(self,c,families=None):
        families=set(families or FAMILIES);g=line(c);z0,z1=c['z0'],c['z1'];lev=next(l for l in self.levels if abs(l['z0']-z0)<.025 and abs(l['z1']-z1)<.025);foot=shape(lev['footprint']);rows=[]
        def add(family,support,observations,origin,reliability,conditions,applicable=True,polarity=1):
            if support.length<1e-7:return
            rows.append({'family':family,'geometry':mapping(support),'observations':observations,'origin':origin,'reliability':float(max(0,min(1,reliability))),'conditions':conditions,'applicable':bool(applicable),'polarity':polarity})
        if 'horizontal' in families:
            for z,seam,obs,origin in self.horizontal:
                if min(abs(z-z0),abs(z-z1))>.025:continue
                support=g.intersection(seam.buffer(.025,cap_style=2)).difference(foot.boundary.buffer(.025))
                add('horizontal',support,obs,'horizontal:'+origin,1.,{'shared_edge_of_distinct_nonoverlapping_patches':True,'same_storey_boundary':True,'exterior_excluded':True})
        own=[(f,w,n) for f,w,n in self.walls if abs(min(v[2] for v in f['vertices'])-z0)<.025 and abs(max(v[2] for v in f['vertices'])-z1)<.025]
        direction=np.array(g.coords[-1])-g.coords[0];direction/=max(g.length,1e-9)
        if 'connection' in families:
            for f,w,n in own:
                d=np.array(w.coords[-1])-w.coords[0];parallel=abs(float(direction@d/max(w.length,1e-9)))>.999
                endpoint=min(Point(a).distance(Point(b)) for a in [g.coords[0],g.coords[-1]] for b in [w.coords[0],w.coords[-1]])<.04
                if not parallel or not endpoint:continue
                origin=digest(['collinear',z0,z1,round(abs(direction[0]),4),round(float(direction[0]*g.coords[0][1]-direction[1]*g.coords[0][0]),3)])[:24]
                add('connection',g,[n],'connection:'+origin,min(1,w.length/g.length),{'actual_endpoint_connection':endpoint,'parallel':parallel,'extrapolation_reliability':'min(1,observed_anchor_length/candidate_length)'})
        if 'cross' in families:
            own_network=unary_union([w for f,w,n in own]);search=g.buffer(max(3.,.3*math.sqrt(foot.area)),cap_style=3);excluded=g.buffer(.10,cap_style=2)
            own_context=own_network.intersection(search).difference(excluded)
            for other in self.levels:
                adjacent=abs(other['z1']-z0)<.025 or abs(other['z0']-z1)<.025
                if not adjacent:continue
                ww=[(f,w,n) for f,w,n in self.walls if abs(min(v[2] for v in f['vertices'])-other['z0'])<.025 and abs(max(v[2] for v in f['vertices'])-other['z1'])<.025]
                other_context=unary_union([w for f,w,n in ww]).intersection(search).difference(excluded)
                similarity=.5*(coverage(own_context,other_context)+coverage(other_context,own_context)) if own_context.length>.5 and other_context.length>.5 else 0.
                for f,w,n in ww:
                    support=g.intersection(w.buffer(.025,cap_style=2));valid=similarity>=.5
                    add('cross',support,[n]+[x[2] for x in own if x[1].intersects(search) and x[1].difference(excluded).length>.1], 'cross:'+digest([other['z0'],other['z1'],mapping(w)])[:24],similarity,{'adjacent_storey':True,'local_similarity_outside_target':similarity,'target_exclusion_m':.1,'minimum_context_length_m':.5,'required_similarity':.5},valid)
        for f,w,n in self.openings:
            if not z0<np.mean(np.asarray(f['vertices'])[:,2])<z1:continue
            if 'opening' in families:
                support=g.intersection(w.buffer(.025,cap_style=2));wd=np.asarray(w.coords[-1])-w.coords[0];parallel=abs(float(direction@wd/max(w.length,1e-9)))>.999
                add('opening',support,[n],'opening:'+digest([mapping(w),z0,z1])[:24],1.,{'same_storey':True,'parallel_aperture':parallel,'local_aperture_coverage_only':True},parallel)
            if 'conflict' in families and g.crosses(w):
                crossing=g.intersection(w);support=g.intersection(crossing.buffer(.05))
                add('conflict',support,[n],'aperture_crossing:'+digest([mapping(w),z0,z1])[:24],1.,{'observed_aperture_crossed_transversely':True,'not_missing_evidence':True},True,-1)
        merged={}
        for r in rows:
            k=(r['family'],r['origin'])
            if k not in merged:merged[k]=r
            else:
                old=merged[k];winner=max([old,r],key=lambda x:(x['applicable'],x['reliability']))
                merged[k]={**winner,'observations':sorted(set(old['observations']+r['observations']))}
        return list(merged.values())

    def register(self,c,families=None,force=False):
        ck=key(c);allowed=tuple(sorted(families or FAMILIES));cachekey=(ck,allowed)
        if cachekey in self.cache and not force:return self.cache[cachekey]
        rows=self.evidence(c,allowed);self.queries+=1;n,changes=self.graph.merge(c,rows)
        self.events.append({'candidate':ck,'event':'EvidenceQuery','changes':changes,'new_geometry':ck not in {k[0] for k in self.cache},'external_observation_added':False,'families':list(allowed)})
        self.cache[cachekey]=(n,rows);return n,rows

    def vector(self,c,families=None,flat=False,ablation=None):
        n,rows=self.register(c,families)
        if flat:return aggregate([r for r in rows if r['applicable']],c['length'])
        return self.graph.vector([n],c['length'],ablation)

    def candidate_features(self,c,**kwargs):
        ctx={**{k:c['features'][k] for k in ['log_length','relative_length','axis_alignment']},**scale_context(c,self.levels)};vector=self.vector(c,**kwargs)
        return {**ctx,**conditional_channels(vector,ctx)}
