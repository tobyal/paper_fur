from data import *
from energy_figures import hourly
def make(which=None):
 c4=load(FINAL/'C4_reused_evidence.json');tm=load(PAPER/'task_models.json');src=[FINAL/'C4_reused_evidence.json',PAPER/'task_models.json',PAPER/'task_sufficiency_cases.json'];cases=['identifiability_00','identifiability_01']
 if which in (None,'L01'):
  panels=[];audit=[]
  for c in cases:
   rr=[r for r in tm if r['case_id']==c];hashes=[sha(r['observation_path']) for r in rr];assert len(set(hashes))==1;assert all((r['provenance'].get('same_observation_sha256') or r['provenance'].get('input_sha256'))==hashes[0] for r in rr);audit.append(dict(case_id=c,observation_paths=[r['observation_path'] for r in rr],same_observed_sha256=hashes[0],roles=[r['role'] for r in rr]))
   panels.append(panel('geom3d',c+' / common observation',path=rr[0]['observation_path'],case_id=c))
   for role in ['Reference-Open','Reference-Partitioned']:
    r=next(r for r in rr if r['role']==role);panels.append(panel('geom3d',c+' / '+role.replace('Reference-',''),path=r['directory']+'/state.json',case_id=c));panels.append(panel('adjacency',c+' / '+role.replace('Reference-','')+' topology',path=r['directory']+'/state.json',case_id=c))
   panels.append(note(c+' / same-input verification',['All three model roles read the same observation path.',hashes[0][:32]+'…','Open and Partitioned are stipulated physical scenarios.','Common envelope / materials / operation; no windows.']))
  dump(OUT/'plot_data/L01_same_input_audit.json',audit)
  figure('L01','Different hidden structures under the same observation','P0','Recoverability / Task sufficiency','C4',panels,'Both declared ambiguity cases use one byte-identical observed input for Reconstructed, Reference-Open and Reference-Partitioned. The panels show actual geometry and adjacency, not two allegedly correct algorithm predictions. The observation hash is independently rechecked from the task-model provenance.','The observation does not uniquely determine hidden internal partitions.','Finite stipulated alternatives are not an exhaustive hypothesis set or confidence interval.',ncols=3,selection='Both predeclared ambiguity cases and both physical reference alternatives.',sources=src)
 if which in (None,'L02'):
  rows=[]
  for r in c4['comparisons']:
   if r['reference_role']!='Reference-Partitioned':continue
   for ch,m in r['metrics'].items():rows.append(dict(case_id=r['case_id'],regime=r['regime'],channel=ch,**m))
  d=pd.DataFrame(rows);d['method']='Reconstructed vs Partitioned';panels=[]
  for metric,label in [('building_relative_error','Building annual error (%)'),('crosswalk_annual_zone_nmae','Zone annual NMAE (%)')]:
   a=d[d.channel=='cooling'].copy();a[metric]*=100;panels.append(summary_bars(a,metric,'regime','method','Cooling / '+label,ylabel=label))
  for c in cases:
   series=[]
   for role in ['Reference-Open','Reference-Partitioned']:
    t=next(r for r in c4['executions'] if r['case_id']==c and r['role']==role and r['regime']=='differential');df=hourly(t);src.append(Path(t['performance']['source_directory'])/'hourly.csv');m=df.groupby('Month').cooling_kwh.sum()/1000;series.append(dict(name=role,x=m.index.tolist(),y=m.tolist()))
   panels.append(line(c+' / differential cooling',series,'Month','Actual cooling demand (MWh)'))
  for c in cases:
   r=next(r for r in c4['comparisons'] if r['case_id']==c and r['regime']=='differential' and r['reference_role']=='Reference-Partitioned');model=next(r for r in tm if r['case_id']==c and r['role']=='Reference-Partitioned');vals={a['reference_zone']:abs(a['crosswalk_predicted_kwh']-a['reference_kwh'])/1000 for a in r['zone_metrics'] if a['channel']=='cooling'};panels.append(panel('spatial',c+' / mapped cooling discrepancy',path=model['directory']+'/state.json',thermal=True,z=0,values=vals,unit='Annual cooling error (MWh)',case_id=c))
  figure('L02','Task consequences of structural ambiguity','P0','Task sufficiency','C4',panels,'Errors are exclusively relative to Reference-Partitioned: mean uniform cooling error is about 0.10% building / 1.02% zone, versus 16.11% / 62.20% under differential operation. Actual monthly demand and reference-region error maps supplement those two-building means.','Operational sensitivity can make hidden partitions consequential.','Opposite reference directions are not averaged; differences are not statistical uncertainty intervals.',ncols=3,sources=src)
 if which in (None,'L03'):
  x=x2rows();p=paperrows();p=p[(p.mechanism=='actual')&(p.method=='Paper-RAEK')];panels=[]
  for metric,label in [('candidate_coverage','Candidate coverage'),('missing_wall_recall','Missing-wall recall'),('space_f1','Space F1')]:
   a=x[x.condition.isin(['R3','R4'])].copy();a['method']='Historical X2';panels.append(summary_bars(a,metric,'condition','method','Historical / '+label,ylabel=label,ylim=[0,1.08]))
  for metric,label in [('candidate_coverage_global','Candidate coverage'),('missing_recovery','Missing-wall recall'),('space_f1','Space F1')]:panels.append(summary_bars(p[p.condition.isin(['R3','R4'])],metric,'condition','method','New Paper / '+label,ylabel=label,ylim=[0,1.08]))
  figure('L03','Historical mechanism evidence and transfer failure','P0','Recoverability','X2 / Paper E1',panels,'The conditional historical cross-storey result is placed beside the independent Paper protocol, retaining its zero true recovery despite candidate availability. Building points remain separated by source protocol.','Historical positive mechanisms coexist with a new-distribution inference boundary.','Different models/protocols prohibit a cross-dataset paired causal comparison.',ncols=3,sources=src+[FINAL/'X2_historical.json',PAPER/'e1_independent_cases.json'])
 if which in (None,'L04'):
  p=paperrows();p=p[(p.method=='Paper-RAEK')&(p.mechanism=='actual')];panels=[summary_bars(p,'candidate_coverage_global','condition','method','Candidate availability can fail',ylabel='Candidate coverage'),summary_bars(p,'missing_recovery','condition','method','Available candidates can remain unrecovered',ylabel='Missing-wall recall')]
  from applications import failure
  models=load(FINAL/'C5_models.json');cc=Counter(failure(r) for r in models if r['status']!='ok') if False else None
  a=frame(FINAL/'X1_cases.csv');rr=[dict(case_id=r['id'].split('__')[0],expression=r['expression'],method=r['guard'],**json.loads(r['metrics'])) for r in a.to_dict('records')];panels.append(summary_bars(pd.DataFrame(rr),'false_added_wall_area_m2','expression','method','Representation-induced false additions',ylabel='False wall area (m²)',methods=['Statistical-only','Both']));t=energies();bad=t[(t.role.isin(['CCR-Full','Observed-Partial']))&(t.building_relative_error<=.05)&(t.crosswalk_annual_zone_nmae>.1)];panels.append(bars('Building sufficient, zone insufficient',['Observed-Partial','CCR-Full'],[dict(name='Repeated C3 records',y=[sum(bad.role==r) for r in ['Observed-Partial','CCR-Full']])],'Records (3 underlying buildings)',annotate=True,fmt='{:.0f}'))
  figure('L04','Observed failure modes and scope limits','P1','All','C1-C5 / Paper / X1',panels,'Separate actual failure mechanisms: absent candidate coverage, unavailable recovery despite candidates, false additions under horizontal representation changes, and scale-dependent task insufficiency. Public conversion failures are retained in A04–A05.','No single success metric covers all stages of the chain.','Panels describe different protocols; counts and metrics must not be pooled.',sources=src+[FINAL/'X1_cases.csv',FINAL/'C3_comparisons.json',PAPER/'e1_independent_cases.json'])
