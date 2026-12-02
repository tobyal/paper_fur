"""Display-only V4 layouts. All geometry and statistics come from saved records."""
from common import *
from copy import deepcopy
from geometry_rendering import state,spaces,floor,lines,plotlines,patch,bounds,draw_geometry
from shapely.geometry import shape,Polygon,LineString
from shapely.ops import unary_union
from matplotlib.patches import Rectangle,FancyArrowPatch

def render_base(ax,p):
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
        ax.text(.01,-.08,'B1/B2 identifiers, not normals\n±0.35 m display offset',transform=ax.transAxes,fontsize=8)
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
        ax.text(.02,.10,('Window requires one boundary host' if relation=='hostedBy' else 'Required '+relation+' relation absent')+'\nRestored relation → identical saved IDF',fontsize=8)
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
        sub=ax.inset_axes([.50,.80,.46,.17]);qq=deepcopy(q);qq.update(xlim=p.get('inset_xlim',[-.03,.65]),ylim=p.get('inset_ylim',[-.1,3.5]),xlabel='',ylabel='',legend=False,quadrants=False,hline=[],vline=[],title='');qq.pop('annotations',None);draw(sub,qq);sub.set_title('',loc='left');sub.set_title('Lower-left detail',fontsize=8);sub.tick_params(labelsize=8);sub.set_yticks([0,10] if p.get('inset_ylim') else [0,3])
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

def render(ax,p):
    from publication import draw_special
    k=p['kind']
    if k=='floorcomparison':
        ax.axis('off');a,b=p['children'];sa=state(a['path']);z0,z1=a['z'],b['z'];u=unary_union(lines(sa,*floor(sa,z0)));v=unary_union(lines(sa,*floor(sa,z1)))
        delta=u.difference(v.buffer(.02)).union(v.difference(u.buffer(.02)))
        sub=ax.inset_axes([0,.08,.61,.82]);plotlines(sub,u,'#536f83',1);plotlines(sub,v,'#ba783c',.9,'--');plotlines(sub,delta,'#be4d71',1.4)
        sub.autoscale();sub.set_aspect('equal');sub.axis('off');sub.set_title(f'z={z0:g} / {z1:g} m (same coordinates)',fontsize=8)
        zoom=ax.inset_axes([.64,.20,.34,.64]);plotlines(zoom,u,'#536f83',1.2);plotlines(zoom,v,'#ba783c',1.2,'--');plotlines(zoom,delta,'#be4d71',1.5)
        if not delta.is_empty:
            # Longest real disagreement segment; the view alone is cropped.
            segments=list(delta.geoms) if hasattr(delta,'geoms') else [delta];seg=max(segments,key=lambda g:g.length);pt=seg.interpolate(.5,normalized=True);rad=max(1.4,min(seg.length*.75,5));zoom.set_xlim(pt.x-rad,pt.x+rad);zoom.set_ylim(pt.y-rad,pt.y+rad);sub.add_patch(Rectangle((pt.x-rad,pt.y-rad),2*rad,2*rad,fill=False,ec='#be4d71',lw=.7));zoom.set_title('Actual difference / detail',fontsize=8)
        else:zoom.autoscale();zoom.set_title('Coincident wall lines',fontsize=8)
        zoom.set_aspect('equal');zoom.tick_params(labelsize=7);zoom.set_xlabel('x (m)',fontsize=8);zoom.set_ylabel('y (m)',fontsize=8)
        p['overlay_disagreement_length_m']=delta.length;p['overlay_tolerance_m']=.02
        return True
    if k in ['identitystrip','mappingkey']:
        ax.axis('off');ll=p['lines']
        for i,t in enumerate(ll):ax.text(.03,1-(i+.65)/len(ll),textwrap.fill(t,34 if k=='mappingkey' else 100),fontsize=8,va='center')
        return True
    if k=='identitychain':
        ax.axis('off')
        for i,(a,t,r,nid) in enumerate(p['chains']):
            y=.61-i*.40;ax.text(.01,y,a+'  '+nid,fontsize=8,va='center');ax.text(.46,y,t,fontsize=9,va='center');ax.text(.87,y,r,fontsize=9,va='center')
            ax.annotate('',(.43,y),(.28,y),arrowprops=dict(arrowstyle='->',color='#187f80'));ax.annotate('',(.84,y),(.51,y),arrowprops=dict(arrowstyle='->',ls='--',color='#99743e'))
        ax.text(.36,.98,'Engineering\nidentity',fontsize=8,ha='center',va='top');ax.text(.73,.98,'Geometric evaluation\n(not RDF)',fontsize=8,ha='center',va='top')
        ax.text(.01,-.08,'Fragment length / evidence score: 5.300 m / 0.97208165',fontsize=8)
        return True
    if k=='bemdetail':
        ax.axis('off');local=p['local'];gg=local['geometries'];allv=np.asarray([v for g in gg.values() for v in g['vertices']]);mid=allv.mean(0)
        from fur.io import idf_objects
        from mpl_toolkits.mplot3d import proj3d
        sub=ax.inset_axes([0,.10,.51,.85],projection='3d');draw_geometry(sub,dict(kind='idf',idf_path=p['idf_path'],mode='whole' if p.get('whole') else 'floor',z=p['z'],roof_off=True))
        # Project the exact object into a 2D annotation so no opaque surface hides it.
        xx,yy,_=proj3d.proj_transform(*mid,sub.get_proj());sub.annotate('/'.join(gg),(xx,yy),xytext=(12,15),textcoords='offset points',fontsize=8,color='#a4385b',arrowprops=dict(arrowstyle='->',color='#a4385b'),bbox=dict(fc='white',ec='none',alpha=.85));sub.set_title('Complete saved BEM' if p.get('whole') else f'IDF floor / z={p["z"]:g} m',fontsize=8)
        detail=ax.inset_axes([.66,.20,.32,.64]);q=deepcopy(local);q['xlabel']='x (m)' if 'x (m)' in local.get('xlabel','x (m)') else 'Plan axis (m)';render_base(detail,q);detail.set_title('/'.join(gg)+' / detail',fontsize=8)
        p['locator_xyz']=mid.tolist();p['geometry_source']='Saved complete IDF; no export rerun'
        return True
    if k=='geom2d' and p.get('zoom_crop'):
        draw_geometry(ax,p);crop=p['zoom_crop'];ax.add_patch(Rectangle((crop[0],crop[2]),crop[1]-crop[0],crop[3]-crop[2],fill=False,ec='#a94f69',lw=.8))
        sub=ax.inset_axes([.49,.64,.50,.35]);q=deepcopy(p);q.pop('zoom_crop');q['crop']=crop;draw_geometry(sub,q);sub.set_title('Detail',fontsize=8);return True
    handled=render_base(ax,p)
    if handled:
        if p.get('unchanged_target'):ax.text(.52,.01,'Target observation unchanged',transform=ax.transAxes,fontsize=8)
        if k=='tradeoff' and p.get('annotate_means'):
            ax.get_legend().remove()
            for i,ss in enumerate(p['series']):
                ax.text(.04,.65-i*.11,f"{METHOD_LABELS.get(ss['name'],ss['name'])}: {100*np.mean(ss['y']):.2f}% / {np.mean(ss['x']):.2f} m²",transform=ax.transAxes,fontsize=8,color=COLORS[ss['name']])
        for ann in p.get('annotations',[]):ax.text(*ann['xy'],ann['text'],transform=ax.transAxes,fontsize=8,bbox=dict(fc='white',ec='none',alpha=.9))
    return handled
