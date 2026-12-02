from data import *
from revision import *
from fur_v2.evaluation.energy import zone_arrays
ROLES=['Observed-Partial','CCR-Full','Integrated-EGKR']
def task(case,role='Integrated-EGKR',h='H3',regime='differential'):
 return next(r for r in load(FINAL/'C3_energy_execution.json') if r['case_id']==case and r['role']==role and r['regime']==regime and (r['condition']==h or role=='Reference'))
def hourly(r):
 p=Path(r['performance']['source_directory'])/'hourly.csv';df=frame(p);assert len(df)==8760 and not df.TimeIndex.duplicated().any()
 for ch in ['heating','cooling']:assert abs(df[ch+'_kwh'].sum()-r['performance'][ch+'_kwh'])<max(.01,r['performance'][ch+'_kwh']*1e-7)
 return df
def make(fid):
 ps=old(fid);case=C3CASES[0];j=job(case);z=floor(state(core(j)))[0];d=energies();d=d[d.role.isin(ROLES)];panels=[]
 if fid=='E01':
  panels=ps
  for p in panels:p['equal_aspect']=True;p['title']+='\n3 buildings; 6 records / method'
  for regime in ['uniform','differential']:
   a=d[d.regime==regime].copy();a['value']=a.building_relative_error*100;panels.append(summary_bars(a,'value','channel','role',regime+' / annual relative error',ylabel='Annual building error (%)',methods=ROLES))
  changes='1:1 图使用相同物理轴范围及等比例坐标；标明独立建筑/重复记录；增加年误差分布，不用 R² 支持泛化。'
 elif fid=='E02':
  for offset in [0,4]:
   monthly=ps[offset+1];week=ps[offset+3];panels.extend([monthly,week]);ref=week['series'][0];assert ref['name']=='Reference';res=[dict(name=s['name'],x=s['x'],y=(np.asarray(s['y'])-ref['y']).tolist()) for s in week['series'][1:]];panels.append(line(week['title']+' / residual',res,'Hour of year','Prediction − reference (kW)',hline=[0]))
  changes='移除重复年度柱图与密集全年日曲线；保留真实月负荷、参考峰值周逐小时曲线并加入同小时残差；E05 动态/峰值指标移表。'
 elif fid=='E03':
  panels=ps;maxerr=max(d.building_relative_error.max(),d.crosswalk_annual_zone_nmae.max())*105
  for p in panels:p['hline']=[5,10];p['ylim']=[-.5,maxerr];p['title']+=' / 3 building means'
  changes='Observed/CCR/Integrated 同时显示建筑平均点；统一误差范围，加 5%/10% 研究容差参考线；年度相对误差和区域 NMAE 不混为同一指标。'
 elif fid=='E04':
  roles=['Reference',*ROLES];ts={r:task(case,r) for r in roles};states={r:state(t['directory']+'/state.json') for r,t in ts.items()};arr={};annual={}
  for r,t in ts.items():
   src=Path(t['performance']['source_directory'])/'zone_hourly.csv.gz';SOURCES.add(rel(src));arr[r]=zone_arrays(src.parent,spaces(states[r],True))['cooling'];annual[r]=arr[r].sum(1)/1000
  ref=spaces(states['Reference'],True);mapped={};coverage={};diff={};aud=[]
  for r in ROLES:
   pred=spaces(states[r],True);over=np.array([[shape(a['polygon']).intersection(shape(b['polygon'])).area*max(0,min(a['z1'],b['z1'])-max(a['z0'],b['z0'])) for b in ref] for a in pred]);w=over/np.array([a['volume'] for a in pred])[:,None];assert w.sum(1).max()<=1+1e-7;mapped[r]=w.T@annual[r];coverage[r]=over.sum(0)/np.array([b['volume'] for b in ref]);assert coverage[r].max()<=1+1e-6;diff[r]=mapped[r]-annual['Reference'];aud.append(dict(role=r,native_sum_MWh=float(annual[r].sum()),mapped_sum_MWh=float(mapped[r].sum()),unallocated_MWh=float(annual[r].sum()-mapped[r].sum()),reference_regions=[dict(id=b['id'],coverage=float(cov),mapped_MWh=float(v),signed_error_MWh=float(e)) for b,cov,v,e in zip(ref,coverage[r],mapped[r],diff[r])]))
  mapped['Reference']=annual['Reference'];coverage['Reference']=np.ones(len(ref));diff['Reference']=np.zeros(len(ref));floorindices={r:[i for i,a in enumerate(spaces(states[r],True)) if abs(a['z0']-z)<.025] for r in roles};refidx=floorindices['Reference'];loadmax=max([max(annual[r][floorindices[r]],default=0) for r in roles]+[max(v[refidx],default=0) for v in mapped.values()]);errmax=max(max(abs(v[refidx]),default=0) for v in diff.values());display={b['id']:'R'+str(i+1) for i,b in enumerate(ref)}
  for r in roles:panels.append(panel('spatial',r+' / native zone demand',path=ts[r]['directory']+'/state.json',thermal=True,z=z,values={a['id']:float(v) for a,v in zip(spaces(states[r],True),annual[r])},clim=[0,loadmax],unit='MWh / native zone',labels=True,value_labels=True,value_fmt='{:.2g}',display_ids=display if r=='Reference' else {a['id']:'N'+str(i+1) for i,a in enumerate(spaces(states[r],True))},case_id=case))
  for r in roles:panels.append(panel('spatial',r+' / conserved reference allocation',path=ts['Reference']['directory']+'/state.json',thermal=True,z=z,values={a['id']:float(v) for a,v in zip(ref,mapped[r])},clim=[0,loadmax],unit='MWh / reference region',labels=True,value_labels=True,value_fmt='{:.2g}',display_ids=display,uncovered_ids=[a['id'] for a,c in zip(ref,coverage[r]) if c<1-1e-6],case_id=case))
  for r in roles:panels.append(panel('spatial',r+' / signed reference-region error',path=ts['Reference']['directory']+'/state.json',thermal=True,z=z,values={a['id']:float(v) for a,v in zip(ref,diff[r])},clim=[-errmax,errmax],cmap='RdBu_r',unit='Prediction − reference (MWh)',labels=True,value_labels=True,value_fmt='{:.2g}',display_ids=display,uncovered_ids=[a['id'] for a,c in zip(ref,coverage[r]) if c<1-1e-6],case_id=case))
  dump(OUT/'plot_data/E04_conserved_mapping.json',dict(audit=aud,shown_z=z,load_clim=[0,loadmax],error_clim=[-errmax,errmax],color_scope='shared across methods on the shown floor; full-building numbers retained',hatching='incomplete/no overlap coverage; not a zero native load'));changes='加入 Observed；原生分区、守恒映射参考区域、共同参考误差三层分开；展示层内共享负荷/有符号误差色标，区域编号一致；无完整覆盖区域网纹标识，并保存守恒检查。'
 elif fid=='E06':
  from geometry_figures import localbox
  from knowledge_rendering import subgraph
  traces=load(FINAL/'C3_local_knowledge_performance_traces.json');aud=[]
  for tr in traces:
   q=job(tr['case_id']);geom=tr['geometry'];crop=localbox(geom,7);cid=tr.get('candidate_id');base=dict(z=geom['z0'],case_id=q['case_id']);title=q['case_id'].split('_')[0];prep=load(raw(q,file='prepared.json'));cid=next(c['id'] for c in prep['candidates'] if c['a']==geom['a'] and c['b']==geom['b'] and abs(c['z0']-geom['z0'])<.03);inf=load(raw(q));prob=inf['probabilities'][cid];selected=cid in inf['selected'];length=float(np.linalg.norm(np.array(geom['a'])-geom['b']));a=pd.DataFrame(tr['actual_zone_energy_correspondence']);a=a[(a.regime=='differential')&(a.channel=='cooling')];names=list(a.reference_zone.unique());gg=subgraph(gs(q),[tr['wall_assertion'],*tr.get('current_graph_dependents',[])],limit=12,explicit_edges=[])
   panels += [panel('geom2d',title+' / floor locator',path=q['path'],locator=crop,**base),panel('geom2d',title+f' / missing fragment {length:.3g} m',path=q['path'],crop=crop,reference=q['clean'],observed=q['path'],candidate_locator=[geom['a'],geom['b']],**base),panel('candidate',title+f' / c{cid}: p={prob:.4g}; '+('selected' if selected else 'rejected'),path=q['path'],prepared=raw(q,file='prepared.json'),inference=raw(q),crop=crop,candidate_ids=[cid],candidate_locator=[geom['a'],geom['b']],**base),panel('geom2d',title+' / recovered partition',path=core(q),crop=crop,reference=q['clean'],observed=q['path'],**base),panel('graph',title+' / actual assertion dependencies',graph=gg),panel('geom2d',title+' / adjacent reference regions',path=q['reference'],crop=crop,labels=True,display_ids={n:'R'+str(i+1) for i,n in enumerate(names)},**base)]
   series=[dict(name=role,y=[float(a[(a.role==role)&(a.reference_zone==n)].crosswalk_predicted_kwh.iloc[0]/1000) for n in names]) for role in ROLES];series.append(dict(name='Reference',y=[float(a[a.reference_zone==n].reference_kwh.iloc[0]/1000) for n in names]));nooverlap=a[(a.role=='CCR-Full')&(a.overlap_coverage==0)];label='\nCCR: no spatial overlap / zero mapped demand' if len(nooverlap) else '\nWhole-model comparison; not wall causality';panels.append(panel('dots',title+' / adjacent cooling'+label,labels=['R'+str(i+1) for i in range(len(names))],series=series,ylabel='Mapped annual cooling (MWh)',annotate=True,fmt='{:.2g}'));aud.append(dict(case_id=q['case_id'],candidate_fragment_m=length,candidate_id=cid,probability=prob,selected=selected,reference_ids=names,correspondence=a.to_dict('records'),not_single_wall_causal=True))
  dump(OUT/'plot_data/E06_region_correspondence.json',aud);changes='三栋固定案例完整定位—缺失—候选—最终空间—依赖—参考区域—实际负荷链；0.1 m 等候选只称片段；2193 CCR 无重叠/零映射明确标注；1196 非单调收益原样保留。'
 else:raise ValueError(fid)
 emit(fid,panels,changes,'真实已完成的 8760 小时模拟与保存比较；映射不新建模拟房间；未运行 EnergyPlus。',ncols=7 if fid=='E06' else 4 if fid=='E04' else 3 if fid=='E02' else 2,caption=meta(fid)['caption'].replace('Measured annual','Simulated annual').replace('Measured','Simulated')+(' V2: hatching denotes incomplete overlap, shared color limits apply to this displayed storey.' if fid=='E04' else ''))
