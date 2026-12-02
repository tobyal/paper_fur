"""Orthographic raw-geometry rendering; holes retained by constrained triangulation.
Truth is used exclusively in evaluation overlays, never for inference.
"""
from common import *
from shapely.geometry import shape,Polygon,LineString,GeometryCollection
from shapely.ops import unary_union,triangulate
from mpl_toolkits.mplot3d.art3d import Poly3DCollection,Line3DCollection
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath
from fur.io import vertical,horizontal,wall_line,idf_objects
def state(p):
 if str(p).endswith('.geo'):return {'faces':geo(p),'spaces':[]}
 x=load(p);return x.get('state',x)
def spaces(s,thermal=False):return s.get('spaces',[]) if thermal else s.get('architectural_spaces',s.get('spaces',[]))
def geoms(g):return list(g.geoms) if hasattr(g,'geoms') else [g]
def patch(ax,g,**kw):
 for p in geoms(g):
  if p.geom_type!='Polygon':continue
  from shapely.geometry.polygon import orient
  p=orient(p,sign=1);verts=[];codes=[]
  for r in [p.exterior,*p.interiors]:
   a=list(r.coords);verts+=a;codes += [MPath.MOVETO]+[MPath.LINETO]*(len(a)-2)+[MPath.CLOSEPOLY]
  ax.add_patch(PathPatch(MPath(verts,codes),**kw))
def floor(s,z=None):
 ss=spaces(s);zs=sorted(set(round(t['z0'],4) for t in ss))
 if not zs:zs=sorted(set(round(min(v[2] for v in f['vertices']),4) for f in s.get('faces',[]) if vertical(f)))
 z=zs[len(zs)//2] if z is None and zs else (z or 0);upper=min([q for q in zs if q>z+.02]+[z+4.5]);return z,upper
def lines(s,z,upper):return [wall_line(f) for f in s.get('faces',[]) if vertical(f) and f.get('category')==0 and max(v[2] for v in f['vertices'])>z+.05 and min(v[2] for v in f['vertices'])<upper-.05]
def plotlines(ax,g,color,lw=1,ls='-',alpha=1):
 for t in geoms(g):
  if t.geom_type in ['LineString','LinearRing'] and not t.is_empty:
   x,y=t.xy;ax.plot(x,y,color=color,lw=lw,ls=ls,alpha=alpha)
def bounds(s):
 v=[v for f in s.get('faces',[]) for v in f['vertices']]
 if not v:
  for t in spaces(s):v += [[x,y,t['z0']] for x,y in shape(t['polygon']).exterior.coords]
 a=np.asarray(v);return a.min(0),a.max(0)
def triangles(f):
 v=np.asarray(f['vertices'],float)
 if len(v)<3:return []
 n=np.cross(v[1]-v[0],v[2]-v[0])
 if np.linalg.norm(n)<1e-8:
  _,_,vt=np.linalg.svd(v-v.mean(0));n=vt[-1]
 n=n/np.linalg.norm(n);u=v[1]-v[0];u=u/max(np.linalg.norm(u),1e-12);w=np.cross(n,u)
 poly=Polygon(np.column_stack(((v-v[0])@u,(v-v[0])@w)),[np.column_stack(((np.asarray(r)-v[0])@u,(np.asarray(r)-v[0])@w)) for r in f.get('holes',{}).values()]).buffer(0)
 out=[]
 for g in geoms(poly):
  if g.geom_type!='Polygon':continue
  for t in triangulate(g):
   # full coverage check avoids filling holes or spanning concavities
   if g.covers(t) or t.difference(g).area<1e-9:
    a=np.asarray(t.exterior.coords)[:-1];out.append(v[0]+a[:,0,None]*u+a[:,1,None]*w)
 return out
def draw3d(ax,s,p):
 fs=s.get('faces',[]);z,upper=floor(s,p.get('z'));vmin,vmax=bounds(s);fs=[f for f in fs if f.get('vertices')]
 if p.get('storey_only'):fs=[f for f in fs if min(v[2] for v in f['vertices'])<upper-.01 and max(v[2] for v in f['vertices'])>=z-.01]
 slabs=[];walls=[];wins=[];recovered=[];outlines=[]
 top=max([v[2] for f in fs for v in f['vertices']]+[0])
 for f in fs:
  if horizontal(f) and p.get('roof_off',True) and abs(f['vertices'][0][2]-top)<.02:continue
  target=wins if f.get('category')==1 else recovered if str(f.get('id','')).startswith(('v3_candidate','v2_inferred','paper_candidate')) else slabs if horizontal(f) else walls
  tt=triangles(f)
  if p.get('explode'):
   zz=min(v[2] for v in f['vertices']);shift=math.floor((zz+1e-4)/p.get('height',4.5))*p.get('gap',3)
   for t in tt:t[:,2]+=shift
  target.extend(tt)
  for ring in [f['vertices'],*f.get('holes',{}).values()]:
   rr=np.asarray(ring+[ring[0]],float)
   if p.get('explode'):rr[:,2]+=shift
   outlines.extend([rr[k:k+2] for k in range(len(rr)-1)])
 for ts,c,a in [(slabs,'#b0c8be',.16),(walls,'#75828a',.25),(wins,'#77bfdd',.48),(recovered,'#2176ae',.85)]:
  if ts:ax.add_collection3d(Poly3DCollection(ts,facecolors=c,alpha=a,edgecolors='none',linewidths=0,rasterized=True))
 if outlines:ax.add_collection3d(Line3DCollection(outlines,colors='#526b78',linewidths=.22,alpha=.32,rasterized=True))
 for f in fs:
  if 'display_index' in f:
   n=f['display_index'];c=PALETTE[(n-1)%6];ax.add_collection3d(Poly3DCollection(triangles(f),facecolors=c,alpha=.4,edgecolors=c,linewidths=.15,rasterized=True));v=np.asarray(f['vertices']).mean(0);v[2]+=(n%3)*.22;ax.text(*v,str(n),fontsize=9,color=c,bbox=dict(facecolor='white',edgecolor='none',alpha=.9,pad=.7))
 if p.get('highlight'):
  for f in fs:
   if f.get('id') in p['highlight']:ax.add_collection3d(Poly3DCollection(triangles(f),facecolors='#cc6d36',alpha=.95,edgecolors='#aa3f29',linewidths=.5,rasterized=True))
 if p.get('explode'):vmax=vmax.copy();vmax[2]+=math.floor(vmax[2]/p.get('height',4.5))*p.get('gap',3)
 if 'bounds' in p:vmin,vmax=map(np.array,p['bounds'])
 span=np.maximum(vmax-vmin,1);mid=(vmin+vmax)/2;vmin=mid-span/2;vmax=mid+span/2;ax.set_xlim(vmin[0],vmax[0]);ax.set_ylim(vmin[1],vmax[1]);ax.set_zlim(vmin[2],vmax[2]);ax.set_box_aspect(span);ax.view_init(elev=p.get('elev',29),azim=p.get('azim',-53));ax.set_proj_type('ortho');ax.set_axis_off()
def draw_geometry(ax,p):
 s=state(p['path']) if 'path' in p else {'faces':p.get('faces',[]),'spaces':[]}
 if p['kind']=='idf':
  SOURCES.add(rel(p['idf_path']));obj=idf_objects(path(p['idf_path']));fs=[]
  for typ,offset,nidx in [('BUILDINGSURFACE:DETAILED',11,10),('FENESTRATIONSURFACE:DETAILED',9,8)]:
   for r in obj.get(typ,[]):
    try:
     n=int(float(r[nidx]));a=np.asarray(list(map(float,r[offset:offset+3*n]))).reshape(-1,3)
     fs.append({'id':r[0],'category':int(typ.startswith('FENESTRATION')),'vertices':a.tolist(),'holes':{},'normal':[0,0,1] if np.ptp(a[:,2])<.015 else [1,0,0]})
    except (ValueError,IndexError):raise ValueError('Cannot read actual IDF polygon '+r[0])
  s={'faces':fs,'spaces':[]}
 if p['kind'] in ['geom3d','idf','surface']:draw3d(ax,s,p);return
 z,upper=floor(s,p.get('z'));ss=[t for t in spaces(s,p.get('thermal',False)) if abs(t['z0']-z)<.025]
 vals=p.get('values',{});cmap=plt.get_cmap(p.get('cmap','YlOrRd'));norm=Normalize(*p.get('clim',[0,max([abs(v) for v in vals.values()]+[1])]))
 for t in ss:
  g=shape(t['polygon']);value=vals.get(t['id']);color=cmap(norm(value)) if value is not None else '#e7eef1'
  patch(ax,g,facecolor=color,edgecolor='#607986',lw=.55,alpha=1 if value is not None else .65)
  if p.get('labels'):pt=g.representative_point();ax.text(pt.x,pt.y,t['id'].split('_')[-2],fontsize=7,ha='center')
 if p['kind']=='spatial':
  from matplotlib.cm import ScalarMappable
  plt.colorbar(ScalarMappable(norm=norm,cmap=cmap),ax=ax,shrink=.7,label=p.get('unit','kWh'))
 fs=s.get('faces',[])
 for f in fs:
  if not vertical(f) or max(v[2] for v in f['vertices'])<=z+.02 or min(v[2] for v in f['vertices'])>=upper-.02:continue
  c='#71b6d0' if f['category']==1 else '#2176ae' if str(f['id']).startswith(('v3_candidate','v2_inferred','paper_candidate')) else '#838d94';plotlines(ax,wall_line(f),c,.7)
 if p.get('horizontal'):
  for f in fs:
   if horizontal(f) and abs(f['vertices'][0][2]-p.get('horizontal_z',z))<.03:
    v=np.asarray(f['vertices']);holes=[np.asarray(r)[:,:2] for r in f.get('holes',{}).values()];patch(ax,Polygon(v[:,:2],holes).buffer(0),facecolor='#b9d3b6',edgecolor='#729e75',alpha=.28,lw=.8)
 if p.get('reference'):
  ref=state(p['reference']);rr=unary_union(lines(ref,z,upper));pred=unary_union(lines(s,z,upper));obs=unary_union(lines(state(p['observed']),z,upper)) if p.get('observed') else GeometryCollection()
  missing=rr.difference(obs.buffer(.03));hit=missing.intersection(pred.buffer(.03));miss=missing.difference(pred.buffer(.03));false=pred.difference(rr.buffer(.03))
  plotlines(ax,miss,'#d5653b',1.7,'--');plotlines(ax,hit,'#2176ae',1.6);plotlines(ax,false,'#b94e91',1.6)
 if p['kind']=='candidate':
  inf=load(p['inference']) if p.get('inference') else {};prep=load(p['prepared']) if p.get('prepared') else inf;chosen=set(inf.get('selected',p.get('selected_ids',[])));probs=inf.get('probabilities',[])
  for c in prep['candidates']:
   if abs(c['z0']-z)>.03:continue
   cid=c['id'];sel=cid in chosen
   if p.get('only')=='selected' and not sel:continue
   color='#2176ae' if sel else '#d8a052'
   if sel and p.get('evaluate_reference'):
    seg=LineString([c['a'],c['b']]);truth=unary_union(lines(state(p['evaluate_reference']),c['z0'],c['z1']))
    if seg.intersection(truth.buffer(.03)).length/max(seg.length,1e-9)<.1:color='#b94e91'
   ax.plot([c['a'][0],c['b'][0]],[c['a'][1],c['b'][1]],color=color,lw=1.4,ls='-' if sel else '--')
   if p.get('scores'):
    xy=(np.array(c['a'])+c['b'])/2;ax.text(*xy,f'{cid}: {probs[cid]:.2f}',fontsize=7,color='#354553')
 if p['kind']=='adjacency':
  ids={t['id']:shape(t['polygon']).centroid for t in ss};edges=s.get('adjacency',[]);mapping={m['prediction']:m['reference'] for m in p.get('matching',[])};ref=state(p['reference_state']) if p.get('reference_state') else None
  refedges={tuple(sorted((e['source'],e['target']))) for e in ref.get('adjacency',[])} if ref else set();mapped=set()
  for e in edges:
   if e['source'] in ids and e['target'] in ids:
    key=tuple(sorted((mapping.get(e['source'],'?'),mapping.get(e['target'],'?'))));mapped.add(key);c='#218c89' if not ref or key in refedges else '#b94e91';a,b=ids[e['source']],ids[e['target']];ax.plot([a.x,b.x],[a.y,b.y],color=c,lw=1.5,alpha=.8);ax.scatter([a.x,b.x],[a.y,b.y],s=12,c=c,zorder=5)
  if ref:
   rid={t['id']:shape(t['polygon']).centroid for t in spaces(ref) if abs(t['z0']-z)<.025}
   for a,b in refedges-mapped:
    if a in rid and b in rid:ax.plot([rid[a].x,rid[b].x],[rid[a].y,rid[b].y],color='#d5653b',lw=1.3,ls='--')
 if p.get('highlight_segment'):
  a,b=p['highlight_segment'];ax.plot([a[0],b[0]],[a[1],b[1]],color='#d26a38',lw=3,zorder=8)
 ax.set_aspect('equal');ax.set_xlabel('x (m)');ax.set_ylabel('y (m)');ax.grid(alpha=.10)
 if 'crop' in p:ax.set_xlim(p['crop'][0],p['crop'][1]);ax.set_ylim(p['crop'][2],p['crop'][3])
 else:
  lo,hi=bounds(state(p.get('bounds_path',p.get('path')))) if p.get('path') else bounds(s);margin=max(hi[:2]-lo[:2])*.04;ax.set_xlim(lo[0]-margin,hi[0]+margin);ax.set_ylim(lo[1]-margin,hi[1]+margin)
