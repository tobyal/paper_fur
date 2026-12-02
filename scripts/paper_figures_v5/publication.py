"""Vector publication layouts at explicit final dimensions (millimetres)."""
from common import *
from matplotlib.patches import FancyArrowPatch,Rectangle,FancyBboxPatch
from matplotlib.lines import Line2D
from copy import deepcopy
import string

def publication_style():
    style()
    plt.rcParams.update({'font.size':8.2,'axes.labelsize':8.2,'axes.titlesize':8.5,
        'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,'lines.linewidth':1.1,
        'figure.constrained_layout.h_pad':.06,'figure.constrained_layout.w_pad':.04})

def label(name):return METHOD_LABELS.get(name,name)

def semantic_graph(ax,p):
    """Draw real RDF edges in role columns. Positions change, semantics do not."""
    from knowledge_rendering import dtype
    g=p['graph'];nodes=g['nodes'];SOURCES.update(g[k] for k in ['graph_path','rdf_path','geometry_registry'] if k in g)
    def rank(n):
        t=dtype(n);nid=n['id']
        if n.get('evidenceRole')=='A' or nid.startswith('actual:'):return 0
        if t in ['ObservedWall','InferredWall','Face','Window','EvidenceOrigin']:return 0
        if 'Assertion' in t and n.get('evidenceRole')!='B':return 1
        if t in ['ArchitecturalSpace','Storey','Building']:return 2
        if t in ['Space','Boundary']:return 3
        if t in ['SharedInterface','KnowledgeGoal']:return 4
        return 2 if n.get('evidenceRole')=='B' else 1
    groups={}
    for n in nodes:groups.setdefault(rank(n),[]).append(n)
    columns=sorted(groups);pos={}
    for ci,k in enumerate(columns):
        for ri,n in enumerate(groups[k]):pos[n['id']]=(ci/max(len(columns)-1,1),1-(ri+.5)/len(groups[k]))
    if p.get('positions'):pos.update({k:tuple(v) for k,v in p['positions'].items()})
    names={'KnowledgeAssertion':'Wall assertion','EvidenceAssertion':'Decision record','EvidenceGroup':'Validation group',
        'ApplicabilityCondition':'Applicability','EvidenceValidation':'Verification','ArchitecturalSpace':'Arch. space',
        'SharedInterface':'Interface','KnowledgeGoal':'Task','EvidenceOrigin':'Evidence origin','Observation':'Observation','InferredWall':'Recovered wall',
        'ObservedWall':'Observed wall','Space':'Thermal zone','Boundary':'Boundary'}
    grouped={}
    for e in g['edges']:grouped.setdefault((e['source'],e['target']),[]).append(e['relation'])
    predicate_key={r:str(i+1) for i,r in enumerate(sorted({e['relation'] for e in g['edges']}))} if p.get('predicate_key') else {}
    text_objects={}
    for i,n in enumerate(nodes):
        t=dtype(n);x,y=pos[n['id']];idx=n.get('display_id',str(i+1));name=n.get('display_name',names.get(t,t))
        role=n.get('evidenceRole');name='Post-hoc evidence' if role=='B' and t=='EvidenceAssertion' else name;name+=f' ({role})' if role else ''
        color=n.get('display_color','#e2ebe8' if n['kind']=='Entity' else '#f1dfbd' if 'Assertion' in t else '#e4dfee')
        if n.get('display_color'):
            from matplotlib.colors import to_rgb,to_hex
            color=to_hex(.6+.4*np.array(to_rgb(color)))
        name=textwrap.fill(name,p.get('node_wrap',14),break_long_words=False)
        text_objects[n['id']]=ax.text(x,y,name+'\n'+idx,ha='center',va='center',fontsize=8,
            bbox=dict(boxstyle='round,pad=.3',fc=color,ec='#607883',lw=.6),zorder=3)
    ax.set_xlim(min(-.18,min(v[0] for v in pos.values())-.18),max(1.18,max(v[0] for v in pos.values())+.18));ax.set_ylim(-.32 if min(v[1] for v in pos.values())<0 else -.12,1.12);ax.axis('off')
    ax.figure.canvas.draw()
    entries=[]
    for (a,b),relations in grouped.items():
        deleted=p.get('deleted_edge')
        split=deleted and deleted[0]==a and deleted[2]==b and deleted[1] in relations and len(relations)>1
        if split:
            entries.extend([(a,b,[r for r in relations if r!=deleted[1]],-.18),(a,b,[deleted[1]],.18)])
        else:entries.append((a,b,relations,None))
    for edge_i,(a,b,relations,curve_override) in enumerate(entries):
        x,y=pos[a];u,v=pos[b];deleted=p.get('deleted_edge');removed=deleted and deleted[0]==a and deleted[2]==b and deleted[1] in relations
        color='#b64d69' if removed else '#596e77';curvature=curve_override if curve_override is not None else .15 if (b,a) in grouped else .04
        arrow=FancyArrowPatch((x,y),(u,v),arrowstyle='-|>',mutation_scale=9,lw=.7,
            color=color,linestyle='--' if removed else '-',shrinkA=2,shrinkB=2,
            patchA=text_objects[a].get_bbox_patch(),patchB=text_objects[b].get_bbox_patch(),connectionstyle=f'arc3,rad={curvature}')
        ax.add_patch(arrow)
        text=','.join(predicate_key[r] for r in relations) if predicate_key else '\n'.join(p.get('relation_aliases',{}).get(r,r) for r in relations)
        if p.get('edge_labels',True):
            # Full predicate names remain in plot data; wrapping does not change them.
            verts=arrow.get_path().vertices;t=p.get('edge_label_fraction',.5);mid=(1-t)**2*verts[0]+2*t*(1-t)*verts[1]+t*t*verts[2]
            if (b,a) in grouped or curve_override is not None:
                if abs(x-u)>abs(y-v):mid[1]+=.05*np.sign(mid[1]-(y+v)/2)
                else:mid[0]+=.07*np.sign(mid[0]-(x+u)/2)
            elif abs(x-u)<.1:mid[0]+=.10
            else:mid[1]+=.055
            ax.text(*mid,text,
                ha='center',va='center',fontsize=8,color=color,bbox=dict(fc='white',ec='none',pad=.25),zorder=2)
    # Query-resolved geometry is a separate panel in V4. Never cover a node
    # with a fixed inset; query fields and later geometry resolution differ.
    if predicate_key:
        ax.set_ylim(-.32,1.12)
        columns=p.get('predicate_key_cols',3)
        for i,(name,number) in enumerate(predicate_key.items()):ax.text((i%columns)/columns+.02,-.06-(i//columns)*.11,number+' '+name,transform=ax.transAxes,fontsize=8,ha='left')
        p['predicate_key_mapping']=predicate_key
    p['display_graph_layout']={'kind':'semantic role columns; explicit real RDF predicates','positions':pos}

def flow(ax,p):
    ax.axis('off');nodes=p['nodes'];positions={}
    for n in nodes:
        x,y,w,h=n['box'];positions[n['id']]=(x,y,w,h)
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.01,rounding_size=.015',fc=n.get('color','#e4eeea'),ec='#6a8089',lw=.7))
        ax.text(x+w/2,y+h/2,n['text'],ha='center',va='center',fontsize=8.5)
    for e in p.get('edges',[]):
        a,b=e[:2];xa,ya,wa,ha=positions[a];xb,yb,wb,hb=positions[b]
        if abs(yb-ya)>.08:start=(xa+wa/2,ya if yb<ya else ya+ha);end=(xb+wb/2,yb+hb if yb<ya else yb)
        else:
            start=(xa+wa if xb>xa else xa,ya+ha/2);end=(xb if xb>xa else xb+wb,yb+hb/2)
        ax.annotate('',end,start,arrowprops=dict(arrowstyle='-|>',color='#617981',lw=1.1,connectionstyle='arc3,rad='+str(e[3] if len(e)>3 else 0)))
        if len(e)>2:
            point=e[4] if len(e)>4 else [(start[0]+end[0])/2,(start[1]+end[1])/2+.03]
            ax.text(*point,e[2],ha='center',fontsize=8)
    ax.set_xlim(-.03,1.03);ax.set_ylim(-.03,1.03)

def draw_special(ax,p):
    k=p['kind']
    from renderers import render
    if render(ax,p):return
    if k=='agreement':
        from collections import Counter
        maximum=max(v for s in p['series'] for key in ['x','y'] for v in s[key])*1.05
        for s in p['series']:
            ax.scatter(s['x'],s['y'],color=s['color'],marker=s['marker'],s=24,alpha=.8)
            for (x,y),count in Counter(zip(s['x'],s['y'])).items():
                if count>1:ax.annotate(str(count),(x,y),xytext=(4,4),textcoords='offset points',fontsize=8,color=s['color'])
        ax.plot([0,maximum],[0,maximum],ls='--',color='#8c979a',lw=.8);ax.set_xlim(0,maximum);ax.set_ylim(0,maximum);ax.set_aspect('equal');ax.set_xlabel(p['xlabel']);ax.set_ylabel(p['ylabel']);ax.grid(alpha=.15)
        inset=ax.inset_axes([.17,.60,.43,.28]);inset.axhline(0,color='#87999d',lw=.7)
        for s in p['series']:inset.scatter(s['x'],np.array(s['y'])-s['x'],color=s['color'],marker=s['marker'],s=10)
        inset.set_title('Residual (MWh)',fontsize=8);inset.tick_params(labelsize=8);return
    if k=='graph':semantic_graph(ax,p);return
    if k=='flow':flow(ax,p);return
    if k=='spacepair':
        from geometry_rendering import draw_geometry
        ax.axis('off')
        for i,key in enumerate(['architectural_panel','thermal_panel']):
            sub=ax.inset_axes([i*.51,.02,.48,.86]);draw_geometry(sub,p[key]);sub.set_title(['Architecture','Thermal zones'][i],fontsize=8)
        return
    if k=='atomic':
        from geometry_rendering import patch,plotlines
        from shapely.geometry import shape
        a=p['arrangement']
        for i,cell in enumerate(a['cells']):
            g=shape(cell['polygon'] if isinstance(cell,dict) and 'polygon' in cell else cell)
            shared={e[q] for e in p.get('shared_edges',[]) for q in ['a','b']}
            patch(ax,g,facecolor=('#d4e4ed' if i==min(shared) else '#e8d7bc') if i in shared else '#ecf0ed',edgecolor='#a1adae',lw=.45)
            if i in shared:
                pt=g.representative_point();ax.text(pt.x,pt.y,'Cell '+str(i),ha='center',fontsize=8)
        for c in p.get('candidates',[]):
            ax.plot([c['a'][0],c['b'][0]],[c['a'][1],c['b'][1]],color='#b46591' if c['id'] in p.get('changed',[]) else '#a5b1b3',lw=1.5 if c['id'] in p.get('changed',[]) else .6)
        ax.set_aspect('equal');ax.autoscale();ax.axis('off')
        if p.get('crop'):ax.set_xlim(*p['crop'][:2]);ax.set_ylim(*p['crop'][2:])
        return
    if k=='values':
        ax.axis('off');rr=p['rows'];n=len(rr)
        for i,r in enumerate(rr):
            y=1-(i+.6)/(n+.4)
            ax.text(.02,y,textwrap.fill(r[0],p.get('key_wrap',27)),ha='left',va='center',fontsize=8)
            ax.text(.98,y,textwrap.fill(str(r[1]),p.get('value_wrap',27)),ha='right',va='center',fontsize=8,color='#187f80',fontweight='semibold')
            if i<n-1:ax.axhline(y-.42/(n+.4),color='#e2e6e5',lw=.5)
        ax.set_xlim(0,1);ax.set_ylim(0,1);return
    if k=='key':
        ax.axis('off')
        for i,t in enumerate(p['lines']):ax.text(.03,1-(i+.7)/len(p['lines']),textwrap.fill(t,23),fontsize=8,va='center')
        return
    if k=='sourcecoverage':
        labels=p['labels'];yy=np.arange(len(labels))
        for i,s in enumerate(p['series']):
            x=np.asarray(s['y']);offset=(i-.5)*.28;c=['#516a89','#bb7839'][i]
            ax.scatter(x,yy+offset,c=c,s=24,label=s['name'],marker=['o','D'][i],zorder=3)
            for row,pts in enumerate(s.get('points',[])):ax.scatter(pts,np.full(len(pts),row+offset),color=c,alpha=.2,s=10)
        ax.set_yticks(yy,labels);ax.invert_yaxis();ax.set_xlim(*p.get('xlim',[0,1.05]));ax.set_xlabel(p['xlabel']);ax.grid(axis='x');ax.legend(frameon=False,ncols=2)
        for i,t in enumerate(p.get('key_values',[])):ax.text(.03,.12-i*.09,t,transform=ax.transAxes,fontsize=8,bbox=dict(fc='white',ec='none',alpha=.9,pad=.2))
        if p.get('mean_labels'):
            ax.legend(frameon=False,ncols=2,loc='center right',bbox_to_anchor=(1,.21))
            for t,x,y in p['mean_labels']:ax.text(x,y,t,fontsize=8,ha='left',va='center')
        return
    # Use the inherited scientific renderers, with consistent method aliases.
    q=deepcopy(p)
    for s in q.get('series',[]):
        s['color']=s.get('color',COLORS.get(s['name']));s['name']=label(s['name'])
        if s.get('color') is None:s.pop('color')
    if k=='transition':q['xlim']=[0,48]
    draw(ax,q)
    if k=='scatter' and p.get('count_duplicates'):
        from collections import Counter
        for s in q['series']:
            for (x,y),count in Counter(zip(s['x'],s['y'])).items():
                if count>1:ax.annotate(str(count),(x,y),xytext=(4,4),textcoords='offset points',fontsize=8,color=s.get('color','#596d76'))
    if k=='paired' and p.get('diagonal'):
        lo=max(ax.get_xlim()[0],ax.get_ylim()[0]);hi=min(ax.get_xlim()[1],ax.get_ylim()[1]);ax.plot([lo,hi],[lo,hi],ls='--',c='#89949a',lw=.7,zorder=0)
    if p.get('integer_months'):ax.set_xticks([1,3,5,7,9,12])
    for annotation in p.get('annotations',[]):ax.text(*annotation['xy'],annotation['text'],transform=ax.transAxes,fontsize=8,va='bottom',bbox=dict(fc='white',ec='none',alpha=.9))
    ax.set_title('')
    ax.set_title('',loc='left')
    # Avoid annotations silently dropping below publication text size.
    for text in ax.texts:
        if text.get_fontsize()<8:text.set_fontsize(8)
    if ax.get_legend():
        for t in ax.get_legend().get_texts():t.set_fontsize(8)

def panel_axis(fig,slot,p):return fig.add_subplot(slot,projection='3d' if p['kind'] in ['geom3d','surface','idf'] else None)

def save_figure(spec):
    publication_style();fid=spec['figure_id'];panels=spec['panels'];n=len(panels)
    if all('slot' in p for p in panels):panels.sort(key=lambda p:(p['slot'][0],p['slot'][1]))
    cols=spec.get('cols',2);rows=spec.get('rows',math.ceil(n/cols))
    width=spec.get('width_mm',180);height=spec.get('height_mm',rows*60+9)
    fig=plt.figure(figsize=(width/25.4,height/25.4),layout='constrained')
    gs=fig.add_gridspec(rows,cols,height_ratios=spec.get('height_ratios'),width_ratios=spec.get('width_ratios'))
    axes=[]
    for i,p in enumerate(panels):
        if p.get('slot'):
            row,col,rs,cs=p['slot'];slot=gs[row:row+rs,col:col+cs]
        else:slot=gs[i//cols,i%cols]
        ax=panel_axis(fig,slot,p);draw_special(ax,p);axes.append(ax)
        title=p.get('short_title',p['title']);letter=string.ascii_lowercase[i] if i<26 else str(i+1)
        ax.set_title(f'({letter}) {title}',loc='left',fontsize=8.5,pad=7,fontweight='semibold')
        if p.get('row_label'):ax.text(-.05,.5,p['row_label'],transform=ax.transAxes,rotation=90,va='center',ha='right',fontsize=8.5)
    handles=[]
    for color,ls,t in spec.get('custom_legend',[]):handles.append(Line2D([],[],color=color,ls=ls,label=t))
    if spec.get('merged_legend'):
        from matplotlib.patches import Patch
        handles.append(Patch(fc='#e6e6e6',hatch='///',label='Merged space'))
    if spec.get('transition_legend'):
        from matplotlib.patches import Patch
        for c,t in zip(['#268c83','#a2bfba','#daa164','#bb6070'],['I→S','S→S','I→I','S→I']):handles.append(Patch(fc=c,label=t))
    if spec.get('method_legend'):
        for m in spec['method_legend']:handles.append(Line2D([],[],color=COLORS[m],marker=None if spec.get('building_legend') else METHOD_MARKERS.get(label(m),'o'),ls='-',label=label(m),ms=4))
    if spec.get('building_legend'):
        for name,marker in zip(['1196','2193','5914'],['o','s','^']):handles.append(Line2D([],[],color='#647981',marker=marker,ls='',label=name,ms=4))
    if spec.get('geometry_legend'):
        for color,ls,t in [('#47565f','-','Observed'),('#187f80','-','Recovered'),('#d5653b','--','Missing'),('#b94e91','-','False added')]:handles.append(Line2D([],[],color=color,ls=ls,label=t))
    if spec.get('adjacency_legend'):
        for color,ls,t in [('#218c89','-','Correct edge'),('#d5653b','--','Missing reference adjacency'),('#b94e91','-','False edge')]:handles.append(Line2D([],[],color=color,ls=ls,label=t))
    if spec.get('remote_support_legend'):handles.append(Line2D([],[],color='#be7835',ls='-',label='Remote support overlap'))
    if spec.get('status_legend'):
        from matplotlib.patches import Patch
        for color,text in [('#67a5a3','Completed'),('#be665d','Conversion failed'),('#dbac65','Runtime limit'),('#e6e9eb','Not reached')]:handles.append(Patch(fc=color,label=text))
    if handles:fig.legend(handles=handles,loc='outside lower center',ncols=min(len(handles),4),frameon=False,fontsize=8)
    if spec.get('spatial_colorbars'):
        from matplotlib.cm import ScalarMappable
        for group in spec['spatial_colorbars']:
            fig.colorbar(ScalarMappable(norm=Normalize(*group['clim']),cmap=group.get('cmap','YlOrRd')),ax=[axes[i] for i in group['indices']],fraction=.02,pad=.015,shrink=.8,label=group['label'])
    fit_panel_text(fig)
    if spec.get('pipeline_connectors'):
        stage_axes={p['stage']:a for p,a in zip(panels,axes)}
        for stage in range(1,8):
            aa=stage_axes[stage].get_position();bb=stage_axes[stage+1].get_position()
            if abs(aa.y0-bb.y0)<.05:
                start=(aa.x1+.005,(aa.y0+aa.y1)/2) if bb.x0>aa.x0 else (aa.x0-.005,(aa.y0+aa.y1)/2)
                end=(bb.x0-.005,(bb.y0+bb.y1)/2) if bb.x0>aa.x0 else (bb.x1+.005,(bb.y0+bb.y1)/2)
            else:
                x=.985 if (aa.x0+aa.x1)/2>.5 else .015;y=(aa.y0+bb.y1)/2
                start=(x,y+.018);end=(x,y-.018)
            fig.add_artist(FancyArrowPatch(start,end,transform=fig.transFigure,arrowstyle='-|>',mutation_scale=10,color='#75868d',lw=.9))
    outputs=[];d=FIG/spec.get('destination','main');d.mkdir(parents=True,exist_ok=True)
    for ext in ['png','pdf','svg']:
        dest=d/(fid+'.'+ext);fig.savefig(dest,dpi=300);outputs.append(rel(dest))
    # Text and canvas records support QA, but do not replace actual visual inspection.
    fig.canvas.draw();renderer=fig.canvas.get_renderer();text_boxes=[]
    for ax in axes:
        for t in [ax._left_title,*ax.texts]:
            if t.get_text():text_boxes.append(dict(text=t.get_text(),font_pt=t.get_fontsize(),bbox_px=list(t.get_window_extent(renderer).bounds)))
    plt.close(fig)
    ip=FIG/'individual_panels'/fid;ip.mkdir(parents=True,exist_ok=True)
    for i,p in enumerate(panels):
        pw=p.get('independent_width_mm',180 if p['kind'] in ['graph','flow','facets','operation','evidencecontext','identitystrip','identitychain','bemdetail'] else 90);ph=p.get('independent_height_mm',35 if p['kind']=='identitystrip' else 75 if p['kind'] not in ['graph','flow'] else 90)
        f=plt.figure(figsize=(pw/25.4,ph/25.4),layout='constrained');ax=panel_axis(f,111,p);q=deepcopy(p)
        if q['kind']=='spatial':q['show_colorbar']=True
        draw_special(ax,q)
        ax.set_title(p.get('short_title',p['title']),loc='left',fontsize=9,pad=9)
        fit_panel_text(f)
        for ext in ['png','pdf','svg']:
            dest=ip/(fid+'_'+string.ascii_lowercase[i]+'.'+ext);f.savefig(dest,dpi=400);outputs.append(rel(dest))
        plt.close(f)
    specsources=set(spec.get('source_paths',[]))|SOURCES;SOURCES.clear()
    sources=[dict(path=s,sha256=sha(s)) for s in sorted(specsources) if path(s).is_file()]
    result={**spec,'source_commit':PARENT,'source_files':sources,'output_paths':outputs,'width_mm':width,'height_mm':height,
        'display_identity_mapping':[p['identity_mapping'] for p in panels if 'identity_mapping' in p],
        'panel_definitions':[dict(letter=string.ascii_lowercase[i],title=p['title'],kind=p['kind']) for i,p in enumerate(panels)],
        'generation_script':'scripts/paper_figures_v5/build_all.py','rendered_text_audit':text_boxes}
    dump(OUT/'plot_data'/(fid+'.json'),result)
    manifest={k:v for k,v in result.items() if k not in ['panels','rendered_text_audit','display_identity_mapping']}
    dump(OUT/'manifest_parts'/(fid+'.json'),manifest)
    print('FIGURE',fid,n,'panels',width,height,'mm',flush=True)
    return result
