from data import *
from revision import *
from geometry_rendering import *
ROLES=['Observed-Partial','CCR-Full','Integrated-EGKR']
def make(fid):
 ps=old(fid);panels=[];changes='';d=energies();d=d[d.role.isin(ROLES)];j=job();z=floor(state(core(j)))[0]
 if fid=='S01':
  panels=ps
  for p in panels:
   series=[]
   regime='uniform' if p['title'].startswith('Uniform') else 'differential';ch='heating' if 'heating' in p['title'] else 'cooling';a=d[(d.regime==regime)&(d.channel==ch)]
   for role in ROLES:
    for i,case in enumerate(C3CASES):
     b=a[(a.role==role)&(a.case_id==case)];series.append(dict(name=role+' / '+case.split('_')[0],color=COLORS[role],marker=['o','s','^'][i],x=(b.building_relative_error*100).tolist(),y=(b.crosswalk_annual_zone_nmae*100).tolist()))
   p['series']=series;p['quadrants']=True;p['legend']=False;p['legend_methods']=True;p['title']+='\nColor: method; ○1196 □2193 △5914'
  changes='四象限完整命名；颜色为方法、形状为建筑，同位置重复 H 记录保留；5%/10% 仅研究假设，不当成验收标准。'
 elif fid=='S02':
  a=frame(FINAL/'C3_transitions.csv')
  for baseline in ['CCR-Full','Observed-Partial']:
   b=a[a.baseline==baseline];panels.append(panel('transition',baseline+' → Integrated\n48 = 3 buildings × 2 H × 2 regimes × 2 channels × 2 scales',counts=[int((b.transition==c).sum()) for c in ['I->S','S->S','I->I','S->I']]))
  panels += [ps[3],ps[1]];changes='同时报告 CCR 32/48 和 Observed 4/48 不足→充分，四类转移均保留；明确三独立建筑和 48 重复任务分母；Observed 改善来自分区制冷。'
 elif fid=='S03':
  for metric,title in [('building_relative_error','Building error'),('crosswalk_annual_zone_nmae','Zone NMAE')]:
   for ch in ['heating','cooling']:
    ss=[]
    for role in ROLES:
     for i,case in enumerate(C3CASES):
      a=d[(d.role==role)&(d.case_id==case)&(d.channel==ch)].pivot(index='condition',columns='regime',values=metric);ss.append(dict(name=role+' / '+case.split('_')[0],color=COLORS[role],marker=['o','s','^'][i],x=(a.uniform*100).tolist(),y=((a.differential-a.uniform)*100).tolist(),condition_ids=a.index.tolist()))
    panels.append(panel('paired',title+' / '+ch+'\nNegative = differential error improves; ○1196 □2193 △5914',series=ss,xlabel='Same-model uniform error (%)',ylabel='Differential − uniform (percentage points)',legend=False,legend_methods=True))
  changes='同建筑、模型、H 条件配对，纵轴直接呈现差异工况−均匀工况；保留改善、相等和恶化，身份存入数据，去除误导性笼统增误差论述。'
 elif fid=='S04':
  for metric,title,threshold in [('building_relative_error','Building',5),('crosswalk_annual_zone_nmae','Zone',10)]:
   for ch in ['heating','cooling']:
    panels.append(panel('ecdf',title+' / '+ch+'\n12 task records / method; 3 buildings',series=[dict(name=role,x=(d[(d.role==role)&(d.channel==ch)][metric]*100).tolist()) for role in ROLES],vline=[threshold],xlabel='Study tolerance (%)'))
  changes='用全部实际误差构建经验阶梯分布，替代四个容差点的插值连线；无重新选择有利阈值。'
 elif fid=='L01':
  models=load(PAPER/'task_models.json');audit=[];boards=[]
  for case in ['identifiability_00','identifiability_01']:
   rr=[r for r in models if r['case_id']==case];hashes={sha(r['observation_path']) for r in rr};assert len(hashes)==1;shared=next(iter(hashes));assert all((r['provenance'].get('same_observation_sha256') or r['provenance'].get('input_sha256'))==shared for r in rr);audit.append(dict(case_id=case,observation_sha256=shared,source_records=rr));board=[panel('geom3d',case+' / one shared observation',path=rr[0]['observation_path'],mode='cutaway')]
   for role in ['Reference-Open','Reference-Partitioned']:
    r=next(r for r in rr if r['role']==role);fp=r['directory']+'/state.json';board += [panel('geom3d',role+' / stipulated physical alternative',path=fp,mode='cutaway'),panel('adjacency',role+' / all spaces and topology',path=fp),panel('geom2d',role+' / actual thermal partition',path=fp,thermal=True,labels=True)]
   boards.append(board)
  panels=boards[0];dump(OUT/'auxiliary_specs/L01.json',boards);dump(OUT/'plot_data/L01_same_input_audit.json',audit);changes='主板围绕同一观测分支展示两种规定物理情景；几何、拓扑、热区分开；另一固定案例完整附板；再次核验三角色输入 SHA 一致。'
 elif fid=='L02':
  panels=ps;sp=[p for p in panels if p['kind']=='spatial'];mx=max(abs(v) for p in sp for v in p['values'].values())
  for p in sp:p.update(clim=[0,mx],labels=True)
  changes='固定 Partitioned 参考方向；两建筑逐点值和共同误差色标；保留实际月制冷差异及空间对应，不将误差当成统计不确定性。'
 elif fid=='A01':
  models=load(FINAL/'C5_models.json')
  for i in range(0,len(ps),3):
   context,plan,notes=ps[i:i+3];case=context['case_id'];context['mode']='whole';plan['title']=case+f' / geometric section z={plan["z"]:g} m';s=state(plan['path']);lo,hi=bounds(s);center=(lo[:2]+hi[:2])/2;segments=lines(s,plan['z'],floor(s,plan['z'])[1]);anchor=min(segments,key=lambda g:np.linalg.norm(np.array(g.centroid.coords[0])-center)).centroid;cx,cy=anchor.x,anchor.y;span=min(hi[:2]-lo[:2])*.23;crop=[cx-span,cx+span,cy-span,cy+span];plan['locator']=crop;statuses='; '.join(t.replace('Paper-compatible','Paper').replace('Integrated-EGKR','Integrated') for t in notes['lines'][:2]);context['title']+=f'\n{len(s["faces"])} observed surfaces';plan['title']+='\nPhysical storey count: NA';panels += [context,plan,{**plan,'crop':crop,'locator':None,'title':case+' / local geometry\n'+statuses}]
  changes='四公开模型全楼/真实标高截面/局部展示；物理楼层数标 NA，几何标高数移表且不等价楼层；两管线状态与面数明确。'
 elif fid=='A02':
  for i in range(0,16,4):
   group=ps[i:i+4];group[0]['mode']='cutaway';arch=group[1];thermal={**arch,'thermal':True,'labels':True,'title':arch['title'].split('\n')[0]+' / thermal zones'};group[3]['mode']='cutaway';panels += [group[0],arch,thermal,group[2],group[3]]
  demand=ps[-1];panels.append(heat('All eight simulated annual demands (MWh)',np.array([s['y'] for s in demand['series']]).tolist(),[s.replace('\n',' / ') for s in demand['labels']],['Heating','Cooling'],fmt='{:.2f}',full_row=True,wide=True));changes='四条件/管线保留各自建筑空间、热区、连通 RDF、实际 IDF；30/22/15 空间数量注明为输出而非真值；八次实际成功负荷点图水平分组标签。'
 elif fid=='A03':
  panels=ps[:4];panels[0]['mode']='cutaway';panels[3]['mode']='cutaway';a=np.column_stack([ps[4]['series'][0]['x'],ps[4]['series'][0]['y']])[:-1];b=np.column_stack([ps[5]['series'][0]['x'],ps[5]['series'][0]['y']])[:-1];removed=[v for v in a if not np.any(np.linalg.norm(b-v,axis=1)<1e-7)];assert len(a)==6 and len(b)==4;assert Polygon(a).symmetric_difference(Polygon(b)).area<1e-8;v=np.array(removed[0]);panels += [panel('vertices','Same window coverage / 6 → 4 vertices',before=a.tolist(),after=b.tolist()),panel('vertices','Redundant collinear vertex / enlarged',before=a.tolist(),after=b.tolist(),xlim=[v[0]-.12,v[0]+.12],ylim=[v[1]-.12,v[1]+.12])];dump(OUT/'plot_data/A03_window_geometry_audit.json',dict(before=a,after=b,removed=removed,symmetric_difference_area=Polygon(a).symmetric_difference(Polygon(b)).area,canonical_windows=1691,final_canonical_repairs=26,total_setter_calls=52));changes='窗口保留/删除顶点分别标记，增加 0.24 m 局部放大；直接验证修复前后覆盖不变；1691 个最终窗、26 个最终修复与52调用分别记录；Integrated 失败不掩盖。'
 elif fid=='A04':
  panels=ps[:2]
  for p in panels:p['xlabels']=[v.replace('EP uniform','EP\nuniform').replace('EP differ.','EP\ndiffer.') for v in p['xlabels']]
  panels[0]['title']='Paper / models 4 of 8; EnergyPlus 8 of 16';panels[1]['title']='Integrated / models 2 of 8; EnergyPlus 4 of 16';changes='以全部16模型/32任务阶段矩阵为主体；标记转换 Fail、预算 Limit 和下游未到达，不将未运行当成求解器失败；失败原因完整移表。'
 elif fid=='X01':
  a=frame(FINAL/'X1_cases.csv');rr=pd.DataFrame([dict(case_id=r['id'].split('__')[0],expression=r['expression'],guard=r['guard'],**json.loads(r['metrics'])) for r in a.to_dict('records')]);guards=['Statistical-only','Support','Conflict','Both']
  for expr,b in rr.groupby('expression'):
   panels.append(scatter(expr+' / recovery–false-addition tradeoff',[dict(name=g,marker=['o','s','^','x'][guards.index(g)],size=[40,31,24,18][guards.index(g)],x=b[b.guard==g].false_added_wall_area_m2.tolist(),y=b[b.guard==g].missing_wall_recall.tolist()) for g in guards],'False-added physical wall area (m²)','Missing-wall recall',ylim=[-.03,1.05]))
  for metric in ['space_f1','adjacency_f1']:
   rows=[]
   for expr,b in rr.groupby('expression'):
    x=b.pivot(index='case_id',columns='guard',values=metric);v=x.Both-x['Statistical-only'];rows.append(dict(label=expr+' / Both − statistical',value=v.mean(),points=v.tolist(),building_ids=v.index.tolist()))
   panels.append(panel('forest',METRICS[metric]+' / guard tradeoff',rows=rows))
  for p in ps[-2:]:p.update(kind='geom2d',horizontal=True,title=p['title']+' / actual seams');panels.append(p)
  changes='176 记录的召回—误加墙面积权衡分表达展示；空间/邻接同建筑守卫差值保留损失；真实接缝平面替代近似三维。'
 elif fid=='X02':
  rows=load(FINAL/'X3_revisions.json');panels=[ps[1]];panels[0]['equal_aspect']=True
  for r in [r for r in rows if r['id']==j['id']]:
   from knowledge_rendering import subgraph
   folder=BASE/'X3'/j['id']/r['edit']/'invalidated_previous_graph';g=load(folder/'knowledge.json');invalid=[n['id'] for n in g['nodes'] if n.get('state')=='Invalidated'];gg=subgraph(folder,invalid[:4],relations=['dependsOn'],limit=12);panels.append(panel('graph',r['edit']+' / actual invalidated dependencies',graph=gg))
   p=BASE/'X3'/j['id']/r['edit']/'observed.geo';assert p.exists();panels += [panel('geom2d',r['edit']+' / actual edited geometry',path=p,z=z),note(r['edit']+' / dependency and output audit',[f'Invalidated previous objects: {r["invalidated_previous_objects"]}',f'Stale dependency edges: {r["outputs"]["Dependency-aware"]["stale_dependency_edges"]}',f'Geometry equal: {r["full_dependency_structure_equal"]}; IDF equal: {r["full_dependency_idf_equal"]}',r['dependency_scope']])]
  changes='吸收 K06/X05 三事件及匹配运行时间；几何/知识失效/IDF 相等分别表达；计数与布尔量不共用色标；保守整楼重算、共享服务器时长和内存 NA 明示。'
 elif fid=='X03':
  a=frame(FINAL/'X4_task_priority_pairs.csv');panels=[]
  for ch in ['heating','cooling']:
   b=a[a.channel==ch];series=[]
   for outcome,g in b.groupby('outcome'):series.append(dict(name=outcome,x=(g.task_cost_m-g.baseline_cost_m).tolist(),y=(g.task_minus_baseline*100).tolist()))
   panels.append(panel('paired',ch+' / same-building and same-budget pairs',series=series,xlabel='Task-aware − baseline actual length (m)',ylabel='Task-aware − baseline NMAE (percentage points)',count_duplicates=True))
  ps[4]['legend']=False;ps[4]['labels']=['Confidence','Geometry','Task-aware','Full']
  better=a[(a.outcome=='improved')&(a.task_cost_m<=a.baseline_cost_m+1e-9)];panels += [ps[4],note('Measured allocation outcome',[f'64 pairs: 24 improved; 32 equal; 8 worse.',f'{len(better)} pairs improve error without increasing actual length.','Actual online evidence queries: 0.','Two buildings; candidates precomputed; fixed budget cap ≠ equal actual spending.'])];dump(OUT/'plot_data/X03_pair_audit.json',a.assign(cost_difference_m=a.task_cost_m-a.baseline_cost_m,qualifying_error_and_cost=(a.outcome=='improved')&(a.task_cost_m<=a.baseline_cost_m+1e-9)).to_dict('records'));changes='以建筑/工况/区域/预算配对的实际成本差和误差差为主体；明确改善且实际成本不增的计数，保留24/32/8及零在线查询；无获取效率主张。'
 elif fid=='X04':
  a=frame(FINAL/'X5_paths.csv');panels=ps[:4];boards=[]
  for case in [C3CASES[0],C3CASES[2]]:
   q=job(case);board=[]
   for k in ['K0','K1','K2','K3']:board.append(panel('geom2d',case.split('_')[0]+' / '+k+(' / already sufficient' if k=='K0' and case==C3CASES[0] else ' / first sufficient zone cooling' if k=='K3' and case==C3CASES[2] else ''),path=BASE/'X5'/q['id']/k/'state.json',z=z if case==C3CASES[0] else floor(state(core(q)))[0],case_id=case))
   boards.append(board);panels.extend(board)
  panels.append(note('All frozen recovery paths',['24 paths from 3 buildings.','22 first sufficient at K0; 2 at K3; none at K1/K2.','4 error paths are nonmonotonic.','First sufficient on this fixed path; not a global minimum.']));panels.pop();dump(OUT/'auxiliary_specs/X04.json',boards);changes='同时提供1196的K0已充分路径与5914的K3首次充分路径；真实K0–K3分区和阈值误差；保留重复中间态及四条非单调路径，不宣称全局最小知识集。'
 else:raise ValueError(fid)
 emit(fid,panels,changes,'从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。',ncols=5 if fid=='A02' else 4 if fid in ['L01','X04'] else 3 if fid=='A01' else 2)
