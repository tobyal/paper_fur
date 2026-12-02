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
 if not zs:zs=sorted(set(round(min(v[2] for v in f['vertices']),4) for f in s.get('faces',[]) if vertical(f) and f.get('category')==0))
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
  from shapely import constrained_delaunay_triangles
  for t in constrained_delaunay_triangles(g).geoms:
   # full coverage check avoids filling holes or spanning concavities
   if g.covers(t) or t.difference(g).area<1e-9:
    a=np.asarray(t.exterior.coords)[:-1];out.append(v[0]+a[:,0,None]*u+a[:,1,None]*w)
 return out
def legacy_draw3d(ax,s,p):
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
 for ts,c,a in [(slabs,'#b0c8be',.16),(walls,'#75828a',.25),(wins,'#77bfdd',.48),(recovered,'#187f80',.85)]:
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
def clip_polygon(vertices,axis,value,keep_greater):
 out=[];a=np.asarray(vertices[-1]);ia=(a[axis]>=value) if keep_greater else (a[axis]<=value)
 for b in vertices:
  b=np.asarray(b);ib=(b[axis]>=value) if keep_greater else (b[axis]<=value)
  if ia!=ib:out.append(a+(b-a)*(value-a[axis])/(b[axis]-a[axis]))
  if ib:out.append(b)
  a=b;ia=ib
 return np.array(out)
def draw3d(ax,s,p):
 """Visibility clipping only; input surfaces/holes never edited or inferred."""
 fs=s.get('faces',[]);lo,hi=bounds(s);z,upper=floor(s,p.get('z'));mode=p.get('mode','component' if p['kind']=='surface' else 'cutaway' if p.get('storey_only') else 'whole');viewlo=lo.copy();viewhi=hi.copy();levels=sorted({min(v[2] for v in f['vertices']) for f in fs if vertical(f) and f.get('category')==0})
 if p.get('context_storeys') and levels:
  focus=min(range(len(levels)),key=lambda i:abs(levels[i]-z));start=max(0,focus-1);stop=min(len(levels),start+p['context_storeys']);hi[2]=levels[stop] if stop<len(levels) else hi[2];lo[2]=levels[start];levels=levels[start:stop];viewlo=lo.copy();viewhi=hi.copy()
 if p.get('explode'):
  # Physical wall bases define storeys; window sill elevations must never
  # acquire a separate explosion offset. Split spanning faces for display.
  from copy import deepcopy
  split=[];ends=levels[1:]+[float(hi[2])]
  for f in fs:
   for level,(bottom,top) in enumerate(zip(levels,ends)):
    if horizontal(f):
     elevation=f['vertices'][0][2];owner=bottom if f.get('normal',[0,0,1])[2]>=0 else top
     if abs(elevation-owner)>.025:continue
     ff=deepcopy(f)
    else:
     vv=clip_polygon(np.asarray(f['vertices'],float),2,bottom,True)
     if len(vv)<3:continue
     vv=clip_polygon(vv,2,top,False)
     if len(vv)<3 or np.ptp(vv[:,2])<1e-6:continue
     ff=deepcopy(f);ff['vertices']=vv.tolist();holes={}
     for key,ring in f.get('holes',{}).items():
      ring=clip_polygon(np.asarray(ring,float),2,bottom,True)
      if len(ring)<3:continue
      ring=clip_polygon(ring,2,top,False)
      if len(ring)>=3 and np.ptp(ring[:,2])>1e-6:holes[key]=ring.tolist()
     ff['holes']=holes
    ff['_display_shift']=level*p.get('gap',1.5);split.append(ff)
  fs=split
 if mode in ['cutaway','floor','horizontal']:
  viewlo[2]=z;viewhi[2]=upper
 batches={};outlines=[]
 for f in fs:
  if not f.get('vertices'):continue
  horizontal_face=horizontal(f);a=np.array(f['vertices']);fz=a[:,2].min()
  if mode=='horizontal' and (not horizontal_face or abs(fz-z)>.03):continue
  if mode in ['floor','cutaway'] and horizontal_face and abs(fz-z)>.03:continue
  if mode=='whole' and horizontal_face and abs(fz-hi[2])<.03 and p.get('roof_off',True):continue
  c='#68adc6' if f.get('category')==1 else '#187f80' if str(f['id']).startswith(('v3_candidate','v2_inferred','paper_candidate')) else '#c7d4ce' if horizontal_face else '#c4c5be'
  if p.get('highlight_target') and not horizontal_face and f.get('category')==0 and abs(fz-z)<.03:c='#daa258'
  if mode=='horizontal':c=['#d5e5df','#e7d9bd','#d9deef','#ead2d9'][len(batches)%4]
  if 'display_index' in f:c=PALETTE[(f['display_index']-1)%6]
  polygons=[]
  for tri in triangles(f):
   t=tri.copy()
   if mode in ['floor','cutaway','horizontal']:
    t=clip_polygon(t,2,z-.005,True)
    if len(t)<3:continue
    # A low section exposes the real plan while retaining actual wall bases.
    t=clip_polygon(t,2,z+(upper-z)*(.47 if mode=='cutaway' else 1)+.005,False)
    if len(t)<3:continue
   shift=0
   if p.get('explode'):shift=f.get('_display_shift',0);t[:,2]+=shift
   if mode=='component' and p.get('semantic_offset') and 'display_index' in f:t[:,p.get('offset_axis',0)]+=(f['display_index']-1)*p['semantic_offset']
   polygons.append(t)
  batches.setdefault(c,[]).extend(polygons)
  # Polygon ring outlines, not triangle diagonals.
  for ring in [f['vertices'],*f.get('holes',{}).values()]:
   v=np.asarray(ring,float)
   if mode in ['floor','cutaway','horizontal']:
    v=clip_polygon(v,2,z-.005,True)
    if len(v)<3:continue
    v=clip_polygon(v,2,z+(upper-z)*(.47 if mode=='cutaway' else 1)+.005,False)
    if len(v)<3:continue
   if p.get('explode'):v[:,2]+=shift
   if mode=='component' and p.get('semantic_offset') and 'display_index' in f:v[:,p.get('offset_axis',0)]+=(f['display_index']-1)*p['semantic_offset']
   vv=np.vstack([v,v[0]]);outlines.extend([vv[k:k+2] for k in range(len(vv)-1)])
  if 'display_index' in f:
   pos=np.array(f['vertices']).mean(0);pos[p.get('offset_axis',0)]+=(f['display_index']-1)*p.get('semantic_offset',0);indices=[q['display_index'] for q in fs if 'display_index' in q and np.linalg.norm(np.array(q['vertices']).mean(0)-np.array(f['vertices']).mean(0))<1e-6] if not p.get('semantic_offset') else [f['display_index']]
   if f['display_index']==min(indices):
    original_pos=pos.copy();pos[2]+=f.get('label_z_offset',0)
    if f.get('label_z_offset'):ax.plot(*np.stack([original_pos,pos]).T,c='#526772',lw=.5)
    names=[q.get('display_label',str(q['display_index'])) for q in fs if q.get('display_index') in indices]
    ax.text(*pos,' / '.join(names),fontsize=12,color='#152e3e',zorder=1000,bbox=dict(fc='white',ec=c,alpha=1,pad=1.5))
 polygons=[poly for pp in batches.values() for poly in pp];colors=[c for c,pp in batches.items() for poly in pp]
 if polygons:ax.add_collection3d(Poly3DCollection(polygons,facecolors=colors,edgecolors='none',alpha=.92 if mode!='component' else .72,rasterized=True,zsort='average'))
 if outlines:ax.add_collection3d(Line3DCollection(outlines,colors='#41515b',linewidths=.35,alpha=.7,rasterized=True))
 if p.get('explode'):viewhi[2]+=max(len(levels)-1,0)*p.get('gap',1.5)
 if p.get('semantic_offset'):viewhi[p.get('offset_axis',0)]+=max([f.get('display_index',1) for f in fs])*p['semantic_offset']
 if p.get('bounds') and mode=='whole':viewlo,viewhi=map(np.asarray,p['bounds'])
 span=np.maximum(viewhi-viewlo,1);mid=(viewhi+viewlo)/2;ax.set_xlim(mid[0]-span[0]/2,mid[0]+span[0]/2);ax.set_ylim(mid[1]-span[1]/2,mid[1]+span[1]/2);ax.set_zlim(mid[2]-span[2]/2,mid[2]+span[2]/2);ax.set_box_aspect(span);ax.view_init(elev=p.get('elev',43 if mode=='cutaway' else 29),azim=p.get('azim',-53));ax.set_proj_type('ortho');ax.set_axis_off()
def draw_geometry(ax,p):
 if p['kind']=='component_grid':
  ax.axis('off')
  columns=p.get('columns',2);rows=math.ceil(len(p['faces'])/columns)
  for i,f in enumerate(p['faces']):
   sub=ax.inset_axes([(i%columns)/columns,1-(i//columns+1)/rows,.96/columns,.90/rows],projection='3d');draw3d(sub,{'faces':[f]},dict(kind='surface',mode='component',roof_off=False))
  return
 s=state(p['path']) if 'path' in p else {'faces':p.get('faces',[]),'spaces':[]}
 if p.get('wall_path'):s={**s,'faces':state(p['wall_path']).get('faces',[])}
 if p['kind']=='idf':
  SOURCES.add(rel(p['idf_path']));obj=idf_objects(path(p['idf_path']));fs=[]
  for typ,offset,nidx in [('BUILDINGSURFACE:DETAILED',11,10),('FENESTRATIONSURFACE:DETAILED',9,8)]:
   for r in obj.get(typ,[]):
    try:
     n=int(float(r[nidx]));a=np.asarray(list(map(float,r[offset:offset+3*n]))).reshape(-1,3)
     fs.append({'id':r[0],'category':int(typ.startswith('FENESTRATION')),'vertices':a.tolist(),'holes':{},'normal':[0,0,1] if np.ptp(a[:,2])<.015 else [1,0,0]})
    except (ValueError,IndexError):raise ValueError('Cannot read actual IDF polygon '+r[0])
  # IDF host surfaces retain their gross polygons. Mask their actual saved
  # fenestration polygons for display, avoiding coplanar wall/window z-fighting.
  hosts={f['id']:f for f in fs if f['category']==0};windows={f['id']:f for f in fs if f['category']==1}
  for r in obj.get('FENESTRATIONSURFACE:DETAILED',[]):
   if r[3] in hosts and r[0] in windows:hosts[r[3]]['holes'][r[0]]=windows[r[0]]['vertices']
  s={'faces':fs,'spaces':[]}
 if p['kind'] in ['geom3d','idf','surface']:draw3d(ax,s,p);return
 z,upper=floor(s,p.get('z'));ss=[t for t in spaces(s,p.get('thermal',False)) if abs(t['z0']-z)<.025]
 vals=p.get('values',{});cmap=plt.get_cmap(p.get('cmap','YlOrRd'));norm=Normalize(*p.get('clim',[0,max([abs(v) for v in vals.values()]+[1])]))
 for index,t in enumerate(ss):
  g=shape(t['polygon']);value=vals.get(t['id']);color=cmap(norm(value)) if value is not None else p.get('space_colors',{}).get(t['id'],'#e8edeb')
  patch(ax,g,facecolor=color,edgecolor='#536775',lw=.55,alpha=1,hatch='///' if t['id'] in p.get('uncovered_ids',[]) else p.get('space_hatches',{}).get(t['id']) if value is None else None)
  if p.get('labels'):
   visible=g
   if p.get('crop'):
    from shapely.geometry import box
    a,b,c,d=p['crop'];visible=g.intersection(box(a,c,b,d))
   if not visible.is_empty:
    pt=visible.representative_point();label=p.get('display_ids',{}).get(t['id'],str(index+1));offset=p.get('label_offsets',{}).get(label)
    if value is not None and p.get('value_labels'):
     number=p.get('value_fmt','{:.0f}').format(value);number=number.lstrip('-') if float(number)==0 else number;label+='\n'+number
    kw=dict(fontsize=7,ha='center',va='center',clip_on=True,bbox=dict(facecolor='white',edgecolor='none',alpha=.7,pad=.3))
    if offset:ax.annotate(label,(pt.x,pt.y),xytext=offset,textcoords='offset points',arrowprops=dict(arrowstyle='-',lw=.4,color='#657681'),**kw)
    else:ax.text(pt.x,pt.y,label,**kw)
 if p['kind']=='spatial' and p.get('show_colorbar',True):
  from matplotlib.cm import ScalarMappable
  plt.colorbar(ScalarMappable(norm=norm,cmap=cmap),ax=ax,shrink=.7,label=p.get('unit','kWh'))
 fs=s.get('faces',[])
 for f in fs:
  if not vertical(f) or max(v[2] for v in f['vertices'])<=z+.02 or min(v[2] for v in f['vertices'])>=upper-.02:continue
  c='#5aa9c1' if f['category']==1 else '#187f80' if str(f['id']).startswith(('v3_candidate','v2_inferred','paper_candidate')) else '#47565f';plotlines(ax,wall_line(f),c,1.1 if f['category']==0 else .8)
 if p.get('horizontal'):
  seam_polygons=[]
  for f in fs:
   if horizontal(f) and abs(f['vertices'][0][2]-p.get('horizontal_z',z))<.03:
    v=np.asarray(f['vertices']);holes=[np.asarray(r)[:,:2] for r in f.get('holes',{}).values()];poly=Polygon(v[:,:2],holes).buffer(0);seam_polygons.append(poly);patch(ax,poly,facecolor='#b9d3b6',edgecolor='#729e75',alpha=.28,lw=.8)
  if p.get('classify_seams') and seam_polygons:
   coverage=unary_union(seam_polygons);seams=unary_union([g.boundary for g in seam_polygons]).difference(coverage.boundary.buffer(.001));wallref=state(p['reference']) if p.get('reference') else s;wallbuffer=unary_union(lines(wallref,z,upper)).buffer(.03)
   plotlines(ax,seams.intersection(wallbuffer),'#218c89',1.25);plotlines(ax,seams.difference(wallbuffer),'#9971ad',1.25,':')
 if p.get('reference'):
  ref=state(p['reference']);rr=unary_union(lines(ref,z,upper));pred=unary_union(lines(s,z,upper));obs=unary_union(lines(state(p['observed']),z,upper)) if p.get('observed') else GeometryCollection()
  missing=rr.difference(obs.buffer(.03));hit=missing.intersection(pred.buffer(.03));miss=missing.difference(pred.buffer(.03));false=pred.difference(rr.buffer(.03))
  plotlines(ax,miss,'#d5653b',1.7,'--');plotlines(ax,hit,'#187f80',1.6);plotlines(ax,false,'#b94e91',1.6)
 if p['kind']=='candidate':
  inf=load(p['inference']) if p.get('inference') else {};prep=load(p['prepared']) if p.get('prepared') else inf;chosen=set(inf.get('selected',p.get('selected_ids',[])));probs=inf.get('probabilities',[])
  for c in prep['candidates']:
   if abs(c['z0']-z)>.03:continue
   cid=c['id'];sel=cid in chosen
   if p.get('candidate_ids') is not None and cid not in p['candidate_ids']:continue
   if p.get('only')=='selected' and not sel:continue
   color=p.get('selected_color','#187f80') if sel else '#a2a8ac'
   if sel and p.get('evaluate_reference'):
    seg=LineString([c['a'],c['b']]);truth=unary_union(lines(state(p['evaluate_reference']),c['z0'],c['z1']))
    if seg.intersection(truth.buffer(.03)).length/max(seg.length,1e-9)<.1:color='#b94e91'
   ax.plot([c['a'][0],c['b'][0]],[c['a'][1],c['b'][1]],color=color,lw=1.4,ls='-' if sel else '--')
   if p.get('scores'):
    xy=(np.array(c['a'])+c['b'])/2;prob=probs[cid];ax.text(*xy,f'{cid}: {prob:.2e}' if prob<.001 else f'{cid}: {prob:.3f}',fontsize=6.5,color='#354553',clip_on=True)
 for c in p.get('support_segments',[]):
  ax.plot([c['a'][0],c['b'][0]],[c['a'][1],c['b'][1]],color='#be7835',lw=2)
 if p['kind']=='adjacency':
  ids={t['id']:shape(t['polygon']).centroid for t in ss};edges=s.get('adjacency',[]);mapping={m['prediction']:m['reference'] for m in p.get('matching',[])};ref=state(p['reference_state']) if p.get('reference_state') else None
  refedges={tuple(sorted((e['source'],e['target']))) for e in ref.get('adjacency',[])} if ref else set();mapped=set()
  for index,(key,pt) in enumerate(ids.items()):
   ax.scatter(pt.x,pt.y,s=30,c='#278a88' if not ref or key in mapping else '#b94e91',edgecolors='white',zorder=6)
   ax.annotate(p.get('node_labels',{}).get(key,str(index+1)),(pt.x,pt.y),xytext=(3,3),textcoords='offset points',fontsize=7,zorder=7,clip_on=True)
  for e in edges:
   if e['source'] in ids and e['target'] in ids:
    key=tuple(sorted((mapping.get(e['source'],'?'),mapping.get(e['target'],'?'))));mapped.add(key);c='#218c89' if not ref or key in refedges else '#b94e91';a,b=ids[e['source']],ids[e['target']];ax.plot([a.x,b.x],[a.y,b.y],color=c,lw=1.5,alpha=.8);ax.scatter([a.x,b.x],[a.y,b.y],s=12,c=c,zorder=5)
  if ref:
   rid={t['id']:shape(t['polygon']).centroid for t in spaces(ref) if abs(t['z0']-z)<.025}
   for a,b in refedges-mapped:
    if a in rid and b in rid:ax.plot([rid[a].x,rid[b].x],[rid[a].y,rid[b].y],color='#d5653b',lw=1.3,ls='--')
 if p.get('highlight_segment'):
  a,b=p['highlight_segment'];ax.plot([a[0],b[0]],[a[1],b[1]],color='#d26a38',lw=3,zorder=8,ls=p.get('highlight_style','-'))
 ax.set_aspect('equal');ax.set_axis_off()
 if 'crop' in p:ax.set_xlim(p['crop'][0],p['crop'][1]);ax.set_ylim(p['crop'][2],p['crop'][3])
 else:
  lo,hi=bounds(state(p.get('bounds_path',p.get('path')))) if p.get('path') else bounds(s);margin=max(hi[:2]-lo[:2])*.04;ax.set_xlim(lo[0]-margin,hi[0]+margin);ax.set_ylim(lo[1]-margin,hi[1]+margin)
 if p.get('locator'):
  from matplotlib.patches import Rectangle
  a,b,c,d=p['locator'];ax.add_patch(Rectangle((a,c),b-a,d-c,fill=False,ec='#bb563d',lw=1.2,ls='--'));ax.text(a,d,'detail',fontsize=7,color='#bb563d',va='bottom')
 if p.get('candidate_locator'):
  a,b=np.asarray(p['candidate_locator']);mid=(a+b)/2;ax.scatter(*mid,s=140,facecolors='none',edgecolors='#b85b34',lw=1.1,zorder=10);ax.annotate(p.get('locator_label','candidate location'),mid,xytext=(6,6),textcoords='offset points',fontsize=6.5,color='#9f492f')
 xx=ax.get_xlim();yy=ax.get_ylim();span=xx[1]-xx[0];target=span*.18;power=10**math.floor(math.log10(max(target,1e-9)));length=max([a*power for a in [1,2,5] if a*power<=target]+[power/2]);x=xx[0]+span*.05;y=yy[0]+(yy[1]-yy[0])*.025;ax.plot([x,x+length],[y,y],c='#263640',lw=2);ax.text(x+length/2,y,f'{length:g} m',ha='center',va='bottom',fontsize=7,bbox=dict(facecolor='white',edgecolor='none',alpha=.8,pad=.3))
