"""Display-only V4 layouts. All geometry and statistics come from saved records."""
from common import *
from copy import deepcopy
from geometry_rendering import state,spaces,floor,lines,plotlines,patch,bounds,draw_geometry
from shapely.geometry import shape,Polygon,LineString
from shapely.ops import unary_union
from matplotlib.patches import Rectangle,FancyArrowPatch

def render(ax,p):
    k=p['kind']
    if k=='alternatives':
        from publication import draw_special
        ax.axis('off')
        for q,rect in zip(p['children'],[[0,.15,.35,.7],[.53,.53,.43,.40],[.53,.02,.43,.40]]):
            sub=ax.inset_axes(rect,projection='3d' if q['kind']=='geom3d' else None);draw_special(sub,q);sub.set_title(q['short_title'],fontsize=8,pad=2)
        for y in [.75,.23]:ax.annotate('',(.52,y),(.35,.5),arrowprops=dict(arrowstyle='->',lw=1.2,color='#657c84'))
        return True
    if k=='facets':
        from publication import draw_special
        ax.axis('off');cols=p.get('facet_cols',2);rows=math.ceil(len(p['children'])/cols)
        for i,q in enumerate(p['children']):
            q=deepcopy(q);sub=ax.inset_axes([(i%cols)/cols+.015,1-(i//cols+1)/rows+.07,.95/cols,.81/rows],projection='3d' if q['kind'] in ['geom3d','surface','idf'] else None)
            draw_special(sub,q);sub.set_title(q.get('short_title',q['title']),fontsize=8,pad=2)
        return True
    if k=='intervention':
        ax.axis('off');s=state(p['path']);ref=state(p.get('retained_path',p['path']))
        for i,z in enumerate([9.,13.5]):
            sub=ax.inset_axes([i*.51,.05,.47,.84]);q=dict(kind='geom2d',path=p['path'],z=z,horizontal=i==1)
            if p.get('crop'):q['crop']=p['crop']
            draw_geometry(sub,q)
            removed=unary_union(lines(ref,z,z+4.5)).difference(unary_union(lines(s,z,z+4.5)).buffer(.02))
            plotlines(sub,removed,'#ba5266',1.3,'--')
            sub.set_title(('Remote / z=9 m','Target / z=13.5 m')[i],fontsize=8)
        return True
    if k=='elevation':
        gg=p['geometries'];keys=p.get('keys',['I1','F1','W1']);col={'I1':'#c4c9cb','B1':'#bd7e31','B2':'#7766a6','F1':'#187f80','W1':'#4c9ec3'}
        for key in keys:
            g=gg[key];v=np.asarray(g.get('vertices',g.get('canonical_geometry')));axis=int(np.argmax(np.ptp(v[:,:2],axis=0)));poly=Polygon(v[:,[axis,2]])
            patch(ax,poly,facecolor=col.get(key,'#4c9ec3' if key.startswith('W') else '#d0d9d6'),edgecolor='#536873',lw=.8,alpha=.85)
            xy=poly.representative_point();xx,yy=xy.x,xy.y
            if key.startswith('B'):xx=poly.bounds[0]+.18*(poly.bounds[2]-poly.bounds[0]);yy=poly.bounds[3]-.10*(poly.bounds[3]-poly.bounds[1])
            ax.text(xx,yy,key,fontsize=9,ha='center',va='center',bbox=dict(fc='white',ec='none',pad=1))
        ax.autoscale();ax.margins(.06);ax.set_aspect('equal');ax.set_xlabel(p.get('xlabel','x (m); all objects at y = 43.2 m'));ax.set_ylabel('z (m)');ax.grid(alpha=.12)
        return True
    if k=='interfaceplan':
        a=p['record'];q=dict(kind='geom2d',path=a['state_path'],z=13.5,crop=[23,40,36,51],labels=False)
        draw_geometry(ax,q);ss=spaces(state(a['state_path']))
        for tag in ['A1','A2']:
            nid=next(r['actual_id'].split(':',1)[1] for r in a['mapping'] if r['display_id']==tag)
            s=next(x for x in ss if x['id']==nid);g=shape(s['polygon']);patch(ax,g,facecolor={'A1':'#d5e8df','A2':'#e7d5bd'}[tag],edgecolor='#788c91',alpha=.6)
            # Label within the visible intersection, retaining the actual polygon.
            from shapely.geometry import box
            qg=g.intersection(box(23,36,40,51));pt=qg.representative_point();ax.text(pt.x,pt.y,tag+' / '+tag.replace('A','T'),ha='center',fontsize=8)
        for key,dy,c in [('B1',.35,'#bd7e31'),('B2',-.35,'#7766a6')]:
            v=np.asarray(a['geometries'][key]['vertices']);x0,x1=v[:,0].min(),v[:,0].max();start,end=((x0,x1) if key=='B1' else (x1,x0))
            ax.annotate('',(end,43.2+dy),(start,43.2+dy),arrowprops=dict(arrowstyle='->',color=c,lw=1.2));ax.text(x1+.3,43.2+dy*2,key,color=c,fontsize=8)
        ax.plot([26.352,36],[43.2,43.2],color='#3c5768',lw=1.3);ax.text(24,43.2,'I1',fontsize=8)
        ax.text(.01,-.04,'B1/B2 arrows: ±0.35 m display offset',transform=ax.transAxes,fontsize=8)
        return True
    if k=='evidencecontext':
        r=p['record'];c=r['geometry'];obs=r['B_observations'];ax.axis('off')
        coords=np.array([v for o in obs for v in o['geometry']['vertices']]);lo=coords[:,:2].min(0);hi=coords[:,:2].max(0)
        for i,z in enumerate([c['z0']-4.5,c['z0']]):
            sub=ax.inset_axes([i*.51,.09,.46,.8]);s=state(r['job']['path']);plotlines(sub,unary_union(lines(s,z,z+4.5)),'#d4d9db',.55)
            for j,o in enumerate(obs):
                v=np.array(o['geometry']['vertices']);base=v[:,2].min()
                if abs(base-z)>.02:continue
                points=np.unique(v[:,:2],axis=0)
                if len(points)==2:sub.plot(*points.T,c='#bb7a36' if i==0 else '#536f83',lw=1.6)
            sub.plot(*np.array([c['a'],c['b']]).T,c='#187f80',lw=2,ls='--' if i==0 else '-')
            sub.set_xlim(lo[0]-1,hi[0]+1);sub.set_ylim(lo[1]-1,hi[1]+1);sub.set_aspect('equal');sub.axis('off');sub.set_title(f'z = {z:g} m',fontsize=8)
        return True
    if k=='operation':
        rec=p['record'];ax.axis('off');relation=rec['deleted'][1]
        texts=['Original\n'+relation,'Relation\nremoved','Export\nrejected','Restored\nIDF equal']
        for i,t in enumerate(texts):
            x=.02+i*.25;ax.add_patch(Rectangle((x,.4),.21,.35,fc=['#dcebe7','#f1dfd4','#f1d7dd','#dcebe7'][i],ec='#71848c',lw=.7));ax.text(x+.105,.575,t,ha='center',va='center',fontsize=8)
            if i<3:ax.annotate('',(x+.248,.575),(x+.211,.575),arrowprops=dict(arrowstyle='->',color='#637780',lw=1))
        ax.text(.02,.12,'Recorded deletion and restoration\nSame saved IDF after restoration',fontsize=8)
        return True
    if k=='tradeoff':
        for s in p['series']:
            c=COLORS[s['name']];x=np.array(s['x']);y=np.array(s['y']);ax.scatter(x,y,s=15,color=c,alpha=.45);ax.scatter(x.mean(),y.mean(),marker='D',s=46,color=c,edgecolor='white',zorder=5,label=METHOD_LABELS.get(s['name'],s['name']))
        ax.set_xlabel('False-added wall area (m²)');ax.set_ylabel('Missing-wall recall');ax.set_ylim(-.03,1.07);ax.grid(alpha=.15);ax.legend(fontsize=8,frameon=False)
        return True
    if k=='sufficiency':
        q=deepcopy(p);q['kind']='scatter';draw(ax,q)
        for text in ax.texts:
            if text.get_text()=='Neither':text.set_y(22)
        sub=ax.inset_axes([.50,.81,.46,.15]);qq=deepcopy(q);qq.update(xlim=[-.03,.65],ylim=[-.1,3.5],xlabel='',ylabel='',legend=False,quadrants=False,hline=[],vline=[],title='');qq.pop('annotations',None);draw(sub,qq);sub.set_title('',loc='left');sub.set_title('Lower-left detail',fontsize=8);sub.tick_params(labelsize=8);sub.set_yticks([0,3])
        from collections import Counter
        for s in p['series']:
            for (x,y),count in Counter(zip(s['x'],s['y'])).items():
                if count>1:ax.annotate(str(count),(x,y),xytext=(3,3),textcoords='offset points',fontsize=8,color=s['color'])
        return True
    if k=='strata':
        colors=['#268c83','#a2bfba','#daa164','#bb6070'];yy=np.arange(len(p['rows']))
        left=np.zeros(len(yy))
        for j in range(4):
            val=np.array([r['counts'][j] for r in p['rows']]);ax.barh(yy,val,left=left,color=colors[j],height=.65)
            for i,v in enumerate(val):
                if v:ax.text(left[i]+v/2,i,str(v),ha='center',va='center',fontsize=8)
            left+=val
        ax.set_yticks(yy,[r['label'] for r in p['rows']]);ax.invert_yaxis();ax.set_xlim(0,24);ax.set_xticks([0,8,16,24]);ax.set_xlabel('Records per stratum (n = 24)');return True
    if k=='operating':
        ax.axis('off');cols=['Uniform','Differential'];rows=p['rows']
        for i,name in enumerate(cols):ax.text(.41+i*.38,.93,name,ha='center',fontweight='semibold',fontsize=8.5)
        for j,row in enumerate(rows):
            y=.77-j*.17;ax.text(.01,y,row[0],fontsize=8);ax.text(.41,y,row[1],ha='center',fontsize=8);ax.text(.79,y,row[2],ha='center',fontsize=8)
        return True
    return False
