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
OUT=ROOT/'results/paper_figures_v5'
FIG=ROOT/'figures/paper_v5'
REPORT=ROOT/'reports/paper_figures_v5'
FINAL=ROOT/'results/final_consolidation'
BASE=ROOT/'experiments/final_consolidation'
PAPER=ROOT/'results/paper_validation/compact'
PARENT='62429058661613dc6a003ce698f5eab7faf40ea1'
COLORS={'Observed-Partial':'#92999f','CCR-Full':'#cb872b','GeometryEvidence+CCR':'#6b55a1','GeometryEvidence':'#6b55a1','Full-V4':'#538870','Integrated-EGKR':'#2176ae','Paper-RAEK':'#2176ae','V4-Horizontal-Robust':'#538870','Reference':'#303b44','Reference-Open':'#c48736','Reference-Partitioned':'#303b44','Reconstructed':'#2176ae','Alternative':'#6b55a1'}
METHOD_LABELS={'Integrated-EGKR':'EGKR','Full-V4':'EGKR','GeometryEvidence+CCR':'GeometryEvidence','V4-Classifier-Cell':'Adapted-Classifier-Cell','GEKR-Adapted':'Adapted-GEKR','Paper-RAEK':'Paper-compatible'}
COLORS.update({'EGKR':'#187f80','Integrated-EGKR':'#187f80','Full-V4':'#187f80','Classifier-Cell':'#a56591','V4-Classifier-Cell':'#487faf','Adapted-Classifier-Cell':'#487faf','GEKR-Adapted':'#5b924b','Adapted-GEKR':'#5b924b','Paper-compatible':'#61768d'})
METHOD_MARKERS={'Reference':'o','Observed-Partial':'x','CCR-Full':'s','GeometryEvidence':'^','Classifier-Cell':'v','Adapted-Classifier-Cell':'P','Adapted-GEKR':'D','EGKR':'o'}
METHOD_LABELS.update({'Classifier-Cell':'FrozenClassifier-Cell','V4-Classifier-Cell':'V4-Classifier-Cell','GEKR-Adapted':'GEKR-Adapted','Adapted-Classifier-Cell':'V4-Classifier-Cell','Adapted-GEKR':'GEKR-Adapted'})
COLORS.update({'FrozenClassifier-Cell':'#a56591'});METHOD_MARKERS.update({'FrozenClassifier-Cell':'v','V4-Classifier-Cell':'P','GEKR-Adapted':'D'})
METHOD_LABELS.update({'Classifier-Cell':'Frozen Classifier-Cell','FrozenClassifier-Cell':'Frozen Classifier-Cell','V4-Classifier-Cell':'Adapted Classifier-Cell','Adapted-Classifier-Cell':'Adapted Classifier-Cell','GEKR-Adapted':'Adapted-GEKR','Adapted-GEKR':'Adapted-GEKR'})
COLORS.update({'Frozen Classifier-Cell':'#a56591','Adapted Classifier-Cell':'#487faf'});METHOD_MARKERS.update({'Frozen Classifier-Cell':'v','Adapted Classifier-Cell':'P'})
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
   if kind=='scatter':
    marker=s.get('marker','o');unfilled=marker in ['x','+','1','2','3','4','|','_'];extra={} if unfilled else {'edgecolors':'white'}
    ax.scatter(s['x'],s['y'],s=s.get('size',24),marker=marker,alpha=.8,linewidth=1.2 if unfilled else .4,**extra,**kw)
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
  ax.set_xticks(range(len(p['xlabels'])),[tick_label(t,p.get('tick_wrap',11)) for t in p['xlabels']],rotation=p.get('rotation',0));ax.set_yticks(range(len(p['ylabels'])),p['ylabels'])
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
  for x,y,t in [(2.5,5,'Both'),((5+xl[1])/2,5,'Zone\nonly'),(2.5,(10+yl[1])/2,'Building\nonly'),((5+xl[1])/2,(10+yl[1])/2,'Neither')]:ax.text(x,y,t,fontsize=6.5,color='#69747c',ha='center',va='center',alpha=.8,zorder=0)
 if p.get('legend_methods'):
  from matplotlib.lines import Line2D
  ax.legend(handles=[Line2D([],[],marker='o',ls='',c=COLORS[r],label=r) for r in ['Observed-Partial','CCR-Full','Integrated-EGKR']],loc='lower right',frameon=True,facecolor='white',framealpha=.85,fontsize=6.5)
 ax.set_title(display_title(p['title']),loc='left',pad=9,fontweight='semibold')
 if p.get('footnote'):ax.text(0,-.25,p['footnote'],transform=ax.transAxes,fontsize=7.5,va='top',wrap=True)
