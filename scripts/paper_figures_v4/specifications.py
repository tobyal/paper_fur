"""V4 narrative-led specifications, exclusively from existing measured evidence."""
from baseline import old,identity,flow_panel
from data import *
from copy import deepcopy
from geometry_rendering import lines,plotlines
from shapely.geometry import shape,LineString
from shapely.ops import unary_union
from space_identity import attach

def base(n):
    s=deepcopy(load(f'results/paper_figures_v3/plot_data/Fig_{n:02}.json'))
    s['source_paths']=[r['path'] for r in s['source_files']]
    for k in ['output_paths','source_files','panel_definitions','rendered_text_audit','display_identity_mapping']:s.pop(k,None)
    s.update(source_commit=PARENT,selection_rule='Quantitative cohorts remain complete and unchanged. Qualitative choices and alternatives are audited in case_selection/review.json.',geometry_object_mapping='Actual IDs, geometry versions and display/evaluation correspondences are retained in panel records.',paper_section=s['section'],scientific_question=s['title'])
    for p in s['panels']:
        p.pop('slot',None);p.pop('row_label',None)
    s.pop('height_ratios',None);s.pop('width_ratios',None);s.pop('rows',None)
    return s

def title(p,t):p['title']=p['short_title']=t;return p
def pp(kind,t,**kw):return dict(kind=kind,title=t,short_title=t,**kw)
def slots(s,panels,cols,rows,height,placements=None):
    s.update(panels=panels,cols=cols,rows=rows,height_mm=height,width_mm=180)
    for p in panels:p.pop('slot',None)
    if placements:
        for p,sl in zip(panels,placements):p['slot']=sl
    return s

def dependency(r):
    g=deepcopy(r['C_graph']);pos={};arch=sorted(n['id'] for n in g['nodes'] if n['id'].startswith('architectural:'));therm=sorted(n['id'] for n in g['nodes'] if n['id'].startswith('engineering:'))
    for n in g['nodes']:
        nid=n['id']
        if nid.startswith('wall:'):n.update(display_id='W',display_name='Wall assertion');pos[nid]=(0,.18)
        elif nid.startswith('face:'):n.update(display_id='F',display_name='Recovered face');pos[nid]=(0,.83)
        elif nid in arch:n.update(display_id='A'+str(arch.index(nid)+1));pos[nid]=(.36,.82 if arch.index(nid)==0 else .18)
        elif nid in therm:n.update(display_id='T'+str(therm.index(nid)+1));pos[nid]=(.72,.82 if therm.index(nid)==0 else .18)
        else:n.update(display_id='Cooling');pos[nid]=(1.1,.5)
    return pp('graph','C / actual engineering dependencies',graph=g,positions=pos,node_wrap=13,predicate_key=True,edge_label_fraction=.7)

def assertion_plan(r,observed=False,crop=None):
    c=r['geometry'];j=r['job'];p=pp('candidate' if observed else 'geom2d','Selected c'+str(c['id'])+' / '+f"{r['length']:.3f} m",path=j['path'] if observed else r['state_path'],z=c['z0'],crop=crop or [min(c['a'][0],c['b'][0])-3,max(c['a'][0],c['b'][0])+3,min(c['a'][1],c['b'][1])-4,max(c['a'][1],c['b'][1])+4],highlight_segment=[c['a'],c['b']],labels=False,case_id=r['case_id'])
    if observed:p.update(prepared=rel(raw(j,file='prepared.json')),inference=rel(raw(j)),candidate_ids=[c['id']])
    return p

def spatial_board(case):
    a=load(OUT/'extracted'/f'C3_{case}_cooling_crosswalk.json');ref=a['records'][0];panels=[]
    maxload=max(v for r in a['records'] for k in ['native_MWh','mapped_MWh'] for v in r[k]);maxerr=max(abs(v) for r in a['records'] for v in r['signed_error_MWh'])
    for row in range(3):
        for col,r in enumerate(a['records']):
            key=['native_MWh','mapped_MWh','signed_error_MWh'][row];ids=r['native_ids'] if row==0 else r['reference_ids'];values=dict(zip(ids,r[key]));p=pp('spatial',METHOD_LABELS.get(r['role'],r['role']),path=r['state_path'] if row==0 else ref['state_path'],thermal=True,z=13.5,values=values,clim=[-maxerr,maxerr] if row==2 else [0,maxload],cmap='RdBu_r' if row==2 else 'YlOrRd',unit='MWh',labels=True,value_labels=True,value_fmt='{:.1f}',show_colorbar=False,case_id=case)
            attach(p,ref['state_path']);p['value_labels']=True
            if row>0:p['display_ids']={k:v.replace('T','R').replace('S','R') for k,v in p['display_ids'].items()}
            if row>0 and col>0:p['uncovered_ids']=[rid for rid,v in zip(r['reference_ids'],r['coverage']) if v<1e-8]
            if col==0:p['row_label']=['Native zones','Reference allocation','Signed error'][row]
            panels.append(p)
    return panels,[dict(indices=list(range(8)),clim=[0,maxload],label='Annual cooling (MWh)',cmap='YlOrRd'),dict(indices=list(range(8,12)),clim=[-maxerr,maxerr],label='Mapped − reference (MWh)',cmap='RdBu_r')]

def specification(n):
    assert 7<=n<=30,'Fig. 1–6 must remain immutable V3 assets'
    s=base(n);p=s['panels']
    if n==7:
        out=[]
        out.append(pp('facets','Historical author models / 12 buildings',children=[dict(p[0],title='Multi-storey context',short_title='Multi-storey context',mode='whole',explode=True),pp('geom2d','Example storey',path=p[0]['path'],z=13.5)]))
        for a in p[1:5]:
            st=state(a['path']);zs=sorted(set(round(min(v[2] for v in f['vertices']),4) for f in st['faces'] if vertical(f) and f['category']==0))
            pairs=[(unary_union(lines(st,a0,a1)).symmetric_difference(unary_union(lines(st,a1,a1+(a1-a0)))).length,a0,a1) for a0,a1 in zip(zs,zs[1:])];chosen=max(pairs,key=lambda x:x[0]);children=[pp('geom2d',f'z = {z:g} m',path=a['path'],z=z) for z in chosen[1:]]
            out.append(pp('facets',a['short_title'],children=children,independent_width_mm=180,display_pair_selection='Adjacent saved storeys with maximum wall-line symmetric difference',pair_difference_length_m=chosen[0]))
        children=[]
        for case in ['identifiability_00','identifiability_01']:children.append(pp('geom2d',case.replace('identifiability_','Case '),path=f'experiments/paper_validation/engineering_models/{case}/Reference-Partitioned/state.json',z=0))
        out.append(pp('facets','Controlled ambiguity / 2 cases',children=children))
        for a in p[6:]:a.update(mode='whole');out.append(a)
        slots(s,out,4,4,220,[[0,0,1,2],[1,0,1,2],[1,2,1,2],[2,0,1,2],[2,2,1,2],[0,2,1,2]]+[[3,i,1,1] for i in range(4)])
        s['caption']+=' Adjacent physical storeys are displayed for each generated family, exposing actual repetition or variation. The two ambiguity cases and all four public models remain visible. Development partitions are 44 training and 13 validation buildings; the historical core contains 12 buildings.'
    elif n==8:
        obs=p[:3]
        for i,a in enumerate(obs):a.update(horizontal=i>0,labels=False)
        top=pp('facets','Structural deletion and horizontal representation',children=obs,facet_cols=3)
        out=[top]
        for i,a in enumerate(p[3:]):out.append(pp('intervention',['R1 / H0, remote retained','R2 / H0, remote removed','R3 / H3, remote retained','R4 / H3, remote removed'][i],path=a['path'],retained_path=p[3 if i<2 else 5]['path']))
        slots(s,out,2,3,205,[[0,0,1,2],[1,0,1,1],[1,1,1,1],[2,0,1,1],[2,1,1,1]])
        s['caption']+=' R1–R4 form the actual 2 × 2 intervention: H0/H3 by retained/removed remote walls. Dashed magenta segments are the difference between saved retained and removed observations. Target geometry is shown at 13.5 m and remote support at 9 m. Fourteen H0 horizontal polygons and one H3 polygon have identical union area (4137.407424 m²; symmetric difference zero).'
    elif n==9:
        for q in p[2:4]:q.update(vmin=0,vmax=1)
        title(p[0],'Coverage / n = 11 buildings');title(p[1],'Exclusive coverage / n = 11')
        slots(s,p,2,3,195,[[0,0,1,1],[0,1,1,1],[1,0,1,1],[1,1,1,1],[2,0,1,2]])
        s['spatial_colorbars']=[dict(indices=[2,3],clim=[0,1],cmap='Blues',label='Shared missing-wall fraction')]
        s['caption']+=' Horizontal coverage falls from 100% to zero; cross-storey coverage remains 88.95%, with H3 exclusive coverage 61.10% and all-source coverage 91.54%. Overlapping coverage is not additive; both overlap panels share the [0, 1] scale.'
    elif n==10:
        out=[]
        for i in range(2):
            support,candidate,recovered=deepcopy(p[i*4+1:i*4+4]);support.update(labels=False);candidate.update(crop=[20,44,25,51],scores=False);recovered.update(crop=[20,44,25,51],labels=True)
            # Display-only overlap of actual selected target segments with observed remote lines.
            inf=load(candidate['inference']);prep=load(candidate['prepared']);selected=set(inf['selected']);remote=unary_union(lines(state(support['path']),9,13.5));matches=[]
            for c in prep['candidates']:
                if c['id'] in selected and abs(c['z0']-13.5)<.01:
                    seg=LineString([c['a'],c['b']]);overlap=seg.intersection(remote.buffer(.02)).length
                    if overlap>.05:matches.append(dict(candidate_id=c['id'],a=c['a'],b=c['b'],overlap_length_m=overlap))
            support.update(crop=[20,44,25,51],support_segments=matches)
            label='R3' if i==0 else 'R4';title(support,label+' / observed remote support');title(candidate,label+' / target candidates');title(recovered,label+' / recovered partition')
            recovered['annotations']=[dict(text='Space / adjacency F1\n'+('1.000 / 1.000' if i==0 else '0.857 / 0.667'),xy=[.02,.01])]
            out.extend([support,candidate,recovered])
        slots(s,out,3,2,155);s['remote_support_legend']=True;s['caption']+=' Orange remote segments are geometric overlaps with saved selected target candidates, resolved after inference for display. Their identity is not asserted as the original A evidence association. Dashed candidates are unselected; all target panels share physical coordinates.'
    elif n==11:
        # Two metrics per row keeps contrast labels readable at 180 mm.
        for a in p[4:]:
            for r in a['rows']:r['label']=r['label'].replace(' − ','−')
            a['xlabel']='Paired difference (95% CI)'
        slots(s,[p[0],p[1],p[4],p[5],p[2],p[3],p[6],p[7]],2,4,235)
    elif n==12:
        loc=old('R01');out=[]
        for row in range(3):
            a=deepcopy(loc[row*6]);a.update(mode='whole',highlight_target=True,z=p[row*5]['z']);title(a,['1196 / H3','2193 / H3','5914 / H0'][row]);out.append(a)
            for col in range(5):
                q=p[row*5+col];q['labels']=False
                j=job(q['case_id'],condition='H0' if row==2 else 'H3')
                if col==0:q['wall_path']=j['clean'];q.pop('reference',None);q.pop('observed',None)
                else:q.update(reference=j['clean'],observed=j['path'])
                if col==3:title(q,'Geometry\nevidence')
                out.append(q)
        slots(s,out,6,3,165);s['caption']+=' A building locator precedes every comparison. Actual observed and recovered walls are overlaid with missing and false-added segments. These three cases are retained after reviewing all 46 eligible inputs: two H3 failure/recovery patterns and a successful H0 case. Complete originals remain in the auxiliary archive.'
    elif n==13:
        slots(s,p,2,2,145);s['caption']+=' Plan connectivity is local to the displayed storey; reported method adjacency F1 values are whole-building measurements. Missing reference edges, false edges, merges and isolated components retain separate styles.'
    elif n==14:
        f=c1rows();a=f[(f.variant=='Missing')&(f.condition=='H3')];ss=[]
        for method in ['CCR-Full','GeometryEvidence','Integrated-EGKR']:
            b=a[a.method==method];ss.append(dict(name=method,x=b.false_added_wall_area_m2.tolist(),y=b.missing_wall_recall.tolist(),case_ids=b.case_id.tolist()))
        trade=pp('tradeoff','H3 recovery–false-addition tradeoff',series=ss)
        wall=deepcopy(p[1]);wall['ylim']=[.90,1.005];title(wall,'Wall surface F1 / enlarged range')
        slots(s,[p[0],trade,p[2],p[3],p[4],wall],2,3,215)
        s['caption']+=' The H3 tradeoff retains all eleven missing-wall cases. Mean recall is 0.000, 0.283 and 0.918 for CCR, GeometryEvidence and EGKR; corresponding false-added areas are 0.00, 48.91 and 51.12 m². Similar aggregate false area does not establish paired equivalence. Complete wall F1 values are also retained in plot data; the enlarged detail is explicitly bounded.'
    elif n==15:
        for q in p:
            for key in ['xlabel','ylabel']:
                if key in q:q[key]=q[key].replace('Adapted-Classifier-Cell','V4-Classifier-Cell').replace('Classifier-Cell','FrozenClassifier-Cell') if 'Adapted' not in q[key] else q[key].replace('Adapted-Classifier-Cell','V4-Classifier-Cell')
        slots(s,p,3,2,150);s['caption']+=' The severe H3 Space F1 macro means are 0.79160 (FrozenClassifier-Cell), 0.96972 (V4-Classifier-Cell) and 0.97218 (GEKR-Adapted); classifier adaptation and joint coupling answer separate questions.'
    elif n==16:
        r=load(OUT/'extracted/Fig_16_mechanism.json');c=r['changed_geometry'][0];crop=[70,87,7,23]
        for q in p[:3]:q.update(crop=crop)
        p[0]['changed']=[50];title(p[0],'Shared cells / c50 between cells 2 and 7');p[0]['shared_edges']=r['shared_edges']
        for q in p[1:3]:q.update(highlight_segment=[c['a'],c['b']],labels=True)
        p[1]['highlight_style']='--';title(p[1],'Direct partition / c50 unselected');title(p[2],'Joint partition / c50 selected')
        detail=pp('values','Saved common-score mechanism',key_wrap=19,value_wrap=22,rows=[['c50 probability','0.0101205'],['Direct / joint selection','No / Yes'],['Space F1, whole building','0.97297 → 1.000'],['Adjacency F1','0.87273 → 1.000'],['False-added area','747.884 → 747.884 m²'],['Input condition','H5 combination degradation']])
        slots(s,[p[0],detail,p[1],p[2],p[3],p[4]],2,3,215)
        s['caption']=s['caption'].replace('selected input is','selected degraded input is')+' Candidate c50 (3.386 m) is an actual shared edge between atomic cells 2 and 7. Its unchanged probability is 0.0101205; direct selection rejects it and joint selection accepts it. The clean variant label does not mean complete observed geometry under H5. Whole-building recall changes from 0.96203 to 0.97161, while false-added area is unchanged.'
    elif n==17:
        r=load(OUT/'extracted/Fig_17_common_geometry.json');g=deepcopy(r['graph']);pos={}
        xy={'F1':(0,.9),'A1':(.3,.85),'A2':(.3,.1),'T1':(.65,.85),'T2':(.65,.1),'B1':(1,.85),'B2':(1,.1),'I1':(1.35,.18),'W1':(1.35,.9)}
        for a in g['nodes']:pos[a['id']]=xy[a['display_id']]
        graph=pp('graph','Same physical objects / actual RDF predicates',graph=g,positions=pos,node_wrap=12,predicate_key=True,edge_label_fraction=.65)
        q=pp('values','Architecture → thermal representation',rows=[['A1 → T1','v3_3_0_0'],['A2 → T2','v3_3_2_0'],['B1 ↔ B2','Reciprocal boundaries'],['I1','Common shared interface'],['F1','Recovered c44, 2.924 m'],['W1','Actual hosted window']])
        slots(s,[pp('interfaceplan','Common plan / architecture and boundaries',record=r),pp('elevation','Common elevation / interface, face, window',geometries=r['geometries']),graph,q],2,3,205,[[0,0,1,1],[0,1,1,1],[1,0,1,2],[2,0,1,2]])
        s.update(height_mm=190,height_ratios=[1,1.2,.65])
        s['caption']='Physical and semantic correspondence in building 1196/H3 at z = 13.5–18 m. A1/A2 are architectural spaces and T1/T2 their canonical thermal zones. The reciprocal B1/B2 boundaries derive from interface I1, and W1 is hosted by B1. F1 is the saved recovered face of candidate c44 (2.924 m). The elevation uses common physical coordinates; only plan arrows for coincident boundaries use a labelled ±0.35 m display displacement. Every displayed graph edge is an existing RDF triple. The compact mapping records this example’s one-to-one architecture–thermal correspondence without generalizing it to all conversions.'
    elif n==18:
        r=load(OUT/'extracted/Fig_18_assertion.json');d=r['decision'][0];b=r['B_record']['record']
        A=pp('values','A / actual frozen decision',rows=[['Candidate','c44 / selected'],['Source family','adjacent storey'],['Saved probability',f"{d['probability']:.8f}"],['Repetition feature','1.0'],['Layout similarity feature',f"{d['frozenFeatures']['layout_similarity']:.6f}"],['Original source IDs','Not persisted']])
        B=pp('values','B / post-hoc applicability and reliability',rows=[['Evidence origin','cross-storey source key'],['Observed source objects',str(len(r['B_observations']))],['Outside-target similarity',f"{b['reliability']:.6f}"],['Required similarity','0.500000'],['Context / exclusion','≥0.5 m / 0.1 m'],['Applicable / used in decision','Yes / No']])
        slots(s,[assertion_plan(r,True),A,pp('evidencecontext','B / actual observed support geometry',record=r),B,dependency(r)],2,3,215,[[0,0,1,1],[0,1,1,1],[1,0,1,1],[1,1,1,1],[2,0,1,2]])
        s['caption']='Decision evidence, subsequent verification and engineering dependency for saved candidate c44 in building 1196/H3. A records the adjacent-storey source family, fourteen frozen feature values and selection probability 0.99926546. The main table highlights relevant raw features; the complete vector is supplied in the auxiliary board and data. B resolves actual observed surfaces and their typed EvidenceOrigin, with local similarity 0.853974 outside a 0.1 m excluded target and minimum context length 0.5 m, compared with threshold 0.5. This record is applicable and was not used in original inference. C contains the actual wall, recovered face, architectural spaces, thermal zones and cooling-task dependencies. Exact original A source-object associations remain unknown where they were not persisted. The original c37 case is retained.'
    elif n==19:
        out=[]
        for i,q in enumerate(p[:4]):
            q.pop('returned_faces',None);q.pop('returned_geometry',None)
            if i==3:q['positions']={a['id']:xy for a,xy in zip(q['graph']['nodes'],[(0,.8),(1,.8),(1,.15),(0,.15)])}
            out.append(q)
        k4=old('K04');geom=pp('facets','Geometry resolved from query results',children=[title(k4[i*3+1],f'Q{i+1} resolved objects') for i in range(4)],facet_cols=4)
        operations=load(OUT/'extracted/Fig_19_actual_operations.json');rec=operations['interventions'][0]
        host=pp('surface','Exact hostedBy intervention objects',faces=rec['faces'],mode='component',roof_off=False)
        op=pp('operation','Actual hostedBy deletion and restoration',record=rec)
        summary=pp('values','Saved checks across the fixed cohorts',rows=[['Architecture/face/adjacency audits','46 / 46 inputs'],['Boundary/host/interface audits','46 / 46 inputs'],['Equivalent exported IDFs','12 / 12 pairs'],['hostedBy / bounds / pairedWith','3 / 3 each'],['Recorded rejection + restoration','9 / 9 operations']])
        summary['key_wrap']=60
        slots(s,out+[geom,host,op,summary],2,5,270,[[0,0,1,1],[0,1,1,1],[1,0,1,1],[1,1,1,1],[2,0,1,2],[3,0,1,1],[3,1,1,1],[4,0,1,2]])
        s.update(height_mm=235,height_ratios=[1,1,.8,.9,.65])
        s['caption']+=' Query-resolved geometry occupies a separate panel and never covers task nodes. The main intervention follows the exact recorded Window_00bd4d705d7b5c6907ae and Boundary_e01a6fe768ee5c6f7dbc hostedBy relation: original, deletion, recorded conversion rejection, restoration and identical IDF. The companion boards expose all three necessary-relation operations.'
    elif n==20:
        r=load(OUT/'extracted/Fig_18_assertion.json');gp=dependency(r);gp['graph']['nodes']=[a for a in gp['graph']['nodes'] if not a['id'].startswith('task:')];ids={a['id'] for a in gp['graph']['nodes']};gp['graph']['edges']=[e for e in gp['graph']['edges'] if e['source'] in ids and e['target'] in ids]
        ab=pp('values','4. A decision / B verification',rows=[['A: c44 selected','p = 0.99926546'],['B: outside-target check','0.853974 ≥ 0.5'],['B timing','Post-hoc'],['Architecture exists before C','Saved partition']])
        out=[p[0],p[1],p[2],ab,p[5],gp,p[7],p[6]]
        names=['1. Observed DM','2. Geometric candidates','3. Recovered walls + architecture','4. A decision / B verification','5. Canonical zones + interfaces','6. C / engineering dependencies','7. RDF-derived EnergyPlus BEM','8. Simulated thermal demand']
        for i,(q,t) in enumerate(zip(out,names)):title(q,t);q['stage']=i+1
        out[2].update(reference=job()['clean'],observed=job()['path'])
        from fur.io import idf_objects
        ob=idf_objects(path(out[6]['idf_path']));gg={}
        for key,typ,name,offset,nidx in [('B1','BUILDINGSURFACE:DETAILED','Boundary_0cf73175836dd58dc79a',11,10),('W1','FENESTRATIONSURFACE:DETAILED','Window_5299d7bf62a2a62345c4',9,8)]:
            row=next(x for x in ob[typ] if x[0]==name);nv=int(float(row[nidx]));gg[key]={'vertices':np.array(list(map(float,row[offset:offset+3*nv]))).reshape(-1,3).tolist(),'idf_name':name}
        out[6]=pp('elevation','7. Exported IDF / actual boundary and window',geometries=gg,keys=['B1','W1'],idf_path=out[6]['idf_path'],stage=7)
        out[7]['integer_months']=True
        # Readable narrow dependency view: one actual space branch; complete pair is Fig. 18.
        retain={a['id'] for a in gp['graph']['nodes'] if a.get('display_id') in ['W','F','A1','T1']};gp['graph']['nodes']=[a for a in gp['graph']['nodes'] if a['id'] in retain];gp['graph']['edges']=[e for e in gp['graph']['edges'] if e['source'] in retain and e['target'] in retain];gp['positions']={a['id']:xy for a,xy in zip(gp['graph']['nodes'],[(.95,.85),(.95,.15),(0,.85),(0,.15)])}
        gp['predicate_key_cols']=1
        slots(s,out,2,4,250);s['pipeline_connectors']=False
        s['caption']='A saved end-to-end transformation, read in panel order (a–h). Observed geometry supplies candidates and recovered physical walls with architectural partitions. A records the original decision and B verifies observed support after inference. Canonical thermal zones and shared interfaces are assembled before C engineering entities and dependencies are instantiated. RDF readback supplies actual EnergyPlus boundary and fenestration objects, followed by the previously completed ideal-load simulation. Architectural spaces, thermal zones and performance evaluation regions have distinct roles. This board summarizes one existing execution and introduces no new reconstruction or simulation.'
    elif n==21:
        slots(s,p,2,2,165)
    elif n==22:
        for q in [p[0],p[3]]:q['integer_months']=True
        slots(s,p,3,2,145)
    elif n==23:
        for row in range(2):
            group=p[row*4:row*4+4];mx=max(v for q in group for a in q['series'] for pts in a['points'] for v in pts)
            for q in group:q['ylim']=[-.4,max(mx*1.15,6 if row==0 else 12)];q['hline']=[5 if row==0 else 10];q['ylabel']='Building error (%)' if row==0 else 'Zone NMAE (%)'
        slots(s,p,4,2,150)
    elif n==24:
        out,cb=spatial_board(C3CASES[0]);slots(s,out,4,3,190);s['spatial_colorbars']=cb
        s['caption']+=' The three explicitly named rows show native-zone demand, volume-overlap allocation to reference regions and signed allocation error. Values are MWh. Shared load and symmetric error scales apply across methods. Hatched regions have zero spatial overlap, so zero allocated demand is not evidence of zero native demand. Complete native = mapped + unmapped conservation is checked separately.'
    elif n==25:
        r=load(OUT/'extracted/Fig_25_assertion.json');j=r['job'];candidate=assertion_plan(r,True,[69,88,28,64]);part=assertion_plan(r,False,[69,88,28,64]);identity([part],j['reference']);part['labels']=True;title(candidate,'2193 / c79, observed context');title(part,'Actual recovered partition / c79')
        region=deepcopy(old('E06')[12]);region.update(crop=[69,88,28,64],labels=True);identity([region],j['reference']);title(region,'Reference evaluation regions / R14, R13')
        energy=deepcopy(p[7]);energy.update(annotate=False,fmt='{:.2f}',legend=False,labels=['R14','R13']);title(energy,'Cooling / saved regional allocations (MWh)')
        region['display_ids']={k:v.replace('S','R') for k,v in region.get('display_ids',{}).items()}
        region['display_ids']={k:v if v in ['R14','R13'] else '' for k,v in region['display_ids'].items()}
        aid={a['id'].split(':',1)[1]:'A'+str(i+1)+' / T'+str(i+1) for i,a in enumerate(r['spatial'])};part['display_ids']={k:aid.get(k,'') for k in part.get('display_ids',{})}
        mapping=pp('values','Engineering objects → evaluation correspondence',rows=[['c79 / probability','5.300 m / 0.97208165'],['Architecture A1, A2','v3_3_11_0, v3_3_2_0'],['Thermal T1, T2','Same canonical IDs'],['Evaluation regions','R14, R13 (geometric overlap)'],['CCR allocation / both regions','0: no spatial overlap'],['Interpretation','Whole-model association']])
        slots(s,[candidate,part,dependency(r),mapping,region,energy],2,4,250,[[0,0,1,1],[0,1,1,1],[1,0,1,2],[2,0,1,2],[3,0,1,1],[3,1,1,1]])
        s['method_legend']=['Reference','Observed-Partial','CCR-Full','Integrated-EGKR'];s['planned_N']=3;s['effective_N']={'main_illustrative_building':1,'preserved_complete_cases':3}
        s['caption']='A spatially traceable knowledge–performance example from building 2193/H3 under differential operation. The saved 5.3 m candidate c79 is linked to its selected wall assertion, recovered face and the same two architectural spaces as the original c77 example. Actual RDF dependencies connect these spaces to canonical thermal zones; reference regions R14/R13 are linked separately by conservative geometric overlap for evaluation. Their cooling demands are 30.2702/4.0574 MWh for the reference, 32.3048/11.0759 for observed-only, 0/0 for CCR and 30.1355/4.0523 for EGKR. CCR has no spatial overlap with these regions: the zeros are allocated demand, not native zero loads. This is a whole-model correspondence and does not identify the causal energy effect of one wall. The original three local cases, including the mixed 1196 result, remain available in complete auxiliary boards.'
    elif n==26:
        for q in p:q['kind']='sufficiency'
        slots(s,p,2,2,175);s['caption']+=' Insets enlarge the low-error quadrant at exact saved coordinates, with no point displacement or new pairing. Full-range panels preserve all large-error cases.'
    elif n==27:
        f=frame(FINAL/'C3_transitions.csv');out=p[:2]
        for column,labelmap in [('metric',{'building_relative_error':'Building','crosswalk_annual_zone_nmae':'Zone'}),('channel',{'heating':'Heating','cooling':'Cooling'}),('regime',{'uniform':'Uniform','differential':'Differential'})]:
            for baseline in ['CCR-Full','Observed-Partial']:
                rows=[]
                for value,label0 in labelmap.items():
                    a=f[(f.baseline==baseline)&(f[column]==value)];rows.append(dict(label=label0,counts=[int((a.transition==t).sum()) for t in ['I->S','S->S','I->I','S->I']]))
                out.append(pp('strata',METHOD_LABELS.get(baseline,baseline)+' / '+column,rows=rows))
        slots(s,out,2,4,235);s['caption']+=' Stratified views separate evaluation scale, load channel and operating regime; each stratum has 24 repeated records. All four observed-only improvements occur in zone cooling. Zero I→I and S→I outcomes remain recorded, and the full 16-stratum matrices are supplied in an auxiliary board.'
    elif n==28:
        operating=pp('operating','Actual controlled operating assumptions',rows=[['Heat / cool (°C)','20 / 26','16–21 / 24–30'],['Daily occupancy','Weekdays 08–18','Four spatial programmes'],['Lights / equipment','8 / 10 W m⁻²','2–12 / 3–15 W m⁻²'],['Merged zones','Shared controls','Area / density weighting']]);s['source_paths']+=['src/fur/simulation.py','src/fur_v3/simulation.py']
        branch=pp('alternatives','Shared observation → stipulated physical alternatives',children=p[:3],independent_width_mm=180,independent_height_mm=110)
        for a in p[3:5]:a.update(annotate=True,fmt='{:.2f}')
        slots(s,[branch,operating,p[3],p[4],p[5],p[6]],2,4,230,[[0,0,1,2],[1,0,1,2],[2,0,1,1],[2,1,1,1],[3,0,1,1],[3,1,1,1]])
        s['caption']+=' The regime panel gives the implemented schedules, densities and setpoints; differential programmes are defined from observed-coordinate quadrants. Merged spaces use area/density weighting and shared control, without reference-based splitting. These C4 tasks reuse the original Paper protocol.'
    elif n==29:
        z=p[2]['architectural_panel'].get('z');observed_children=[pp('geom2d','Original observed',path=p[0]['path'],z=z),pp('geom2d','Controlled missing / removed walls',path=p[1]['path'],z=z,reference=p[0]['path'],observed=p[1]['path'])]
        observed=pp('facets','Public 02 / actual observed wall removal',children=observed_children,facet_cols=2)
        arch=[]
        for i,q in enumerate(p[2:6]):
            a=deepcopy(q['architectural_panel']);title(a,['Original / Paper-compatible: 30','Original / EGKR: 30','Missing / Paper-compatible: 22','Missing / EGKR: 15'][i]);a['labels']=False;arch.append(a)
        models=pp('facets','Actual architectural partitions / all four models',children=arch,facet_cols=4,independent_width_mm=180)
        title(p[6],'Paper-compatible / matched window');hosts=pp('facets','Matched window / actual RDF identity',children=p[6:8],facet_cols=2,independent_width_mm=180)
        # Window and host geometry resolved from the exact RDF objects in the existing views.
        from knowledge_rendering import physical
        faces=[]
        for q in p[6:8]:
            g=q['graph'];ff=physical(path(g['graph_path']).parent,[a['id'] for a in g['nodes'] if 'Window' in a['id'] or 'Boundary' in a['id']]);gg={'W2' if f['category']==1 else 'B1':f for f in ff};faces.append(pp('elevation','Paper-compatible' if not faces else 'EGKR',geometries=gg,keys=['B1','W2'],xlabel='Plan-axis coordinate (m)'))
            vv=np.array(gg['B1']['vertices']);axis=int(np.argmax(np.ptp(vv[:,:2],axis=0)));fixed=1-axis;faces[-1]['xlabel']=f"{'xy'[axis]} (m); {'xy'[fixed]} = {vv[0,fixed]:g} m"
            if len(faces)==1:
                mid=np.array(gg['W2']['vertices']).mean(0);observed_children[0].update(candidate_locator=[mid[:2].tolist(),mid[:2].tolist()],locator_label='W2')
        geom=pp('facets','Matched window and host / resolved geometry',children=faces,facet_cols=2)
        for q in p[10:]:
            q['annotate']=False
            q['labels']=[a.replace('Paper','Paper-compatible') for a in q['labels']]
        slots(s,[observed,models,hosts,geom,p[10],p[11]],2,5,250,[[0,0,1,2],[1,0,1,2],[2,0,1,2],[3,0,1,2],[4,0,1,1],[4,1,1,1]])
        s['caption']+=' All four input–pipeline models are shown once. The matching window and host are resolved from each model’s actual RDF objects and displayed beside the identity views. Architecture and thermal counts coincide in these models; the full separate representations and actual exported BEM remain preserved in the original auxiliary evidence. Each of the eight completed annual tasks contributes once to the heating and cooling comparisons.'
    elif n==30:
        title(p[0],'Paper-compatible / 4 of 8 models; 8 of 16 tasks')
        for q in p:
            q['xlabels']=['Input','Model','Geometry','Semantic','IDF','EP\nuniform','EP\ndifferential']
            q['tick_wrap']=15
            q['independent_width_mm']=180
        slots(s,p,1,2,190)
        s['caption']+=' The twenty nonexecuted EnergyPlus tasks stopped upstream; they are not twenty solver failures. A companion table preserves all sixteen model rows and thirty-two planned task states for manuscript placement.'
    s['scientific_checks']+=['No new experiment or cohort selection','Qualitative case selection explicitly audited','A/B/C timing and evaluation correspondence distinguished','Original Fig. 1–6 and earlier releases unchanged']
    return s

if __name__=='__main__':
    for n in range(7,31):
        s=specification(n);dump(OUT/'specifications'/(s['figure_id']+'.json'),s);print('SPEC',n,len(s['panels']),flush=True)
