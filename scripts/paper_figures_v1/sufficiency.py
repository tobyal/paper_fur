from data import *
ROLES=['Observed-Partial','CCR-Full','Integrated-EGKR']
def make(which=None):
 d=energies();d=d[d.role.isin(ROLES)];src=[FINAL/'C3_comparisons.json'];panels=[]
 if which in (None,'S01'):
  for regime in ['uniform','differential']:
   for ch in ['heating','cooling']:
    a=d[(d.regime==regime)&(d.channel==ch)];panels.append(scatter(regime.title()+' / '+ch,[dict(name=role,x=(b.building_relative_error*100).tolist(),y=(b.crosswalk_annual_zone_nmae*100).tolist()) for role in ROLES for b in [a[a.role==role]]],'Building annual error (%)','Zone annual NMAE (%)',hline=[10],vline=[5],xlim=[-.5,max(10,a.building_relative_error.max()*106)],ylim=[-1,max(20,a.crosswalk_annual_zone_nmae.max()*106)]))
  figure('S01','Task sufficiency depends on evaluation scale','P0','Task sufficiency','C3',panels,'Annual building error and conservative reference-region zone NMAE for three buildings, H0/H3, and two operating regimes. Dashed thresholds (5% building, 10% zone) define the four sufficiency quadrants; they are study assumptions, not acceptance standards. Duplicate Full-V4 geometry is omitted from statistical points.','Building-scale success does not imply spatial sufficiency.','Repeated conditions are not independent buildings; mapped regions are accounting units.',sources=src)
 if which in (None,'S02'):
  t=frame(FINAL/'C3_transitions.csv');panels=[]
  for baseline in ['Observed-Partial','CCR-Full']:
   a=t[t.baseline==baseline];cats=['S->S','I->S','S->I','I->I'];counts=a.transition.value_counts();panels.append(heat(baseline+' → Integrated',[[counts.get('I->I',0),counts.get('I->S',0)],[counts.get('S->I',0),counts.get('S->S',0)]],['After: insufficient','After: sufficient'],['Before: insufficient','Before: sufficient'],fmt='{:.0f}',vmin=0,vmax=48))
   vals=[];names=[]
   for (regime,ch,metric),b in a.groupby(['regime','channel','metric']):names.append(regime[:4]+' / '+ch[:4]+' / '+('building' if metric=='building_relative_error' else 'zone'));vals.append([int((b.transition==c).sum()) for c in cats])
   panels.append(heat(baseline+' / all strata',vals,cats,names,fmt='{:.0f}',vmin=0,vmax=6))
  figure('S02','Sufficiency transitions from both baselines','P0','Task sufficiency','C3',panels,'All 48 scale/channel/regime/condition records per baseline, from three buildings. The matrix retains sufficient-to-sufficient and any adverse transitions; detailed strata each contain six records (three buildings × H0/H3).','Baseline choice changes the apparent transition rate.','48 records are not 48 independent buildings.',sources=src+[FINAL/'C3_transitions.csv'])
 if which in (None,'S03'):
  panels=[]
  for metric,title in [('building_relative_error','Building annual error'),('crosswalk_annual_zone_nmae','Zone annual NMAE')]:
   for ch in ['heating','cooling']:
    a=d[d.channel==ch];series=[]
    for role in ROLES:
     b=a[a.role==role].pivot(index=['case_id','condition'],columns='regime',values=metric);series.append(dict(name=role,x=(b.uniform*100).tolist(),y=(b.differential*100).tolist()))
    panels.append(scatter(title+' / '+ch,series,'Uniform (%)','Differential (%)',diagonal=True))
  figure('S03','Operating-regime sensitivity','P0','Task sufficiency','C3',panels,'Each paired point uses the same reconstructed physical model, channel and evaluation scale under uniform and differential operation. The dashed diagonal denotes equal error. All changes, including improvements, are retained.','Operating assumptions alter the task impact of geometric loss.','Differential operation does not necessarily increase every error.',sources=src)
 if which in (None,'S04'):
  panels=[]
  for metric,title,thresholds in [('building_relative_error','Building',[.01,.02,.05,.1]),('crosswalk_annual_zone_nmae','Zone',[.05,.1,.2,.3])]:
   for ch in ['heating','cooling']:
    series=[]
    for role in ROLES:
     a=d[(d.role==role)&(d.channel==ch)];series.append(dict(name=role,x=np.array(thresholds)*100,y=[int((a[metric]<=t).sum()) for t in thresholds],marker='o'))
    panels.append(line(title+' / '+ch,series,'Error tolerance (%)','Passing records (of 12)',vline=[5 if title=='Building' else 10],ylim=[-.3,12.7]))
  figure('S04','Sensitivity to the existing task thresholds','P1','Task sufficiency','C3',panels,'Passing counts at the already configured tolerance values; no new favorable threshold was selected. Each method/channel/scale has twelve repeated records from three buildings. Lines connect the discrete evaluated tolerances only.','Task sufficiency is conditional on tolerance choice.','Descriptive counts, not independent-case confidence intervals.',sources=src)
 if which in (None,'S05'):
  q=c1rows();q=q[q.variant=='Missing'];a=d.merge(q,left_on=['case_id','condition','role'],right_on=['case_id','condition','method'],suffixes=('','_structure'));panels=[]
  for metric,label in [('space_f1','Space F1'),('adjacency_f1','Adjacency F1'),('missing_wall_recall','Missing-wall recall')]:
   for energy,title in [('building_relative_error','Building error'),('crosswalk_annual_zone_nmae','Zone NMAE')]:
    panels.append(scatter(label+' vs '+title,[dict(name=role,x=b[metric].tolist(),y=(b[energy]*100).tolist()) for role in ['CCR-Full','Integrated-EGKR'] for b in [a[a.role==role]]],label,title+' (%)'))
  figure('S05','Structural and task metrics are not interchangeable','P1','Task sufficiency','C1 / C3',panels,'C1 structural metrics joined to corresponding C3 method/building/H-condition task results. Only roles with stored C1 structural metrics are plotted; both channels and regimes remain repeated observations.','Structure and engineering errors measure different requirements.','Three buildings cannot support a general regression or statistical superiority claim.',ncols=3,sources=src+[FINAL/'C1_cases.json'])
