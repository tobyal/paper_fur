"""Actual qualitative geometry and dependency figures; no simulated performance plots."""
import sys,json,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np,pandas as pd,matplotlib.pyplot as plt,networkx as nx
from shapely.geometry import shape
from fur.io import load
from fur_v3.candidates import line

def draw(ax,geometries,color,width=1,style='-'):
    for g in geometries:
        if g.geom_type=='Polygon':draw(ax,[g.boundary],color,width,style)
        elif g.geom_type=='LineString':x,y=g.xy;ax.plot(x,y,color=color,lw=width,ls=style)
        else:draw(ax,list(getattr(g,'geoms',[])),color,width,style)

def quantitative(output):
    tables=ROOT/'results/v5/tables';f=pd.read_csv(tables/'geometry_overall.csv');p=pd.read_csv(tables/'paired_building_bootstrap.csv');c=pd.read_csv(tables/'candidate_coverage.csv');feedback=pd.read_csv(tables/'feedback_cases.csv');shared=pd.read_csv(tables/'shared_pool_cases.csv');energy=pd.read_csv(tables/'energy_cases.csv')
    fig,axes=plt.subplots(2,3,figsize=(18,10),constrained_layout=True);colors=['#8a9ba8','#a4b6c7','#ceab73','#62a0a1','#286686']
    methods=['Full-V4','Local-Routing','Without-Topology','Without-Refinement','RAEK-V5'];g=f[f.cohort.eq('independent')].set_index('method').reindex(methods)
    axes[0,0].barh(methods,g.space_f1_building_macro,color=colors);axes[0,0].set_xlim(0,1);axes[0,0].set_title('Independent buildings: Space F1');axes[0,0].set_xlabel('Building macro mean');axes[0,0].invert_yaxis()
    g=p[p.cohort.eq('independent') & p.metric.eq('space_f1')].reset_index(drop=True)
    axes[0,1].errorbar(g.building_mean_delta,np.arange(len(g)),xerr=np.vstack([g.building_mean_delta-g.ci_low,g.ci_high-g.building_mean_delta]),fmt='o',color='#286686',capsize=3);axes[0,1].set_yticks(np.arange(len(g)),g.baseline);axes[0,1].axvline(0,color='#aaaaaa',lw=1);axes[0,1].set_title('RAEK minus baseline, paired 95% CI');axes[0,1].set_xlabel('Space F1 difference; building bootstrap')
    g=c[c.cohort.eq('independent') & c.method.eq('RAEK-V5') & c.stage.isin(['initial','final'])].pivot(index='condition',columns='stage',values='global_candidate_coverage');g[['initial','final']].plot.bar(ax=axes[0,2],color=['#a4b6c7','#286686'],rot=0);axes[0,2].set_ylim(0,1.05);axes[0,2].set_title('Independent missing-wall coverage');axes[0,2].set_ylabel('Global denominator; non-empty cases')
    for cohort,color in [('historical','#a4b6c7'),('independent','#286686')]:
        values=feedback[feedback.method.eq('RAEK-V5') & feedback.cohort.eq(cohort)].delta_space_f1
        axes[1,0].hist(values,bins=np.linspace(-1,1,41),alpha=.7,color=color,label=cohort)
    axes[1,0].set_title('Actual RAEK refinement rounds');axes[1,0].set_xlabel('After minus before Space F1');axes[1,0].set_ylabel('Rounds, not independent buildings');axes[1,0].legend()
    g=shared[shared.cohort.eq('independent')].groupby(['case_id','method']).space_f1.mean().groupby('method').mean().reindex(['FinalPool-Independent','FinalPool-Joint','FinalPool-Separator','SameWalls-CCR']);axes[1,1].barh(g.index,g.values,color=['#a4b6c7','#62a0a1','#286686','#ceab73']);axes[1,1].set_xlim(0,1);axes[1,1].set_title('Same final pool / selected walls');axes[1,1].set_xlabel('Independent building macro Space F1')
    e=energy[energy.cohort.eq('independent') & energy.status.eq('ok') & energy.method.isin(['Full-V4','Local-Routing','RAEK-V5'])].pivot(index=['case_id','variant','condition','regime'],columns='method',values='cooling_crosswalk_annual_zone_nmae').reindex(columns=['Full-V4','Local-Routing','RAEK-V5']).dropna()
    if len(e):
        g=e.groupby('case_id').mean().mean();axes[1,2].bar(g.index,g.values,color=['#a4b6c7','#62a0a1','#286686'])
        axes[1,2].set_title('Annual cooling zone crosswalk error');axes[1,2].set_ylabel('Building macro NMAE; common successful inputs')
    else:
        names=['Full-V4','Local-Routing','RAEK-V5'];rows=energy[energy.cohort.eq('independent') & energy.method.isin(names)];total=rows.groupby('method').size().reindex(names);ok=rows[rows.status.eq('ok')].groupby('method').size().reindex(names,fill_value=0)
        axes[1,2].barh(names,ok,color='#62a0a1',label='Completed');axes[1,2].barh(names,total-ok,left=ok,color='#cf9b88',label='Failed')
        for i,name in enumerate(names):axes[1,2].text(total[name]/2,i,f'{ok[name]} / {total[name]} completed',ha='center',va='center',fontsize=9)
        axes[1,2].set_title('Independent EnergyPlus condition outcomes\nNo common successes for error comparison');axes[1,2].set_xlabel('Conditions, including both regimes and cache reuse');axes[1,2].legend(loc='lower right')
    for ax in axes.flat:ax.spines[['top','right']].set_visible(False);ax.grid(axis='x' if ax in [axes[0,0],axes[0,1],axes[1,1]] else 'y',alpha=.15)
    fig.suptitle('RAEK-V5: measured outcomes on frozen protocols',fontsize=16);fig.savefig(output/'measured_outcomes.png',dpi=180);plt.close(fig)
def refinement_example(candidates, inputs, output):
    """Display an actual negative feedback episode, not a schematic recovery."""
    episodes=[]
    for _,_,_,file in candidates:
        cohort=inputs[file.parent.parent.name]['cohort']
        for row in load(file)['feedback']:
            if row['delta_space_f1'] < -1e-8:
                episodes.append((cohort!='independent',row['delta_space_f1'],str(file),row))
    if not episodes:return
    _,_,source,measured=min(episodes,key=lambda x:x[:3]);file=Path(source);r=load(file.parent/'inference.json')
    level=next(t for t in r['inference']['levels'] if t['storey']==measured['storey'])
    episode=next(f for f in level['feedback'] if f['iteration']==measured['iteration'])
    truth=load(ROOT/inputs[file.parent.parent.name]['reference']);reference=[s for s in truth['spaces'] if abs(s['z0']-level['final_level']['z0'])<.01]
    fig,axes=plt.subplots(1,4,figsize=(18,4.5),constrained_layout=True)
    for ax,key,title in [(axes[0],'before','Before feedback'),(axes[1],'after','After feedback')]:
        draw(ax,[shape(s['polygon']).boundary for s in episode[key]['spaces']],'#258752',1.6)
        draw(ax,[shape(g) for g in level['final_level']['observed_lines']],'#202020',1.2)
        ax.set_title(f"{title}\nSpace F1 = {measured[key+'_space_f1']:.4f}")
    if episode['separator_gap']:draw(axes[0],[shape(episode['separator_gap']['geometry'])],'#ba3454',1.8,':')
    draw(axes[2],[shape(s['polygon']).boundary for s in reference],'#3464a4',1.8);axes[2].set_title('Reference (evaluation only)')
    bounds=np.array([shape(level['final_level']['footprint']).bounds]+[shape(s['polygon']).bounds for s in reference]);x0,y0=bounds[:,:2].min(axis=0);x1,y1=bounds[:,2:].max(axis=0);pad=max(x1-x0,y1-y0)*.05
    for ax in axes[:3]:ax.set_aspect('equal');ax.set_xlim(x0-pad,x1+pad);ax.set_ylim(y0-pad,y1+pad);ax.set_xticks([]);ax.set_yticks([])
    import textwrap
    trigger=episode['trigger']
    details=f"Measured degradation\n\nStorey: {measured['storey']}\nIteration: {measured['iteration']}\nNew candidates: {episode['new_candidates']}\nSpace F1 change: {measured['delta_space_f1']:+.4f}\nRepeated state: {episode['repeated_state']}\n\nTarget: "+textwrap.fill(str(episode['target']),32)+f"\n\nRecorded trigger state\nDangling length: {trigger['dangling_length']:.3f} m\nTopology gaps: {trigger['topology_gaps']}\nUnhosted openings: {len(trigger['unhosted_openings'])}\nConflicting assertions: {len(trigger['conflicting_assertions'])}\nSpace overlap: {trigger['space_overlap_m2']:.3f} m²\n\nBlack: observed walls\nGreen: reconstructed boundaries\nRed dots: queried gap"
    axes[3].text(0,1,details,va='top',fontsize=9,transform=axes[3].transAxes);axes[3].axis('off')
    fig.suptitle(file.parent.parent.name,fontsize=10);fig.savefig(output/'refinement_episode.png',dpi=180);plt.close(fig)
    record={'case':file.parent.parent.name,'cohort':inputs[file.parent.parent.name]['cohort'],'source':str(file.relative_to(ROOT)),'selection_rule':'most negative independent feedback episode, or most negative available episode if none independent','metrics':measured,'target':episode['target'],'trigger':episode['trigger'],'new_candidates':episode['new_candidates'],'repeated_state':episode['repeated_state']}
    (output/'refinement_episode.json').write_text(json.dumps(record,indent=2),encoding='utf-8')

def main(include_quantitative=True):
    output=ROOT/'figures/v5';output.mkdir(parents=True,exist_ok=True);candidates=[]
    inputs={j['id']:j for name in ['existing_inputs','independent_inputs'] for j in load(ROOT/f'configs/v5/{name}.json')}
    for f in sorted((ROOT/'experiments/v5_r3/matrix').glob('*/RAEK-V5/evaluation.json')):
        if not (f.parent.parent/'status.json').exists():continue
        e=load(f);row=load(f.parent/'result.json')
        if row['status']=='ok':candidates.append((e.get('exclusive_new_correct_area',0),row.get('new_candidates',0),row['case_id'].startswith('independent'),f))
    choices=[]
    for subset in [candidates,[r for r in candidates if r[2]],[r for r in candidates if not r[2]]]:
        if subset:
            f=max(subset,key=lambda r:(r[0],r[1]))[-1]
            if f not in choices:choices.append(f)
    # Include a refinement degradation if present, otherwise a no-change case.
    for f in [x[-1] for x in candidates]:
        e=load(f)
        if any(row['delta_space_f1']<0 for row in e['feedback']):choices.append(f);break
    index=[]
    for number,file in enumerate(choices[:4],1):
        r=load(file.parent/'inference.json');t=max(r['inference']['levels'],key=lambda t:(sum(f['new_candidates'] for f in t['feedback']),len(t['final_candidates'])-len(t['initial_candidates'])));cs={c['id']:c for c in t['candidates']};initial=set(t['initial_candidates']);new=set(t['final_candidates'])-initial
        fig,axes=plt.subplots(1,5,figsize=(20,4),constrained_layout=True)
        for ax,title in zip(axes,['Observed/envelope','Initial candidate pool','Acquired candidates','Selected spaces','Reference (evaluation only)']):
            if not title.startswith('Reference'):draw(ax,[shape(t['final_level']['footprint'])],'#bbbbbb');draw(ax,[shape(g) for g in t['final_level']['observed_lines']],'#202020',1.6)
            ax.set_aspect('equal');ax.set_title(title);ax.set_xticks([]);ax.set_yticks([])
        draw(axes[1],[line(cs[i]) for i in initial],'#75809a',.8,'--');draw(axes[2],[line(cs[i]) for i in new],'#e37916',2)
        draw(axes[3],[line(cs[i]) for i in t['selected']],'#258752',2)
        truth=load(ROOT/inputs[file.parent.parent.name]['reference']);draw(axes[4],[shape(s['polygon']).boundary for s in truth['spaces'] if abs(s['z0']-t['final_level']['z0'])<.01],'#3464a4',1.8)
        bounds=np.array([shape(t['final_level']['footprint']).bounds]+[shape(s['polygon']).bounds for s in truth['spaces'] if abs(s['z0']-t['final_level']['z0'])<.01]);x0,y0=bounds[:,:2].min(axis=0);x1,y1=bounds[:,2:].max(axis=0);pad=max(x1-x0,y1-y0)*.05
        for ax in axes:ax.set_xlim(x0-pad,x1+pad);ax.set_ylim(y0-pad,y1+pad)
        axes[3].set_title('Selected: '+t['hypotheses']['mode'])
        for gap in t['topology']['gaps']:draw(axes[2],[shape(gap['geometry'])],'#ba3454',1,':')
        for si,space in enumerate(s for s in r['state']['spaces'] if abs(s['z0']-t['final_level']['z0'])<.01):
            p=shape(space['polygon']);axes[3].text(p.representative_point().x,p.representative_point().y,str(si),fontsize=7)
        fig.suptitle(file.parent.parent.name+f" | floor {t['storey']} | new candidates: {len(new)}",fontsize=9);name=f'case_{number:02}_geometry.png';fig.savefig(output/name,dpi=160);plt.close(fig)
        measured=load(file.parent/'result.json');evaluation=load(file)
        index.append({'figure':name,'case':file.parent.parent.name,'cohort':inputs[file.parent.parent.name]['cohort'],'storey':t['storey'],'building_space_f1':measured['metrics']['space_f1'],'new_correct_wall_area_m2':evaluation['exclusive_new_correct_area'],'source':str(file.relative_to(ROOT)),'selection_rule':'largest correct new coverage overall/independent/existing, plus an observed refinement degradation; illustrative extremes, not distribution estimates'})
        if number==1:
            graph=nx.DiGraph();ops=t['operations'];core=[op['path'] for op in ops if any(op['operation'].endswith(n) for n in ['partition','hosts','boundaries','classify'])];paths=sorted(core,key=len,reverse=True)[:3]+[op['path'] for op in ops if 'refinement' in op['operation']][:3]
            for path in paths:
                for a,b in zip(path[:-1],path[1:]):graph.add_edge(a.replace(f"L{t['storey']}:",''),b.replace(f"L{t['storey']}:",''))
            if graph:
                fig,ax=plt.subplots(figsize=(15,8))
                if nx.is_directed_acyclic_graph(graph):
                    layers=list(nx.topological_generations(graph));pos={n:(i,-j+(len(layer)-1)/2) for i,layer in enumerate(layers) for j,n in enumerate(sorted(layer))}
                else:pos=nx.spring_layout(graph,seed=51,k=1.4)
                snapshot=load(file.parent/f"level_{t['storey']}/final/knowledge.json");kinds={n['id'].replace(f"L{t['storey']}:",''):n['kind'] for n in snapshot['nodes']};is_op=lambda n:kinds.get(n)=='RecoveryOperation'
                labels={n:n.replace('operation:','op:\n').replace('refinement:','refine:\n') for n in graph};nx.draw_networkx(graph,pos,ax=ax,labels=labels,node_size=1550,font_size=7,node_color=['#f2d4aa' if is_op(n) else '#dbe9f4' for n in graph],arrowsize=12)
                nx.draw_networkx_edge_labels(graph,pos,ax=ax,edge_labels={(a,b):'requires' if is_op(a) else 'producer' for a,b in graph.edges},font_size=6)
                ax.set_title('Executed backward paths (orange: operations; blue: knowledge)');ax.axis('off');fig.savefig(output/'executed_dependency_paths.png',dpi=160,bbox_inches='tight');plt.close(fig)
    refinement_example(candidates,inputs,output)
    if include_quantitative:quantitative(output)
    (output/'figure_index.json').write_text(json.dumps(index,indent=2));print(index)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--qualitative-only',action='store_true');args=parser.parse_args();main(not args.qualitative_only)
