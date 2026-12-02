from data import *
from geometry_rendering import lines,unary_union,wall_line,vertical
def make(which=None):
 j=job();prep=load(raw(j,file='prepared.json'));z=prep['levels'][len(prep['levels'])//2]['z0'];src=[FINAL/'C1_cases.json'];common='Gray: observed geometry; blue: recovered reference overlap; orange dashed: unrecovered reference wall; magenta: predicted wall outside reference coverage. Evaluation overlays use 0.03 m plan tolerance at the shown storey.'
 if which in (None,'R01'):
  chosen=[('2156_9_60_64_259','H0'),('1196_26_63_131_358','H3'),('2193_19_54_128_409','H3'),('5914_33_53_142_380','H0')];panels=[]
  for case,h in chosen:
   q=job(case,h);pp=load(raw(q,file='prepared.json'));zz=pp['levels'][len(pp['levels'])//2]['z0'];lo,hi=bounds(state(q['clean']));paths=[('Reference',q['clean']),('Observed',q['path']),('CCR-Full',raw(q,'CCR-Full')),('GeometryEvidence',raw(q,'GeometryEvidence')),('Integrated-EGKR',core(q))]
   for kind in ['geom3d','geom2d']:
    for role,p in paths:panels.append(panel(kind,case.split('_')[0]+' / '+h+' / '+role,path=p,case_id=case,z=zz,bounds=[lo.tolist(),hi.tolist()],bounds_path=q['clean'],reference=q['clean'] if kind=='geom2d' else None,observed=q['path'] if kind=='geom2d' else None))
  dump(OUT/'case_selection.json',{'R01':chosen,'rule':'Three predeclared energy buildings plus the smallest-storey historical building 2156; fixed H0/H3 mix, middle storeys. No selection by favorable error.','reference_overlay':'evaluation-only'})
  figure('R01','Reconstruction across four historical buildings','P0','Recoverability','C1',panels,'Four buildings with a fixed mix of H0 and H3 observations, shown as matched-camera 3D views and middle-storey plans. '+common+' Integrated-EGKR retains the frozen Full-V4 architecture exactly.','Real reconstructed geometry supports the measured historical comparison.','Large review board: use independent panels at journal size. No new-distribution generalization.',selection='Three fixed C3 buildings plus lowest-storey historical building, fixed H mix.',ncols=5,sources=src)
 if which in (None,'R02'):
  # Deterministic diagnostic examples, explicitly outcome-conditioned illustrations.
  cases=[]
  for q in [job(c) for c in sorted(set(t['case_id'] for t in JOBS if t['variant']!='clean'))]:
   pp=load(raw(q,file='prepared.json'));rr=load(raw(q));ref=state(q['clean']);obs=state(q['path']);pred=rr['state']
   for c in pp['candidates']:
    a,b=np.array(c['a']),np.array(c['b']);seg=__import__('shapely').geometry.LineString([a,b]);truth=unary_union(lines(ref,c['z0'],c['z1']));cov=seg.intersection(truth.buffer(.03)).length/max(seg.length,1e-9);typ='Recovered reference wall' if c['id'] in rr['selected'] and cov>.9 else 'Unaccepted true candidate' if c['id'] not in rr['selected'] and cov>.9 else 'False-added candidate' if c['id'] in rr['selected'] and cov<.1 else None
    if typ and typ not in [x[0] for x in cases]:cases.append((typ,q,c))
   if len(cases)==3:break
  panels=[]
  for typ,q,c in cases:
   a,b=np.array(c['a']),np.array(c['b']);lo=np.minimum(a,b)-3;hi=np.maximum(a,b)+3;crop=[lo[0],hi[0],lo[1],hi[1]]
   for role,p in [('Observed',q['path']),('Integrated',core(q))]:panels.append(panel('geom2d',typ+'\n'+q['case_id'].split('_')[0]+' / '+role,path=p,case_id=q['case_id'],z=c['z0'],reference=q['clean'],observed=q['path'],crop=crop,highlight_segment=[c['a'],c['b']]))
  q=job(condition='H0');root=BASE/'X1/historical'/q['id']/'Arbitrary';pp=load(root/'prepared.json');rr=load(root/'Statistical-only.json');ref=state(q['clean']);false=None
  for c in pp['candidates']:
   if c['id'] not in rr['selected_ids']:continue
   seg=__import__('shapely').geometry.LineString([c['a'],c['b']]);truth=unary_union(lines(ref,c['z0'],c['z1']))
   if seg.intersection(truth.buffer(.03)).length<.1*seg.length:false=c;break
  if false:
   c=false;a,b=np.array(c['a']),np.array(c['b']);lo=np.minimum(a,b)-3;hi=np.maximum(a,b)+3;crop=[lo[0],hi[0],lo[1],hi[1]]
   panels.append(panel('geom2d','Arbitrary expression / observed detail',path=root/'observed.geo',case_id=q['case_id'],z=c['z0'],crop=crop,horizontal=True))
   panels.append(panel('candidate','Actual false-added selected wall / X1',path=root/'observed.geo',prepared=root/'prepared.json',selected_ids=rr['selected_ids'],only='selected',evaluate_reference=q['clean'],case_id=q['case_id'],z=c['z0'],crop=crop))
   src += [root/'Statistical-only.json',root/'prepared.json']
  figure('R02','Local recovery and failure details','P0','Recoverability','C1 / X1 diagnostic',panels,common+' Each C1 example is the first sorted stored candidate satisfying the diagnostic category; orange solid locators mark inspected candidates. The final pair separately shows an actual selected false wall in X1 Arbitrary, reconstructed for display from saved candidate coordinates and selected IDs only.','Local success and failure coexist in stored outputs.','Outcome-conditioned illustrations; the X1 mechanism adapter is explicitly separate from C1.',selection='First sorted qualifying C1 candidate; first saved X1 Arbitrary selected candidate with <=10% reference coverage in the first C3 building.',sources=src)
 if which in (None,'R03'):
  j0=job(j['case_id'],'H0');root=BASE/'X2/historical'/j0['id'];panels=[]
  for c in ['R3','R4']:
   pathobs=root/c/'observed.geo';pathobs=pathobs if pathobs.exists() else j['path'];panels.append(panel('geom3d',c+' / exploded observed storeys',path=pathobs,explode=True,case_id=j['case_id']))
  panels.extend([panel('candidate','Target-storey candidate pool',path=j['path'],prepared=raw(j,file='prepared.json'),inference=raw(j),z=z,case_id=j['case_id']),panel('geom2d','Selected structure and actual spaces',path=core(j),z=z,reference=j['clean'],observed=j['path'],case_id=j['case_id'])])
  figure('R03','Cross-storey observations and target recovery','P0','Recoverability','X2 / C1',panels,'Actual R3 and R4 observed geometry, target candidate pool, and selected historical reconstruction. Blue candidate lines were selected; dashed orange candidates were rejected. B-layer observation correspondences are later validation records, not persisted original feature-source associations.','Remote observed structure provides inspectable contextual information.','Cross-storey correspondence is conditional; geometry removal changes context.',selection='First predeclared C3 building and middle storey.',sources=src+[FINAL/'X2_historical.json'])
 if which in (None,'R04'):
  npth='experiments/paper_validation/e1/paper_test_00__actual_R3/Paper-RAEK/inference.json';ni=load(npth);nz=ni['candidates'][0]['z0'];panels=[]
  for label,obs,prepfile,inf,case,zz,reference in [('Historical',j['path'],raw(j,file='prepared.json'),raw(j),j['case_id'],z,j['clean']),('New R3','data/paper_validation/independent/paper_test_00/actual_R3/observed.geo',None,npth,'paper_test_00',nz,'data/paper_validation/independent/paper_test_00/clean.geo')]:
   panels.extend([panel('candidate',label+' / candidates and scores',path=obs,prepared=prepfile,inference=inf,z=zz,scores=label=='New R3',case_id=case),panel('geom2d',label+' / accepted reconstruction',path=inf,z=zz,reference=reference,observed=obs,case_id=case)])
   ii=load(inf);pp=load(prepfile) if prepfile else ii;cc=[c for c in pp['candidates'] if abs(c['z0']-zz)<.02];families=sorted({s for c in cc for s in c['sources']});panels.append(bars(label+' / source families',families,[dict(name='Candidates',y=[sum(f in c['sources'] for c in cc) for f in families])],'Candidate count',rotation=25))
  figure('R04','From candidate generation to accepted geometry','P0','Recoverability','C1 / Paper actual R3',panels,'Saved candidate families, probabilities and selections for one historical case and the first new building. The new case retains true available candidates without recovering them. Family counts overlap when a candidate has multiple sources.','Candidate existence, score and acceptance are separate observable steps.','Historical success does not establish transfer; exact original A-layer source associations remain unknown.',ncols=3,selection='First C3 building and paper_test_00; fixed middle/target storeys.',sources=src+[PAPER/'e1_independent_cases.json'])
 if which in (None,'R05'):
  r=next(r for r in load(FINAL/'C1_cases.json') if r['id']==j['id']);panels=[panel('adjacency','Reference adjacency at actual centroids',path=j['reference'],z=z,case_id=j['case_id'])]
  for role in ['CCR-Full','GeometryEvidence','Integrated-EGKR']:
   m=next(m for m in r['methods'] if m['method']==role);panels.append(panel('adjacency',role,path=raw(j,'Full-V4' if role=='Integrated-EGKR' else role),z=z,case_id=j['case_id'],reference_state=j['reference'],matching=m['metrics']['matching']))
  figure('R05','Spatial adjacency correspondence','P0','Recoverability','C1',panels,'Edges connect actual space centroids on the fixed target storey. Teal is matched adjacency, orange dashed is missing reference adjacency, and magenta is unmatched/false predicted adjacency under saved IoU matching. Reference matches are evaluation-only.','Topology losses are spatially localized.','This is a storey view; cross-storey slab edges are omitted and unmatched nodes remain unmatched.',selection='First C3 building and middle storey.',sources=src)
 if which in (None,'R06'):
  s=state(core(j));arch=spaces(s);thermal=spaces(s,True);aa=[a for a in arch if abs(a['z0']-z)<.02];tt=[a for a in thermal if abs(a['z0']-z)<.02];ov=[[shape(a['polygon']).intersection(shape(t['polygon'])).area/a['area'] for t in tt] for a in aa]
  panels=[panel('geom2d','Architectural spaces',path=core(j),z=z,labels=True,case_id=j['case_id']),panel('geom2d','Canonical thermal zones',path=core(j),z=z,thermal=True,labels=True,case_id=j['case_id']),heat('Actual overlap / architectural area',ov,[str(i+1) for i in range(len(tt))],[str(i+1) for i in range(len(aa))],vmin=0,vmax=1),note('Mapping interpretation',[f'{len(arch)} architectural spaces; {len(thermal)} canonical thermal zones (whole building).','Rows / columns follow stored object order. Full IDs are retained in plot data.','Thermal normalization does not establish additional real rooms.'])]
  panels[2]['architectural_ids']=[a['id'] for a in aa];panels[2]['thermal_ids']=[a['id'] for a in tt]
  figure('R06','Architectural and thermal space mapping','P1','Knowledge / transformation','C2',panels,'Actual architectural and canonical thermal polygons with their area-overlap matrix on the middle storey. The example may preserve one-to-one correspondence; no artificial splitting is introduced for illustration.','Engineering normalization retains explicit space correspondence.','Thermal-zone count is not independent structural ground truth.',selection='First C3 building; stored middle storey.',sources=src+[FINAL/'C2_knowledge_checks.json'])
