"""Measured geometry examples only; no conceptual or final quantitative figures."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from shapely.geometry import shape
from common import *
from fur.io import read_geo,vertical,horizontal,wall_line
from fur_final.structural import historical,architectural

FIG=RESULTS/'figures'

def draw(ax,faces,ss,z,title):
    upper=min([s['z1'] for s in ss if abs(s['z0']-z)<.025]+[f['vertices'][0][2] for f in faces if horizontal(f) and f['vertices'][0][2]>z+.025]+[z+4.5])
    for s in ss:
        if abs(s['z0']-z)>.025:continue
        p=shape(s['polygon']);x,y=p.exterior.xy;ax.fill(x,y,alpha=.10,color='tab:blue');ax.plot(x,y,lw=.6,color='steelblue')
    for f in sorted(faces,key=lambda f:(f['category']==1,f['id'].startswith(('v3_candidate','v2_inferred')))):
        if not vertical(f) or max(v[2] for v in f['vertices'])<=z+.01 or min(v[2] for v in f['vertices'])>=upper-.01:continue
        x,y=wall_line(f).xy;color='crimson' if f['id'].startswith(('v3_candidate','v2_inferred')) else 'darkorange' if f['id'].startswith('v3_exterior') else 'royalblue' if f['category']==1 else 'black'
        ax.plot(x,y,color=color,lw=1.4 if color=='crimson' else .7)
    ax.set_aspect('equal');ax.set_title(title,fontsize=10);ax.set_xlabel('x (m)');ax.set_ylabel('y (m)');ax.grid(alpha=.15)

def main():
    FIG.mkdir(parents=True,exist_ok=True);jobs=load(CONFIG/'core_inputs.json');cases=load(CONFIG/'protocol.json')['C3']['buildings'];index=[]
    for case in cases:
        j=next(j for j in jobs if j['case_id']==case and j['condition']=='H3' and j['variant']=='missing_interior_L3_S31');p,r,aa,_=historical(j);z=p['levels'][len(p['levels'])//2]['z0'];obs=load(BASE/'core'/j['id']/'Observed-Partial/state.json');full=load(BASE/'core'/j['id']/'Integrated-EGKR/state.json');fixed=load(BASE/'X5'/j['id']/'K3/state.json')
        fig,axs=plt.subplots(1,3,figsize=(15,5));draw(axs[0],obs['faces'],obs['architectural_spaces'],z,'Observed-Partial');draw(axs[1],full['faces'],full['architectural_spaces'],z,'Integrated-EGKR (frozen Full-V4 structure)');draw(axs[2],fixed['faces'],fixed['architectural_spaces'],z,'Fixed envelope / actual recovered interior')
        fig.suptitle(f'{case} | missing interior, V4 H3 | z = {z:g} m\nBlack: observed walls; red: recovered interior; orange: recovered exterior; blue: openings',fontsize=10);fig.tight_layout();path=FIG/(case+'_C3.png');fig.savefig(path,dpi=160);plt.close(fig);index.append({'path':str(path.relative_to(ROOT)),'case_id':case,'floor_z0':z,'source':j['id'],'kind':'actual architectural geometry; no per-wall causal performance claim'})
    j=next(j for j in jobs if j['case_id']==cases[0] and j['condition']=='H3' and j['variant']=='missing_interior_L3_S31');p,_,_,_=historical(j);z=p['levels'][len(p['levels'])//2]['z0'];fig,axs=plt.subplots(1,4,figsize=(16,4.6))
    for i,ax in enumerate(axs):
        state=load(BASE/'X5'/j['id']/('K'+str(i))/'state.json');draw(ax,state['faces'],state['architectural_spaces'],z,'K'+str(i))
    fig.suptitle(cases[0]+' | one frozen recovery path; duplicate states retained',fontsize=10);fig.tight_layout();path=FIG/'X5_actual_path.png';fig.savefig(path,dpi=160);plt.close(fig);index.append({'path':str(path.relative_to(ROOT)),'kind':'actual path partitions','source':j['id']})
    # Fragment/origin colors on a fixed historical example, with no score selection.
    jj=next(j for j in jobs if j['case_id']==cases[0] and j['condition']=='H0' and j['variant']=='missing_interior_L3_S31');base=BASE/'X1/historical'/jj['id'];fig,axs=plt.subplots(1,2,figsize=(12,2.8))
    original=read_geo(base/'Room/observed.geo');fragments=read_geo(base/'Fragmented/observed.geo');origin_map=load(base/'Fragmented/representation_audit.json')['fragment_origin_map'];parent=next(f for f in sorted(original,key=lambda f:f['id']) if f['category']==0 and vertical(f) and sum(v==f['id'] for v in origin_map.values())>1);pieces=[f for f in fragments if origin_map[f['id']]==parent['id']];ab=np.asarray(wall_line(parent).coords)[[0,-1]];u=(ab[1]-ab[0])/np.linalg.norm(ab[1]-ab[0])
    for ax,name,fs in zip(axs,['Room','Fragmented'],[[parent],pieces]):
        for k,f in enumerate(fs):
            v=np.asarray(f['vertices']);x=(v[:,:2]-ab[0])@u;zz=v[:,2];ax.fill(x,zz,alpha=.35,color=['steelblue','darkorange','seagreen'][k%3]);ax.plot(np.r_[x,x[0]],np.r_[zz,zz[0]],color='black',lw=1)
        ax.set_aspect('equal');ax.set_title(name+' | origin '+parent['id']);ax.set_xlabel('distance along physical wall (m)');ax.set_ylabel('z (m)');ax.grid(alpha=.15)
    fig.suptitle('Same physical coverage; fragmentation is not additional physical evidence',fontsize=11);fig.tight_layout();path=FIG/'X1_fragmented_geometry.png';fig.savefig(path,dpi=160);plt.close(fig);index.append({'path':str(path.relative_to(ROOT)),'kind':'physically coverage-preserving fragmentation','source':jj['id']})
    if (RESULTS/'C5_models.json').exists():
        rows=load(RESULTS/'C5_models.json')
        for case in load(CONFIG/'protocol.json')['C5']['cases']:
            fig,axs=plt.subplots(1,3,figsize=(15,5));obs=read_geo(ROOT/f'experiments/paper_validation/public/{case}/original/observed.geo')
            successful=next((r for r in rows if r['case_id']==case and r['condition']=='original' and r['status']=='ok'),None)
            if successful:zs=sorted({s['z0'] for s in load(ROOT/successful['directory']/'state.json')['architectural_spaces']})
            else:
                prepared=BASE/'public'/(case+'__original__Paper-compatible')/'prepared.json'
                if prepared.exists():zs=[l['z0'] for l in load(prepared)['levels']]
                else:
                    from fur_v3.candidates import storeys
                    zs=[l['z0'] for l in storeys(obs)]
            z=zs[len(zs)//2];draw(axs[0],obs,[],z,'Original observed geometry')
            for ax,pipeline in zip(axs[1:],['Paper-compatible','Integrated-EGKR']):
                r=next(r for r in rows if r['case_id']==case and r['condition']=='original' and r['pipeline']==pipeline)
                if r['status']=='ok':state=load(ROOT/r['directory']/'state.json');draw(ax,state['faces'],state['architectural_spaces'],z,pipeline)
                else:
                    error=r.get('error','');reason='Model generation failed'
                    for needle,label in [('RuntimeBudgetExceeded','30-minute runtime limit reached'),('collapse topology','Canonical assembly rejected topology'),('space IDs must be unique','Native spaces have duplicate IDs'),('TopologyException','Geometry topology exception'),('MultiPolygon','Unsupported MultiPolygon geometry')]:
                        if needle in error:reason=label;break
                    ax.text(.5,.5,reason+'\nNo completed reconstructed model\nSee C5 report',ha='center',va='center',transform=ax.transAxes,fontsize=10);ax.set_title(pipeline);ax.set_axis_off()
            for ax in axs:ax.set_anchor('N')
            fig.suptitle(case+f' | z = {z:g} m | no independent structural truth\nBlack: observed; red/orange: inferred interior/exterior; blue: openings; shading: reconstructed spaces',fontsize=10);fig.tight_layout();path=FIG/(case+'_application.png');fig.savefig(path,dpi=150);plt.close(fig);index.append({'path':str(path.relative_to(ROOT)),'kind':'actual public result or preserved failure','case_id':case,'floor_z0':z})
    dump(RESULTS/'qualitative_index.json',index);print('QUALITATIVE',len(index),flush=True)

if __name__=='__main__':main()
