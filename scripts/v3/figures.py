#!/usr/bin/env python3
"""Scientific figures from measured condition artifacts; no generated imagery."""
import sys,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Patch,FancyBboxPatch
from shapely.geometry import shape
import networkx as nx
from fur.io import load,dump,read_geo,vertical,wall_line
from analysis_helpers import feedback_changes,no_feedback_choice

OUT=ROOT/'figures/v3';OUT.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':180})
records=[]

def save(fig,name,source):
    fig.savefig(OUT/(name+'.png'),bbox_inches='tight');fig.savefig(OUT/(name+'.svg'),bbox_inches='tight');plt.close(fig)
    records.append({'figure':name,'source':source})

def draw_spaces(ax,spaces,z,alpha=.3):
    polys=[shape(s['polygon']) for s in spaces if abs(s['z0']-z)<.02]
    for i,p in enumerate(polys):
        ax.add_patch(Patch(np.array(p.exterior.coords),facecolor=plt.cm.tab20(i%20),edgecolor='#334155',alpha=alpha,lw=.8))
        for ring in p.interiors:ax.add_patch(Patch(np.array(ring.coords),facecolor='white',edgecolor='#334155',lw=.8))
    ax.autoscale_view();ax.set_aspect('equal');ax.set_xlabel('x (m)');ax.set_ylabel('y (m)')

def draw_walls(ax,faces,z,color='#182536',width=1.5):
    for f in faces:
        if f['category']!=0 or not vertical(f):continue
        zs=np.array(f['vertices'])[:,2]
        if not zs.min()-.02<=z+1<=zs.max()+.02:continue
        g=wall_line(f);xy=np.array(g.coords);ax.plot(xy[:,0],xy[:,1],color=color,lw=width)
    ax.set_aspect('equal');ax.autoscale_view()

def pipeline():
    fig,ax=plt.subplots(figsize=(14,5));ax.set_xlim(0,3);ax.set_ylim(0,3);ax.axis('off')
    labels=['M1  Normalize observed geometry','M2  Recover exterior enclosure','M3  Initial CCR spaces','M4  Evidence candidate pool','M5  Atomic cells + adjacency','M6  Joint wall / cell hypotheses\n+ geometry / host feedback','M7  Engineering boundaries + KG','M8  KG-driven EnergyPlus IDF','M9  Annual + zone performance']
    positions=[]
    for i,label in enumerate(labels):
        row,col=divmod(i,3);col=2-col if row==1 else col;x=col+.07;y=2.65-row
        ax.add_patch(FancyBboxPatch((x,y-.25),.86,.5,boxstyle='round,pad=.02',fc='#dbeafe' if i<3 else '#dcfce7' if i<6 else '#fef3c7',ec='#64748b'))
        ax.text(x+.43,y,label.replace('  ','\n'),ha='center',va='center',fontsize=10);positions.append((x+.43,y))
    for (x0,y0),(x1,y1) in zip(positions,positions[1:]):
        if y0==y1:
            direction=np.sign(x1-x0);start=(x0+.46*direction,y0);end=(x1-.46*direction,y1)
        else:start=(x0,y0-.28);end=(x1,y1+.28)
        ax.annotate('',xy=end,xytext=start,arrowprops={'arrowstyle':'->','color':'#334155'})
    ax.text(1.5,-.03,'Observed-only inference  |  References enter training labels and evaluation only',ha='center',color='#334155')
    save(fig,'01_pipeline','src/fur_v3 and frozen protocol')

def qualitative(jobid,name):
    job=next(j for j in load(ROOT/'configs/v3/inputs.json') if j['id']==jobid)
    prep=load(ROOT/'experiments/v3/prepared'/jobid/'prepared.json');folder=ROOT/'experiments/v3/matrix'/jobid
    truth=load(ROOT/job['reference']);z=prep['levels'][0]['z0']
    if prep['candidates']:
        z=max(prep['levels'],key=lambda a:len(a['candidate_ids']))['z0']
    selection='most candidates';storey_f1=None
    if name=='05_historical_failure':
        from fur.evaluate import evaluate
        prediction=load(folder/'GEKR/inference.json')['state'];scores=[]
        for level in prep['levels']:
            height=level['z0'];pred=[s for s in prediction['spaces'] if abs(s['z0']-height)<.02];ref=[s for s in truth['spaces'] if abs(s['z0']-height)<.02]
            if ref:
                metrics=evaluate({'spaces':pred,'adjacency':[]},{'spaces':ref,'adjacency':[]})
                scores.append((metrics['space_f1'],-metrics['area_relative_error'],height))
        storey_f1,_,z=min(scores);selection='lowest GEKR storey space F1; ties by largest area error, then height'
    fig,axs=plt.subplots(2,4,figsize=(15,8),constrained_layout=True)
    draw_spaces(axs[0,0],truth['spaces'],z);draw_walls(axs[0,0],read_geo(ROOT/job['clean']),z);axs[0,0].set_title('Reference (evaluation only)')
    draw_walls(axs[0,1],read_geo(ROOT/job['path']),z);axs[0,1].set_title('Observed damaged geometry')
    for ax,method in zip(list(axs.flat)[2:],['CCR-Full','Ours-V1','V2-C','V2-F','GeometryEvidence','GEKR']):
        file=folder/method/'inference.json'
        if file.exists():
            state=load(file)['state'];draw_spaces(ax,state['spaces'],z);draw_walls(ax,state['faces'],z)
            result=load(folder/method/'result.json');f=result.get('metrics',{}).get('space_f1',float('nan'));ax.set_title(f'{method} | building space F1={f:.3f}')
        else:ax.set_title(method+' unavailable')
    detail=f' | GEKR storey F1={storey_f1:.3f}' if storey_f1 is not None else ''
    fig.suptitle(jobid+f' | storey z={z:g} m'+detail,fontsize=12)
    save(fig,name,{'id':jobid,'z0':z,'storey_selection':selection,'storey_space_f1':storey_f1})

def candidates_and_hypotheses(jobid):
    folder=ROOT/'experiments/v3/matrix'/jobid;prep=load(ROOT/'experiments/v3/prepared'/jobid/'prepared.json');result=load(folder/'GEKR/inference.json');arrs=load(folder/'arrangements.json')
    li=max(range(len(arrs)),key=lambda i:len(arrs[i]['candidate_ids']));arr=arrs[li];z=arr['z0'];cs=prep['candidates'];p=result['probabilities'];chosen=set(result['selected'])
    fig,axs=plt.subplots(1,3,figsize=(15,5),constrained_layout=True)
    draw_walls(axs[0],prep['faces'],z)
    for i in arr['candidate_ids']:
        c=cs[i];xy=np.array([c['a'],c['b']]);axs[0].plot(xy[:,0],xy[:,1],color=plt.cm.RdYlGn(p[i]),lw=2,alpha=.85)
    axs[0].set_title('All candidates | red: low p, green: high p')
    for i,g in enumerate(arr['cells']):
        poly=shape(g);axs[1].add_patch(Patch(np.array(poly.exterior.coords),facecolor=plt.cm.tab20(i%20),edgecolor='#94a3b8',alpha=.5,lw=.4))
    draw_walls(axs[1],prep['faces'],z);axs[1].set_title(f'Atomic cells: {len(arr["cells"])}')
    draw_spaces(axs[2],result['state']['spaces'],z);draw_walls(axs[2],prep['faces'],z)
    for i in arr['candidate_ids']:
        if i in chosen:
            xy=np.array([cs[i]['a'],cs[i]['b']]);axs[2].plot(xy[:,0],xy[:,1],color='#dc2626',lw=2)
    axs[2].set_title('Selected interior walls + final spaces')
    fig.suptitle(jobid);save(fig,'02_candidate_cells',jobid)
    traces=result['inference']['levels'];changes=feedback_changes(traces,cs);li=changes[0]['storey'] if changes else li;trace=traces[li]
    hs=sorted(trace['hypotheses'],key=lambda h:h['score'])[:6];feedback={tuple(f['selected']):f for f in trace['feedback']}
    fig,ax=plt.subplots(figsize=(10,5));x=np.arange(len(hs));base=[h['score'] for h in hs];updated=[feedback.get(tuple(h['selected']),{}).get('updated_score',np.nan) for h in hs]
    for i,(a,b) in enumerate(zip(base,updated)):
        ax.plot([a,b],[i,i],color='#94a3b8',lw=2);ax.annotate(f'{a:.2f}',(a,i),xytext=(-2,10),textcoords='offset points',ha='right',fontsize=8);ax.annotate(f'{b:.2f}',(b,i),xytext=(3,-13),textcoords='offset points',ha='left',fontsize=8)
    ax.scatter(base,x,s=70,label='First-stage score',color='#2563eb');ax.scatter(updated,x,s=70,label='After geometry / host checks',color='#d97706')
    ax.set_yticks(x,[f'H{i}: {len(h["selected"])} walls / {h["space_count"]} spaces' for i,h in enumerate(hs)]);ax.set_xlabel('Objective (lower is preferred)');ax.legend(loc='upper right');ax.invert_yaxis();ax.margins(x=.12,y=.15)
    selected_index=next((i for i,h in enumerate(hs) if h['selected']==trace['selected']),None)
    if selected_index is not None:ax.scatter([updated[selected_index]],[selected_index],marker='*',s=220,facecolor='none',edgecolor='#111827',linewidth=1.5)
    ax.set_title(f'Actual competing hypotheses | chosen H{selected_index} | feedback changed={no_feedback_choice(trace,cs)!=trace["selected"]}')
    save(fig,'03_hypothesis_scores',jobid+' storey '+str(li))

def graph(jobid):
    r=load(ROOT/'experiments/v3/matrix'/jobid/'GEKR/inference.json');kg=r['state']['knowledge'];lookup={n['id']:n for n in kg['nodes']}
    target=next((e for e in kg['edges'] if e['relation']=='correspondsTo' and e['target'].startswith('element:v3_candidate_')),None)
    if target is None:target=next(e for e in kg['edges'] if e['relation']=='correspondsTo')
    selected={target['source'],target['target']}
    for relation in ['pairedWith','bounds','derivedFrom','supportedBy']:
        for e in kg['edges']:
            if e['source'] in selected and e['relation']==relation:selected.add(e['target'])
    owners={n for n in selected if lookup[n]['type']=='Space'}
    for owner in owners:
        link=next((e for e in kg['edges'] if e['relation']=='belongsToSpace' and e['target']==owner),None)
        if link:selected.add(link['source'])
    for e in kg['edges']:
        if e['source'] in selected and e['relation']=='derivedFrom':selected.add(e['target'])
    rival=next((e for e in kg['edges'] if e['relation']=='conflictsWith' and e['target'] in selected),None)
    if rival:selected.add(rival['source'])
    g=nx.DiGraph();g.add_nodes_from(selected)
    for e in kg['edges']:
        if e['source'] in selected and e['target'] in selected:g.add_edge(e['source'],e['target'],relation=e['relation'])
    order=['Evidence','CandidateWall','InferredWall','ObservedWall','Slab','Boundary','Space','AtomicCell','SpatialHypothesis'];types=[t for t in order if any(lookup[n]['type']==t for n in g)];palette={t:plt.cm.Set2(i%8) for i,t in enumerate(types)};pos={}
    for i,t in enumerate(types):
        ns=sorted(n for n in g if lookup[n]['type']==t)
        for j,n in enumerate(ns):pos[n]=(i*2.2,(j-(len(ns)-1)/2)*2)
    fig,ax=plt.subplots(figsize=(16,6));nx.draw_networkx_edges(g,pos,arrowsize=16,alpha=.5,ax=ax,node_size=2200,connectionstyle='arc3,rad=0.04')
    for n,(x,y) in pos.items():ax.text(x,y,lookup[n]['type']+'\n'+n[-12:],ha='center',va='center',fontsize=8,bbox={'boxstyle':'round,pad=.5','facecolor':palette[lookup[n]['type']],'edgecolor':'white'})
    nx.draw_networkx_edge_labels(g,pos,{(a,b):d['relation'] for a,b,d in g.edges(data=True)},font_size=7,ax=ax,rotate=False)
    ax.margins(x=.08,y=.3)
    ax.set_title(f'Measured engineering KG excerpt | full graph {len(kg["nodes"])} nodes / {len(kg["edges"])} edges');ax.axis('off');save(fig,'06_engineering_graph',jobid)

def summaries():
    frame=pd.read_csv(ROOT/'results/v3/tables/case_metrics.csv');methods=['CCR-Full','Geometry','Ours-V1','V2-C','V2-F','GeometryEvidence','GEKR']
    test=frame[(frame.split=='test')&(frame.method.isin(methods))]
    fig,axs=plt.subplots(1,3,figsize=(15,4.8),constrained_layout=True)
    for ax,metric in zip(axs,['space_f1','adjacency_f1','wall_surface_f1']):
        means=test.groupby('method')[metric].mean().reindex(methods);ax.bar(np.arange(len(methods)),means,color=['#94a3b8']*6+['#16a34a']);ax.set_xticks(np.arange(len(methods)),methods,rotation=55,ha='right');ax.set_ylim(0,1.04);ax.set_title(metric)
    save(fig,'07_historical_geometry_summary','tables/case_metrics.csv; historical conditions, successful metrics')
    if (ROOT/'results/v3/tables/energy_cases.csv').exists():
        ef=pd.read_csv(ROOT/'results/v3/tables/energy_cases.csv');methods2=['CCR-Full','Geometry','Ours-V1','V2-C','V2-E','V2-F','GEKR']
        fig,axs=plt.subplots(2,2,figsize=(13,9),constrained_layout=True)
        for row,regime in enumerate(['uniform','differential']):
            data=ef[(ef.regime==regime)&(ef.status=='ok')]
            for col,metric in enumerate(['heating_building_relative_error','heating_crosswalk_annual_zone_nmae']):
                vals=[data[data.method==m][metric].dropna().to_numpy()*100 for m in methods2];ax=axs[row,col]
                count=len(data[data.method!='Reference'][['case_id','variant']].drop_duplicates())
                ax.boxplot(vals,tick_labels=methods2,patch_artist=True,boxprops={'facecolor':'#dbeafe'});ax.tick_params(axis='x',rotation=40);ax.set_ylabel('Error (%)');ax.set_title(f'{regime}: {count} inputs | '+('building heat' if col==0 else 'zone heat crosswalk'))
        save(fig,'08_energy_comparison','tables/energy_cases.csv; all successful condition-level comparisons')
    if (ROOT/'results/v3/tables/calibration.csv').exists():
        c=pd.read_csv(ROOT/'results/v3/tables/calibration.csv');fig,ax=plt.subplots(figsize=(6,5))
        for split,g in c.groupby('split'):ax.plot(g.mean_probability,g.positive_fraction,'o-',label=split)
        ax.plot([0,1],[0,1],'--',color='#94a3b8');ax.set(xlabel='Mean predicted probability',ylabel='Positive area fraction',title='Candidate reliability (area weighted)');ax.legend();save(fig,'09_calibration','tables/calibration.csv')

def engineering_3d(jobid):
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    r=load(ROOT/'experiments/v3/matrix'/jobid/'GEKR/inference.json');state=r['state'];fig=plt.figure(figsize=(13,6))
    axes=[fig.add_subplot(121,projection='3d'),fig.add_subplot(122,projection='3d')]
    coordinates=np.concatenate([np.asarray(f['vertices']) for f in state['faces']]);lo=coordinates.min(axis=0);hi=coordinates.max(axis=0)
    for f in state['faces']:
        inferred=f['id'].startswith('v3_');color='#dc2626' if inferred else '#38bdf8' if f['category']==1 else '#94a3b8'
        axes[0].add_collection3d(Poly3DCollection([f['vertices']],facecolor=color,edgecolor=color,alpha=.35 if inferred else .07,linewidth=.45))
    zone_ids=[s['id'] for s in state['spaces']]
    for b in state['boundaries']:
        color=plt.cm.tab20(zone_ids.index(b['zone'])%20)
        axes[1].add_collection3d(Poly3DCollection([b['vertices']],facecolor=color,edgecolor='#334155',alpha=.14,linewidth=.25))
    for ax,title in zip(axes,['Recovered components | inferred walls in red','Final thermal boundaries | colors identify zones']):
        ax.set(xlim=(lo[0],hi[0]),ylim=(lo[1],hi[1]),zlim=(lo[2],hi[2]),xlabel='x (m)',ylabel='y (m)',zlabel='z (m)',title=title);ax.set_box_aspect(np.maximum(hi-lo,1));ax.view_init(elev=25,azim=-55)
    fig.suptitle(jobid);fig.tight_layout();save(fig,'10_engineering_model_3d',jobid)

def main():
    pipeline();frame=pd.read_csv(ROOT/'results/v3/tables/case_metrics.csv')
    fixed='4205_4_24_34_118__missing_interior_L3_S31'
    if (ROOT/'experiments/v3/matrix'/fixed/'GEKR/inference.json').exists():qualitative(fixed,'04_development_mechanism')
    g=frame[(frame.method=='GEKR')&(frame.split=='test')&(frame.defect=='missing')&(frame.location=='interior')&(frame.severity==3)].dropna(subset=['space_f1'])
    if len(g):
        worst=g.sort_values(['space_f1','id']).iloc[0].id;qualitative(worst,'05_historical_failure')
        changed=g[g.feedback_changed_levels>0];illustration=(changed.sort_values('id').iloc[0].id if len(changed) else g.sort_values('id').iloc[0].id)
        candidates_and_hypotheses(illustration);graph(illustration);engineering_3d(illustration)
    summaries();dump(OUT/'manifest.json',records);print('figures',len(records))

if __name__=='__main__':main()
