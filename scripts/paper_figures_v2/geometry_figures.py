from data import *
from revision import *
from geometry_rendering import *
def localbox(c,pad=5):
 a=np.minimum(c['a'],c['b'])-pad;b=np.maximum(c['a'],c['b'])+pad;return [a[0],b[0],a[1],b[1]]
def make(fid):
 j=job();zz=floor(state(core(j)))[0];ps=old(fid);audit=[]
 if fid=='D01':
  inventory=load(OLD/'plot_data/dataset_inventory.json');panels=[];counts=pd.DataFrame(inventory).groupby('dataset').size().to_dict()
  selected=[next(r for r in inventory if r['dataset']==c) for c in ['Historical author models','Controlled ambiguity','Public application']]+[next(r for r in inventory if r['family']==f) for f in ['repeated_grid','weak_grid','repeated_corridor','locally_varying_corridor']]
  for r in selected:
   label=r['family'].replace('_',' ') if r['dataset']=='Post-freeze generated' else r['dataset'];n=counts[r['dataset']]
   panels += [panel('geom3d',label+f' / cohort N={n}',path=r['geometry'],case_id=r['case_id'],mode='whole' if r['dataset']=='Historical author models' else 'cutaway',caption='Visibility cut at 47% of shown storey height; no geometry changes.'),panel('geom2d',r['case_id']+' / '+('no structural truth' if not r['reference'] else 'controlled reference'),path=r['reference'] or r['geometry'],case_id=r['case_id'])]
  changes='四类队列明确唯一建筑数 12/12/2/4；四种生成家族使用相同剖切和平面表达；历史子集计数另列数据表。'
 elif fid=='D03':
  panels=[]
  for p in ps[:4]:
   p.update(mode='cutaway',z=zz);panels.append(p)
  for p in ps[4:]:p.update(horizontal=True,horizontal_z=zz);panels.append(p)
  panels[4]['reference']=None;panels[4]['observed']=None
  # Neighboring storey makes the removal observable rather than hiding it at unchanged target.
  for p in ps[2:4]:panels.append({**p,'kind':'geom2d','title':p['title'].split('\n')[0]+' / adjacent storey','z':zz-4.5,'horizontal':True})
  changes='同楼目标层与邻层分开展示；剖切显示实际物理墙，平面叠加缺失墙及水平面；目标层不变检查见 R03。'
 elif fid=='D04':
  panels=[];areas=[]
  for p in ps[:3]:p.update(mode='horizontal',elev=58);panels.append(p)
  for p in ps[3:]:
   p['classify_seams']=True
   panels.append(p);s=state(p['path']);polys=[Polygon(np.array(f['vertices'])[:,:2],[np.array(r)[:,:2] for r in f.get('holes',{}).values()]).buffer(0) for f in s['faces'] if horizontal(f) and abs(f['vertices'][0][2]-zz)<.03];areas.append(dict(expression=p['title'].split()[0],z=zz,union_area_m2=unary_union(polys).area))
  crop=[24,48,24,48]
  panels += [{**p,'crop':crop,'title':p['title']+' / seam detail'} for p in ps[3:]]

  for k,p in enumerate(panels[:3]):p['title']+=f'\nCoverage {areas[k]["union_area_m2"]:.3f} m²'
  dump(OUT/'plot_data/D04_horizontal_coverage.json',areas);changes='真实水平面单独斜视；统一范围平面与接缝放大；物理墙深灰、对应墙接缝青绿、非对应接缝紫色点线、缺失参考墙橙色虚线；保存同层覆盖并集面积。'
 elif fid=='D05':
  panels=[]
  hist=['H0; remote walls retained','H0; remote walls removed','H3; remote walls retained','H3; remote walls removed']
  # Two contiguous 2x2 matrices: no panel is substituted when an input is absent.
  for i,p in enumerate(ps[:8]):
   assert path(p['path']).exists();p['title']=('Historical X2 ' if i<4 else 'Paper actual ')+['R1','R2','R3','R4'][i%4]+'\n'+(hist[i] if i<4 else ['Room horizontal; cross-storey retained','Room horizontal; cross-storey removed','Merged horizontal; cross-storey retained','Merged horizontal; cross-storey removed'][i-4]);p['mode']='whole';p['context_storeys']=3;p['gap']=4;p['title']+=' / three levels';panels.append(p)
  changes='历史 X2 与新 Paper 各自构成独立 2×2 输入矩阵；核验所有八个观测文件存在，不允许回退至其他条件；显示偏移不修改数据。'
 elif fid=='R01':
  panels=[];cases=[]
  for offset in [10,20,30,0]:
   group=ps[offset:offset+10];plans=group[5:];case=plans[0]['case_id'];h='H3' if offset in [10,20] else 'H0';q=job(case,h);row=next(r for r in load(FINAL/'C1_cases.json') if r['id']==q['id']);local=[]
   context={**group[0],'title':case.split('_')[0]+' / complete context','mode':'whole'};local.append(context)
   for p in plans:
    role=p['title'].split(' / ')[-1];metrics=next((m['metrics'] for m in row['methods'] if m['method']==role),None);p['path']=q['reference'] if role=='Reference' else p['path']
    if role=='Reference':p['reference']=None;p['observed']=None
    if metrics:p['title']+=f'\nSpace F1 {metrics["space_f1"]:.3f}; Adj. {metrics["adjacency_f1"]:.3f}'
    local.append(p)
   pp=load(raw(q,file='prepared.json'));sel=load(raw(q))['selected'];c=next(c for c in pp['candidates'] if c['id'] in sel and abs(c['z0']-plans[0]['z'])<.03);crop=localbox(c,5)
   local += [{**p,'crop':crop,'title':p['title'].split('\n')[0]+' / detail'} for p in plans[1:]]
   dump(OUT/'plot_data'/('R01_'+case.split('_')[0]+'_case.json'),dict(case_id=case,panels=local));cases.append(local)
  # Three main cases; fourth remains in the independent supplementary board.
  panels=[p for board in cases[:3] for p in board[:6]]
  dump(OUT/'auxiliary_specs/R01.json',cases);changes='主板采用三栋不同建筑，每栋一个全楼定位和五种方法同层空间分区；四栋完整局部对照另存独立案例板；加入真实空间/邻接指标及正确、缺失、错误墙评价层。'
 elif fid=='R02':
  panels=[];selection=[];cases=[]
  for p in ps[::2]:
   if 'highlight_segment' not in p:continue
   q=job(p['case_id']);seg=p['highlight_segment'];prep=load(raw(q,file='prepared.json'));c=next(c for c in prep['candidates'] if c['a']==seg[0] and c['b']==seg[1] and abs(c['z0']-p['z'])<.03);cases.append((q,c))
  q=job();prep=load(raw(q,file='prepared.json'));inf=load(raw(q));ref=state(q['clean']);c=next(c for c in prep['candidates'] if c['id'] not in inf['selected'] and LineString([c['a'],c['b']]).intersection(unary_union(lines(ref,c['z0'],c['z1'])).buffer(.03)).length<.1*c['length']);cases.append((q,c))
  for q,c in cases:
   inf=load(raw(q));seg=[c['a'],c['b']];linegeom=LineString(seg);pred=unary_union(lines(state(core(q)),c['z0'],c['z1']));ref=unary_union(lines(state(q['clean']),c['z0'],c['z1']));obs=unary_union(lines(state(q['path']),c['z0'],c['z1']));selected=c['id'] in inf['selected'];cov=linegeom.intersection(ref.buffer(.03)).length/linegeom.length;crop=localbox(c,12);prob=inf['probabilities'][c['id']]
   selection.append(dict(case_id=q['case_id'],candidate_id=c['id'],candidate_length_m=linegeom.length,probability=prob,selected=selected,final_wall_overlap_m=linegeom.intersection(pred.buffer(.001)).length,observed_overlap_m=linegeom.intersection(obs.buffer(.001)).length,reference_coverage=cov,geometry=c))
   title=q['case_id'].split('_')[0]+f' / c{c["id"]}, {linegeom.length:.3g} m';base=dict(z=c['z0'],case_id=q['case_id']);panels.append(panel('geom2d',title+' / floor locator',path=q['path'],locator=crop,**base))
   for role,fp in [('Reference',q['reference']),('Observed',q['path'])]:panels.append(panel('geom2d',title+' / '+role,path=fp,crop=crop,candidate_locator=seg,**base))
   panels.append(panel('candidate',title+f' / p={prob:.3g}; '+('selected' if selected else 'rejected'),path=q['path'],prepared=raw(q,file='prepared.json'),inference=raw(q),candidate_ids=[c['id']],crop=crop,candidate_locator=seg,evaluate_reference=q['clean'],**base))
   panels.append(panel('geom2d',title+' / '+('actual false wall' if selected and cov<.1 else 'recovered fragment' if selected else 'not in final'),path=core(q),crop=crop,candidate_locator=seg,reference=q['clean'],observed=q['path'],**base))
  dump(OUT/'plot_data/R02_candidate_status_audit.json',selection);changes='逐候选核对 ID、概率、选择记录、最终重叠；5273 c85 实际选中并形成 5.4 m 错墙。各案例有全层定位、参考、观测、独立候选状态和最终结构，扩大局部上下文；另有真实拒绝的伪候选。'
 elif fid=='R03':
  j0=job(j['case_id'],'H0');root=BASE/'X2/historical'/j0['id'];x=next(r for r in load(FINAL/'X2_historical.json') if r['id']==j0['id']);panels=[];paths={}
  for cond in ['R3','R4']:
   obs=root/cond/'observed.geo';prepfile=raw(j,file='prepared.json') if cond=='R3' else root/cond/'structural/prepared.json';inffile=raw(j) if cond=='R3' else root/cond/'structural/inference/inference.json';prep=load(prepfile);inf=load(inffile);r=next(r for r in x['rows'] if r['condition']==cond);z=r['target_z0'];assert (sha(obs)==prep['input_sha256']) if 'input_sha256' in prep else sorted((f['id'],f['category'],np.round(f['vertices'],5).tolist()) for f in geo(obs))==sorted((f['id'],f['category'],np.round(f['vertices'],5).tolist()) for f in prep['normalized_faces']);assert r['target_observed_unchanged'];assert sum(abs(c['z0']-z)<.03 and c['id'] in inf['selected'] for c in prep['candidates'])==r['selected_target_candidates']
   chosen=[c for c in prep['candidates'] if c['id'] in inf['selected'] and abs(c['z0']-z)<.03];faces=state(inffile)['faces'];selectedfaces={f['id'] for f in faces};assert all('v3_candidate_'+str(c['id']) in selectedfaces for c in chosen)
   from fur.evaluate import evaluate
   from fur.topology import relations
   shown=[s for s in spaces(state(inffile)) if abs(s['z0']-z)<.025];truth=[s for s in spaces(state(j['reference'])) if abs(s['z0']-z)<.025];verified=evaluate(dict(spaces=shown,adjacency=relations(shown)),dict(spaces=truth,adjacency=relations(truth)));assert all(abs(verified[k]-r['metrics'][k])<1e-10 for k in ['space_f1','adjacency_f1','predicted_spaces'])
   paths[cond]=dict(observed=rel(obs),prepared=rel(prepfile),inference=rel(inffile),input_sha256=sha(obs),prepared_sha256=sha(prepfile),inference_sha256=sha(inffile),method='frozen Full-V4 historical reuse' if cond=='R3' else 'stored frozen Full-V4 on actual removed input',selected_target_ids=[c['id'] for c in chosen],target_z0=z,reported_target_metrics=r['metrics'],selection_count_verified=True)
   panels.extend([panel('geom3d',cond+f' / target at z={z:g} m (gold)',path=obs,z=z,highlight_target=True,context_storeys=3,explode=True,gap=4,case_id=j['case_id']),panel('geom2d',cond+' / adjacent observed support',path=obs,z=z-4.5,case_id=j['case_id']),panel('candidate',cond+' / actual target candidates',path=obs,prepared=prepfile,inference=inffile,z=z,case_id=j['case_id']),panel('geom2d',cond+' / actual recovered partition\n'+f'Space {r["metrics"]["space_f1"]:.3f}; Adj. {r["metrics"]["adjacency_f1"]:.3f}',path=inffile,z=z,reference=j['clean'],observed=obs,case_id=j['case_id'])])
  a=state(root/'R3/observed.geo');b=state(root/'R4/observed.geo');za=paths['R3']['target_z0'];assert za==paths['R4']['target_z0'];la=unary_union(lines(a,za,za+4.5));lb=unary_union(lines(b,za,za+4.5));assert la.symmetric_difference(lb).length<1e-7;paths['target_wall_symmetric_difference_m']=la.symmetric_difference(lb).length;paths['source_implementation']={rel(f):sha(f) for f in ['scripts/final_consolidation/information_extensions.py','src/fur_final/structural.py']};paths['A_B_distinction']='Original exact A feature-source association unknown; B validation is post-hoc, not the source of frozen probabilities.';dump(OUT/'plot_data/R03_condition_provenance.json',paths);changes='R3/R4 各自读取真实观测、prepared、inference 与最终 state，构成独立完整链；R3 明确为冻结基线复用，R4 为已有删除干预结果；验证输入哈希、目标选择数、最终新增墙 ID 及目标物理墙不变。'
 elif fid=='R04':
  panels=[]
  for base in [0,3]:
   p=ps[base];inf=load(p['inference']);prep=load(p['prepared']) if p.get('prepared') else inf;z=p['z'];cs=[c for c in prep['candidates'] if abs(c['z0']-z)<.03];prefix='Historical' if base==0 else 'New actual R3';panels += [panel('geom2d',prefix+' / observed',path=p['path'],z=z,case_id=p['case_id']),p,ps[base+1]]
   rows=[dict(candidate_id=c['id'],probability=inf['probabilities'][c['id']],selected=c['id'] in inf['selected'],eligible=c.get('eligible'),sources=c.get('sources'),features=c.get('features')) for c in cs];dump(OUT/'plot_data'/('R04_'+str(base)+'_decisions.json'),rows)
   panels.append(panel('dots',prefix+' / frozen score and acceptance',labels=[str(c['id']) for c in cs],series=[dict(name='Saved probability',y=[inf['probabilities'][c['id']] for c in cs])],ylabel='Probability',hline=[.6],ylim=[0,1.05],legend=False))
  changes='分开观测、候选、概率/接受和实际最终空间；移除来源数量柱图；小概率采用科学计数法；接受状态来自原始推断日志，无事后因果解释。'
 elif fid=='R05':
  panels=ps;row=next(r for r in load(FINAL/'C1_cases.json') if r['id']==j['id'])
  refids={s['id']:str(i+1) for i,s in enumerate(spaces(state(j['reference']))) if abs(s['z0']-panels[0]['z'])<.025};panels[0]['node_labels']=refids
  for p in panels[1:]:
   p['node_labels']={m['prediction']:refids.get(m['reference'],'U') for m in p['matching']};p['title']+=' / F1 '+f'{next(m for m in row["methods"] if m["method"]==p["title"])["metrics"]["adjacency_f1"]:.3f}'
  changes='绘制所有实际空间节点（含孤立和未匹配节点），平面分区分色；匹配、缺失、错误边区分，保留完整匹配 ID 与实际邻接 F1。'
 else:raise ValueError(fid)
 emit(fid,panels,changes,'所有面、候选、选中状态、评价指标从冻结文件读取；只进行渲染和记录一致性检查。',ncols=5 if fid=='R02' else 4 if fid in ['D03','R03','R04'] else 3 if fid in ['D04','R01'] else 2)
