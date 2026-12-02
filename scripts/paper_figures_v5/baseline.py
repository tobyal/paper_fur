"""The thirty manuscript questions, mapped to immutable saved observations."""
from data import *
from space_identity import attach
from copy import deepcopy
import re

SOURCEMAP={1:['D03','D04','R03'],2:['K07'],3:['D04','Q07'],4:['R01'],5:['K03'],6:['K02','K05'],7:['D01','A01'],8:['D03','D05'],9:[],10:['R03'],11:['Q04'],12:['R01','R02'],13:['R05'],14:['Q01','Q02'],15:['Q03'],16:[],17:['K01','K02'],18:['K03'],19:['K04','K05'],20:['K07'],21:['E01'],22:['E02'],23:['E03'],24:['E04'],25:['E06'],26:['S01'],27:['S02'],28:['L01','L02'],29:['A02','K07'],30:['A04']}
EXPERIMENT={1:'Motivation',2:'Method',3:'Method',4:'Method',5:'Method',6:'Method',7:'Dataset design',8:'Controlled interventions',9:'V4 source availability',10:'Historical X2',11:'Historical X2',12:'C1',13:'C1',14:'C1',15:'V4 common-pool classifier comparison',16:'V4 common-pool joint inference',17:'C2',18:'C2',19:'C1 / C2 / C3',20:'C1 / C2 / C3',21:'C3',22:'C3',23:'C3',24:'C3',25:'C3 local knowledge-performance traces',26:'C3',27:'C3',28:'C4',29:'C5',30:'C5'}
COUNTS={1:(1,1),2:(None,None),3:(None,None),4:(None,None),5:(None,None),6:(None,None),7:(30,30),8:(1,1),9:(11,11),10:(1,1),11:(11,{'coverage_and_recall':9,'space_and_adjacency':11}),12:(3,3),13:(1,1),14:(12,{'clean_buildings':12,'missing_buildings':11,'inputs':46}),15:(11,11),16:(12,{'all_inputs':328,'H0_inputs':52,'H3_inputs':46,'I4_inputs':23}),17:(1,1),18:(1,1),19:(46,{'equivalence_inputs':46,'interventions':9,'IDF_equal':12}),20:(1,1),21:(3,{'buildings':3,'records_per_method_per_panel':6}),22:(1,1),23:(3,3),24:(1,1),25:(3,3),26:(3,{'buildings':3,'records_per_method_per_panel':6}),27:(48,{'repeated_task_records_per_baseline':48,'independent_buildings':3}),28:(2,2),29:(8,{'models':4,'annual_tasks':8}),30:(16,{'models_completed':6,'tasks_completed':12,'tasks_planned':32})}

def old(key):
    a=deepcopy(load(f'results/paper_figures_v2/plot_data/{key}.json'))
    SOURCES.update(s['path'] for s in a['sources'])
    return a['panels']

def choose(key,indices,titles=None):
    pp=old(key);selected=[pp[i-1] for i in indices]
    if titles:
        for p,t in zip(selected,titles):p['short_title']=t
    return selected

def identity(pp,anchor=None,public=False):
    for p in pp:
        if p['kind'] in ['geom2d','adjacency','spatial','candidate'] and p.get('path'):
            a=anchor or p.get('reference_state') or p.get('reference')
            if a:attach(p,a,public)
    return pp

def common_spec(n,panels,**kw):
    titles=dict((int(k),v) for k,v in re.findall(r'^## Fig\. (\d+)\. (.+)$',path('references/paper_figures_v3/USER_BRIEF.md').read_text(encoding='utf-8'),re.M))
    section='Introduction' if n==1 else 'Methodology' if n<7 else 'Experimental design' if n<9 else 'Results'
    names=[s['name'] for p in panels for s in p.get('series',[])]
    spec=dict(figure_id=f'Fig_{n:02}',title=titles[n],section=section,experiment_id=EXPERIMENT[n],
        source_v2_figures=SOURCEMAP[n],source_experiment=EXPERIMENT[n],panels=panels,
        selection_rule='Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.',
        case_ids=sorted({p.get('case_id') for p in panels if p.get('case_id')}),
        conditions=sorted({p.get('condition') for p in panels if p.get('condition')}),
        method_roles=sorted(set(names)),statistical_unit='building; repeated conditions are not independent buildings',
        planned_N=COUNTS[n][0],effective_N=COUNTS[n][1],
        scientific_checks=['Source files hashed','Saved measurements only','Reference geometry used only for evaluation/display','NA retained separately from zero'],
        source_paths=list(SOURCES),caption='',limitations='',**kw)
    return spec

def flow_panel(title,texts,columns=3,edges=None):
    rows=math.ceil(len(texts)/columns);nodes=[]
    for i,t in enumerate(texts):
        row,col=divmod(i,columns);x=col/columns+.025;y=1-(row+1)/rows+.07
        nodes.append(dict(id=str(i),text=t,box=[x,y,1/columns-.07,1/rows-.16]))
    return panel('flow',title,nodes=nodes,edges=edges or [(str(i),str(i+1)) for i in range(len(texts)-1)],schematic=True)

def methods(n):
    if n==1:
        j=job(condition='H0')
        context=choose('D03',[2],['Incomplete observed building / H0'])[0]
        context.update(mode='whole',storey_only=False);context.pop('context_storeys',None)
        seam=choose('D04',[7],['Horizontal surface fragments / H0'])[0]
        seam['classify_seams']=False
        continuation=choose('D03',[6],['Wall continuity and openings / H0'])[0];continuation.update(horizontal=False,crop=[24,48,24,48])
        adjacent=choose('R03',[2],['Adjacent-storey geometry / H3'])[0]
        recovered=panel('geom2d','Recovered walls and spaces / H0',path=rel(core(j)),z=13.5,labels=True,reference=j['clean'],observed=context['path'],case_id=j['case_id'])
        pp=[context,seam,continuation,adjacent,recovered];identity(pp,j['reference'])
        for p,slot in zip(pp,[[0,0,2,1],[0,1,1,1],[1,1,1,1],[1,2,1,1],[0,2,1,1]]):p['slot']=slot
        return common_spec(n,pp,cols=3,rows=2,height_mm=140,geometry_legend=True)
    if n==2:
        texts=['Observed geometry\n+ engineering settings','Normalization\n+ initial CCR','Multi-source candidates\n+ frozen scoring','Atomic cells\n+ joint hypotheses','Physical walls\n+ architectural spaces','A: saved decisions\nB: post-hoc verification','Canonical thermal zones\n+ shared interfaces','C: engineering entities\n+ RDF model readback','EnergyPlus BEM\n+ task assessment']
        p=flow_panel('Actual computational dependencies',texts,3)
        p['nodes'][3]['box'][0],p['nodes'][5]['box'][0]=p['nodes'][5]['box'][0],p['nodes'][3]['box'][0]
        off=flow_panel('Offline representation adaptation',['H0–H3 development\n44 buildings','Validation selection\n13 buildings','Frozen evidence model\n14 features; C = 3'],3)
        return common_spec(n,[p,off],cols=1,height_mm=155,height_ratios=[2.8,1])
    if n==3:
        pp=[flow_panel('Six observed information carriers',['Horizontal\nsurfaces','Wall\ncontinuation','Collinear\ngaps','Cross-storey\nconfigurations','Opening\nassociations','Initial CCR\nboundaries'],3,edges=[]),
            flow_panel('From geometric support to candidate evidence',['Clip to floor domain\n+ remove observed walls','Node common segments\n+ retain source sets','14 geometric features\n+ standardized logit'],3),
            flow_panel('Offline adaptation and frozen use',['Train: H0–H3\nobserved features','Validate and freeze\nC = 3; threshold 0.5','Score actual candidates\nReference excluded'],3)]
        pp[0]['edges']=[]
        return common_spec(n,pp,cols=1,height_mm=180)
    if n==4:
        p=flow_panel('Actual structural–spatial mechanism',['Observed + candidate\nboundary network','Common atomic\nspatial arrangement','Candidate subset S\nblocks cell edges','Connected cells\nform architectural spaces','Evidence + partition\n+ engineering objective','Fixed bounded hypotheses\n+ geometric feedback'],3)
        pp=[p,panel('values','Frozen terms and limits',rows=[('Evidence','log odds × capped length'),('Partition / engineering','2 / 2'),('Preservation / modification','0.5 / 0.04'),('Feedback','3 × geometric violations'),('Visited hypotheses','192 / storey; beam 6'),('V4 added penalties','Both selected weights = 0')])]
        return common_spec(n,pp,cols=1,height_mm=155,height_ratios=[2,1.3])
    if n==5:
        p=flow_panel('Roles and direction of evidence',['A: actual decision record\n14 features, p, selection','Wall-existence\nassertion','B: post-hoc checks\napplicability + geometry','Recovered physical\nwall geometry','Architectural / thermal\nengineering objects','C: task dependency\n+ model readback'],3,
            edges=[('1','0','usedByDecision'),('1','2','validatedBy'),('3','1','dependsOn'),('4','1','dependsOn'),('4','3','boundedByPhysical'),('5','4','dependsOn')])
        return common_spec(n,[p],cols=1,height_mm=130)
    if n==6:
        p=flow_panel('Shared interface and explicit ownership',['Canonical thermal\nzone A','One shared geometric\ninterface I','Canonical thermal\nzone B','Outward boundary A\n+ pairedWith B','RDF consistency\n+ readback','Outward boundary B\n+ pairedWith A'],3,
            edges=[('3','0','bounds'),('5','2','bounds'),('3','1','derivedFrom'),('5','1','derivedFrom'),('3','5','pairedWith',.45),('5','3','pairedWith',.45),('1','4','readback')])
        p2=flow_panel('Knowledge-consistent BEM assembly',['Architectural spaces\n→ canonical thermal zones','0.02 m cluster diameter\n+ narrow-space protection','Shared geometry\n+ opposite orientations','bounds / hostedBy /\nreciprocal pairedWith','Geometry + semantic\nvalidation','Actual IDF\nEnergyPlus 23.1'],3)
        p['nodes']=[q for q in p['nodes'] if q['id']!='4']
        p['edges']=[('3','0','bounds'),('5','2','bounds'),('3','1','derivedFrom'),('5','1','derivedFrom'),('3','5','pairedWith',.45,[.5,.04]),('5','3','pairedWith',.45,[.5,.40])]
        return common_spec(n,[p,p2],cols=1,height_mm=200)

def datasets(n):
    if n==7:
        pp=choose('D01',[1,7,9,11,13,3],['Historical core: 12 buildings','Repeated grid: 4','Weak grid: 2','Repeated corridor: 4','Varying corridor: 2','Controlled ambiguity: 2'])
        pp+=choose('A01',[1,4,7,10],['Public 02','Public 04','Public 07','Public 10'])
        return common_spec(n,pp,cols=5,height_mm=110)
    pp=choose('D03',[5,6,7],['Complete reference','Missing walls / H0','Missing walls / H3'])
    pp+=choose('D05',[1,2,3,4],['R1: H0 / retained','R2: H0 / removed','R3: H3 / retained','R4: H3 / removed'])
    for i,p in enumerate(pp[:3]):p['slot']=[0,i,1,1]
    for i,p in enumerate(pp[3:]):p['slot']=[1,i,1,1]
    return common_spec(n,pp,cols=4,rows=2,height_mm=135)

def mechanism_stats(n):
    target=OUT/'extracted'
    if n==9:
        f=frame(target/'Fig_09_source_buildings.csv');ov=frame(target/'Fig_09_overlap_means.csv')
        sources=['v1_horizontal','wall_extension','collinear_gap','adjacent_storey','opening_host','initial_ccr','all']
        names=['Horizontal','Continuation','Collinear gap','Cross-storey','Opening','Initial CCR','All sources']
        pp=[]
        for metric,title in [('coverage','Covered missing-wall area'),('exclusive_coverage','Exclusive source coverage'),('false_candidate_area_m2','False candidate area')]:
            series=[]
            active_sources=sources[:6] if metric=='exclusive_coverage' else sources
            for condition in ['H0','H3']:
                groups=[f[(f.condition==condition)&(f.source==s)][metric].dropna().tolist() for s in active_sources]
                series.append(dict(name=condition,y=[np.mean(v) if v else None for v in groups],points=groups))
            pp.append(panel('sourcecoverage',title,labels=names[:len(active_sources)],series=series,xlabel='Area (m²)' if 'area' in metric else 'Eligible missing-wall fraction',xlim=[-max(f[metric])*.015,max(f[metric])*1.05] if 'area' in metric else [-.025,1.05]))
        for condition in ['H0','H3']:
            group=ov[ov.condition==condition];a=np.zeros((6,6))
            for i,x in enumerate(sources[:6]):
                for j,y in enumerate(sources[:6]):
                    v=group[(group.source_a==x)&(group.source_b==y)]
                    if v.empty:v=group[(group.source_a==y)&(group.source_b==x)]
                    a[i,j]=v.shared_coverage.iloc[0] if len(v) else f[(f.condition==condition)&(f.source==x)].coverage.mean() if x==y else np.nan
            pp.append(heat(condition+' / shared source coverage',a.tolist(),['Hor.','Cont.','Gap','Cross','Open.','CCR'],['Horizontal','Continuation','Gap','Cross-storey','Opening','CCR'],vmin=0,vmax=1,fmt='{:.2f}'))
        pp[0]['slot']=[0,0,1,1];pp[1]['slot']=[0,1,1,1];pp[2]['slot']=[2,0,1,2];pp[3]['slot']=[1,0,1,1];pp[4]['slot']=[1,1,1,1]
        return common_spec(n,pp,cols=2,rows=3,height_mm=210,height_ratios=[1,1.05,.8])
    if n==15:
        f=frame(target/'Fig_15_16_severe_common_pool.csv');methods=['Classifier-Cell','V4-Classifier-Cell','GEKR-Adapted']
        pp=[]
        for metric in ['missing_wall_recall','space_f1','adjacency_f1']:
            q=summary_bars(f[f.method.isin(methods)],metric,'condition','method',METRICS[metric],order=['H0','H3'],methods=methods,ylim=[-.03,1.07]);q['kind']='dots';q['legend']=False;pp.append(q)
        # Direct within-building pairs make adaptation magnitude visible without ID-order lines.
        for metric in ['missing_wall_recall','space_f1','adjacency_f1']:
            pp.append(panel('paired',METRICS[metric]+' / paired',series=[dict(name=c,x=f[(f.condition==c)&(f.method=='Classifier-Cell')].sort_values('case_id')[metric].tolist(),y=f[(f.condition==c)&(f.method=='V4-Classifier-Cell')].sort_values('case_id')[metric].tolist(),color='#516a89' if c=='H0' else '#bb7839') for c in ['H0','H3']],xlabel='Classifier-Cell',ylabel='Adapted-Classifier-Cell',xlim=[0,1.04],ylim=[0,1.04],diagonal=True,count_duplicates=True))
        return common_spec(n,pp,cols=3,height_mm=150,method_legend=methods)
    if n==16:
        example=load(target/'Fig_16_actual_example.json');j=example['job'];prep=load(example['prepared_path']);z=example['z']
        pp=[panel('atomic','Shared atomic cells',arrangement=example['atomic_arrangement'],candidates=[c for c in prep['candidates'] if abs(c['z0']-z)<.025],changed=example['changed_candidates']),
            panel('geom2d','Direct partition',path=example['direct_path'],z=z,reference=j['clean'],observed=j['path'],labels=True),
            panel('geom2d','Joint evaluation',path=example['joint_path'],z=z,reference=j['clean'],observed=j['path'],labels=True)]
        from shapely.geometry import shape
        xmin,ymin,xmax,ymax=shape(example['atomic_arrangement']['footprint']).bounds
        for p in pp:p['crop']=[xmin-2,xmax+2,ymin-2,ymax+2]
        identity(pp,j['reference'])
        f=frame(target/'paired_building_bootstrap.csv');f=f[(f.method=='GEKR-Adapted')&(f.baseline=='V4-Classifier-Cell')]
        for metric in ['space_f1','adjacency_f1']:
            rows=[]
            for scope in ['historical all','historical H0','historical H3','historical I4']:
                r=f[(f.scope==scope)&(f.metric==metric)].iloc[0];rows.append(dict(label=scope.replace('historical ','')+f' (n={int(r.paired_conditions)})',value=r.mean_building_delta,ci=[r.ci_low,r.ci_high],method='GEKR-Adapted'))
            pp.append(panel('forest',METRICS[metric]+' / existing 95% CI',rows=rows,xlabel='Joint − direct (building macro mean)'))
        for i,p in enumerate(pp[:3]):p['slot']=[0,i*2,1,2]
        pp[3]['slot']=[1,0,1,3];pp[4]['slot']=[1,3,1,3]
        s=common_spec(n,pp,cols=6,rows=2,height_mm=155,height_ratios=[1,.9]);s['selection_rule']=example['rule'];return s

def reconstruction(n):
    if n==10:
        pp=old('R03');short=['Remote context','Observed support','Target candidates','Recovered spaces']
        for i,p in enumerate(pp):p['short_title']=('R3 / ' if i<4 else 'R4 / ')+short[i%4]
        identity(pp,job()['reference']);return common_spec(n,pp,cols=4,height_mm=125,geometry_legend=True)
    if n==11:
        pp=old('Q04');pp=pp[:4]+[pp[5],pp[6],pp[7],pp[4]]
        for p in pp:p['legend']=False
        return common_spec(n,pp,cols=2,height_mm=255,height_ratios=[1,1,1,1])
    if n==12:
        pp=choose('R01',[2,3,4,5,6,8,9,10,11,12,14,15,16,17,18]);roles=['Reference','Observed','CCR-Full','GeometryEvidence','EGKR']
        for i,p in enumerate(pp):
            row=i//5;p['short_title']=roles[i%5];p['labels']=True
            if i%5==0:p['row_label']=['1196 / H3','2193 / H3','5914 / H0'][row]
            attach(p,pp[row*5]['path'])
            if row==1:p['label_offsets']={'S12':[-6,10],'S13':[-3,-3]}
        return common_spec(n,pp,cols=5,height_mm=155,geometry_legend=True)
    if n==13:
        pp=old('R05');identity(pp,pp[0]['path'])
        for p,t in zip(pp,['Reference','CCR-Full','GeometryEvidence','EGKR']):p['short_title']=t
        return common_spec(n,pp,cols=2,height_mm=150,adjacency_legend=True)
    if n==14:
        f=c1rows();f=f[f.method.isin(['CCR-Full','GeometryEvidence','Integrated-EGKR'])];f['group']=f.variant+' / '+f.condition
        pp=[]
        for metric in ['missing_wall_recall','wall_surface_f1','false_added_wall_area_m2','space_f1','adjacency_f1']:
            groups=['Missing / H0','Missing / H3'] if metric=='missing_wall_recall' else ['Clean / H0','Clean / H3','Missing / H0','Missing / H3']
            p=summary_bars(f,metric,'group','method',{'wall_surface_f1':'Wall surface F1','false_added_wall_area_m2':'False-added walls'}.get(metric,METRICS.get(metric,metric)),order=groups,methods=['CCR-Full','GeometryEvidence','Integrated-EGKR'],ylabel='Area (m²)' if 'area' in metric else 'F1' if 'f1' in metric else 'Recall');p.update(kind='dots',legend=False)
            if 'area' not in metric:p['ylim']=[-.02,1.07]
            p['labels']=[s.replace(' / ','\n') for s in p['labels']]
            pp.append(p)
        for i,p in enumerate(pp):p['slot']=[i//2,i%2,1,1] if i<4 else [2,0,1,2]
        return common_spec(n,pp,cols=2,rows=3,height_mm=210,method_legend=['CCR-Full','GeometryEvidence','Integrated-EGKR'])

def knowledge(n):
    if n==17:
        from entity_case import linked_entities
        pp=linked_entities()+choose('K02',[7],['Geometric correspondence'])
        # Reorder thermal rows against actual maximal overlap, not lexical IDs.
        h=pp[-1];a=np.array(h['values']);order=list(np.argmax(a,axis=1)) if len(set(np.argmax(a,axis=1)))==a.shape[1] else list(range(a.shape[1]))
        h['values']=a[:,order].tolist();h['thermal_ids']=[h['thermal_ids'][i] for i in order]
        arch=pp[3]['display_ids'];therm=pp[4]['display_ids'];h['xlabels']=[therm[x] for x in h['thermal_ids']];h['ylabels']=[arch[x] for x in h['architectural_ids']]
        h['axis_definition']='Rows: architectural spaces; columns: canonical thermal zones; overlap / architectural area'
        pp[0]['slot']=[0,0,1,1];pp[1]['slot']=[0,1,1,1];pp[2]['slot']=[1,0,1,2];pp[3]['slot']=[2,0,1,1];pp[4]['slot']=[2,1,1,1];pp[5]['slot']=[3,0,1,2]
        return common_spec(n,pp,cols=2,rows=4,height_mm=265,height_ratios=[.9,1.3,1,.8])
    if n==18:
        pp=old('K03');loc=deepcopy(pp[1]);loc.pop('crop',None);loc['short_title']='Whole-floor assertion locator'
        loc['locator_label']='c37'
        detail=pp[1];detail['short_title']='Saved 0.1 m candidate';detail['crop']=[35.78,36.22,35.83,36.27];detail['highlight_segment']=detail['candidate_locator'];detail['locator_label']='c37'
        features=pp[2];rows=[[name.replace('_',' '),f'{value[0]:.4g}'] for name,value in zip(features['ylabels'],features['values'])]
        actual=next(x for x in pp[0]['graph']['nodes'] if x.get('evidenceRole')=='A');rows += [['Saved probability',f"{actual['probability']:.6f}"],['Actual decision','Selected']]
        a=panel('values','A / actual frozen features',rows=rows)
        graph=pp[0];graph['short_title']='Actual A decisions, B checks and C dependencies'
        for node in graph['graph']['nodes']:
            if node['id'].startswith('wall:'):node['display_id']='c37'
        graph['positions']={x['id']:pos for x,pos in zip(graph['graph']['nodes'],[(-.12,.30),(.22,.93),(.68,.93),(.68,.56),(1.15,.10),(.68,.10),(.68,-.20),(.20,.10),(1.15,.93),(.22,.56)])}
        ps=[loc,detail,a,graph];identity(ps,job()['reference'])
        ps[0]['slot']=[0,0,1,1];ps[1]['slot']=[0,1,1,1];ps[2]['slot']=[0,2,1,1];ps[3]['slot']=[1,0,1,3]
        return common_spec(n,ps,cols=3,rows=2,height_mm=230,height_ratios=[1,1.1])
    if n==19:
        pp=choose('K04',[1,4,7,10],['Q1 / accepted wall and decision','Q2 / space and physical boundary','Q3 / boundary and interface','Q4 / task dependencies'])
        allquery=old('K04')
        for i,p in enumerate(pp):p['returned_faces']=allquery[i*3+1].get('faces',[])
        pp[3]['positions']={x['id']:pos for x,pos in zip(pp[3]['graph']['nodes'],[(.05,.85),(.95,.85),(.95,.05),(.05,.05)])}
        # Full relation intervention sequences are separate, readable auxiliary boards.
        checks=frame(OUT/'extracted/Fig_19_equivalence_46.csv')
        rows=[[name.replace('_',' ').title(),f'{int(checks[name].sum())} / {len(checks)}'] for name in ['architecture','physical_faces','adjacency','geometry_valid','semantic_valid','rdf_readback']]
        pp.append(panel('values','Whole-model equivalence audit',rows=rows))
        q=load(FINAL/'C2_knowledge_checks.json');dump(OUT/'extracted/Fig_19_query_records.json',q)
        interventions=[i for r in q for i in r['interventions']];idf=load(FINAL/'C3_IDF_equivalence.json')
        pp.append(panel('values','Saved relation-operation checks',rows=[['Deleted relations rejected',f"{sum(i['actual_failure'] for i in interventions)} / {len(interventions)}"],['Restored IDFs identical',f"{sum(i['restored_idf_equal'] for i in interventions)} / {len(interventions)}"],['Common historical IDFs',f"{sum(i['Full_V4_IDF_equal'] for i in idf)} / {len(idf)}"]]))
        return common_spec(n,pp,cols=2,height_mm=245)
    if n==20:
        pp=choose('K07',range(1,9),['Observed DM','Geometric candidates','Recovered structure','Architectural spaces','RDF engineering dependencies','Canonical thermal zones','Exported EnergyPlus BEM','Simulated thermal demand'])
        identity(pp,job()['reference'])
        g=old('K03')[0]['graph'];ids=[x['id'] for x in g['nodes'] if x['id'].startswith(('architectural:','engineering:','task:','wall:'))]
        pp[4]['graph']={**g,'nodes':[x for x in g['nodes'] if x['id'] in ids],'edges':[e for e in g['edges'] if e['source'] in ids and e['target'] in ids]}
        pp[4]['positions']={x['id']:pos for x,pos in zip(pp[4]['graph']['nodes'],[(.05,.85),(.95,.85),(.95,.05),(.05,.05)])}
        for i,p in enumerate(pp):
            row,col=divmod(i,2);p['stage']=i+1;p['slot']=[row,col if row%2==0 else 1-col,1,1];p['short_title']=str(i+1)+'. '+p['short_title']
        return common_spec(n,pp,cols=2,rows=4,height_mm=260,pipeline_connectors=True)

def performance(n):
    if n==21:
        pp=[];d=energies()
        for regime in ['uniform','differential']:
            for channel in ['heating','cooling']:
                series=[]
                for role in ['Observed-Partial','CCR-Full','Integrated-EGKR']:
                    for case,marker in zip(C3CASES,['o','s','^']):
                        a=d[(d.regime==regime)&(d.channel==channel)&(d.role==role)&(d.case_id==case)].sort_values('condition')
                        series.append(dict(name=role,case_id=case,marker=marker,color=COLORS[role],x=(a.reference_kwh/1000).tolist(),y=(a.predicted_kwh/1000).tolist()))
                pp.append(panel('agreement',regime.title()+' / '+channel,series=series,xlabel='Reference annual demand (MWh)',ylabel='Predicted annual demand (MWh)',legend=False))
        return common_spec(n,pp,cols=2,height_mm=165,method_legend=['Observed-Partial','CCR-Full','Integrated-EGKR'],building_legend=True)
    if n==22:
        pp=old('E02')
        for p in pp:
            for s in p['series']:s['linestyle']='--' if s['name']=='Observed-Partial' else ':' if s['name']=='CCR-Full' else '-'
            p['legend']=False
        return common_spec(n,pp,cols=3,height_mm=145,method_legend=['Reference','Observed-Partial','CCR-Full','Integrated-EGKR'])
    if n==23:
        pp=[]
        for scale in range(2):
            for p in old('E03'):
                p['short_title']=p['title'].split(' / 3')[0];p['labels']=[['Building','Zone'][scale]];p['hline']=[[5,10][scale]];p['legend']=False
                for s in p['series']:s['y']=[s['y'][scale]];s['points']=[s['points'][scale]]
                pp.append(p)
        return common_spec(n,pp,cols=4,height_mm=145,method_legend=['Observed-Partial','CCR-Full','Integrated-EGKR'])
    if n==24:
        pp=old('E04');anchor=pp[0]['path'];identity(pp,anchor)
        for i,p in enumerate(pp):
            p['short_title']=['Reference','Observed','CCR-Full','EGKR'][i%4];p['value_labels']=False;p['show_colorbar']=False
            if i>=4:
                p['display_ids']={k:v.replace('T','R') for k,v in p['display_ids'].items()};p['evaluation_region_mapping']=p['display_ids']
        pp[8]=panel('key','Evaluation layers',lines=['Native thermal zones','Mapped reference regions','Error: mapped − reference','/// Incomplete coverage'])
        return common_spec(n,pp,cols=4,height_mm=165,spatial_colorbars=[dict(indices=list(range(8)),clim=pp[0]['clim'],label='Annual demand (MWh)'),dict(indices=[9,10,11],clim=pp[9]['clim'],cmap='RdBu_r',label='Mapped − reference (MWh)')])
    if n==25:
        pp=choose('E06',[3,4,5,7,10,11,12,14,17,18,19,21])
        regions=load('results/paper_figures_v2/plot_data/E06_region_correspondence.json')
        for i,p in enumerate(pp):p['short_title']=['Selected fragment','Recovered partition','Actual dependencies','Regional cooling'][i%4]
        for i in [0,4,8]:
            j=job(C3CASES[i//4]);identity(pp[i:i+4],j['reference']);pp[i]['row_label']=j['case_id'].split('_')[0]
            pp[i]['locator_label']='0.1 m fragment';pp[i]['crop']=[min(v[0] for v in pp[i]['candidate_locator'])-.2,max(v[0] for v in pp[i]['candidate_locator'])+.2,min(v[1] for v in pp[i]['candidate_locator'])-.2,max(v[1] for v in pp[i]['candidate_locator'])+.2]
            graph=pp[i+2];graph['positions']={x['id']:pos for x,pos in zip(graph['graph']['nodes'],[(.03,.85),(.97,.85),(.03,.05),(.97,.05)])};graph['relation_aliases']={'dependsOn':'D','boundedByPhysical':'BP'};graph['edge_label_fraction']=.33
            partition=pp[i+1];partition['labels']=True
            region=next(r for r in regions if r['case_id']==j['case_id'])
            pp[i+3]['labels']=[partition['identity_mapping']['anchor_identities'][r]['display_id'] for r in region['reference_ids']]
            for node in graph['graph']['nodes']:
                if node['id'].startswith('architectural:'):node['display_id']=partition['display_ids'].get(node['id'].split(':',1)[1],node['id'])
                elif node['id'].startswith('wall:'):node['display_id']='W1'
                elif node['id'].startswith('face:'):node['display_id']='F1'
            pp[i]['locator_label']='W1 / 0.1 m'
            pp[i+3]['legend']=False;pp[i+3]['annotate']=False
        return common_spec(n,pp,cols=4,height_mm=210,method_legend=['Observed-Partial','CCR-Full','Integrated-EGKR','Reference'])
    if n==26:
        pp=old('S01');maxx=max(v for p in pp for s in p['series'] for v in s['x']);maxy=max(v for p in pp for s in p['series'] for v in s['y'])
        for p in pp:
            p.update(xlim=[-.3,max(10,maxx*1.1)],ylim=[-.6,max(20,maxy*1.1)],legend=False,legend_methods=False,count_duplicates=True,short_title=p['title'].split('\n')[0])
            for s in p['series']:s['color']=COLORS[s['name'].split(' / ')[0]]
        return common_spec(n,pp,cols=2,height_mm=165,method_legend=['Observed-Partial','CCR-Full','Integrated-EGKR'],building_legend=True)
    if n==27:
        pp=old('S02')
        for p in pp[:2]:p['short_title']=p['title'].split('\n')[0].replace('Integrated','EGKR')
        rows=frame(FINAL/'C3_transitions.csv');states=['I->S','S->S','I->I','S->I']
        for p,role in zip(pp[2:],['CCR-Full','Observed-Partial']):
            values=[];labels=[]
            for condition in ['H0','H3']:
                for regime in ['uniform','differential']:
                    for channel in ['heating','cooling']:
                        for metric,scale in [('building_relative_error','B'),('crosswalk_annual_zone_nmae','Z')]:
                            a=rows[(rows.baseline==role)&(rows.condition==condition)&(rows.regime==regime)&(rows.channel==channel)&(rows.metric==metric)]
                            assert len(a)==3
                            values.append([int((a.transition==s).sum()) for s in states]);labels.append(condition+' / '+regime[0].upper()+' / '+channel[0].upper()+' / '+scale)
            p.update(values=values,ylabels=labels,xlabels=['I→S','S→S','I→I','S→I'],vmin=0,vmax=3,short_title=METHOD_LABELS.get(role,role)+' / all strata',colorbar='Building records')
        return common_spec(n,pp,cols=2,height_mm=245,height_ratios=[.65,1.5])
    if n==28:
        pp=choose('L01',[1,3,6],['Same observed geometry','Stipulated open structure','Stipulated partitioned structure'])+choose('L02',[1,2,5,6],['Cooling / building error','Cooling / zone error','Ambiguity 00 / mapped error','Ambiguity 01 / mapped error'])
        for i,p in enumerate(pp[:3]):p['slot']=[0,i*2,1,2]
        for i,p in enumerate(pp[3:]):p['slot']=[1+i//2,(i%2)*3,1,3]
        pp[3]['legend']=False;pp[4]['legend']=False
        lim=max(abs(v) for p in pp[-2:] for v in p['values'].values())
        for p in pp[-2:]:p['clim']=[0,lim]
        return common_spec(n,pp,cols=6,rows=3,height_mm=225)

def public(n):
    if n==30:
        pp=old('A04')
        for p in pp:p['short_title']=p['title'].replace('Integrated','EGKR');p.pop('colorbar',None)
        return common_spec(n,pp,cols=1,height_mm=195,status_legend=True)
    aa=old('A02');pp=[aa[i-1] for i in [1,11,2,7,12,17,4,9,5,10]]
    for p in pp:
        p['short_title']=p['title'].replace(' / Paper-compatible',' / Paper').replace('Integrated-EGKR','EGKR').replace('controlled missing','missing').replace('architecture / ','')
    identity(pp,aa[1]['path'],True)
    # Select the same geometric window in both actual original models, then show
    # the same hostedBy -> bounds relation types rather than unrelated subgraphs.
    from knowledge_rendering import subgraph
    signature=None
    for index,original in [(6,aa[3]),(7,aa[8])]:
        folder=Path(original['graph']['graph_path']).parent;g=load(folder/'knowledge.json');reg=load(folder/'geometry_registry.json');ns={x['id']:x for x in g['nodes']}
        matches=[]
        for e in sorted(g['edges'],key=lambda e:e['source']):
            if e['relation']!='hostedBy':continue
            geom=reg.get(ns[e['source']].get('geometryRef'),{})
            if 'vertices' not in geom:continue
            sig=sorted(tuple(round(float(v),7) for v in row) for row in geom['vertices'])
            if signature is None or sig==signature:matches.append((e,sig))
        assert matches,'No equal public window geometry for controlled RDF display'
        e,sig=matches[0];signature=sig;owner=next(q for q in g['edges'] if q['source']==e['target'] and q['relation']=='bounds')
        gg=subgraph(folder,explicit_edges=[e,owner],limit=3);positions={e['source']:(.05,.85),e['target']:(.95,.85),owner['target']:(.95,.05)}
        pp[index]=panel('graph','Same window–host–zone relations',short_title=['Paper / matched window','EGKR / matched window'][index-6],graph=gg,positions=positions,matched_window_geometry=sig)
    for index,source_index in [(2,1),(3,6),(4,11),(5,16)]:
        arch=pp[index];thermal=deepcopy(aa[source_index+1]);attach(thermal,aa[1]['path'],True)
        thermal['labels']=False
        ss=state(arch['path']);counts=(len(spaces(ss)),len(spaces(ss,True)))
        title=arch['short_title'].split('\n')[0]+'\n'+str(counts[0])+' arch. / '+str(counts[1])+' thermal'
        pp[index]=panel('spacepair',title,short_title=title,architectural_panel=arch,thermal_panel=thermal,case_id='public_02')
    h=aa[20]
    for channel in range(2):
        ps=panel('dots',['Heating','Cooling'][channel]+' / all annual tasks',labels=['Original / U','Original / D','Missing / U','Missing / D'],series=[dict(name=role,y=[h['values'][channel][j] for j in ids],points=[[h['values'][channel][j]] for j in ids]) for role,ids in [('Paper-compatible',[0,1,4,5]),('Integrated-EGKR',[2,3,6,7])]],ylabel='Annual thermal demand (MWh)')
        pp.append(ps)
    return common_spec(n,pp,cols=2,height_mm=265)

def specification(n):
    SOURCES.clear()
    if n<=6:return methods(n)
    if n<=8:return datasets(n)
    if n in [9,15,16]:return mechanism_stats(n)
    if n<=14:return reconstruction(n)
    if n<=20:return knowledge(n)
    if n<=28:return performance(n)
    return public(n)
