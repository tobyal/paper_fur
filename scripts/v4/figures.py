#!/usr/bin/env python3
"""Actual qualitative diagnostic geometry; no conceptual or final-paper score charts."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Patch
from shapely.geometry import shape
from fur.io import load,dump,read_geo,horizontal,vertical,wall_line
from fur.evaluate import evaluate
from fur_v3.candidates import horizontal_polygon

OUT=ROOT/'figures/v4';OUT.mkdir(parents=True,exist_ok=True);RECORDS=[]
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':170})
JOBS={j['id']:j for j in load(ROOT/'configs/v4/inputs.json')}

def save(fig,name,source,rule):
    fig.savefig(OUT/(name+'.png'),bbox_inches='tight');fig.savefig(OUT/(name+'.svg'),bbox_inches='tight');plt.close(fig);RECORDS.append({'figure':name,'source':source,'selection_rule':rule})

def walls(ax,faces,z,color='#24364b',width=1.3):
    for f in faces:
        if f['category']!=0 or not vertical(f):continue
        zz=np.array(f['vertices'])[:,2]
        if zz.min()-.01<=z+1<=zz.max()+.01:
            p=np.asarray(wall_line(f).coords);ax.plot(p[:,0],p[:,1],color=color,lw=width)
    ax.autoscale_view();ax.set_aspect('equal');ax.set_xlabel('x (m)');ax.set_ylabel('y (m)')

def spaces(ax,records,z):
    for i,s in enumerate(r for r in records if abs(r['z0']-z)<.02):
        p=shape(s['polygon']);ax.add_patch(Patch(np.asarray(p.exterior.coords),facecolor=plt.cm.tab20(i%20),edgecolor='#475569',alpha=.3,lw=.7))
        for ring in p.interiors:ax.add_patch(Patch(np.asarray(ring.coords),facecolor='white',edgecolor='#475569'))
    ax.autoscale_view();ax.set_aspect('equal')

def state_panel(ax,state,z,title):
    spaces(ax,state['spaces'],z);walls(ax,state['faces'],z);ax.set_title(title,fontsize=10)

def horizontal_comparison():
    stem='4205_4_24_34_118__missing_interior_L3_S31';j=JOBS[stem+'__H0'];audit=load(ROOT/'data/v4/geometry_audits'/(stem+'__H3.json'));z=max(audit['before'],key=lambda r:r['internal_seam_length_m'])['z']
    fig,axs=plt.subplots(1,4,figsize=(15,4.4),constrained_layout=True)
    for ax,condition in zip(axs,['H0','H1','H2','H3']):
        key=stem+'__'+condition;faces=read_geo(ROOT/JOBS[key]['path']);records=load(ROOT/'data/v4/geometry_audits'/(key+'.json'));summary=next(r for r in records['after'] if abs(r['z']-z)<.01)
        for i,f in enumerate(f for f in faces if horizontal(f) and abs(f['vertices'][0][2]-z)<.02):
            g=horizontal_polygon(f)
            for p in [g] if g.geom_type=='Polygon' else g.geoms:
                ax.add_patch(Patch(np.asarray(p.exterior.coords),facecolor=plt.cm.tab20(i%20),edgecolor='#334155',alpha=.3,lw=1))
                for ring in p.interiors:ax.add_patch(Patch(np.asarray(ring.coords),facecolor='white',edgecolor='#334155'))
        ax.autoscale_view();ax.set_aspect('equal');ax.set_title(f'{condition} | {summary["faces"]} horizontal faces\ninternal seams {summary["internal_seam_length_m"]:.1f} m');ax.set_xlabel('x (m)')
    fig.suptitle(stem+f' | horizontal elevation {z:g} m');save(fig,'01_horizontal_information',{'id':stem,'z':z},'fixed development building; elevation with most original internal seams')

def recoverability():
    stem='1482_28_51_136_388__missing_interior_L3_S31';p0=load(ROOT/'experiments/v4/prepared'/(stem+'__H0')/'prepared.json');z=max(p0['levels'],key=lambda l:len(l['candidate_ids']))['z0'];fig,axs=plt.subplots(1,4,figsize=(16,5),constrained_layout=True)
    from fur_v4.recoverability import labels
    clean=read_geo(ROOT/JOBS[stem+'__H0']['clean'])
    for ax,condition in zip(axs,['H0','H1','H2','H3']):
        key=stem+'__'+condition;prep=load(ROOT/'experiments/v4/prepared'/key/'prepared.json');ys=labels(prep['candidates'],clean);walls(ax,clean,z,'#cbd5e1',3);walls(ax,prep['normalized_faces'],z)
        n=0
        for c,y in zip(prep['candidates'],ys):
            if abs(c['z0']-z)>.02:continue
            xy=np.asarray([c['a'],c['b']]);ax.plot(xy[:,0],xy[:,1],color='#16a34a' if y>=.9 else '#dc2626',lw=1.5,alpha=.8);n+=1
        ax.set_title(f'{condition}: {n} storey candidates')
    fig.suptitle(stem+f' | z={z:g} m | green: reference-supported candidates; red: unsupported');save(fig,'02_candidate_recoverability',{'id':stem,'z0':z},'fixed development case and H0 storey with most candidates; same storey in all conditions')

def evidence_failure():
    f=pd.read_csv(ROOT/'results/v4/tables/classifier_cases.csv');g=f[(f.split=='test')&(f.model=='V3-Frozen')];priority=g[g.probability_08_09_negative_count>0];rule='first historical input with a V3 probability 0.8-0.9 negative candidate'
    if priority.empty:priority=g[g.high_confidence_positive_error_count>0];rule='first historical input with V3 probability >=0.8 negative candidate'
    if priority.empty:return
    key=priority.sort_values('id').iloc[0].id;prep=load(ROOT/'experiments/v4/prepared'/key/'prepared.json');ev=load(ROOT/'experiments/v4/matrix'/key/'candidate_evaluation.json');p=next(x['probabilities'] for x in ev['classification'] if x['model']=='V3-Frozen')
    candidates=[i for i,(v,y) in enumerate(zip(p,ev['labels'])) if .8<=v<.9 and y<=.1] or [i for i,(v,y) in enumerate(zip(p,ev['labels'])) if v>=.8 and y<=.1];i=candidates[0];c=prep['candidates'][i]
    fig,axs=plt.subplots(1,2,figsize=(12,5),constrained_layout=True);walls(axs[0],prep['faces'],c['z0']);xy=np.asarray([c['a'],c['b']]);axs[0].plot(xy[:,0],xy[:,1],color='#dc2626',lw=3);axs[0].scatter(xy[:,0],xy[:,1],color='#dc2626');axs[0].set_title(f'False wall candidate {i} | p={p[i]:.4f}')
    axs[1].axis('off');table=axs[1].table(cellText=[[k,f'{v:.4f}'] for k,v in c['features'].items()],colLabels=['Observed feature','Value'],loc='center',cellLoc='left');table.auto_set_font_size(False);table.set_fontsize(9);table.scale(1,1.35);axs[1].set_title('Sources: '+', '.join(c['sources']),fontsize=9)
    fig.suptitle(key+f' | reference wall coverage={ev["labels"][i]:.3f}');save(fig,'03_high_confidence_error',{'id':key,'candidate_id':i,'probability':p[i],'reference_coverage':ev['labels'][i]},rule+'; candidate order breaks ties; diagnostic only')

def ambiguity():
    rows=load(ROOT/'results/v4/hypothesis_diagnostics.json')
    if not rows:return
    key=rows[0]['id'];group=[r for r in rows if r['id']==key];z=group[0]['z0'];fig,axs=plt.subplots(1,len(group),figsize=(5*len(group),5),squeeze=False,constrained_layout=True)
    for ax,r in zip(axs.flat,group):
        state=load(ROOT/'experiments/v4/hypotheses'/key/f'H{r["rank"]}'/'inference.json')['state'];state_panel(ax,state,z,f'Hypothesis {r["rank"]} | score={r["score"]:.2f}\nbuilding F1={r["metrics"]["space_f1"]:.3f}')
    fig.suptitle(key+f' | competing partitions at z={z:g} m');save(fig,'04_spatial_ambiguity',{'id':key,'z0':z},'first predeclared ambiguity simulation case; actual alternatives from identical feedback pool')

def feedback():
    g=pd.read_csv(ROOT/'results/v4/graph_changes.csv');g=g[g.controlled_feedback_changed.fillna(False).astype(bool)]
    if g.empty:return
    keys=[g.sort_values('id').iloc[0].id];positive=g[g.feedback_space_f1_delta>1e-10].sort_values('id')
    if len(positive) and positive.iloc[0].id not in keys:keys.append(positive.iloc[0].id)
    fig,axs=plt.subplots(len(keys),3,figsize=(15,4.6*len(keys)),squeeze=False,constrained_layout=True);sources=[]
    for row,key in enumerate(keys):
        folder=ROOT/'experiments/v4/matrix'/key;before=load(folder/'controlled_feedback_before/state.json');after=load(folder/'GEKR-V3/inference.json')['state'];prep=load(ROOT/'experiments/v4/prepared'/key/'prepared.json');d=load(folder/'constraint_diagnostics.json')
        a=next(r['selected'] for r in d['counterfactuals'] if r['method']=='NoFeedback-FixedPool');b=next(r['selected'] for r in d['counterfactuals'] if r['method']=='Feedback-FixedPool');changed=sorted(set(a)^set(b));z=prep['candidates'][changed[0]]['z0']
        delta=next(r['metrics']['space_f1'] for r in d['counterfactuals'] if r['method']=='Feedback-FixedPool')-next(r['metrics']['space_f1'] for r in d['counterfactuals'] if r['method']=='NoFeedback-FixedPool')
        walls(axs[row,0],prep['faces'],z);axs[row,0].set_title(key.replace('__','\n',1)+f'\nObserved + exterior | building F1 delta={delta:+.4f}',fontsize=9);state_panel(axs[row,1],before,z,'Same-pool choice without feedback');state_panel(axs[row,2],after,z,'Same-pool choice with feedback')
        for ax,ids,color in [(axs[row,1],set(a)-set(b),'#d97706'),(axs[row,2],set(b)-set(a),'#15803d')]:
            for index in ids:
                c=prep['candidates'][index]
                if abs(c['z0']-z)<.02:
                    xy=np.asarray([c['a'],c['b']]);ax.plot(xy[:,0],xy[:,1],color=color,lw=3)
        sources.append({'id':key,'z0':z,'changed_candidates':changed,'space_f1_delta':delta})
    fig.suptitle('Actual fixed-pool feedback: selection change and spatial improvement\norange: removed by feedback; green: added by feedback')
    save(fig,'05_knowledge_feedback',sources,'first sorted actual fixed-pool selection change, plus first sorted positive space-F1 change when different; diagnostic illustrations, not population estimates')

def preservation():
    f=pd.read_csv(ROOT/'results/v4/tables/exterior_cases.csv');f=f[f.condition=='H0'];p=f.pivot(index='id',columns='method',values='fixed_false_added_wall_area_m2')
    clean_ids=f[f.variant=='clean'].id.unique();damaged_ids=f[f.variant!='clean'].id.unique()
    keys=[p.loc[clean_ids].Original.sort_values(ascending=False,kind='stable').index[0],(p.loc[damaged_ids].Original-p.loc[damaged_ids].EvidenceAware).sort_values(ascending=False,kind='stable').index[0]]
    fig,axs=plt.subplots(2,4,figsize=(17,9),constrained_layout=True);sources=[]
    for row,key in enumerate(keys):
        job=JOBS[key];prep=load(ROOT/'experiments/v4/prepared'/key/'prepared.json');original=load(ROOT/'experiments/v4/exterior'/key/'Original/prepared.json')['faces']
        added=[face for face in original if face['id'].startswith('v3_exterior_')]
        z=max(prep['levels'],key=lambda l:sum(wall_line(face).length for face in added if abs(min(v[2] for v in face['vertices'])-l['z0'])<.02))['z0']
        state_panel(axs[row,0],{'spaces':load(ROOT/job['reference'])['spaces'],'faces':read_geo(ROOT/job['clean'])},z,f'Reference | {job["split"]} | z={z:g} m\n{job["case_id"]} | {job["variant"]}')
        for ax,method in zip(axs[row,1:],['Original','EvidenceAware','StructurePreserving']):
            out=ROOT/'experiments/v4/exterior'/key/method;state=load(out/'inference.json')['state'];state_panel(ax,state,z,method+f'\nwhole-building fixed false area={p.loc[key,method]:.1f} m²')
            walls(ax,[face for face in state['faces'] if face['id'].startswith('v3_exterior_')],z,color='#dc2626',width=2)
        xlimits=[ax.get_xlim() for ax in axs[row]];ylimits=[ax.get_ylim() for ax in axs[row]]
        for ax in axs[row]:ax.set_xlim(min(a for a,b in xlimits),max(b for a,b in xlimits));ax.set_ylim(min(a for a,b in ylimits),max(b for a,b in ylimits))
        sources.append({'id':key,'z0':z})
    fig.suptitle('Exterior policy: retained clean-case error and measured damaged-case change | red: added exterior walls')
    save(fig,'06_structure_preservation',sources,'all core H0: clean case with greatest Original fixed false area, and damaged case with greatest measured reduction; storey with most added exterior length; diagnostic selection, not tuning')

def boundaries():
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    rows=load(ROOT/'results/v4/hypothesis_diagnostics.json')
    if not rows:return
    key=rows[0]['id'];group=[r for r in rows if r['id']==key][:2];z=group[0]['z0'];fig=plt.figure(figsize=(12,5))
    for i,r in enumerate(group):
        state=load(ROOT/'experiments/v4/hypotheses'/key/f'H{r["rank"]}'/'inference.json')['state'];ax=fig.add_subplot(1,len(group),i+1,projection='3d');ids=[s['id'] for s in state['spaces'] if abs(s['z0']-z)<.02];vertices=[]
        for b in state['boundaries']:
            if b['zone'] not in ids:continue
            vertices+=b['vertices'];ax.add_collection3d(Poly3DCollection([b['vertices']],facecolor=plt.cm.tab20(ids.index(b['zone'])%20),edgecolor='#475569',alpha=.2,linewidth=.5))
        v=np.asarray(vertices);lo=v.min(axis=0);hi=v.max(axis=0);span=np.maximum(hi-lo,1);factor=max(1.,.2*max(span[:2])/span[2]);span[2]*=factor
        ax.set(xlim=(lo[0],hi[0]),ylim=(lo[1],hi[1]),zlim=(lo[2],hi[2]),xlabel='x (m)',ylabel='y (m)',zlabel='z (m)',title=f'Hypothesis {r["rank"]}: actual engineering boundaries\nvertical display scale ×{factor:.1f}');ax.set_zticks([lo[2],hi[2]]);ax.grid(False);ax.set_box_aspect(span);ax.view_init(elev=25,azim=-55)
    fig.suptitle(key);fig.tight_layout();save(fig,'07_engineering_boundaries',{'id':key,'z0':z},'same actual hypotheses as ambiguity experiment; only ambiguous storey shown')

def failure():
    f=pd.read_csv(ROOT/'results/v4/tables/geometry_cases.csv');g=f[(f.method=='Full-V4')&(f.split=='test')&(f.condition=='H5')&(f.variant=='missing_interior_L3_S31')&(f.status=='ok')];key=g.sort_values(['space_f1','id']).iloc[0].id;j=JOBS[key];truth=load(ROOT/j['reference']);folder=ROOT/'experiments/v4/matrix'/key;full=load(folder/'Full-V4/inference.json')['state'];levels=sorted({s['z0'] for s in truth['spaces']});scores=[]
    for z in levels:
        a=[s for s in full['spaces'] if abs(s['z0']-z)<.02];b=[s for s in truth['spaces'] if abs(s['z0']-z)<.02];m=evaluate({'spaces':a,'adjacency':[]},{'spaces':b,'adjacency':[]});scores.append((m['space_f1'],-m['area_relative_error'],z))
    floor_f1,_,z=min(scores);fig,axs=plt.subplots(2,3,figsize=(14,9),constrained_layout=True);state_panel(axs[0,0],{'spaces':truth['spaces'],'faces':read_geo(ROOT/j['clean'])},z,'Reference (evaluation only)');walls(axs[0,1],read_geo(ROOT/j['path']),z);axs[0,1].set_title('Observed H5 geometry')
    for ax,method in zip([axs[0,2],*axs[1]],['GeometryEvidence','GEKR-V3','V4-Evidence','Full-V4']):
        path=folder/method/'inference.json'
        if path.exists():state_panel(ax,load(path)['state'],z,method)
        else:ax.text(.5,.5,'Recorded reconstruction failure',ha='center',transform=ax.transAxes);ax.set_title(method)
    fig.suptitle(key+f' | worst Full-V4 storey F1={floor_f1:.3f}, z={z:g} m');save(fig,'08_information_failure',{'id':key,'z0':z,'storey_f1':floor_f1},'lowest historical H5 severe-internal Full-V4 building F1; then worst storey F1 and area error')

def main():
    for fn in [horizontal_comparison,recoverability,evidence_failure,ambiguity,feedback,preservation,boundaries,failure]:fn()
    dump(OUT/'manifest.json',RECORDS);print('qualitative figures',len(RECORDS),flush=True)
if __name__=='__main__':main()
