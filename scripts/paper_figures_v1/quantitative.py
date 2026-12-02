from data import *
def make(which=None):
 d=c1rows();x=x2rows();p=paperrows();source=[FINAL/'C1_cases.json',FINAL/'X2_historical.json',PAPER/'e1_independent_cases.json'];methods=['CCR-Full','GeometryEvidence','Full-V4','Integrated-EGKR'];metrics=['space_f1','adjacency_f1','missing_wall_recall'];labels=['Space F1','Adjacency F1','Missing-wall recall']
 if which in (None,'Q01'):
  panels=[]
  for variant in ['Clean','Missing']:
   for m,label in zip(metrics,labels):
    a=d[d.variant==variant].copy()
    if variant=='Clean' and m=='missing_wall_recall':panels.append(note('Clean / missing-wall recall',['NA: no missing-wall denominator.','Zero is not substituted for NA.','12 clean buildings; 11 missing buildings.']))
    else:panels.append(summary_bars(a,m,'condition','method',variant+' / '+label,ylabel=label,methods=methods,order=['H0','H3'],ylim=[0,1.08]))
  figure('Q01','Recoverability under missing information','P0','Recoverability','C1',panels,'Building-level values and means for all C1 roles, separated by clean/missing and H0/H3. Full-V4 and Integrated-EGKR share exactly the same frozen architectural result; their equality is intentional. Clean missing-wall recall is undefined.','Frozen structural performance is preserved during engineering integration.','Historical cases were previously inspected; no RDF-specific accuracy gain or new-distribution generalization.',sources=source,ncols=3)
 if which in (None,'Q02'):
  panels=[]
  for baseline in ['CCR-Full','GeometryEvidence']:
   for m,label in zip(metrics,labels):
    series=[]
    for i,h in enumerate(['H0','H3']):
     a=d[(d.variant=='Missing')&(d.condition==h)].pivot(index='case_id',columns='method',values=m);v=(a['Integrated-EGKR']-a[baseline]).dropna();series.append(dict(name=h,x=list(range(1,len(v)+1)),y=v.tolist(),marker='o'))
    panels.append(line('Missing / '+label+' / vs '+baseline,series,'Building (sorted ID)','Paired difference',hline=[0]))
  for baseline in ['CCR-Full','GeometryEvidence']:
   for m,label in [('space_f1','Space F1'),('adjacency_f1','Adjacency F1')]:
    series=[]
    for h in ['H0','H3']:
     a=d[(d.variant=='Clean')&(d.condition==h)].pivot(index='case_id',columns='method',values=m);v=(a['Integrated-EGKR']-a[baseline]).dropna();series.append(dict(name=h,x=list(range(1,len(v)+1)),y=v.tolist(),marker='o'))
    panels.append(line('Clean / '+label+' / vs '+baseline,series,'Building (sorted ID)','Paired difference',hline=[0]))
  paired=load(FINAL/'building_paired_statistics.json');dump(OUT/'plot_data/Q02_existing_building_statistics.json',[r for r in paired['results'] if r['study']=='C1'])
  figure('Q02','Building-paired structural differences','P0','Recoverability','C1',panels,'Each point is the within-building Integrated-EGKR minus baseline difference for a fixed H condition. Zero and negative changes are retained. Existing building-bootstrap estimates (seed 20261202, 10,000 draws) accompany the figure as plot data and T03.','Improvement varies across buildings and comparison methods.','Unadjusted historical descriptive comparisons, not fresh-population significance.',ncols=3,sources=source+[FINAL/'building_paired_statistics.json'])
 if which in (None,'Q03'):
  panels=[summary_bars(d[d.variant=='Missing'],m,'condition','method','Historical / '+label,ylabel=label,methods=['GeometryEvidence','Full-V4'],order=['H0','H3'],ylim=[0,1.08]) for m,label in zip(metrics,labels)]
  cov=frame('results/v4/tables/candidate_pool_cases.csv');cov=cov[(cov.case_id.isin(d.case_id))&(cov.variant=='missing_interior_L3_S31')&(cov.condition.isin(['H0','H3']))&(cov.source=='all')].copy();cov['method']='Stored V4 all-source pool';panels.append(summary_bars(cov,'coverage','condition','method','Historical / candidate coverage',ylabel='Candidate coverage',order=['H0','H3'],ylim=[0,1.08]));source.append(ROOT/'results/v4/tables/candidate_pool_cases.csv')
  a=p[(p.mechanism=='actual')&(p.method=='Paper-RAEK')];panels.append(summary_bars(a,'candidate_coverage_global','condition','method','New / candidate coverage',ylabel='Candidate coverage',order=['R1','R2','R3','R4'],ylim=[0,1.08]))
  figure('Q03','Horizontal representation and recovery','P0','Recoverability','C1 / Paper E1',panels,'Historical H0/H3 outcomes are separated from the new Paper actual R1–R4 candidate-coverage panel. GeometryEvidence and Full-V4 use different frozen scoring/inference configurations.','Horizontal representation affects evidence use and final reconstruction.','Paper R conditions are not V4 H conditions; candidate coverage is not recovered-wall recall.',sources=source)
 if which in (None,'Q04'):
  panels=[]
  for m,label in [('candidate_coverage','Candidate coverage'),('missing_wall_recall','Missing-wall recall'),('space_f1','Space F1'),('adjacency_f1','Adjacency F1')]:
   a=x.copy();a['method']='Historical X2';panels.append(summary_bars(a,m,'condition','method',label,ylabel=label,order=['R1','R2','R3','R4'],ylim=[0,1.08]))
  bs=[r for r in load(FINAL/'building_paired_statistics.json')['results'] if r['study']=='X2'];dump(OUT/'plot_data/Q04_existing_contrasts.json',bs)
  for metric in sorted(set(r['metric'] for r in bs)):
   rr=[r for r in bs if r['metric']==metric];panels.append(line('Paired contrasts / '+METRICS.get(metric,metric),[dict(name='Mean and 95% bootstrap CI',x=list(range(len(rr))),y=[r['mean_paired_difference'] for r in rr],yerr=[[r['mean_paired_difference']-r['percentile_bootstrap_95'][0] for r in rr],[r['percentile_bootstrap_95'][1]-r['mean_paired_difference'] for r in rr]],marker='o')],ylabel='Paired difference',xticks=list(range(len(rr))),xticklabels=[r['comparison'].replace(' minus ','−') for r in rr],hline=[0],legend=False))
  figure('Q04','Cross-storey information substitution','P0','Recoverability','X2',panels,'All 11 historical buildings under actual R1–R4 interventions. Two buildings have no target missing-wall area, so coverage/recovery use nine valid buildings; space/adjacency use eleven. Contrast intervals reuse the existing whole-building bootstrap.','Actual remote-storey information can support recovery in this historical set.','Remote removal also changes context; not a pure feature intervention or proof of transfer.',sources=source+[FINAL/'building_paired_statistics.json'])
 if which in (None,'Q05'):
  panels=[]
  for m,label in [('missing_wall_recall','Missing-wall recall'),('space_f1','Space F1'),('adjacency_f1','Adjacency F1')]:
   ss=[dict(name=c,x=a.candidate_coverage.tolist(),y=a[m].tolist()) for c,a in x.groupby('condition')];panels.append(scatter('Historical X2 / '+label,ss,'Candidate coverage',label,xlim=[-.03,1.04],ylim=[-.03,1.04]))
  a=p[(p.mechanism=='actual')&(p.method=='Paper-RAEK')]
  for m,label in [('missing_recovery','Missing-wall recall'),('space_f1','Space F1'),('separation_recovery','Separation recovery')]:panels.append(scatter('New Paper / '+label,[dict(name=c,x=q.candidate_coverage_global.tolist(),y=q[m].tolist()) for c,q in a.groupby('condition')],'Candidate coverage',label,xlim=[-.03,1.04],ylim=[-.03,1.04]))
  figure('Q05','Candidate availability and actual recovery','P0','Recoverability','X2 / Paper E1',panels,'Historical and new protocols occupy separate panels. Every dot is a building-condition observation; overlapping observations are retained in plot data. New actual R3 has complete candidate coverage yet zero true missing-wall recovery.','Candidate availability and successful inference are different stages.','No pooled regression, causal fit or inflated independent sample count.',ncols=3,sources=source)
 if which in (None,'Q06'):
  a=p[(p.mechanism=='actual')&(p.condition=='R3')].copy();a.building_family=a.building_family.str.replace('_','\n');panels=[summary_bars(a,m,'building_family','method',label,ylabel=label,methods=['CCR-Full','GeometryEvidence','V4-Horizontal-Robust','Paper-RAEK']) for m,label in [('candidate_coverage_global','Candidate coverage'),('missing_recovery','Missing-wall recall'),('space_f1','Space F1'),('adjacency_f1','Adjacency F1'),('false_added_wall_m2','False-added wall area (m²)'),('separation_recovery','Separation recovery')]]
  figure('Q06','Results by predeclared building family','P1','Recoverability','Paper E1 actual R3',panels,'Building-family definitions come from the saved generator/protocol labels. All four existing methods and their building-level values are retained; CCR candidate coverage is NA.','Transfer limitations differ from candidate generation alone.','Families were not created by clustering performance outcomes.',ncols=3,sources=source)
 if which in (None,'Q07'):
  rr=[r for r in load(PAPER/'frozen_score_diagnostics.json') if r['cohort']=='independent' and r['condition']=='R3'];names=[r['case_id'].replace('paper_test_','') for r in rr];features=list(rr[0]['mean_logit_contributions']);mat=[[r['mean_logit_contributions'][f] for f in features] for r in rr]
  panels=[line('Frozen true-candidate scores',[dict(name='Mean',x=list(range(len(rr))),y=[r['probability_mean'] for r in rr],marker='o'),dict(name='Maximum',x=list(range(len(rr))),y=[r['probability_max'] for r in rr],marker='s')],'New building index','Probability',hline=[.6],ylim=[-.02,1.05]),bars('Decision and guard diagnostics',names,[dict(name=k.replace('_',' '),y=[r[k] for r in rr]) for k in ['true_candidate_pieces','above_model_threshold','applicable_support_pass','conflict_pass','selected_true_pieces']],'Candidate pieces'),heat('Frozen logit contribution (evaluation-labeled)',np.array(mat).T.tolist(),names,[f.replace('_',' ') for f in features],cmap='RdBu_r',annotate=False,colorbar='Mean additive logit',vmin=-max(abs(np.array(mat)).max(),1),vmax=max(abs(np.array(mat)).max(),1)),note('Scope of the decomposition',['Intercept: '+str(rr[0]['intercept'])[:9],'Threshold = 0.60; unchanged frozen model.','True-candidate labels are evaluation-only.','Feature terms are additive model components, not causal effects.'])]
  figure('Q07','Why available candidates are not recovered','P1','Recoverability','Paper frozen-score diagnostic',panels,'Saved post-outcome diagnostics of true candidate pieces in new actual R3. The plot separates classifier threshold, applicability/conflict guards and final selection. Mean frozen linear-model contributions explain numerical scoring, not causal influence.','Available true candidates can be rejected by frozen scoring and constraints.','No refitting, threshold tuning or feature causal attribution.',sources=source+[PAPER/'frozen_score_diagnostics.json'])
