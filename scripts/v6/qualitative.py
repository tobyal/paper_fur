"""Only actual case geometry; no paper framework or aggregate metric charts."""
import json,numpy as np,matplotlib.pyplot as plt
from matplotlib.path import Path as PlotPath
from matplotlib.patches import PathPatch
from shapely.geometry.polygon import orient
from shapely.geometry import shape
from common import ROOT,load,dump
from fur.io import read_geo,vertical,wall_line
from fur_v6.evidence_semantics import EvidenceContext
from fur_v2.common.geometry import line_segments
from matplotlib.lines import Line2D

OUT=ROOT/'figures/v6'

def draw(ax,faces,spaces=(),walls=(),z0=None,title=''):
    if z0 is None:z0=min([min(v[2] for v in f['vertices']) for f in faces],default=0)
    upper=next((s['z1'] for s in spaces if abs(s['z0']-z0)<.025),min([max(v[2] for v in f['vertices']) for f in faces if f['category']==0 and vertical(f) and abs(min(v[2] for v in f['vertices'])-z0)<.025],default=z0+3.2))
    for i,s in enumerate(spaces):
        if abs(s['z0']-z0)>.025:continue
        p=orient(shape(s['polygon']),1);vertices=[];codes=[]
        for ring in [p.exterior,*p.interiors]:
            vv=list(ring.coords);vertices+=vv;codes+=[PlotPath.MOVETO]+[PlotPath.LINETO]*(len(vv)-2)+[PlotPath.CLOSEPOLY]
        ax.add_patch(PathPatch(PlotPath(vertices,codes),facecolor=plt.cm.Set3(i%12),alpha=.4,edgecolor='#74808b',lw=.6))
    for f in faces:
        if not vertical(f):continue
        if f['category']==0 and abs(min(v[2] for v in f['vertices'])-z0)>.025:continue
        if f['category']==1 and not z0<float(np.mean([v[2] for v in f['vertices']]))<upper:continue
        w=wall_line(f);ax.plot(*w.xy,color='#202b35' if f['category']==0 else '#159b9d',lw=1.1 if f['category']==0 else 3.,zorder=4 if f['category']==1 else 2)
    for c in walls:
        if abs(c['z0']-z0)<.025:ax.plot([c['a'][0],c['b'][0]],[c['a'][1],c['b'][1]],color='#d34b40',lw=2)
    ax.set_aspect('equal');ax.set_title(title,fontsize=10);ax.set_xlabel('x (m)');ax.set_ylabel('y (m)');ax.grid(alpha=.12)

def main():
    OUT.mkdir(parents=True,exist_ok=True);catalog=[];inter=load(ROOT/'results/v6/evidence_interventions.json');js=load(ROOT/'configs/v5_1/identifiability_inputs.json');case='identifiability_00';fig,axes=plt.subplots(1,3,figsize=(12,4),constrained_layout=True)
    for ax,stage in zip(axes,[2,3,4]):
        j=next(j for j in js if j['case_id']==case and j['stage']==stage and j['variant']=='partitioned');r=next(r for r in inter['stages'] if r['case_id']==case and r['stage']==stage);p=load(ROOT/j['preparation']);draw(ax,p['normalized_faces'],z0=0,title=f"Stage {stage}: {j['condition']}\nV6={r['confidence']:.3f}; V5.1={r['frozen_v51_confidence']:.3f}")
        context=EvidenceContext(p['normalized_faces'],p['levels'])
        for z,geometry,_,_ in context.horizontal:
            if abs(z)<.025:
                for w in line_segments(geometry):ax.plot(*w.xy,color='#d88722',ls='--',lw=1.4)
        if stage>=3:
            for f in p['normalized_faces']:
                if f['category']==0 and vertical(f) and abs(min(v[2] for v in f['vertices'])-3.2)<.025:ax.plot(*wall_line(f).xy,color='#7857ab',ls=':',lw=1.2,alpha=.8)
    handles=[Line2D([0],[0],color=c,ls=ls,label=label,lw=2) for c,ls,label in [('#202b35','-','Observed wall'),('#d88722','--','Observed horizontal seam'),('#7857ab',':','Adjacent-storey wall'),('#159b9d','-','Observed aperture')]];fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,-.06),ncol=4,fontsize=9)
    path=OUT/'actual_evidence_stages.png';fig.savefig(path,dpi=170,bbox_inches='tight');plt.close(fig);catalog.append({'file':str(path.relative_to(ROOT)),'case_id':case,'selection':'pre-existing controlled identifiability case 00','caption':'Observed floor 0 walls (black), shared horizontal seam (orange dashed), adjacent-storey wall projections (purple dotted), aperture (cyan), and actual recomputed fixed-target scores. The final score remains below the acceptance threshold.'})
    allrows=[]
    for suite in ['diagnostic','independent','validation']:
        p=ROOT/f'results/v6/compact/{suite}_cases.json'
        if p.exists():allrows+=load(p)
    by={(r['id'],r['method']):r for r in allrows};selective=[r for r in allrows if r['method']=='V6-Selective' and r['status']=='ok' and r.get('metrics',{}).get('space_f1') is not None and (r['id'],'Frozen-V5.1') in by]
    if not selective:return
    def delta(r):return r['metrics']['space_f1']-by[(r['id'],'Frozen-V5.1')]['metrics'].get('space_f1',0)
    improved=max(selective,key=delta);clean=next((r for r in selective if r['id'].startswith('v6_test') and r['variant']=='clean' and r['condition']=='H0'),None);failure=min([r for r in selective if r['id'].startswith('v6_test')] or selective,key=lambda r:r['metrics']['space_f1']);clean_damage=next((r for r in selective if r['id'].startswith('v6_test') and r['variant']=='clean' and r['condition']=='H0' and delta(r)<-1e-9),None)
    removals=load(ROOT/'results/v6/compact/validation_revision.json')['physical_removals'];retracted=max(removals,key=lambda r:r['removed_false_inferred_wall_area_m2']);retraction=next((r for r in selective if r['id']==retracted['id']),None)
    manifest={}
    for name in ['configs/v5_1/existing_inputs.json','configs/v5_1/test_inputs.json','configs/v6/learning_inputs.json','configs/v6/test_inputs.json']:
        if (ROOT/name).exists():manifest.update({j['id']:j for j in load(ROOT/name)})
    for label,r in [('selective_improvement',improved),('preserved_clean',clean),('residual_failure',failure),('clean_h0_regression',clean_damage),('validation_false_wall_retraction',retraction)]:
        if r is None:continue
        j=manifest[r['id']];obs=read_geo(ROOT/j['path']);reference=load(ROOT/j['reference']);base=load(ROOT/by[(r['id'],'Frozen-V5.1')]['inference_directory']/'inference.json');result=load(ROOT/r['inference_directory']/'inference.json');tx=result.get('transactions',[]);chosen=max(tx,key=lambda t:len(t.get('walls_before',[]))-len(t.get('walls_after',[]))) if tx else None;z0=load(ROOT/j['preparation'])['levels'][chosen['floor']]['z0'] if chosen else min(s['z0'] for s in reference['spaces']);fig,axes=plt.subplots(1,3,figsize=(13,4.5),constrained_layout=True)
        if label=='validation_false_wall_retraction':z0=load(ROOT/j['preparation'])['levels'][retracted['floor']]['z0']
        if label=='clean_h0_regression':
            changed=next(t for t in tx if t['decision']=='Commit');z0=load(ROOT/j['preparation'])['levels'][changed['floor']]['z0']
        for ax,name,record in [(axes[0],'Frozen V5.1',base),(axes[1],'V6 Selective',result)]:draw(ax,obs,record['state']['architectural_spaces'],[record['candidates'][i] for i in record['selected']],z0,name)
        draw(axes[2],read_geo(ROOT/j['clean']),reference['spaces'],z0=z0,title='Reference (evaluation only)');fig.suptitle(r['id']+f" | whole-building Space F1: {by[(r['id'],'Frozen-V5.1')]['metrics']['space_f1']:.3f} to {r['metrics']['space_f1']:.3f}",fontsize=10);path=OUT/(label+'.png');fig.savefig(path,dpi=170);plt.close(fig);catalog.append({'file':str(path.relative_to(ROOT)),'input':r['id'],'floor_z0':z0,'selection':'largest observed Space improvement' if label=='selective_improvement' else 'first new clean H0 case' if label=='preserved_clean' else 'lowest new-test Selective Space F1','baseline_directory':by[(r['id'],'Frozen-V5.1')]['inference_directory'],'selective_directory':r['inference_directory'],'caption':'Actual observed walls black, inferred walls red, spaces colored; one selected floor. Labels report whole-building metrics, not floor metrics.'})
        if label=='validation_false_wall_retraction':catalog[-1]['selection']='validation case with greatest removed false inferred-wall area; evaluation-only illustration selection';catalog[-1]['evaluation_of_removal']=retracted
        if label=='clean_h0_regression':catalog[-1]['selection']='first new-test clean H0 case with measured Selective degradation; committed floor shown'
    dump(ROOT/'results/v6/compact/qualitative_index.json',catalog);print('FIGURES',len(catalog),flush=True)

if __name__=='__main__':main()
