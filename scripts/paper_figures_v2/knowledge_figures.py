from knowledge_rendering import *
from revision import *
def make(fid):
 j=job();folder=gs(j);g=load(folder/'knowledge.json');ns={n['id']:n for n in g['nodes']};ps=old(fid);z=floor(state(core(j)))[0];check=next(r for r in load(FINAL/'C2_knowledge_checks.json') if r['id']==j['id']);trace=next(r for r in load(FINAL/'C3_local_knowledge_performance_traces.json') if r['case_id']==j['case_id']);panels=[]
 if fid=='K01':
  types=['Building','Storey','ArchitecturalSpace','ObservedWall','Window','Boundary','SharedInterface','Space','KnowledgeGoal','KnowledgeAssertion'];seeds=[]
  for typ in types:
   n=next((n for n in g['nodes'] if dtype(n)==typ),None)
   if n:seeds.append(n['id'])
  gg=subgraph(folder,seeds,limit=24,explicit_edges=[]);panels=[panel('graph','Actual connected engineering network\nIndices resolve to full RDF URIs',graph=gg),panel('geom2d','Corresponding architectural model',path=core(j),z=z,labels=True,case_id=j['case_id'])]
  table('KG_inventory','Authoritative RDF node and edge inventory',[dict(category='node_type',name=k,count=v) for k,v in __import__('collections').Counter(dtype(n) for n in g['nodes']).items()]+[dict(category='relation',name=k,count=v) for k,v in __import__('collections').Counter(e['relation'] for e in g['edges']).items()],'Counts are inventory, not knowledge quality or independent observations.',[folder/'knowledge.json',folder/'knowledge.ttl']);changes='节点/边数量移表；用 RDF 中真实存在的各类型节点及最短实际路径构成连通网络；单节点单次显示，完整 URI 可追踪。'
 elif fid=='K02':
  triples=[a['deleted'] for a in check['interventions']];seeds=list(dict.fromkeys(n for t in triples for n in [t[0],t[2]]));gg=subgraph(folder,seeds,limit=22,explicit_edges=[]);ids=[n['id'] for n in gg['nodes']];faces=physical(folder,ids)
  for i,n in enumerate(gg['nodes']):n['display_color']=PALETTE[i%6]
  coords=[v for f in faces for v in f['vertices']];a=np.array(coords);lo=a.min(0);hi=a.max(0);crop=[lo[0]-2,hi[0]+2,lo[1]-2,hi[1]+2];rz=float(lo[2]);panels=[panel('geom2d','Whole-floor component locator',path=core(j),z=rz,locator=crop),panel('surface','Actual component geometry / shared indices',faces=faces,roof_off=False,mode='component',semantic_offset=0),panel('graph','One identity per RDF node',graph=gg),panel('geom2d','Local geometry context',path=core(j),z=rz,crop=crop)]
  for p in old('R06')[:3]:panels.append(p)
  panels.append(panel('component_grid','Individual objects / original geometry',faces=faces))
  dump(OUT/'plot_data/K02_identity_mapping.json',[dict(display_index=i+1,node_id=n['id'],full_uri=n['full_uri'],geometryRef=n.get('geometryRef')) for i,n in enumerate(gg['nodes'])]);changes='全层定位、真实局部构件与连通 RDF 共用节点编号；共面边界合并标签 1/2，另附四构件各自原形，不偏移原始坐标；吸收真实建筑空间/热区面积映射，不虚构一对多拆分。'
 elif fid=='K03':
  wall=trace['wall_assertion'];edges=[]
  for p in ps:
   if p['kind']=='graph':edges.extend(p['graph']['edges'])
  seeds=[wall]+list(dict.fromkeys(n for e in edges for n in [e['source'],e['target']]));gg=subgraph(folder,seeds,limit=20,explicit_edges=[]);geom=trace['geometry'];cid=next(c['id'] for c in load(raw(j,file='prepared.json'))['candidates'] if c['a']==geom['a'] and c['b']==geom['b'] and abs(c['z0']-geom['z0'])<.03);crop=__import__('geometry_figures').localbox(geom,6)
  panels=[panel('graph','A decision / B validation / C dependency',graph=gg),panel('geom2d',f'Assertion locator / candidate {cid}\nStored fragment {geom.get("length",np.linalg.norm(np.array(geom["a"])-geom["b"])):.3g} m',path=core(j),z=geom['z0'],crop=crop,candidate_locator=[geom['a'],geom['b']]),panel('heat','A / actual frozen feature values',values=[[v] for v in trace['A_actual_features'].values()],xlabels=['Saved value'],ylabels=list(trace['A_actual_features']),cmap='Blues',fmt='{:.3g}'),note('Decision provenance boundary',[f'Saved probability {trace["A_probability"]:.6f}.','Exact original source-object association: Unknown.','usedByDecision = actual frozen A; validatedBy = post-hoc B.','dependsOn = engineering C; acceptance is not truth.'])];changes='以真实墙断言为中心连接 A、B、C 层；保留三种边语义；冻结特征/概率和实际几何并置；原始观测来源 Unknown 明示。'
 elif fid=='K04':
  meaning={'Q1':'Accepted wall → actual decision evidence','Q2':'Architectural space → physical boundary','Q3':'Thermal boundary → shared interface','Q4':'Engineering goal → dependency path'}
  for query in ['Q1','Q2','Q3','Q4']:
   ex=check['queries'][query]['examples'][0];ids=[unquote(v).split('|',1)[-1] for v in ex if v.startswith('urn:')];gg=subgraph(folder,ids,limit=12,explicit_edges=[]);fs=physical(folder,[n['id'] for n in gg['nodes']]);panels.append(panel('graph',query+' / '+meaning[query],graph=gg))
   if fs:
    panels.append(panel('surface',query+' / returned physical objects',faces=fs,mode='component',roof_off=False))
    v=np.array([v for f in fs for v in f['vertices']]);lo=v.min(0);hi=v.max(0);crop=[lo[0]-6,hi[0]+6,lo[1]-6,hi[1]+6];mid=(lo[:2]+hi[:2])/2;panels.append(panel('geom2d',query+' / exact object locator',path=core(j),z=float(lo[2]),crop=crop,candidate_locator=[mid.tolist(),mid.tolist()],locator_label='object location'))
   else:panels.append(panel('geom2d',query+' / model locator (no direct geometry ref)',path=core(j),z=z))
  changes='每个实际查询返回行对应真实连通路径、对象和几何；数量移入查询表，不能代表图谱质量；无 geometryRef 的返回对象明确限制定位精度。'
 elif fid=='K05':
  for item in check['interventions']:
   a,r,b=item['deleted'];gg=subgraph(folder,explicit_edges=[dict(source=a,relation=r,target=b)],limit=2)
   panels += [panel('graph',r+' / intact',graph=gg),panel('graph',r+' / removed → actual rejection',graph=gg,deleted_edge=item['deleted']),note(r+' / restored validation',[item['error'],f'Restored IDF exactly equal: {item["restored_idf_equal"]}','Actual deletion and restoration records; no new conversion executed.'])]
  changes='三种关系分别展示完好、实际删边拒绝、恢复及 IDF 相等证据；九次验证完整表保留；不把转换约束验证解释成结构预测提升。'
 elif fid=='K07':
  panels=ps
  for i,p in enumerate(panels):
   stage=i%8
   if stage==0:p['mode']='whole'
   if stage==2:p.update(mode='cutaway',z=floor(state(p['path']))[0])
   if stage==4:
    p['graph']=repair_graph(p['graph'],14)
   if stage==5:p.update(labels=True)
   if stage==6:p.update(mode='cutaway',z=panels[i-1]['z'])
   if stage==7:p['title']=p['title'].replace('actual thermal output','simulated thermal demand')
   p['title']=p['title'].replace(' / ',' → ',1)
  changes='历史/公开两条真实八阶段链；全楼观测、候选平面、物理剖切、空间分区、连通 RDF、热区、实际 IDF 和模拟负荷采用不同表达；标题改为 simulated thermal demand。'
 else:raise ValueError(fid)
 emit(fid,panels,changes,'每条边核验 authoritative Turtle，节点仅一次显示；几何版本及 URI 记录到 plot_data。',ncols=4 if fid=='K07' else 3 if fid in ['K04','K05'] else 2,title='From observed design geometry to simulated thermal demand' if fid=='K07' else None,caption=meta(fid)['caption'].replace('measured monthly thermal demand','simulated monthly thermal demand').replace('measured thermal','simulated thermal')+(' Semantic boundary offsets are display-only (0.15 m per index); originals remain coincident.' if fid=='K02' else ''))
