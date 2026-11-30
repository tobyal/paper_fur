#!/usr/bin/env python3
"""Diagnostic figures from saved predictions; never synthesize algorithm outputs."""
import sys,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Patch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from shapely.geometry import shape
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo,vertical,wall_line
OUT=ROOT/'figures/v2';OUT.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})

def save(fig,name,source):
    fig.savefig(OUT/(name+'.png'),dpi=180,bbox_inches='tight');fig.savefig(OUT/(name+'.svg'),bbox_inches='tight');plt.close(fig);dump(OUT/(name+'_source.json'),source)

def walls(ax,faces,z,color='#536271',lw=.7):
    for f in faces:
        v=np.asarray(f['vertices'])
        if f['category']==0 and vertical(f) and v[:,2].min()<=z+.02 and v[:,2].max()>z+.1:
            xy=np.asarray(wall_line(f).coords);ax.plot(xy[:,0],xy[:,1],color=color,lw=lw,zorder=5)

def spaces(ax,rows,z):
    selected=sorted([s for s in rows if abs(s['z0']-z)<.03],key=lambda s:shape(s['polygon']).centroid.x+1e3*shape(s['polygon']).centroid.y)
    for i,s in enumerate(selected):
        p=shape(s['polygon']);ax.add_patch(Patch(np.array(p.exterior.coords),facecolor=plt.cm.Set3(i%12),edgecolor='#263648',linewidth=.9,alpha=.65))
        for ring in p.interiors:ax.add_patch(Patch(np.array(ring.coords),facecolor='white',edgecolor='#263648',linewidth=.9))
    return len(selected)

def panel(ax,faces,rows,z,bounds,title):
    if rows is not None:spaces(ax,rows,z)
    walls(ax,faces,z);ax.set_title(title,loc='left',fontsize=11,fontweight='bold');ax.set_aspect('equal');ax.set_xlim(bounds[0],bounds[2]);ax.set_ylim(bounds[1],bounds[3]);ax.set_xlabel('x (m)');ax.set_ylabel('y (m)');ax.grid(alpha=.12)

def reconstruction_figure(case,variant,name,methods):
    reference=load(ROOT/'data/ground_truth'/case/'reference.json');z=min(s['z0'] for s in reference['spaces']);polys=[shape(s['polygon']) for s in reference['spaces']];bounds=np.array([min(p.bounds[0] for p in polys),min(p.bounds[1] for p in polys),max(p.bounds[2] for p in polys),max(p.bounds[3] for p in polys)])+[-2,-2,2,2]
    observed=read_geo(ROOT/'data/corrupted'/case/variant/'observed.geo');panels=[('Reference zones',[],reference['spaces'],None),('Observed walls',observed,None,None)];sources=[]
    for phase,label,title in methods:
        folder=ROOT/'experiments/v2'/phase/(case+'__'+variant+'__'+label)
        if not (folder/'pipeline.json').exists():continue
        result=load(folder/'result.json');state=load(folder/'pipeline.json')['state'];f1=result.get('metrics',{}).get('space_f1')
        panels.append((title+f'\nBuilding space F1: {f1:.3f}',state['faces'] if label not in ['cage','polyroom'] else [],state['spaces'],folder))
        sources.append({'folder':str(folder),'space_f1':f1})
    cols=4 if len(panels)>6 else 3;rows=int(np.ceil(len(panels)/cols));fig,axes=plt.subplots(rows,cols,figsize=(4.25*cols,4.0*rows),squeeze=False,constrained_layout=True)
    for ax,(title,faces,regions,folder) in zip(axes.flat,panels):panel(ax,faces,regions,z,bounds,title)
    for ax in list(axes.flat)[len(panels):]:ax.axis('off')
    fig.suptitle(f'{case} | {variant} | first-storey output (z = {z:g} m)',fontsize=13)
    save(fig,name,{'case_id':case,'variant':variant,'z0':z,'sources':sources,'scope':'Diagnostic example, not a representative sample estimate'})

def learning_inputs(case,variant):
    fig,axes=plt.subplots(1,2,figsize=(10,4.8),constrained_layout=True);sources=[]
    for ax,method in zip(axes,['cage','polyroom']):
        path=ROOT/'experiments/v2/learning_benchmark'/f'{case}__{variant}__{method}'/'pipeline.json'
        if not path.exists():plt.close(fig);return
        pipeline=load(path);audit=pipeline['stages']['m3']['audit'];meta=audit['density_inputs'][0];density=np.load(meta['file'])['density']
        ax.imshow(density,cmap='gray',origin='upper',vmin=0,vmax=1)
        for i,p in enumerate(audit['predicted_floor_details'][0]['polygons']):
            p=np.array(p);p=np.vstack([p,p[0]]);ax.plot(p[:,0],p[:,1],color=plt.cm.tab10(i%10),lw=1.6)
        ax.set_title(method.upper()+' official pretrained output',loc='left',fontweight='bold');ax.set_xlabel('pixel x');ax.set_ylabel('pixel y');sources.append({'method':method,'pipeline':str(path),'normalization':meta})
    save(fig,'density_and_learning',sources)

def boundary_figure(case):
    path=ROOT/'experiments/v2/boundary_transform'/case/'projection/engineering_relations.json';state=load(path);z=min(s['z0'] for s in state['spaces']);chosen={s['id'] for s in state['spaces'] if abs(s['z0']-z)<.03}
    boundaries=[b for b in state['boundaries'] if b['zone'] in chosen];names={b['name'] for b in boundaries};windows=[w for w in state['windows'] if w['surface'] in names]
    fig=plt.figure(figsize=(12,7));ax=fig.add_subplot(111,projection='3d')
    for b in boundaries:
        color='#d95f02' if b['outside']=='Surface' else '#4c78a8';v=np.array(b['vertices']);v=np.vstack([v,v[0]])
        ax.plot(v[:,0],v[:,1],v[:,2],color=color,lw=.7,alpha=.65)
    for w in windows:ax.add_collection3d(Poly3DCollection([w['vertices']],facecolor='#31a354',edgecolor='none',alpha=.45))
    for i,s in enumerate([s for s in state['spaces'] if s['id'] in chosen]):
        c=shape(s['polygon']).centroid;ax.text(c.x,c.y,z+1.2,f'Zone {i+1}',fontsize=9)
    points=np.concatenate([np.array(b['vertices']) for b in boundaries]);mins=points.min(axis=0);maxs=points.max(axis=0);ax.set_xlim(mins[0],maxs[0]);ax.set_ylim(mins[1],maxs[1]);ax.set_zlim(mins[2],maxs[2]);ax.set_box_aspect([maxs[0]-mins[0],maxs[1]-mins[1],10])
    ax.view_init(elev=27,azim=-65);ax.set_xlabel('x (m)');ax.set_ylabel('y (m)');ax.set_zlabel('z (m)');ax.set_zticks([mins[2],(mins[2]+maxs[2])/2,maxs[2]]);ax.set_title('Explicit boundary patches and hosted windows\nOrange: paired internal sides | Blue: external/ground | Green: windows',fontsize=12)
    save(fig,'boundary_and_hosts',{'source':str(path),'first_storey_boundaries':len(boundaries),'first_storey_window_patches':len(windows)})

def kg_figure(case):
    path=ROOT/'experiments/v2/ultra'/case/'predictions.json';rows=load(path);row=next(r for r in rows if r['relation']=='hostedBy' and not r['correct_top1']);scores=np.array(row['scores']);order=np.argsort(-scores)[:5].tolist();truth=row['candidates'].index(row['target'])
    if truth not in order:order.append(truth)
    labels=[row['candidates'][i]+(' (reference)' if i==truth else '') for i in order];fig,ax=plt.subplots(figsize=(9,4.5),constrained_layout=True);ax.barh(range(len(order)),scores[order],color=['#31a354' if i==truth else '#4c78a8' for i in order]);ax.set_yticks(range(len(order)),labels);ax.invert_yaxis();ax.set_xlabel('ULTRA raw score (not a calibrated probability)');ax.set_title(f'Masked host query: {row["source"]}\nFiltered reference rank: {row["filtered_rank"]:g}',loc='left')
    save(fig,'ultra_host_example',{'source':str(path),'query':row,'selection':'First incorrect host query in fixed case; diagnostic, not aggregate performance'})

def zone_figure():
    path=ROOT/'results/v2/full_pipeline_results.json'
    if not path.exists():return
    rows=[r for r in load(path) if r.get('energy_comparison') and r['pipeline_id'].startswith('D_')]
    if not rows:return
    chosen=max(rows,key=lambda r:r['energy_comparison']['heating']['crosswalk_annual_zone_nmae']);comparison=load(Path(chosen['directory'])/'energy_comparison.json')
    fig,axes=plt.subplots(1,2,figsize=(13,5),constrained_layout=True)
    for ax,channel in zip(axes,['heating','cooling']):
        zones=[z for z in comparison['zone_metrics'] if z['channel']==channel];x=np.arange(len(zones));ax.bar(x-.2,[z['reference_kwh']/1000 for z in zones],.4,label='Reference');ax.bar(x+.2,[z['crosswalk_predicted_kwh']/1000 for z in zones],.4,label='Prediction crosswalk');ax.set_xlabel('Reference zone index');ax.set_ylabel('Annual thermal demand (MWh)');ax.set_title(channel.title());ax.margins(y=.25);ax.legend(frameon=False,loc='upper left')
    fig.suptitle(f'{chosen["case_id"]} | {chosen["variant"]} | {chosen["pipeline_id"]}',fontsize=12)
    save(fig,'zone_energy_example',{'selection':'Largest heating zone NMAE among successful learned pipelines; diagnostic only','condition':chosen,'zone_metrics':comparison['zone_metrics']})

def main():
    case='4205_4_24_34_118';variant='missing_exterior_L3_S31'
    reconstruction_figure(case,variant,'exterior_recovery', [('development','M2_short_gap','V1 short gap'),('development','M2_exterior','Exterior recovery'),('development','M2_kinetic','Kinetic adaptation'),('development','M2_factor_graph','Binary factor graph'),('learning_benchmark','cage','CAGE'),('learning_benchmark','polyroom','PolyRoom')])
    candidates=[]
    for file in (ROOT/'experiments/v2/development').glob('*__missing_interior_L3_S31__M2_factor_graph/result.json'):
        r=load(file)
        if r['status']=='ok':candidates.append((r['metrics']['space_f1'],r['job']['case_id']))
    if candidates:
        _,interior=min(candidates)
        reconstruction_figure(interior,'missing_interior_L3_S31','interior_failure', [('development','M2_none','No recovery'),('development','M2_exterior','Exterior only'),('development','M2_factor_graph','Binary factor graph'),('development','M2_gestalt','Closure/proximity')])
    learning_inputs(case,variant);boundary_figure(case);kg_figure('1028_17_46_89_255');zone_figure()

if __name__=='__main__':main()
