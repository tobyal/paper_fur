"""Read-only figure production. No reconstruction, training or solver entry points."""
from pathlib import Path
import sys, json, hashlib, csv, textwrap, math
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, Normalize
from fur.io import read_geo as _geo
OUT=ROOT/'results/paper_figures_v2'
FIG=ROOT/'figures/paper_v2'
REPORT=ROOT/'reports/paper_figures_v2'
FINAL=ROOT/'results/final_consolidation'
BASE=ROOT/'experiments/final_consolidation'
PAPER=ROOT/'results/paper_validation/compact'
PARENT='d909132c5c9d25c7f37c2208c1c4fe1c486b4d04'
COLORS={'Observed-Partial':'#92999f','CCR-Full':'#cb872b','GeometryEvidence+CCR':'#6b55a1','GeometryEvidence':'#6b55a1','Full-V4':'#538870','Integrated-EGKR':'#2176ae','Paper-RAEK':'#2176ae','V4-Horizontal-Robust':'#538870','Reference':'#303b44','Reference-Open':'#c48736','Reference-Partitioned':'#303b44','Reconstructed':'#2176ae','Alternative':'#6b55a1'}
PALETTE=['#2176ae','#d27a35','#6f9d78','#8664a2','#949da4','#bc4c79']
FAMILIES={'D':'01_datasets','R':'02_reconstruction','Q':'03_recoverability_analysis','K':'04_engineering_knowledge','E':'05_energy_performance','S':'06_task_sufficiency','L':'07_identifiability','A':'08_public_applications','X':'09_extensions'}
METRICS={'space_f1':'Space F1','adjacency_f1':'Adjacency F1','missing_interior_recovery_recall':'Missing-wall recall','missing_recovery':'Missing-wall recall','missing_wall_recall':'Missing-wall recall','candidate_coverage':'Candidate coverage','crosswalk_annual_zone_nmae':'Zone annual NMAE','building_relative_error':'Building annual relative error','separation_recovery':'Separation recovery','false_added_wall_m2':'False-added wall area (m²)'}
SOURCES=set()
def path(p):return Path(p) if Path(p).is_absolute() else ROOT/p
def rel(p):
 p=path(p)
 try:return p.relative_to(ROOT).as_posix()
 except ValueError:return str(p)
@lru_cache(maxsize=400)
def _load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def load(p):
 p=path(p);SOURCES.add(rel(p));return _load(str(p))
@lru_cache(maxsize=100)
def _readgeo(p):return _geo(p)
def geo(p):
 p=path(p);SOURCES.add(rel(p));return _readgeo(str(p))
def frame(p):
 p=path(p);SOURCES.add(rel(p));return pd.read_csv(p)
def sha(p):return hashlib.sha256(path(p).read_bytes()).hexdigest()
def clean(v):
 if isinstance(v,dict):return {str(k):clean(x) for k,x in v.items()}
 if isinstance(v,(tuple,list,np.ndarray)):return [clean(x) for x in v]
 if isinstance(v,(np.integer,)):return int(v)
 if isinstance(v,(np.floating,float)):return float(v) if math.isfinite(v) else None
 if isinstance(v,np.bool_):return bool(v)
 if isinstance(v,Path):return rel(v)
 return v
def dump(p,v):
 p=path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(clean(v),indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
def csvfile(p,rows):
 p=path(p);p.parent.mkdir(parents=True,exist_ok=True)
 if not rows:return
 keys=list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,keys,lineterminator='\n');w.writeheader();w.writerows({k:json.dumps(clean(v),ensure_ascii=False) if isinstance(v,(dict,list,tuple)) else clean(v) for k,v in r.items()} for r in rows)
def style():
 plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.5,'axes.titlesize':9,'axes.labelsize':8.5,'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':7.5,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,'savefig.facecolor':'white','figure.facecolor':'white','pdf.fonttype':42,'svg.fonttype':'none','grid.alpha':.18,'lines.linewidth':1.35})
def panel(kind,title,**kw):return dict(kind=kind,title=title,**kw)
def display_title(t):
 t=t.replace('ChangeCrossStoreyCorrespondence','Cross-storey correspondence edit').replace('WithdrawEvidenceSupport','Withdraw support').replace('AddDirectWall','Add direct wall')
 return '\n'.join(textwrap.fill(s,42,break_long_words=False) for s in t.split('\n'))

def tick_label(t,width=12):
 return '\n'.join(textwrap.fill(str(s),width,break_long_words=True,break_on_hyphens=False) for s in str(t).split('\n'))

def fit_panel_text(fig):
 # Constrained layout does not always contain left-aligned titles, especially
 # on equal-aspect geometry axes. Fit against the actual rendered column.
 for _ in range(3):
  fig.canvas.draw();renderer=fig.canvas.get_renderer();changed=False
  for ax in fig.axes:
   if not hasattr(ax,'get_subplotspec') or ax.get_subplotspec() is None:continue
   sp=ax.get_subplotspec();right=(sp.colspan.stop/sp.get_gridspec().ncols)*fig.bbox.width-10
   for obj in [ax._left_title]+[t for t in ax.texts if getattr(t,'_figure_note',False)]:
    box=obj.get_window_extent(renderer);available=right-box.x0
    if box.x1<=right or available<=35:continue
    old=obj.get_text();width=max(10,int(max(map(len,old.split('\n')))*available/max(box.width,1)) - 2)
    new='\n'.join(textwrap.fill(s,width,break_long_words=False) for s in old.split('\n'))
    if new!=old:obj.set_text(new);changed=True
  if not changed:break
def bars(title,labels,series,ylabel='',**kw):return panel('bars',title,labels=labels,series=series,ylabel=ylabel,**kw)
def line(title,series,xlabel='',ylabel='',**kw):return panel('line',title,series=series,xlabel=xlabel,ylabel=ylabel,**kw)
def scatter(title,series,xlabel='',ylabel='',**kw):return panel('scatter',title,series=series,xlabel=xlabel,ylabel=ylabel,**kw)
def heat(title,values,xlabels,ylabels,**kw):return panel('heat',title,values=values,xlabels=xlabels,ylabels=ylabels,**kw)
def note(title,lines,**kw):return panel('note',title,lines=lines,**kw)
def draw(ax,p):
 kind=p['kind']
 if kind in ['dots','forest','ecdf','countscatter','feature','vertices','paired','transition']:
  from statistical_rendering import render
  render(ax,p)
 elif kind.startswith('geom') or kind in ['adjacency','spatial','candidate','surface','idf','component_grid']:
  from geometry_rendering import draw_geometry
  draw_geometry(ax,p)
 elif kind=='graph':
  from knowledge_rendering import draw_graph
  draw_graph(ax,p)
 elif kind=='hbars':
  labels=p['labels'];ss=p['series'];xx=np.arange(len(labels));width=.7/len(ss)
  for i,s in enumerate(ss):ax.barh(xx+(i-(len(ss)-1)/2)*width,s['y'],height=width*.9,color=PALETTE[i%6],label=s['name'])
  ax.set_yticks(xx,labels);ax.invert_yaxis();ax.set_xlabel(p.get('ylabel',''));ax.grid(axis='x');ax.set_axisbelow(True)
  if len(ss)>1:ax.legend(frameon=False)
 elif kind=='bars':
  xs=np.arange(len(p['labels']));n=len(p['series']);width=.76/max(n,1)
  for i,s in enumerate(p['series']):
   y=np.asarray([np.nan if x is None else x for x in s['y']],float);xx=xs+(i-(n-1)/2)*width;c=s.get('color',COLORS.get(s['name'],PALETTE[i%6]));ax.bar(xx,y,width*.9,color=c,alpha=.85,label=s['name'])
   if 'points' in s:
    for j,pts in enumerate(s['points']):
     pts=[v for v in pts if v is not None and np.isfinite(v)];ax.scatter(xx[j]+np.linspace(-width*.26,width*.26,len(pts)),pts,s=9,facecolors='white',edgecolors=c,linewidths=.6,zorder=3)
   if 'err' in s:ax.errorbar(xx,y,yerr=s['err'],fmt='none',color='#26343c',capsize=2,lw=.8)
   if p.get('annotate'):
    for x,v in zip(xx,y):
     if np.isfinite(v):ax.annotate(p.get('fmt','{:.2f}').format(v),(x,v),xytext=(0,3),textcoords='offset points',ha='center',fontsize=7.5)
  ax.set_xticks(xs,[tick_label(t) for t in p['labels']],rotation=p.get('rotation',0));ax.set_ylabel(p['ylabel']);ax.grid(axis='y');ax.set_axisbelow(True)
  if n>1:ax.legend(frameon=False,loc=p.get('legend_loc','best'))
 elif kind in ['scatter','line']:
  for i,s in enumerate(p['series']):
   c=s.get('color',COLORS.get(s['name'],PALETTE[i%6]));kw=dict(label=s['name'],color=c)
   if kind=='scatter':ax.scatter(s['x'],s['y'],s=s.get('size',24),marker=s.get('marker','o'),alpha=.8,edgecolors='white',linewidth=.4,**kw)
   else:ax.plot(s['x'],s['y'],marker=s.get('marker',None),markersize=3.5,linestyle=s.get('linestyle','-'),**kw)
   if 'yerr' in s:ax.errorbar(s['x'],s['y'],yerr=s['yerr'],fmt='none',color=c,capsize=2)
  ax.set_xlabel(p.get('xlabel',''));ax.set_ylabel(p.get('ylabel',''));ax.grid(True);ax.set_axisbelow(True)
  if p.get('diagonal'):
   allv=[v for s in p['series'] for k in ['x','y'] for v in s[k] if v is not None];lo=min(0,min(allv));hi=max(allv)*1.04;ax.plot([lo,hi],[lo,hi],ls='--',c='#8a9198',lw=.8);ax.set_xlim(lo,hi);ax.set_ylim(lo,hi)
  if p.get('legend',True):ax.legend(frameon=False,loc=p.get('legend_loc','best'))
  if 'xticks' in p:ax.set_xticks(p['xticks'],p.get('xticklabels',p['xticks']))
  if p.get('xlog'):ax.set_xscale('log')
  if p.get('ylog'):ax.set_yscale('symlog',linthresh=.0001)
 elif kind=='heat':
  a=np.array(p['values'],dtype=float);im=ax.imshow(a,cmap=ListedColormap(p['colors']) if 'colors' in p else p.get('cmap','Blues'),aspect='auto',vmin=p.get('vmin'),vmax=p.get('vmax'))
  ax.set_xticks(range(len(p['xlabels'])),[tick_label(t,11) for t in p['xlabels']],rotation=p.get('rotation',0));ax.set_yticks(range(len(p['ylabels'])),p['ylabels'])
  if p.get('annotate',True):
   for y in range(a.shape[0]):
    for x in range(a.shape[1]):
     val=a[y,x];label=p.get('cell_labels',[])[y][x] if 'cell_labels' in p else ('NA' if not np.isfinite(val) else p.get('fmt','{:.2f}').format(val));ax.text(x,y,label,ha='center',va='center',fontsize=8,color='white' if np.isfinite(val) and im.norm(val)>.65 else '#25333c')
  if p.get('colorbar'):plt.colorbar(im,ax=ax,shrink=.75,label=p['colorbar'])
 elif kind=='note':
  ax.axis('off');n=len(p['lines']);ys=np.linspace(.88,.12,max(n,1))
  for y,t in zip(ys,p['lines']):
   obj=ax.text(.03,y,textwrap.fill(str(t),min(p.get('wrap',40),40)),transform=ax.transAxes,va='center',fontsize=8.5,color='#26343c',bbox=dict(boxstyle='round,pad=.55',facecolor='#eef3f5',edgecolor='#c8d3da',lw=.6));obj._figure_note=True
 for v in p.get('hline',[]):ax.axhline(v,color='#b44c39',ls='--',lw=.9)
 for v in p.get('vline',[]):ax.axvline(v,color='#b44c39',ls='--',lw=.9)
 if 'ylim' in p:ax.set_ylim(*p['ylim'])
 if 'xlim' in p:ax.set_xlim(*p['xlim'])
 if p.get('equal_aspect'):ax.set_aspect('equal',adjustable='box')
 if p.get('quadrants'):
  xl=ax.get_xlim();yl=ax.get_ylim()
  for x,y,t in [(2.5,5,'Both sufficient'),((5+xl[1])/2,5,'Zone only'),(2.5,(10+yl[1])/2,'Building only'),((5+xl[1])/2,(10+yl[1])/2,'Neither')]:ax.text(x,y,t,fontsize=6.5,color='#69747c',ha='center',va='center',alpha=.8,zorder=0)
 if p.get('legend_methods'):
  from matplotlib.lines import Line2D
  ax.legend(handles=[Line2D([],[],marker='o',ls='',c=COLORS[r],label=r) for r in ['Observed-Partial','CCR-Full','Integrated-EGKR']],loc='lower right',frameon=True,facecolor='white',framealpha=.85,fontsize=6.5)
 ax.set_title(display_title(p['title']),loc='left',pad=9,fontweight='semibold')
 if p.get('footnote'):ax.text(0,-.25,p['footnote'],transform=ax.transAxes,fontsize=7.5,va='top',wrap=True)
def figure(fid,title,priority,contribution,experiment,panels,caption,claim,limit,selection='All planned cases; repeated measurements retained within building.',unit='building',ncols=2,sources=(),status='complete'):
 style();d=FIG/FAMILIES[fid[0]];d.mkdir(parents=True,exist_ok=True);ip=FIG/'individual_panels'/fid;ip.mkdir(parents=True,exist_ok=True)
 sources=set(map(rel,sources))|SOURCES.copy();SOURCES.clear()
 n=len(panels);cols=min(ncols,n);full_row=bool(panels[-1].get('full_row'));rows=math.ceil((n-1)/cols)+1 if full_row else math.ceil(n/cols);w=4.2*cols;ratios=[1]*(rows-1)+[.5] if full_row else [1]*rows;h=3.65*sum(ratios)+.62
 fig=plt.figure(figsize=(w,h),layout='constrained');gs=fig.add_gridspec(rows,cols,height_ratios=ratios)
 for i,p in enumerate(panels):
  cell=gs[-1,:] if full_row and i==n-1 else gs[i//cols,i%cols];ax=fig.add_subplot(cell,projection='3d' if p['kind'] in ['geom3d','surface','idf'] else None);draw(ax,p);ax.set_title(display_title(f'({chr(97+i) if i<26 else str(i+1)}) '+p['title']),loc='left',fontsize=9,pad=10,fontweight='semibold')
 fig.suptitle(fid+'  |  '+title,fontsize=11,fontweight='bold',x=.015,ha='left')
 fit_panel_text(fig)
 outputs=[]
 for ext in ['png','pdf','svg']:
  dest=d/(fid+'.'+ext);fig.savefig(dest,dpi=300);outputs.append(rel(dest))
 plt.close(fig)
 for i,p in enumerate(panels):
  f=plt.figure(figsize=(9.2,3.5) if p.get('wide') else (4.6,4.1),layout='constrained');ax=f.add_subplot(111,projection='3d' if p['kind'] in ['geom3d','surface','idf'] else None);draw(ax,p);fit_panel_text(f)
  for ext in ['png','pdf','svg']:
   dest=ip/(fid+'_'+str(i+1).zfill(2)+'.'+ext)
   if p['kind']=='graph':
    from knowledge_rendering import export_graph
    export_graph(p,dest)
   else:f.savefig(dest,dpi=300)
   outputs.append(rel(dest))
  plt.close(f)
 sources|=SOURCES
 data=OUT/'plot_data'/(fid+'.json');dump(data,{'figure_id':fid,'source_commit':PARENT,'panels':panels,'sources':[{'path':s,'sha256':sha(s)} for s in sorted(sources)],'selection_rule':selection,'statistical_unit':unit})
 item=dict(figure_id=fid,title=title,priority=priority,contribution=contribution,experiment=experiment,source_files=sorted(sources),source_cases=sorted(set(p.get('case_id','') for p in panels)-{''}),source_commit=PARENT,plot_data_path=rel(data),generation_script='scripts/paper_figures_v2/build_all.py',output_paths=outputs,selection_rule=selection,statistical_unit=unit,supported_claim=claim,interpretation_limit=limit,generation_status=status,caption=caption,panel_count=n,panel_captions=[p['title']+'. '+p.get('caption',p.get('footnote','')) for p in panels],width_mm=w*25.4,height_mm=h*25.4)
 dump(OUT/'manifest_parts'/(fid+'.json'),item);print('FIGURE',fid,n,flush=True);return item
def table(tid,title,rows,caption,sources=()):
 d=OUT/'tables';d.mkdir(parents=True,exist_ok=True);df=pd.DataFrame(rows);df.to_csv(d/(tid+'.csv'),index=False,na_rep='NA')
 def val(x):
  if x is None or (isinstance(x,float) and not math.isfinite(x)):return 'NA'
  return f'{x:.5g}' if isinstance(x,float) else str(x)
 cells=[[val(v) for v in row] for row in df.itertuples(index=False,name=None)];heads=list(df.columns)
 text='| '+' | '.join(heads)+' |\n| '+' | '.join(['---']*len(heads))+' |\n'+'\n'.join('| '+' | '.join(v.replace('|','\\|').replace('\n',' ') for v in row)+' |' for row in cells)
 (d/(tid+'.md')).write_text('# '+title+'\n\n'+caption+'\n\n'+text+'\n',encoding='utf-8')
 def tex(s):
  return ''.join({'&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','\\':r'\textbackslash{}'}.get(c,c) for c in str(s)).replace('→',r'$\rightarrow$').replace('−','-').replace('×',r'$\times$')
 spec=''.join('p{3cm}' if max([len(str(h))]+[len(row[i]) for row in cells])>35 else 'l' for i,h in enumerate(heads));lt='% Requires booktabs, longtable and array. Wide audit tables may be placed in landscape.\n'+r'\begin{longtable}{'+spec+'}\n'+r'\caption{'+tex(caption)+'}'+r'\label{tab:'+tid+'}'+r'\\'+'\n'+r'\toprule'+'\n'+' & '.join(r'\shortstack{'+tex(h).replace(r'\_',r'\\')+'}' for h in heads)+r'\\'+'\n'+r'\midrule\endhead'+'\n'+'\n'.join(' & '.join(tex(v) for v in row)+r'\\' for row in cells)+'\n'+r'\bottomrule\end{longtable}'+'\n'
 (d/(tid+'.tex')).write_text(lt,encoding='utf-8')
 dump(OUT/'table_parts'/(tid+'.json'),dict(table_id=tid,title=title,rows=len(rows),caption=caption,source_files=[{'path':rel(s),'sha256':sha(s)} for s in sources],source_commit=PARENT,outputs=[rel(d/(tid+'.'+x)) for x in ['csv','md','tex']]));print('TABLE',tid,len(rows),flush=True)
