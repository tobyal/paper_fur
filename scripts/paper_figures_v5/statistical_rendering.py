"""Display-only statistics. No fitted models, new bootstrap or inference."""
from common import *
from collections import Counter
def render(ax,p):
 k=p['kind'];ss=p.get('series',[])
 if k=='dots':
  n=max(len(ss),1);xs=np.arange(len(p['labels']));width=.75/n
  for i,s in enumerate(ss):
   c=s.get('color',COLORS.get(s['name'],PALETTE[i%6]));xx=xs+(i-(n-1)/2)*width
   for j,v in enumerate(s['y']):
    pts=[a for a in s.get('points',[[] for _ in xs])[j] if a is not None and np.isfinite(a)]
    marker=METHOD_MARKERS.get(s['name'],'D');unfilled=marker in ['x','+','1','2','3','4','|','_']
    if len(pts)>1:
     kw=dict(marker=marker,s=18,c=c,alpha=.48,linewidths=.9 if unfilled else .35)
     if not unfilled:kw['edgecolors']='white'
     ax.scatter(xx[j]+np.linspace(-width*.27,width*.27,len(pts)),pts,**kw)
    if v is not None:ax.plot(xx[j],v,marker=marker,ms=5.2,color=c,markeredgecolor=c if unfilled else 'white',markeredgewidth=1.2 if unfilled else .6,label=s['name'] if j==0 else None,zorder=4)
    if p.get('annotate') and v is not None:ax.annotate(p.get('fmt','{:.2f}').format(v),(xx[j],v),xytext=(0,5),textcoords='offset points',ha='center',fontsize=7)
   if 'err' in s:ax.errorbar(xx,s['y'],yerr=s['err'],fmt='none',color=c,capsize=3)
  ax.set_xticks(xs,[tick_label(x,15) for x in p['labels']]);ax.set_ylabel(p.get('ylabel',''));ax.margins(x=.13)
 elif k=='forest':
  rr=p['rows']
  for i,r in enumerate(rr):
   c=COLORS.get(r.get('method'),PALETTE[r.get('color_index',i)%6]);v=r['value'];pts=r.get('points',[])
   if pts:ax.scatter(pts,i+np.linspace(-.16,.16,len(pts)),s=12,c=c,alpha=.4)
   if r.get('ci') is not None:ax.plot(r['ci'],[i,i],c=c,lw=1.4)
   ax.plot(v,i,'D',ms=4.5,c=c)
  ax.set_yticks(range(len(rr)),[r['label'] for r in rr]);ax.invert_yaxis();ax.axvline(0,c='#7e8790',ls='--',lw=.8);ax.set_xlabel(p.get('xlabel','Paired difference'));ax.grid(axis='x',alpha=.15)
 elif k=='countscatter':
  for i,s in enumerate(ss):
   cc=Counter((round(float(x),8),round(float(y),8)) for x,y in zip(s['x'],s['y']) if x is not None and y is not None and np.isfinite(x) and np.isfinite(y));c=COLORS.get(s['name'],PALETTE[i%6]);off=(i-(len(ss)-1)/2)*.008
   for (x,y),n in cc.items():
    ax.scatter(x,y,s=28+14*n,c=c,alpha=.72,edgecolors='white',lw=.5,label=s['name'] if (x,y)==next(iter(cc)) else None)
    if n>1:ax.annotate(str(n),(x,y),xytext=(3,3),textcoords='offset points',fontsize=6.5,color=c)
  ax.set_xlabel(p.get('xlabel',''));ax.set_ylabel(p.get('ylabel',''))
 elif k=='ecdf':
  for i,s in enumerate(ss):
   a=np.sort(np.asarray(s['x'],float));right=p.get('xlim',[0,max(max(t['x']) for t in ss)*1.05])[1];x=np.r_[0,a,right];y=np.r_[0,np.arange(1,len(a)+1)/len(a)*100,100];ax.step(x,y,where='post',label=s['name'],c=COLORS.get(s['name'],PALETTE[i%6]))
  ax.set_xlabel(p.get('xlabel','Error threshold (%)'));ax.set_ylabel('Tasks meeting tolerance (%)');ax.set_ylim(-3,103)
 elif k=='paired':
  for i,s in enumerate(ss):
   c=s.get('color',COLORS.get(s['name'],PALETTE[i%6]));x=np.asarray(s['x']);y=np.asarray(s['y']);ax.scatter(x,y,c=c,marker=s.get('marker','o'),s=24,label=s['name'],alpha=.7)
   if p.get('count_duplicates'):
    for (xx,yy),count in Counter(zip(np.round(x,8),np.round(y,8))).items():
     if count>1:ax.annotate(str(count),(xx,yy),xytext=(4,4),textcoords='offset points',fontsize=7,color=c)
  ax.axhline(0,c='#a4abb0',lw=.8);ax.axvline(0,c='#a4abb0',lw=.8);ax.set_xlabel(p['xlabel']);ax.set_ylabel(p['ylabel'])
 elif k=='feature':
  vals=np.array(p['values']);ax.imshow(vals,aspect='auto',cmap=p.get('cmap','RdBu_r'),vmin=p.get('vmin'),vmax=p.get('vmax'));ax.set_xticks(range(len(p['xlabels'])),p['xlabels']);ax.set_yticks(range(len(p['ylabels'])),p['ylabels'])
 elif k=='vertices':
  a=np.array(p['before']);b=np.array(p['after']);ax.plot(*np.vstack([a,a[0]]).T,c='#55636e',lw=2,label='Stored boundary');ax.scatter(*b.T,marker='o',c='#2a827f',s=45,label='Retained vertex',zorder=4)
  removed=np.array([v for v in a if not np.any(np.linalg.norm(b-v,axis=1)<1e-7)])
  if len(removed):ax.scatter(*removed.T,marker='x',s=60,c='#c25847',lw=2,label='Removed collinear vertex',zorder=5)
  ax.set_aspect('equal');ax.set_xlabel('Local u (m)');ax.set_ylabel('Local v (m)')
 elif k=='transition':
  labels=['I → S','S → S','I → I','S → I'];counts=p['counts'];ax.barh(range(4),counts,color=['#268c83','#a2bfba','#daa164','#bb6070']);ax.set_yticks(range(4),labels);ax.invert_yaxis();ax.set_xlim(0,48)
  ax.set_xticks([0,12,24,36,48])
  for i,n in enumerate(counts):ax.text(n-1 if n>=24 else n+.5,i,f'{n} ({100*n/sum(counts):.1f}%)',va='center',ha='right' if n>=24 else 'left',color='white' if i==0 and n>=24 else '#243e48')
  ax.set_xlabel('Repeated task records (3 buildings)')
 if k not in ['forest','feature','transition']:ax.grid(axis='y',alpha=.15)
 if ss and p.get('legend',True):ax.legend(frameon=False,fontsize=7,loc=p.get('legend_loc','best'))
 if k=='vertices':ax.legend(frameon=False,fontsize=7)
