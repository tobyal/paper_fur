"""Actual case geometry only; no conceptual or invented outcome figures."""
import sys,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import shape
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load,dump,read_geo,vertical,wall_line
from fur_v3.candidates import line
from fur_v4.recoverability import labels
from fur_v5_1.evidence import predict
from run_matrix import inputs

DEST=ROOT/'reports/v5_1/figures';DEST.mkdir(parents=True,exist_ok=True);INDEX=[]

def lines(ax,g,color='black',lw=1,ls='-'):
    if g.is_empty:return
    if g.geom_type=='Polygon':
        lines(ax,g.exterior,color,lw,ls)
        for h in g.interiors:lines(ax,h,color,lw,ls)
    elif hasattr(g,'geoms'):
        for part in g.geoms:lines(ax,part,color,lw,ls)
    else:
        xy=list(g.coords);ax.plot([p[0] for p in xy],[p[1] for p in xy],color=color,linewidth=lw,linestyle=ls)

def spaces(ax,ss,z,color='steelblue',fill=False):
    for s in ss:
        if abs(s['z0']-z)>.01:continue
        p=shape(s['polygon']);lines(ax,p,color,1.4)
        if fill:
            xy=list(p.exterior.coords);ax.fill([v[0] for v in xy],[v[1] for v in xy],color=color,alpha=.08)
    ax.set_aspect('equal');ax.set_xlabel('x (m)');ax.set_ylabel('y (m)')

def walls(ax,faces,z,z1):
    for f in faces:
        if f['category']==0 and vertical(f) and min(v[2] for v in f['vertices'])>=z-.025 and max(v[2] for v in f['vertices'])<=z1+.025:lines(ax,wall_line(f),'#333333',1.7)

def save(fig,name,description,source):
    fig.tight_layout();fig.savefig(DEST/(name+'.png'),dpi=170);plt.close(fig);INDEX.append({'file':'reports/v5_1/figures/'+name+'.png','description':description,'source':source})

if __name__=='__main__':
    jobs=inputs();main=load(ROOT/'results/v5_1/independent_matrix.json')+load(ROOT/'results/v5_1/known_matrix.json');full=[r for r in main if r['method']=='RAEK-V5.1' and r['status']=='ok']
    selected=[]
    for tag,predicate in [('clean',lambda r:r['cohort']=='new_test' and r['variant']=='clean' and r['condition']=='H0'),('recovery',lambda r:r['cohort']=='new_test' and r['variant']!='clean' and r['condition']=='H0' and r.get('committed_transactions',0)>0),('difficult',lambda r:r['cohort']=='new_test' and r['variant']!='clean' and r['condition']=='I4')]:
        r=next(r for r in full if predicate(r));selected.append((tag,r));inf=load(ROOT/r['inference_directory']/'inference.json');j=jobs[r['id']];initial=load(ROOT/r['inference_directory']/'initial_state.json');z=min(s['z0'] for s in inf['state']['architectural_spaces']);z1=min(s['z1'] for s in inf['state']['architectural_spaces'] if abs(s['z0']-z)<.01)
        fig,axes=plt.subplots(1,3,figsize=(12,4));spaces(axes[0],initial.get('architectural_spaces',initial['spaces']),z,'#888888');walls(axes[0],read_geo(ROOT/j['path']),z,z1);axes[0].set_title('Initial spaces + observed walls')
        spaces(axes[1],inf['state']['architectural_spaces'],z,'#1565c0',True)
        for i in inf['selected']:
            c=inf['candidates'][i]
            if abs(c['z0']-z)<.01:lines(axes[1],line(c),'#d32f2f',2.1)
        axes[1].set_title('V5.1 final + committed walls')
        spaces(axes[2],load(ROOT/j['reference'])['spaces'],z,'#111111');axes[2].set_title('Reference (evaluation only)');fig.suptitle(r['id']+' | Building F1 = '+f'{r["metrics"]["space_f1"]:.3f}')
        save(fig,'case_'+tag,r['id']+'：初始、最终与参考，红线为实际提交墙体。',r['inference_directory'])
    # Targeted local proposal with an actual retained/rejected or harmful decision.
    qs=load(ROOT/'results/v5_1/qualitative_candidates.json');q=next((q for q in qs if q['quality']=='harmful' and q['decision']!='Commit'),qs[0] if qs else None)
    if q:
        inf=load(ROOT/q['folder']/'inference.json');tx=next(t for t in inf['transactions'] if t['id']==q['transaction']);goal=next(g for g in inf['goals'] if g['id']==tx['goal']);z=goal['z0'];fig,ax=plt.subplots(1,3,figsize=(12,4))
        for a,ss,title in zip(ax,[tx['before_spaces'],tx['proposed_spaces'],tx['before_spaces'] if tx['decision']!='Commit' else tx['proposed_spaces']],['Before','Tentative proposal',tx['decision']+' formal result']):
            spaces(a,ss,z,'#1565c0');lines(a,shape(goal['region']),'#f57c00',2,':');a.set_title(title)
        for c in tx['proposed_walls']:lines(ax[1],line(c),'#d32f2f',2)
        fig.suptitle(q['id']+' | evaluated proposal: '+q['quality']);save(fig,'transaction_case','橙色为实际目标；提案有益/有害判断仅来自参考侧评价。',q)
        snapshot={'case':q,'goal':goal,'decision':tx['decision'],'checks':tx['validation'],'formal_before_hash':tx['formal_before_hash'],'formal_after_hash':tx['formal_after_hash'],'invalidated':tx['invalidated']};dump(ROOT/'results/v5_1/qualitative_transaction.json',snapshot)
    # Actual probability errors, searched in the frozen independent result pool.
    model=load(ROOT/'configs/v5_1/evidence_model.json');best=None
    for r in full:
        if r['cohort']!='new_test' or r['variant']=='clean':continue
        inf=load(ROOT/r['inference_directory']/'inference.json');cs=inf['candidates'];probs=predict(cs,model);ys=labels(cs,read_geo(ROOT/jobs[r['id']]['clean']));wrong=[i for i,(p,y) in enumerate(zip(probs,ys)) if p>=.9 and y<.5]
        if wrong:best=(r,inf,cs,probs,ys,wrong);break
    if best:
        r,inf,cs,probs,ys,wrong=best;c=cs[wrong[0]];fig,ax=plt.subplots(figsize=(7,5));walls(ax,read_geo(ROOT/jobs[r['id']]['path']),c['z0'],c['z1']);spaces(ax,inf['state']['architectural_spaces'],c['z0'],'#777777')
        for i in wrong:
            if abs(cs[i]['z0']-c['z0'])<.01:lines(ax,line(cs[i]),'#d32f2f',2.8)
        ax.set_title('Actual high-confidence false candidates (p >= 0.9)');save(fig,'high_confidence_error','实际高置信错误候选，说明校准修订未消除所有分布外误判。',r['inference_directory']);dump(ROOT/'results/v5_1/qualitative_high_confidence_error.json',{'id':r['id'],'candidates':[{'candidate':cs[i],'probability':probs[i],'reference_support':ys[i]} for i in wrong]})
    # Same observed geometry with two truths, followed by the strongest evidence stage.
    rows=load(ROOT/'results/v5_1/identifiability_matrix.json');rr=[r for r in rows if r['case_id']=='identifiability_00' and r['method']=='RAEK-V5.1'];fig,axes=plt.subplots(2,3,figsize=(12,7))
    for col,stage in enumerate([0,2,4]):
        r=next(r for r in rr if jobs[r['id']]['stage']==stage and r['variant']=='partitioned');inf=load(ROOT/r['inference_directory']/'inference.json');j=jobs[r['id']];z=0.;z1=min(s['z1'] for s in inf['state']['architectural_spaces']);walls(axes[0,col],read_geo(ROOT/j['path']),z,z1);axes[0,col].set_title('Ground-floor observed walls | stage '+str(stage));axes[0,col].set_aspect('equal');spaces(axes[1,col],load(ROOT/j['reference'])['spaces'],z,'#aaaaaa');spaces(axes[1,col],inf['state']['architectural_spaces'],z,'#1565c0');axes[1,col].set_title('Blue: prediction, grey: reference\nBuilding F1 '+f'{r["metrics"]["space_f1"]:.3f}')
    save(fig,'identifiability_evidence','stage 0/2/4 的底层墙体与空间投影；蓝色为预测、灰色为参考，重合处显示蓝色。水平分片、上层隔墙和开口证据未在墙体投影中显示；F1 为整栋建筑指标。','results/v5_1/identifiability_analysis.json')
    failed=load(ROOT/'results/v5_1/revisions/b0/failure_diagnostics.json')
    item=next((r for r in failed if r['id']=='v51_test_02__clean__H5'),None)
    if item:
        ss=load(ROOT/item['raw_directory']/'failed_state.json')['formal']['1'];by={s['id']:s for s in ss};fig,axes=plt.subplots(1,2,figsize=(11,5));ax=axes[0];spaces(ax,ss,3.2,'#555555')
        for pair in item['formal_overlaps']:
            overlap=shape(by[pair['space_a']]['polygon']).intersection(shape(by[pair['space_b']]['polygon']));lines(ax,overlap,'#d32f2f',3)
            if overlap.geom_type=='Polygon':
                xy=list(overlap.exterior.coords);ax.fill([v[0] for v in xy],[v[1] for v in xy],color='#d32f2f',alpha=.25)
        ax.set_title('B0 rejected model\nRed = overlapping architectural spaces')
        corrected=next(r for r in load(ROOT/'results/v5_1/b0_diagnostic_matrix.json') if r['id']==item['id'] and r['method']=='RAEK-V5.1')
        if corrected['status']=='ok':
            inf=load(ROOT/corrected['inference_directory']/'inference.json');spaces(axes[1],inf['state']['architectural_spaces'],3.2,'#1565c0');axes[1].set_title('R1 same-input diagnostic reconstruction\nSpace F1 = '+f'{corrected["metrics"]["space_f1"]:.3f}')
        save(fig,'scope_revision_b0_r1','B0 原始重叠失败与 R1 同输入诊断修订；该已接触案例不作为 R1 新独立测试。',[item['raw_directory'],corrected['inference_directory']])
    # Most extreme absolute numerical area change among the old fixed models.
    candidates=[]
    for p in (ROOT/'experiments/v5_1/boundary_preflight').glob('*/state.json'):
        state=load(p)
        if not state.get('architectural_spaces'):continue
        by={s['id']:s for s in state['spaces']}
        for s in state['architectural_spaces']:
            if s['id'] in by:
                t=by[s['id']];delta=shape(s['polygon']).symmetric_difference(shape(t['polygon'])).area;candidates.append((delta,p,s,t))
    if candidates:
        delta,p,s,t=max(candidates,key=lambda v:v[0]);fig,ax=plt.subplots(figsize=(7,5));lines(ax,shape(s['polygon']),'#333333',3);lines(ax,shape(t['polygon']),'#ef6c00',1.5,'--');ax.set_aspect('equal');ax.set_title('Architecture (black) vs thermal geometry (orange)\nSymmetric difference = '+f'{delta:.6f}'+' m2');save(fig,'canonical_geometry_change','固定原空间后的实际热工数值修订，显示对称差最大空间而非理想示意。',str(p.relative_to(ROOT)))
    dump(ROOT/'results/v5_1/qualitative_index.json',INDEX);print('FIGURES',len(INDEX),flush=True)
