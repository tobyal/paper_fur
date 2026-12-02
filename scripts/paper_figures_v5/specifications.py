"""Targeted V5 changes to immutable V4 specifications; no experiment entry point."""
from inherited import pp,title,slots,dependency,assertion_plan
from data import *
from copy import deepcopy
from geometry_rendering import floor,lines
from space_identity import attach
from shapely.geometry import shape

def remap(x):
    if isinstance(x,str):return x.replace('results/paper_figures_v4/extracted/','results/paper_figures_v5/extracted/')
    if isinstance(x,list):return [remap(v) for v in x]
    if isinstance(x,dict):return {k:remap(v) for k,v in x.items()}
    return x

def base(n):
    src=f'results/paper_figures_v4/plot_data/Fig_{n:02}.json';s=remap(deepcopy(load(src)))
    s['source_paths']=[x['path'] for x in s['source_files']]+[src]
    for k in ['output_paths','source_files','panel_definitions','rendered_text_audit','display_identity_mapping']:s.pop(k,None)
    s['source_commit']=PARENT;s['parent_specification']=src
    s['selection_rule']='V4 fixed cases and complete cohorts retained; display-only V5 refinements.'
    return s

def note(p,text,xy=(.02,.02)):
    p.setdefault('annotations',[]).append(dict(text=text,xy=list(xy)))

def spatial_board(case):
    from inherited import spatial_board as previous
    panels,cb=previous(case);audit=[];maxload=0.;maxerr=0.
    for i,p in enumerate(panels):
        ids={a['id'] for a in spaces(state(p['path']),True) if abs(a['z0']-p['z'])<.01}
        values=[v for k,v in p['values'].items() if k in ids]
        if i<8:maxload=max(maxload,max(values,default=0))
        else:maxerr=max(maxerr,max(map(abs,values),default=0))
        audit.append(dict(panel=i,displayed_ids=sorted(ids),displayed_values={k:v for k,v in p['values'].items() if k in ids}))
        p['coverage_semantics']='Hatching indicates zero spatial coverage (<1e-8); no partial-coverage category.'
        p['row_label']=['Native zones','Reference allocation','Signed error'][i//4] if i%4==0 else ''
    for i,p in enumerate(panels):p['clim']=[0,maxload] if i<8 else [-maxerr,maxerr]
    cb[0]['clim']=[0,maxload];cb[1]['clim']=[-maxerr,maxerr];cb[1]['indices']=[9,10,11]
    panels[8]=pp('mappingkey','Evaluation / displayed floor',lines=['Native zone demand','Volume-overlap allocation → R','Error = allocated − reference','Hatching: zero spatial coverage','All values in MWh'],row_label='Signed error')
    dump(OUT/'extracted'/f'{case}_displayed_floor_color_limits.json',dict(case_id=case,z=13.5,load_limits=[0,maxload],error_limits=[-maxerr,maxerr],panels=audit,whole_building_values_preserved=True))
    return panels,cb

def central_graph(r):
    g=deepcopy(r['central_graph']);xy={'D1':(-.5,.85),'VG1':(-.5,.17),'K1':(.05,.5),'F1':(.55,.5),'A1':(.85,.9),'A2':(.85,.1),'T1':(1.35,.9),'T2':(1.35,.1),'Cooling':(1.85,.5)}
    return pp('graph','K1 / actual assertion connected to A, B and C',graph=g,positions={n['id']:xy[n['display_id']] for n in g['nodes']},predicate_key=True,predicate_key_cols=3,node_wrap=12,independent_width_mm=180,independent_height_mm=110)

def bem_panel(local,idf_path,z,title0):
    if z is None:z=min(v[2] for g in local['geometries'].values() for v in g['vertices'])
    return pp('bemdetail',title0,idf_path=idf_path,z=z,local=deepcopy(local),independent_width_mm=180,independent_height_mm=110)

def align_query(graphpanel,geometrypanel):
    from knowledge_rendering import dtype
    g=graphpanel['graph'];mapping={};counts={}
    for n in g['nodes']:
        tag={'Window':'W','Boundary':'B','Space':'T','ArchitecturalSpace':'A','SharedInterface':'I','InferredWall':'F','Face':'F','KnowledgeGoal':'Task','KnowledgeAssertion':'K','EvidenceAssertion':'D'}.get(dtype(n),'N')
        counts[tag]=counts.get(tag,0)+1;n['display_id']=tag+str(counts[tag]);mapping[n['id']]=n['display_id']
    for f in geometrypanel.get('faces',[]):
        assert f['id'] in mapping,(f['id'],list(mapping));f['display_label']=mapping[f['id']]
    graphpanel['query_identity_mapping']=mapping;geometrypanel['query_identity_mapping']=mapping

def specification(n):
    s=base(n);p=s['panels']
    if n==7:
        for i in [2,3,4,5]:
            if p[i]['kind']=='facets':p[i]['kind']='floorcomparison'
        title(p[1],'Controlled ambiguity / stipulated reference structures')
        s['custom_legend']=[['#536f83','-','Lower saved floor'],['#ba783c','--','Upper saved floor'],['#be4d71','-','Actual disagreement']]
        s['caption']+=' V5 overlays same-coordinate wall lines for the two saved floors of every generated family. Magenta segments mark disagreement outside a 0.02 m display tolerance. The inset enlarges actual differences without moving geometry. Ambiguity drawings are stipulated reference structures.'
    elif n==8:
        note(p[0],'Horizontal polygons: 14 → 1; union: 4137.407424 m²; difference: 0 m²',(.01,0))
        s['custom_legend']=[['#47565f','-','Observed wall'],['#d5653b','--','Missing reference wall'],['#ba5266','--','Remote removed wall'],['#729e75','-','Horizontal polygon seam']]
        for q in p[1:]:q['unchanged_target']=True
        s.update(height_mm=195,height_ratios=[.85,1,1])
    elif n==9:
        p[0]['mean_labels']=[['100% → 0%',.45,-.25],['88.95%',.55,2.65],['H3: 91.54%',.51,5.65]];p[1]['mean_labels']=[['H3: 61.10%',.38,2.60]]
        s['caption']+=' Small translucent points are individual buildings; large markers are unweighted building means (n=11).'
    elif n==10:
        for i,q in enumerate(p):title(q,('R3' if i<3 else 'R4')+' / '+['Remote storey z=9 m','Target candidates z=13.5 m','Recovered / z=13.5 m'][i%3])
        s['custom_legend']=[['#d27a35','-','Selected candidate'],['#187f80','-','Recovered wall']]
        for q in p:
            if q['kind']=='candidate':q['selected_color']='#d27a35'
        s['geometry_legend']=False;s['custom_legend'] += [['#47565f','-','Observed wall'],['#d5653b','--','Missing wall'],['#b94e91','-','False-added wall']]
    elif n==11:
        s.update(height_mm=205,height_ratios=[.72,1,.72,1])
        for i in [2,3,6,7]:
            q=p[i];r=q['rows'][1];q['highlight_row']=1;title(q,q['title'].split(' /')[0]+f" / R3−R4: +{r['value']:.4f}")
        s['caption']+=' Small points show paired building differences; large markers show means with saved 95% bootstrap intervals.'
    elif n==12:
        s['width_ratios']=[.48,1,1,1,1,1];s['height_mm']=190;s['rows']=4;s['height_ratios']=[1,1,1,.85]
        for i,q in enumerate(p):q['slot']=[i//6,i%6,1,1]
        for row in range(3):
            title(p[row*6],['1196\nH3','2193\nH3','5914\nH0'][row]+'\n'+str(p[row*6]['z'])+' m')
            for col,name in enumerate(['Reference','Observed','CCR-Full','Geometry\nEvidence','EGKR']):title(p[row*6+col+1],name)
        for row in range(2):
            children=[deepcopy(p[row*6+col]) for col in [2,5]]
            for q in children:q.pop('slot');q.update(crop=([23,40,36,51] if row==0 else [69,88,28,64]))
            p.append(pp('facets',['1196 / merged → separated detail','2193 / merged → separated detail'][row],children=children,slot=[3,row*3,1,3]))
        s['merged_legend']=True;s['caption']+=' Local comparison panels magnify saved merged/repartitioned regions in observed and EGKR plans for 1196 and 2193. Grey hatching marks merged spaces. Reference walls are evaluation overlays.'
    elif n==13:
        s['merged_legend']=True
        for q in p:title(q,q['title'].replace(' / F1','\nWhole-building Adj. F1').replace('Integrated-EGKR','EGKR'))
        s['caption']+=' Building 1196, displayed floor z=13.5 m. Dashed missing edges denote missing reference adjacency in an evaluation overlay; isolated nodes are retained.'
    elif n==14:
        p[1]['annotate_means']=True;s['caption']+=' Small dots represent buildings; diamonds represent means. Clean has 12 buildings, severe missing has 11; missing-wall recall is undefined for clean inputs.'
    elif n==15:
        for q in p:
            for k in ['xlabel','ylabel']:
                if k in q:q[k]=METHOD_LABELS.get(q[k],q[k])
        note(p[1],'H3 Space F1\nFrozen: 0.79160\nAdapted: 0.96972\nJoint: 0.97218',(.02,.03))
        s['caption']='Controlled evidence comparison: Frozen Classifier-Cell (code: Classifier-Cell), Adapted Classifier-Cell (V4-Classifier-Cell) and Adapted-GEKR (GEKR-Adapted). Each H0/H3 group repeats the same 11 buildings; frozen/adapted classifiers share the candidate pool and atomic-cell kernel. H3 Space F1 means are 0.79160, 0.96972 and 0.97218. Paired scatter multiplicities count coincident observations. The joint model is contextual; full EGKR exterior handling is outside this contrast.'
    elif n==16:
        den=load(OUT/'extracted/Fig_16_denominators.json')
        for q in p[4:]:
            for r in q['rows']:
                key=r['label'].split()[0];r['label']=f"{key}: {den[key]['paired_conditions']}\npaired conditions"
            title(q,q['title'].split(' /')[0]+' / 12 buildings');q['xlabel']='Joint − direct\n(building macro mean; 95% CI)'
        p[1]['rows']=[['1072 / clean / H5','z=13.5 m; combined degradation'],['c50: 3.386 m','p = 0.0101205'],['Direct → joint','Unselected → selected'],['Whole-building Space F1','0.97297 → 1.000'],['Whole-building adjacency F1','0.87273 → 1.000'],['Missing-wall recall','0.96203 → 0.97161'],['False-added area (m²)','747.884 → 747.884']]
        p[1].update(key_wrap=19,value_wrap=21)
        s['geometry_legend']=True;s['custom_legend']=[['#b46591','-','Candidate c50']]
        s['caption']+=' Forest row counts are paired conditions, not independent buildings; every displayed stratum contains 12 distinct buildings. Intervals and point estimates are unchanged.'
    elif n==17:
        r=load(OUT/'extracted/Fig_17_common_geometry.json');p[0]['record']=r;p[1]['geometries']=r['geometries']
        p[3]=pp('identitystrip','Exact architecture / thermal correspondence',lines=['A1 → T1: v3_3_0_0       A2 → T2: v3_3_2_0','F1 = c44 (2.924 m); I1 = shared interface; W1 = hosted window'],slot=[2,0,1,2]);s.update(height_mm=185,height_ratios=[1.35,1.15,.25])
        s['caption']+=' Boundary arrows are display identifiers, not normals. The inherited c42 display_faces field was removed only in V5; every active F1 entry resolves c44.'
    elif n==18:
        r=load(OUT/'extracted/Fig_18_assertion.json');A=deepcopy(p[1]);B=deepcopy(p[3])
        A['rows']=[['c44 length / score','2.924 m / 0.99926546'],['Source / repetition','Adjacent storey / 1.0'],['Layout feature / timing','0.873569 / original decision']]
        B['rows']=[['Outside-target similarity','0.853974 ≥ 0.5'],['Context / exclusion','≥0.5 m / 0.1 m'],['VG1 verification timing','Post-hoc; not used in decision']]
        slots(s,[central_graph(r),pp('evidencecontext','B / actual observed support for VG1',record=r),A,B],2,3,225,[[0,0,1,2],[1,0,1,2],[2,0,1,1],[2,1,1,1]]);s['height_ratios']=[1.4,1.1,.6]
        s['caption']+=' Central K1 connects to original A record D1 through actual usedByDecision and B group VG1 through actual validatedBy. F1, A1/A2, T1/T2 and the cooling task retain necessary intermediate objects. The auxiliary retains full VG1, Observation versus EvidenceOrigin types, 14 features and both cross-storey checks (0.853974 / 0.964974).'
    elif n==19:
        for i in range(4):align_query(p[i],p[4]['children'][i])
        rec=load(OUT/'extracted/Fig_19_actual_operations.json')['interventions'][0];p[5]['faces']=rec['faces'];p[6]['record']=rec
        p[7]=pp('identitystrip','Existing checks / complete data in Table 9',lines=['46/46 model checks · 9/9 deletion rejections · 9/9 restored IDFs','12/12 common IDF pairs equal; W1/B1 identify this recorded intervention'],slot=[4,0,1,2]);s.update(height_mm=235,height_ratios=[1,1,.45,1.1,.25])
        s['caption']+=' Here W1 = Window_00bd4d705d7b5c6907ae and B1 = Boundary_e01a6fe768ee5c6f7dbc (a different example from Fig.17). Rejection: Window requires one boundary host. Dashed edges in removal boards are removed-relation hints, not active relations.'
    elif n==20:
        p[0].update(highlight_target=True,z=13.5);title(p[0],'1. Observed DM / target z=13.5 m')
        m=load(OUT/'extracted/Fig_18_assertion.json')['display_identities']
        for node in p[5]['graph']['nodes']:node['display_id']=m[node['id']]
        for panel,tag in [(p[2],'A'),(p[4],'T')]:
            panel['labels']=True;panel['display_ids']={k:(tag+'1' if k=='v3_3_0_0' else tag+'2' if k=='v3_3_2_0' else '') for k in panel.get('display_ids',{})}
        p[4]['highlight_segment']=[[26.352,43.2],[36,43.2]];p[4]['locator_label']='I1';p[4]['candidate_locator']=[[26.352,43.2],[36,43.2]]
        p[6]=bem_panel(p[6],p[6]['idf_path'],13.5,'7. Exported BEM floor / B1 and W1');p[6]['stage']=7;title(p[7],'8. Whole-building monthly demand');s['height_mm']=270
        s['caption']+=' The complete representative floor is read directly from the saved IDF, with an exact B1/W1 locator. The c44/F1 and architecture/zone identities match Figs.17–18. Monthly curves describe the whole building.'
    elif n==21:s['caption']+=' Residual insets retain the full signed range; duplicate labels count coincident records.'
    elif n==22:
        s['reuse_exact_v4']=True;s['caption']+=' The seven-day window is centered on the reference peak day, clipped at the year boundary; saved hour-of-year indices are 1–168 (heating) and 5065–5232 (cooling). Residuals are prediction minus reference. Graphic files reuse V4 byte-for-byte.'
    elif n==23:
        for q in p:title(q,q['title'].replace(' / ',' /\n'))
        for i in [3,7]:p[i].update(annotate=True,fmt='{:.2f}%')
        s['caption']+=' Means average H0/H3 within each of three independent buildings before averaging buildings. Tolerances remain 5% building and 10% zone.'
    elif n==24:
        ps,cb=spatial_board(C3CASES[0]);slots(s,ps,4,3,195);s['spatial_colorbars']=cb
        s['caption']='1196/H3, differential cooling, z=13.5 m. Rows: native-zone demand, allocation to reference regions, and allocation minus reference (MWh). Shared load and symmetric error scales use all displayed floor regions and methods. Only zero coverage (<1e-8) is hatched. Whole-building arrays retain larger errors on other floors; R16 retains the actual EGKR local error. Negative zero is suppressed in rounded labels only.'
    elif n==25:
        p[3]=pp('identitychain','Engineering correspondence and separate evaluation mapping',chains=[['A1','T1','R13','v3_3_11_0'],['A2','T2','R14','v3_3_2_0']],length_m=5.3,score=.9720816521403697,slot=[2,0,1,2])
        colors={v:p[4]['space_colors'][k] for k,v in p[4]['display_ids'].items() if v in ['R13','R14']}
        for k,v in p[1]['display_ids'].items():
            if v:p[1]['space_colors'][k]=colors['R13' if k=='v3_3_11_0' else 'R14']
        s.update(height_mm=225,height_ratios=[1,1,.55,1]);s['caption']+=' A1 (v3_3_11_0) → T1 → R13; A2 (v3_3_2_0) → T2 → R14. A–T is actual engineering correspondence; T–R is geometric evaluation, not an RDF edge. Matching colors preserve region identity.'
    elif n==26:
        for q in p:q['inset_xlim']=[-.05,2.5];q['inset_ylim']=[-.1,11.5]
        s['caption']+=' Enlarged exact-coordinate detail includes observed-only and EGKR records; full axes retain threshold failures.'
    elif n==27:
        slots(s,p[:6],2,3,185);s['transition_legend']=True;s['caption']+=' Main strata are scale and channel; operating regime and all 16 combined strata remain in the auxiliary. I = insufficient, S = sufficient. All four observed-only improvements are zone cooling.'
    elif n==28:
        s.update(height_mm=210,height_ratios=[1.15,.45,.8,.85])
        for q in p[2:4]:q['fmt']='{:.3f}'
        for i,q in enumerate(p[4:]):q['show_colorbar']=False;title(q,f'Case {i:02} / Differential cooling')
        s['spatial_colorbars']=[dict(indices=[4,5],clim=p[4]['clim'],cmap=p[4].get('cmap','YlOrRd'),label='Cooling discrepancy (MWh)')]
        s['caption']+=' Both spatial fields share one colorbar: Reconstructed vs Partitioned reference under differential cooling. Controls are the implemented settings, not new simulations.'
    elif n==29:
        local=p[3]['children'][1];full=load('results/paper_figures_v3/plot_data/Fig_29.json')['panels'][9]
        for q in p[2]['children']:
            for node in q['graph']['nodes']:node['display_id']='W2' if 'Window_' in node['id'] else 'B1' if 'Boundary_' in node['id'] else 'T3'
        p[3]=bem_panel(local,full['idf_path'],p[0]['children'][0]['z'],'EGKR / complete exported BEM and located window')
        p[3]['whole']=True
        slots(s,p,2,5,250,[[0,0,1,2],[1,0,1,2],[2,0,1,2],[3,0,1,2],[4,0,1,1],[4,1,1,1]]);s['height_ratios']=[.7,.65,.85,1.35,1]
        s['caption']+=' Successful original-input EGKR IDF: complete floor with exact window/host locator. Four architecture counts and eight annual records are unchanged; duplicate elevations are compressed.'
    elif n==30:
        s['reuse_exact_v4']=True;s['caption']+=' V4 main and independent files are copied byte-for-byte. Table 12 adds saved failure reasons and downstream not-reached states.'
    return s
