"""Measured geometry illustrations only; no conceptual or aggregate charts."""
import importlib.util,copy
import matplotlib.pyplot as plt
from shapely.geometry import shape
from common import ROOT,load,dump
from fur.io import read_geo,horizontal,wall_line,vertical
from fur_v3.candidates import horizontal_polygon
from fur_v6.evidence_semantics import EvidenceContext
from fur_v2.common.geometry import line_segments

spec=importlib.util.spec_from_file_location('v6_geometry_drawing',ROOT/'scripts/v6/qualitative.py');drawing=importlib.util.module_from_spec(spec);spec.loader.exec_module(drawing);draw=drawing.draw
OUT=ROOT/'figures/paper_validation'

def main():
    OUT.mkdir(parents=True,exist_ok=True);index=[];jobs=load(ROOT/'configs/paper_validation/independent_inputs.json');known=load(ROOT/'configs/paper_validation/development_inputs.json');by={j['id']:j for j in jobs+known}
    def finish(fig,name,metadata):
        p=OUT/(name+'.png');fig.savefig(p,dpi=170,bbox_inches='tight');plt.close(fig);index.append({'file':str(p.relative_to(ROOT)),**metadata})
    case='paper_test_00';fig,axes=plt.subplots(1,3,figsize=(13,4.5),constrained_layout=True)
    for ax,condition,label in zip(axes,['R1','R3','Arbitrary'],['Room-based patches','Merged patches','Arbitrary patches']):
        j=by[case+'__actual_'+condition];p=load(ROOT/'experiments/paper_validation/e1'/j['id']/'prepared.json');z0=p['levels'][j['target_floor']]['z0'];faces=read_geo(ROOT/j['path']);draw(ax,faces,z0=z0,title=label)
        for n,f in enumerate([f for f in faces if horizontal(f) and abs(f['vertices'][0][2]-z0)<.025 and f['normal'][2]>0]):
            poly=horizontal_polygon(f);ax.fill(*poly.exterior.xy,color=plt.cm.Set3(n%12),alpha=.3,zorder=0);ax.plot(*poly.exterior.xy,color='#dc8d20',ls='--',lw=1)
    fig.suptitle(case+' | same physical horizontal coverage, different information expression');finish(fig,'horizontal_expression',{'case_id':case,'selection':'predeclared first fresh case','caption':'Observed walls black, apertures cyan, horizontal patches colored; source coverage equality audited before reconstruction.'})
    for case,label in [('1014_42_44_625_704','development'),('paper_test_00','independent')]:
        fig,axes=plt.subplots(1,3,figsize=(13,4.5),constrained_layout=True)
        for ax,condition in zip(axes[:2],['R3','R4']):
            j=by[case+'__actual_'+condition];out=ROOT/'experiments/paper_validation/e1'/j['id'];r=load(out/'Paper-RAEK/result.json');p=load(out/'prepared.json');z0=p['levels'][j['target_floor']]['z0'];obs=read_geo(ROOT/j['path'])
            if r['status']=='ok':
                result=load(out/'Paper-RAEK/inference.json');walls=[result['candidates'][i] for i in result['selected']];value=r['metrics']['missing_recovery'];draw(ax,obs,result['state']['architectural_spaces'],walls,z0,f'{condition}: recovery={value:.3f}' if value is not None else f'{condition}: no missing-wall denominator')
            else:draw(ax,obs,z0=z0,title=condition+': '+r['status'])
        draw(axes[2],read_geo(ROOT/j['clean']),load(ROOT/j['reference'])['spaces'],z0=z0,title='Reference (evaluation only)');fig.suptitle(case+' | horizontal absent; cross-storey available vs unavailable');finish(fig,'substitution_'+label,{'case_id':case,'selection':'predeclared first original development / first fresh case, regardless outcome','caption':'Actual target-floor outputs. Red inferred physical walls; no improvement is hidden.'})
    e2=load(ROOT/'results/paper_validation/e2_independent.json');allgoals=[r for c in e2 for r in c['rows']];chosen=next((r for r in allgoals if len(r['enumeration']['minimal_support_sets'])>1),next((r for r in allgoals if r['enumeration']['minimal_support_sets']),allgoals[0] if allgoals else None))
    if chosen:
        j=by[chosen['input_id']];p=load(ROOT/'experiments/paper_validation/e1'/j['id']/'prepared.json');goal=chosen['enumeration']['goal'];cs=[p['candidates'][i] for i in goal['candidate_ids']];z0=p['levels'][goal['floor']]['z0'];fig,axes=plt.subplots(1,2,figsize=(10,4.5),constrained_layout=True);ctx=EvidenceContext(p['normalized_faces'],p['levels'])
        for ax,family in zip(axes,['horizontal','cross']):
            draw(ax,p['normalized_faces'],walls=cs,z0=z0,title=family+' support for the actual goal')
            for c in cs:
                for row in ctx.evidence(c,[family]):
                    for w in line_segments(shape(row['geometry'])):ax.plot(*w.xy,color='#d88a20' if family=='horizontal' else '#7858a7',ls='--',lw=3,alpha=.8)
        fig.suptitle(chosen['case_id']+' | measured minimal sets: '+str(chosen['enumeration']['minimal_support_sets']),fontsize=10);finish(fig,'minimal_support_geometry',{'case_id':chosen['case_id'],'goal':goal['id'],'scope':chosen['localization_scope'],'selection':'first measured multiple-minimal-set goal, otherwise first supported goal; illustration selection only','caption':'Displayed support geometries are computed from actual observations; minimal sets are rule-relative, not logical proof of physical existence.'})
    eventcase='paper_test_00__access_R1';folder=ROOT/'experiments/paper_validation/e3'/eventcase/'Remove_Observation'
    if (folder/'result.json').exists():
        r=load(folder/'result.json')
        if r['status']=='ok':
            fig,axes=plt.subplots(1,3,figsize=(13,4.5),constrained_layout=True)
            for ax,part,label in zip(axes,['before','incremental','full'],['Before actual withdrawal','Dependency update','Full recomputation']):
                state=load(folder/part/'state.json');draw(ax,state['faces'],state['architectural_spaces'],z0=3.2,title=label)
            finish(fig,'actual_dependency_update',{'case_id':'paper_test_00','event':'Remove Observation','selection':'predeclared first fresh event case','caption':'Physical geometry, spaces, boundaries, current knowledge states and actual exported IDFs are compared; engineering assembly remains whole-building.'})
    tasks=load(ROOT/'results/paper_validation/energy_execution.json');case='identifiability_00';fig,axes=plt.subplots(1,2,figsize=(10,4.5),constrained_layout=True)
    for ax,role in zip(axes,['Reference-Open','Reference-Partitioned']):
        folder=ROOT/'experiments/paper_validation/engineering_models'/case/role;state=load(folder/'state.json');r=next(r for r in tasks if r['case_id']==case and r['role']==role and r['regime']=='differential' and r['option']=='Base');label=role
        if r['status']=='ok':label+=f"\nAnnual heat+cool: {r['performance']['heating_kwh']+r['performance']['cooling_kwh']:.1f} kWh"
        else:label+='\n'+r['status']
        draw(ax,state['faces'],state['architectural_spaces'],z0=0,title=label)
    fig.suptitle('Same available observation; two declared physical structures');finish(fig,'ambiguity_and_actual_thermal_demand',{'case_id':case,'selection':'predeclared first known ambiguity family','caption':'Actual differential-operation annual Ideal Loads thermal demand, not HVAC electricity; both physical alternatives are controlled scenarios, not two predictions from one input.'})
    selection=load(ROOT/'configs/paper_validation/public_case_selection.json')['selected']
    for case in [selection[0],selection[-1]]:
        if not (ROOT/'experiments/paper_validation/public'/case/'manifest.json').exists():continue
        fig,axes=plt.subplots(1,2,figsize=(11,5),constrained_layout=True)
        for ax,condition in zip(axes,['original','controlled_missing']):
            folder=ROOT/'experiments/paper_validation/public'/case/condition;faces=read_geo(folder/'observed.geo');source=folder/'inference/inference.json'
            if source.exists():
                r=load(source);ss=r['state']['architectural_spaces'];p=load(folder/'prepared.json');z0=p['levels'][min(1,len(p['levels'])-1)]['z0'] if p['levels'] else None;draw(ax,faces,ss,[r['candidates'][i] for i in r['selected']],z0,condition if ss else condition+' | no architectural spaces')
            else:draw(ax,faces,title=condition+' | reconstruction failed')
        fig.suptitle(case+' | public design geometry; no independent reference accuracy');finish(fig,'public_'+case,{'case_id':case,'selection':'smallest/largest complexity quantiles fixed before inference; controlled target floor shown','caption':'Actual public design input and reconstructed spaces at the controlled deletion floor. Black observed walls, red inferred walls, cyan apertures, colored spaces; colors are not cross-model identity labels. The supplied author conversion output is not treated as independent truth.'})
    dump(ROOT/'results/paper_validation/compact/qualitative_index.json',index);print('QUALITATIVE FIGURES',len(index),flush=True)

if __name__=='__main__':main()
