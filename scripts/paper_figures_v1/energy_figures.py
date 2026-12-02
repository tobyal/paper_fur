from data import *
from fur_v2.evaluation.energy import zone_arrays
ROLES=['Observed-Partial','CCR-Full','Integrated-EGKR']
def task(case,role='Integrated-EGKR',h='H3',regime='differential'):
 return next(r for r in load(FINAL/'C3_energy_execution.json') if r['case_id']==case and r['role']==role and r['regime']==regime and (r['condition']==h or role=='Reference'))
def hourly(r):
 p=Path(r['performance']['source_directory'])/'hourly.csv';df=frame(p);assert len(df)==8760 and not df.TimeIndex.duplicated().any()
 for ch in ['heating','cooling']:assert abs(df[ch+'_kwh'].sum()-r['performance'][ch+'_kwh'])<max(.01,r['performance'][ch+'_kwh']*1e-7)
 return df
def make(which=None):
 d=energies();d=d[d.role.isin(ROLES)];src=[FINAL/'C3_comparisons.json',FINAL/'C3_energy_execution.json'];case=C3CASES[0];j=job(case);z=floor(state(core(j)))[0]
 if which in (None,'E01'):
  panels=[]
  for regime in ['uniform','differential']:
   for ch in ['heating','cooling']:
    a=d[(d.regime==regime)&(d.channel==ch)];panels.append(scatter(regime.title()+' / '+ch,[dict(name=role,x=(b.reference_kwh/1000).tolist(),y=(b.predicted_kwh/1000).tolist()) for role in ROLES for b in [a[a.role==role]]],'Reference annual demand (MWh)','Predicted annual demand (MWh)',diagonal=True))
  figure('E01','Annual thermal-demand correspondence','P0','Task sufficiency','C3',panels,'Measured annual Ideal Loads heating/cooling demand against the complete controlled reference. The 1:1 line is descriptive; no R² is used to imply generalization from three buildings. Full-V4/Integrated duplicate IDFs are counted once.','Annual demand can be compared on the common BEM basis.','Thermal demand is not HVAC electricity; repeated H conditions are not new buildings.',sources=src)
 if which in (None,'E02'):
  panels=[];all_sources=list(src);records=[]
  for ch in ['heating','cooling']:
   ts={r:task(case,r) for r in ['Reference',*ROLES]};dfs={r:hourly(t) for r,t in ts.items()};all_sources += [Path(t['performance']['source_directory'])/'hourly.csv' for t in ts.values()];ref=dfs['Reference'];peak=int(np.argmax(ref[ch+'_kwh'].values));start=(peak//24)*24;start=max(0,min(start-72,8760-168));week=range(start,start+168)
   panels.append(bars(ch.title()+' / annual',[r.replace('-','\n') for r in ts],[dict(name='Actual annual demand',y=[df[ch+'_kwh'].sum()/1000 for df in dfs.values()])],'MWh'))
   for agg,title,xlabel,ylabel in [('monthly','Monthly demand','Month','MWh'),('daily','Daily demand','Day of year','MWh'),('week','Reference-peak week','Hour of year','Hourly average load (kW)')]:
    series=[]
    for role,df in dfs.items():
     if agg=='monthly':v=df.groupby('Month')[ch+'_kwh'].sum()/1000;x=v.index.tolist()
     elif agg=='daily':v=df[ch+'_kwh'].groupby(np.arange(8760)//24+1).sum()/1000;x=v.index.tolist()
     else:v=df[ch+'_kwh'].iloc[list(week)];x=(np.array(list(week))+1).tolist()
     series.append(dict(name=role,x=x,y=v.tolist()));records += [dict(case_id=case,condition='H3',regime='differential',channel=ch,aggregation=agg,role=role,x=a,value=b) for a,b in zip(x,v)]
    panels.append(line(ch.title()+' / '+title,series,xlabel,ylabel))
  csvfile(OUT/'plot_data/E02_aggregations.csv',records)
  figure('E02','Thermal demand from annual to hourly scales','P0','Task sufficiency','C3',panels,'Actual 8760-hour source streams are summed by calendar month and day; a seven-day window is centered on the complete-reference peak day for each channel (clipped at year ends). The same hours are shown for all models. No favorable week selection or smoothing is used.','Annual agreement can be checked against temporal demand patterns.','One fixed historical building; hourly peaks are hourly averages, not instantaneous design loads.',selection='First predeclared C3 building, H3, differential; reference peak-day window.',ncols=4,sources=all_sources)
 if which in (None,'E03'):
  panels=[]
  for regime in ['uniform','differential']:
   for ch in ['heating','cooling']:
    a=d[(d.regime==regime)&(d.channel==ch)];long=[]
    for _,r in a.iterrows():
     for m,label in [('building_relative_error','Building'),('crosswalk_annual_zone_nmae','Zone')]:long.append(dict(case_id=r.case_id,method=r.role,scale=label,value=r[m]*100))
    panels.append(summary_bars(pd.DataFrame(long),'value','scale','method',regime.title()+' / '+ch,ylabel='Error (%)',methods=ROLES))
  figure('E03','Whole-building and spatial energy error','P0','Task sufficiency','C3',panels,'Annual relative building error and annual zone NMAE on the common conservative reference-region mapping. Dots are building averages across H0/H3 within each regime/channel, not independent condition samples.','Building totals can conceal distributional error.','The two error definitions are different; mapped regions are not newly simulated rooms.',sources=src)
 if which in (None,'E04'):
  roles=['Reference','CCR-Full','Integrated-EGKR'];tasks={r:task(case,r) for r in roles};states={r:state(t['directory']+'/state.json') for r,t in tasks.items()};arrays={}
  for r,t in tasks.items():
   pp=Path(t['performance']['source_directory'])/'zone_hourly.csv.gz';SOURCES.add(rel(pp));arrays[r]=zone_arrays(pp.parent,spaces(states[r],True));src.append(pp)
  annual={r:arrays[r]['cooling'].sum(1) for r in roles};clim=[0,max(max(v) for v in annual.values())/1000];panels=[]
  for r in roles:panels.append(panel('spatial',r+' / native annual cooling',path=tasks[r]['directory']+'/state.json',thermal=True,z=z,values={s['id']:float(v/1000) for s,v in zip(spaces(states[r],True),annual[r])},clim=clim,unit='MWh / native thermal zone',case_id=case))
  ref=spaces(states['Reference'],True);mapped={};diff={}
  for r in ['CCR-Full','Integrated-EGKR']:
   pp=spaces(states[r],True);weights=np.array([[shape(p['polygon']).intersection(shape(t['polygon'])).area*max(0,min(p['z1'],t['z1'])-max(p['z0'],t['z0']))/p['volume'] for t in ref] for p in pp]);mapped[r]=weights.T@arrays[r]['cooling'];diff[r]=np.abs(mapped[r].sum(1)-annual['Reference'])/1000
  errorlim=[0,max(max(v) for v in diff.values())]
  for r in ['CCR-Full','Integrated-EGKR']:panels.append(panel('spatial',r+' / mapped absolute error',path=tasks['Reference']['directory']+'/state.json',thermal=True,z=z,values={s['id']:float(v) for s,v in zip(ref,diff[r])},clim=errorlim,unit='MWh / reference region',case_id=case))
  peak=int(arrays['Reference']['cooling'].sum(0).argmax());v=arrays['Integrated-EGKR']['cooling'][:,peak];panels.append(panel('spatial','Integrated / reference peak hour '+str(peak+1),path=tasks['Integrated-EGKR']['directory']+'/state.json',thermal=True,z=z,values={s['id']:float(x) for s,x in zip(spaces(states['Integrated-EGKR'],True),v)},clim=[0,float(max(v))],unit='Native hourly average load (kW)',case_id=case))
  figure('E04','Spatial distribution of actual thermal demand','P0','Task sufficiency','C3',panels,'Actual thermal polygons on the fixed middle storey. Top: native annual cooling demand with a shared color scale. Bottom: absolute annual errors allocated to complete-reference regions by conserved volume overlap, and native load at the reference building cooling-peak hour.','Native model demand and evaluation crosswalk error are separately inspectable.','Crosswalk regions are evaluation accounting, not recovered physical rooms. One fixed case/regime.',ncols=3,selection='First C3 building, H3 differential, middle storey; reference peak cooling hour.',sources=src)
 if which in (None,'E05'):
  panels=[]
  for m,label in [('building_hourly_mae_kwh','Building hourly MAE (kWh)'),('building_hourly_rmse_kwh','Building hourly RMSE (kWh)'),('crosswalk_hourly_zone_rmse_kwh','Crosswalk zone hourly RMSE (kWh)'),('building_peak_hourly_kw_relative_error','Building peak relative error'),('crosswalk_peak_zone_mae_kw','Crosswalk zone peak MAE (kW)')]:
   panels.append(summary_bars(d,m,'channel','role',label,ylabel=label,methods=ROLES))
  zm=[dict(case_id=r['case_id'],role=r['role'],channel=a['channel'],reference_peak=a['reference_peak_hourly_kw'],predicted_peak=a['predicted_peak_hourly_kw']) for r in load(FINAL/'C3_comparisons.json') if r['role'] in ROLES for a in r['zone_metrics']];zz=pd.DataFrame(zm);panels.append(scatter('Crosswalk zone peak loads',[dict(name=r,x=q.reference_peak.tolist(),y=q.predicted_peak.tolist(),size=8) for r,q in zz.groupby('role')],'Reference peak (kW)','Mapped peak (kW)',diagonal=True))
  figure('E05','Hourly and peak-demand deviations','P1','Task sufficiency','C3',panels,'Temporal error metrics reuse the saved hourly comparisons. Bar points are building averages over H0/H3 and operating regimes; the final scatter includes repeated reference-region peak records.','Temporal deviations add information beyond annual totals.','Hourly-average peaks are not instantaneous design loads; zone records are not independent buildings.',ncols=3,sources=src)
 if which in (None,'E06'):
  traces=load(FINAL/'C3_local_knowledge_performance_traces.json');panels=[]
  for tr in traces:
   q=job(tr['case_id']);g=tr['geometry'];xy=(np.array(g['a'])+g['b'])/2;crop=[xy[0]-8,xy[0]+8,xy[1]-8,xy[1]+8]
   for role,p in [('Observed',q['path']),('Reconstructed',core(q))]:panels.append(panel('geom2d',tr['case_id'].split('_')[0]+' / '+role,path=p,z=g['z0'],crop=crop,highlight_segment=[g['a'],g['b']],reference=q['clean'],observed=q['path'],case_id=tr['case_id']))
   a=pd.DataFrame(tr['actual_zone_energy_correspondence']);a=a[(a.regime=='differential')&(a.channel=='cooling')];names=list(a.reference_zone.unique());panels.append(bars(tr['case_id'].split('_')[0]+' / adjacent-region cooling',[str(i+1) for i in range(len(names))],[dict(name=role,y=[float(a[(a.role==role)&(a.reference_zone==n)].crosswalk_predicted_kwh.iloc[0]/1000) for n in names]) for role in ROLES]+[dict(name='Reference',y=[float(a[a.reference_zone==n].reference_kwh.iloc[0]/1000) for n in names])],'Annual cooling demand (MWh)'))
  figure('E06','Local reconstruction and neighboring task outputs','P0','Knowledge / Task sufficiency','C3 local traces',panels,'The recorded first selected middle-storey candidate in each C3 building is located before and after reconstruction. Saved A features/probability, later B validation and engineering dependents are linked in the plot-data sources. Bars use the actual adjacent reference-region cooling comparisons under differential operation.','A real geometry–knowledge–performance trace can be followed.','Multiple structures change in the full model; this is not a single-wall causal energy experiment.',selection='Existing predeclared local trace: first selected middle-storey candidate per C3 building.',ncols=3,sources=src+[FINAL/'C3_local_knowledge_performance_traces.json'])
 if which in (None,'E07'):
  rr=load(FINAL/'C3_envelope_audit.json');rows=[dict(case_id=r['id'].split('__')[0],condition=r['id'].split('__')[-1],role=role,**v) for r in rr for role,v in r['models'].items()];df=pd.DataFrame(rows);panels=[]
  for m,label in [('floor_area_m2','Floor area (m²)'),('volume_m3','Volume (m³)'),('outdoor_boundary_area_m2','Outdoor boundary area (m²)'),('window_area_m2','Window area (m²)')]:
   pp=[]
   for role in ['Observed-Partial','CCR-Full','Integrated-EGKR','FixedEnvelope-InternalRecovery']:
    a=df[df.role==role].merge(df[df.role=='Reference'][['case_id','condition',m]],on=['case_id','condition'],suffixes=('','_reference'));pp.append(dict(name=role,x=a[m+'_reference'].tolist(),y=a[m].tolist()))
   panels.append(scatter(label,pp,'Reference','Model',diagonal=True))
  c=load(FINAL/'C3_fixed_envelope_comparison.json');panels.append(scatter('Actual fixed-envelope control',[dict(name='All 32 metric records',x=[r['integrated_error'] for r in c],y=[r['fixed_envelope_error'] for r in c])],'Integrated error','Control error',diagonal=True));panels.append(note('Exact common-basis checks',['12 / 12 Full-V4–Integrated IDF pairs identical.','8 / 8 fixed-envelope control IDFs identical to Integrated.','32 / 32 control metric records equal.','Identical models do not add independent solver evidence.']))
  figure('E07','Common BEM basis and envelope controls','P1','Knowledge / Task sufficiency','C3 controls',panels,'Actual geometry inventories and already completed control comparisons. The common exporter does not make every baseline envelope identical: deviations remain visible. All eight required fixed-envelope control IDFs equal their Integrated counterpart.','Engineering-basis equality and envelope differences are explicitly audited.','Equivalent IDFs are not independent simulation confirmations; control equality does not isolate one physical wall.',ncols=3,sources=src+[FINAL/'C3_envelope_audit.json',FINAL/'C3_fixed_envelope_comparison.json',FINAL/'C3_IDF_equivalence.json'])
