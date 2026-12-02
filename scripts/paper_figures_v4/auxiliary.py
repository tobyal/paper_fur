"""Targeted complementary boards; unchanged earlier supplements remain linked."""
from specifications import *
from publication import save_figure

SUPPLEMENTS={
'S01':('Cohorts and actual interventions',['D01','D03','D04','D05','A01']),
'S02':('Complete reconstruction and topology',['R01','R02','R05']),
'S03':('Candidate availability versus acceptance',['R04','Q05']),
'S04':('Frozen scores and evidence guards',['Q07','R04']),
'S05':('X1 representation controls',['X01']),
'S06':('X3 revision consistency',['X02']),
'S07':('Complete local performance cases',['E06']),
'S08':('Complete-range tolerance ECDFs',['S04']),
'S09':('Operating regimes and Paper E5A',['S03','S05']),
'S10':('X5 structural information depth',['X04']),
'S11':('X4 same-budget allocation',['X03']),
'S12':('Public 10 window repair and failures',['A03','A04'])}

def emit(fid,title0,panels,source_n=18,cols=2,height=200,**kw):
    s=base(source_n);s.update(figure_id=fid,title=title0,destination='auxiliary_boards',caption=title0+'. Existing saved evidence; no new experiment.',source_paths=s['source_paths'],section='Supplementary material',panels=panels,cols=cols,rows=math.ceil(len(panels)/cols),height_mm=height,width_mm=180)
    s.update(planned_N=None,effective_N=None,statistical_unit='Illustrative saved-case board; statistical denominators remain in the corresponding main figure and source records',selection_rule='Complete saved case or explicitly targeted evidence; no quantitative cohort selection')
    for k in ['pipeline_connectors','spatial_colorbars','building_legend','geometry_legend','status_legend']:s.pop(k,None)
    for p in panels:
        p.pop('slot',None);p.pop('row_label',None)
        if cols>1 and p.get('predicate_key'):p['predicate_key_cols']=1
    s.update(kw);return save_figure(s)

def run():
    results=[]
    # All three original local cases, with corrected visible observed markers.
    for i in range(1,4):
        oldspec=deepcopy(load(f'results/paper_figures_v3/plot_data/Case_Performance_{i:02}.json'));ps=oldspec['panels']
        results.append(emit(f'Original_Performance_{i:02}',oldspec['title'],ps,25,2,260,method_legend=['Reference','Observed-Partial','CCR-Full','Integrated-EGKR']))
    # Complete expanded primary case; the small original c77 remains above.
    s=specification(25);ps=deepcopy(s['panels']);locator=old('E06')[7];title(locator,'2193 / complete target floor');locator.pop('crop',None)
    results.append(emit('Selected_2193_Complete','2193 c79: location, observed geometry, recovery, dependencies and regional demand',[locator]+ps,25,2,290,method_legend=['Reference','Observed-Partial','CCR-Full','Integrated-EGKR']))
    r=load(OUT/'extracted/Fig_18_assertion.json');rows=[[k,f'{v:.8g}'] for k,v in r['decision'][0]['frozenFeatures'].items()]
    g=deepcopy(r['B_graph'])
    for i,n in enumerate(g['nodes']):n['display_id']='B'+str(i+1)
    positions={};oi=0
    for n in g['nodes']:
        if n.get('evidenceType')=='Observation':positions[n['id']]=(-.35 if oi<4 else 1.35,.95-(oi%4)*.27);oi+=1
        else:positions[n['id']]={'EvidenceGroup':(.15,.84),'ApplicabilityCondition':(.48,.04),'EvidenceAssertion':(.5,.56),'EvidenceValidation':(.84,.04),'EvidenceOrigin':(.1,.04),'KnowledgeAssertion':(.85,.84)}[n['kind']]
    graph=pp('graph','B / actual typed evidence relationships',graph=g,positions=positions,predicate_key=True,predicate_key_cols=3,edge_label_fraction=.72,node_wrap=13,independent_height_mm=135)
    results.append(emit('Candidate_c44_Full_Evidence','c44 complete frozen features and post-hoc evidence graph',[pp('values','A / fourteen raw recorded features',rows=rows),pp('values','B / every saved cross-storey verification',rows=[[str(i+1)+' reliability',f"{b['record']['reliability']:.8f}"] for i,b in enumerate(r['bnodes'])]),graph],18,1,290,height_ratios=[1,.35,1.6],method_legend=[]))
    # All query paths and their separately resolved geometry/location.
    q=old('K04')
    for i in range(4):
        ps=q[i*3:(i+1)*3]
        for p in ps:p.pop('returned_faces',None)
        title(ps[1],f'Q{i+1} / geometry resolved from query results')
        if i==3:ps[0]['positions']={n['id']:xy for n,xy in zip(ps[0]['graph']['nodes'],[(0,.8),(1,.8),(1,.15),(0,.15)])}
        results.append(emit(f'Query_Q{i+1}','Saved query Q'+str(i+1)+' with resolved geometry and actual location',ps,19,1,235))
    ops=load(OUT/'extracted/Fig_19_actual_operations.json')
    for rec in ops['interventions']:
        relation=rec['deleted'][1];g=deepcopy(rec['graph']);pos={n['id']:(i,.5) for i,n in enumerate(g['nodes'])}
        ps=[pp('graph','Original relation',graph=g,positions=pos),pp('graph','Deleted relation / saved rejection',graph=deepcopy(g),positions=pos,deleted_edge=rec['deleted']),pp('surface','Exact intervention objects',faces=rec['faces'],mode='component',roof_off=False),pp('operation','Saved restoration / identical IDF',record=rec)]
        results.append(emit('Relation_'+relation,'Actual '+relation+' intervention',ps,19,2,175))
    ps,cb=spatial_board(C3CASES[1])
    for i,p in enumerate(ps):
        p['label_offsets']={'T13':(-12,-22),'R13':(-12,-22)}
        title(p,['Native','Allocated','Signed error'][i//4]+'\n'+p['title'])
    results.append(emit('Spatial_2193_Complete','2193: native, allocated and signed-error fields',ps,24,4,225,spatial_colorbars=cb))
    ps=base(27)['panels'][2:];results.append(emit('Transition_All_Strata','All sixteen task strata per baseline',ps,27,2,180))
    ps=old('R04');ps[3]['hline']=[.5];ps[7]['hline']=[.6]
    title(ps[3],'Historical / diagnostic score threshold 0.5');title(ps[7],'Paper / diagnostic score threshold 0.6')
    ps[5]['scores']=False
    results.append(emit('R04_Thresholds','Frozen scores and actual selections; thresholds are diagnostic, joint selection is not thresholding',ps,15,2,275,method_legend=[]))
    # Preserve all complete case and special correction assets by immutable reference.
    preserved=[]
    for p in sorted((ROOT/'figures/paper_v3/auxiliary_boards').glob('*.pdf')):preserved.append(dict(path=rel(p),sha256=sha(p),reason='Complete original case/query or corrected S08/S12, unchanged'))
    for p in [ROOT/'figures/paper_v3/main/Fig_17.pdf',ROOT/'figures/paper_v3/main/Fig_18.pdf',ROOT/'figures/paper_v3/main/Fig_29.pdf']:preserved.append(dict(path=rel(p),sha256=sha(p),reason='Original full object, candidate or public conversion case retained'))
    dump(OUT/'preserved_auxiliary.json',preserved)
    dump(OUT/'auxiliary_manifest.json',[{k:r[k] for k in ['figure_id','title','output_paths']} for r in results])
    dump(OUT/'supplementary_index.json',[dict(id=k,title=t,v2_groups=ids) for k,(t,ids) in SUPPLEMENTS.items()])

if __name__=='__main__':run()
