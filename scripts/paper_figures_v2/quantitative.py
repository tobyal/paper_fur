from data import *
from revision import *
def make(fid):
 ps=old(fid);d=c1rows();x=x2rows();pap=paperrows();changes=''
 if fid=='Q01':
  panels=[p for p in ps if p['kind']!='note']
  for p in panels:
   p['series']=[s for s in p['series'] if s['name']!='Full-V4']
   for s in p['series']:
    if s['name']=='Integrated-EGKR':s['name']='Integrated-EGKR = Full-V4';s['color']=COLORS['Integrated-EGKR']
  changes='逐建筑散点与均值；图中合并结构完全等价的 Full-V4/Integrated（原表保留两角色）；Clean 的恢复召回分母不存在，在图注直接标 NA。'
 elif fid=='Q02':
  panels=[];saved=[r for r in load(FINAL/'building_paired_statistics.json')['results'] if r['study']=='C1']
  for metric in ['space_f1','adjacency_f1','missing_wall_recall']:
   rr=[]
   for variant in ['Clean','Missing']:
    if variant=='Clean' and metric=='missing_wall_recall':continue
    for baseline in ['CCR-Full','GeometryEvidence']:
     for h in ['H0','H3']:
      a=d[(d.variant==variant)&(d.condition==h)].pivot(index='case_id',columns='method',values=metric);v=(a['Integrated-EGKR']-a[baseline]).dropna();rr.append(dict(label=variant+' / '+h+' / '+baseline+f' (n={len(v)})',value=v.mean(),points=v.tolist(),building_ids=v.index.tolist(),color_index=0 if baseline=='CCR-Full' else 1))
     b=next(r for r in saved if r['variant']==('clean' if variant=='Clean' else 'missing_interior_L3_S31') and r['metric']==metric and r['comparison']=='Integrated-EGKR minus '+baseline);rr.append(dict(label=variant+' / H-averaged CI / '+baseline,value=b['mean_paired_difference'],ci=b['percentile_bootstrap_95'],color_index=0 if baseline=='CCR-Full' else 1))

   for r in rr:r['label']=r['label'].replace('GeometryEvidence','GE').replace('CCR-Full','CCR').replace('H-averaged CI','H-avg CI').replace('Clean','C').replace('Missing','M')
   panels.append(panel('forest',METRICS.get(metric,metric)+' / paired difference',rows=rr,xlabel='Integrated − baseline'))
  changes='三张森林图合并原十张编号连线；H0/H3 保留建筑内真实差值与零/负值；95% CI 只附在原统计定义的建筑内 H 平均行，未将其冒充单 H 条件 CI。'
 elif fid=='Q03':
  panels=[]
  for metric,label in [('missing_wall_recall','Missing-wall recall'),('space_f1','Space F1'),('adjacency_f1','Adjacency F1')]:
   rr=[]
   for method in ['GeometryEvidence','Full-V4']:
    a=d[(d.variant=='Missing')&(d.method==method)].pivot(index='case_id',columns='condition',values=metric);v=(a.H3-a.H0).dropna();rr.append(dict(label=method+f' (n={len(v)})',value=v.mean(),points=v.tolist(),building_ids=v.index.tolist()))
   panels.append(panel('forest',label+' / same-building H3 − H0',rows=rr))
  c=frame('results/v4/tables/candidate_pool_cases.csv');c=c[(c.case_id.isin(d.case_id))&(c.variant=='missing_interior_L3_S31')&(c.condition.isin(['H0','H3']))&(c.source=='all')];a=c.pivot(index='case_id',columns='condition',values='coverage');v=(a.H3-a.H0).dropna();panels.append(panel('forest','Candidate coverage / H3 − H0',rows=[dict(label=f'All-source pool (n={len(v)})',value=v.mean(),points=v.tolist(),building_ids=v.index.tolist())]));changes='历史 H0/H3 限定同一建筑配对差值；三个重建指标和候选覆盖单独定义；新 Paper 结果移入 Q05，避免跨协议合并。'
 elif fid=='Q04':
  panels=ps[:4];saved=[r for r in load(FINAL/'building_paired_statistics.json')['results'] if r['study']=='X2']
  for metric in sorted({r['metric'] for r in saved}):
   rows=[dict(label=r['comparison'].replace(' minus ',' − ')+f' (n={r["effective_buildings"]})',value=r['mean_paired_difference'],ci=r['percentile_bootstrap_95'],points=[v['delta'] for v in r.get('building_pairs',[])]) for r in saved if r['metric']==metric];panels.append(panel('forest',METRICS.get(metric,metric)+' / planned contrasts',rows=rows))
  changes='R1–R4 分布/均值点图加四组配对森林图；覆盖/召回有效 n=9，空间/邻接 n=11；保留原 bootstrap CI，不连接离散对比。'
 elif fid=='Q05':
  panels=ps
  for p in panels:p['kind']='countscatter';p['title']+='\nNumbers = coincident records'
  for p in old('L03'):
   p['title']='R3/R4 detail / '+p['title'];panels.append(p)
  changes='历史与新队列分开；重合坐标按计数缩放并作仅显示微偏移，精确原值保留；吸收原 L03 的 R3/R4 对照，明确新 R3 覆盖 100% 但真实恢复 0。'
 elif fid=='Q07':
  from fur_v4.recoverability import labels
  diagnostics=[r for r in load(PAPER/'frozen_score_diagnostics.json') if r['cohort']=='independent' and r['condition']=='R3'];jobs=load('configs/paper_validation/independent_inputs.json');values=[];intersections=[];details=[]
  for r in diagnostics:
   j=next(j for j in jobs if j['case_id']==r['case_id'] and j['condition']=='R3' and j['mechanism']=='actual');f=ROOT/'experiments/paper_validation/e1'/j['id']/'Paper-RAEK/inference.json';i=load(f);prep=load(f.parents[1]/'prepared.json');truth=labels(i['candidates'],geo(j['clean']));z=prep['levels'][j['target_floor']]['z0'];ids=[k for k,c in enumerate(i['candidates']) if abs(c['z0']-z)<.025 and truth[k]>=.9];v=[i['probabilities'][k] for k in ids];assert len(ids)==r['true_candidate_pieces'];assert abs(max(v)-r['probability_max'])<1e-10;values.append(v)
   sets=[{k for k in ids if i['probabilities'][k]>=.6},{k for k in ids if max(i['vectors'][k].get(f,0) for f in ['horizontal','cross','connection','opening'])>=.5},{k for k in ids if i['vectors'][k].get('conflict',0)<=.02}];intersections.append([len(ids),*[len(s) for s in sets],len(set.intersection(*sets)),len(set(ids)&set(i['selected']))]);details += [dict(case_id=j['case_id'],candidate_id=k,probability=i['probabilities'][k],threshold_pass=k in sets[0],support_pass=k in sets[1],conflict_pass=k in sets[2],selected=k in i['selected']) for k in ids]
  names=[r['case_id'].replace('paper_test_','') for r in diagnostics];panels=[panel('dots','Every true-candidate score; diamond = maximum',labels=names,series=[dict(name='Saved probability',y=[max(v) for v in values],points=values)],ylabel='Frozen probability',hline=[.6],ylim=[-.02,1.02]),heat('Parallel guard tests and intersection',np.array(intersections).T.tolist(),names,['True pieces','p ≥ 0.60','Support pass','Conflict pass','All 3 pass','Selected'],fmt='{:.0f}',cmap='Blues'),ps[2]]
  dump(OUT/'plot_data/Q07_individual_candidates.json',details);changes='每个真实候选保存并显示原始概率，均值改为最大值标记；守卫按并行条件及交集呈现，不构造漏斗；真值只用于事后评价标签，未调用推断/训练。'
 else:raise ValueError(fid)
 emit(fid,panels,changes,'原始建筑级值、计划/有效样本量、冻结概率和已有 CI；无新显著性检验。',ncols=2,caption=meta(fid)['caption']+' V2: clean missing-wall recall is NA. Count-scatter offsets are display-only (±0.012); raw coordinates are unchanged.' if fid in ['Q01','Q05'] else None)
