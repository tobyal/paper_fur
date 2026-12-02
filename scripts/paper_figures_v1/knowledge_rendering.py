from data import *
import networkx as nx
from collections import Counter
from urllib.parse import quote,unquote
from rdflib import Graph,Namespace
K=Namespace('https://paper-fur.example/v5/');U=Namespace('urn:paper-fur:v5:')
def dtype(n):return n.get('engineeringType',n.get('entityType',n['kind']))
@lru_cache(maxsize=12)
def rdf(p):return Graph().parse(p,format='turtle')
def subgraph(folder,seeds=None,relations=None,limit=9,explicit_edges=None):
 folder=path(folder);g=load(folder/'knowledge.json');nodes={n['id']:n for n in g['nodes']};edges=g['edges'];seeds=seeds or [next((n['id'] for n in g['nodes'] if n['id'].startswith('task:')),next((n['id'] for n in g['nodes'] if 'Window' in n['id']),g['nodes'][0]['id']))]
 selected=list(dict.fromkeys(seeds));ee=[]
 if explicit_edges is not None:
  ee=explicit_edges;selected=list(dict.fromkeys(v for e in ee for v in [e['source'],e['target']]))
 else:
  for depth in range(3):
   for e in edges:
    if relations and e['relation'] not in relations:continue
    if e['source'] in selected or e['target'] in selected:
     new=[v for v in [e['source'],e['target']] if v not in selected]
     if len(selected)+len(new)<=limit:selected.extend(new);ee.append(e)
  ee=[e for e in edges if e['source'] in selected and e['target'] in selected and (not relations or e['relation'] in relations)]
 ttl=folder/'knowledge.ttl';SOURCES.add(rel(ttl));rr=rdf(str(ttl));uri=lambda n:U[quote(g['scope']+'|'+n,safe='')]
 assert all((uri(e['source']),K[e['relation']],uri(e['target'])) in rr for e in ee),'JSON view differs from authoritative RDF'
 return dict(nodes=[nodes[n] for n in selected],edges=ee,graph_path=rel(folder/'knowledge.json'),rdf_path=rel(ttl),geometry_registry=rel(folder/'geometry_registry.json'),rdf_verified=True)
def draw_graph(ax,p):
 gg=p['graph'];SOURCES.update(gg[k] for k in ['graph_path','rdf_path','geometry_registry'] if k in gg);nn={n['id']:n for n in gg['nodes']};idx={n:i+1 for i,n in enumerate(nn)};edges=gg['edges'][:8]
 # Repeated object labels retain the same index. Triple lanes preserve actual
 # edge direction and relation names without a force-layout hairball.
 for y,e in zip(np.linspace(.91,.09,max(len(edges),1)),edges):
  removed=e['relation']==p.get('deleted_relation')
  for x,key in [(.15,'source'),(.85,'target')]:
   n=nn[e[key]];typ=dtype(n);short={'KnowledgeAssertion':'Assertion','EvidenceAssertion':'Evidence'+(' ('+n['evidenceRole']+')' if n.get('evidenceRole') else ''),'EvidenceGroup':'Evidence group','ApplicabilityCondition':'Applicability','EvidenceValidation':'Validation','ArchitecturalSpace':'Arch. space','SharedInterface':'Shared interface','KnowledgeGoal':'Task goal','EvidenceOrigin':'Origin'}.get(typ,typ);label=f'{idx[e[key]]}  '+short+'\n'+n['id'].split(':')[-1][:11];ax.text(x,y,label,ha='center',va='center',fontsize=7.5,transform=ax.transAxes,bbox=dict(boxstyle='round,pad=.3',fc='#e8f1f6' if n['kind']=='Entity' else '#eee8f4',ec='#8298a5',lw=.6))
  ax.annotate('',(.69,y),(.31,y),xycoords='axes fraction',arrowprops=dict(arrowstyle='->',color='#b74d40' if removed else '#7f9099',lw=.8,linestyle='--' if removed else '-'));ax.text(.5,y+.022,e['relation'],transform=ax.transAxes,fontsize=7.5,ha='center',va='bottom',color='#536773',bbox=dict(facecolor='white',edgecolor='none',pad=.2))
 if not edges:ax.text(.5,.5,'No relation in this bounded view',ha='center',transform=ax.transAxes)
 ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
def physical(folder,node_ids):
 g=load(path(folder)/'knowledge.json');reg=load(path(folder)/'geometry_registry.json');ns={n['id']:n for n in g['nodes']};faces=[]
 for index,name in enumerate(node_ids):
  n=ns[name];ref=n.get('geometryRef');v=reg.get(ref,{})
  if 'vertices' in v:
   a=np.array(v['vertices']);faces.append(dict(id=name,display_index=index+1,category=int('Window' in name),vertices=v['vertices'],holes=v.get('holes',{}),normal=[0,0,1] if np.ptp(a[:,2])<.015 else [1,0,0]))
 return faces
def make(which=None):
 j=job();folder=gs(j);graph=load(folder/'knowledge.json');checks=load(FINAL/'C2_knowledge_checks.json');check=next(r for r in checks if r['id']==j['id']);trace=next(r for r in load(FINAL/'C3_local_knowledge_performance_traces.json') if r['case_id']==j['case_id']);src=[FINAL/'C2_knowledge_checks.json',FINAL/'C3_local_knowledge_performance_traces.json',folder/'knowledge.json',folder/'knowledge.ttl',folder/'geometry_registry.json'];z=floor(state(core(j)))[0]
 if which in (None,'K01'):
  types=Counter(dtype(n) for n in graph['nodes']);rels=Counter(e['relation'] for e in graph['edges']);inside=next(e for e in graph['edges'] if e['relation']=='inStorey');hier=[inside]+[e for e in graph['edges'] if e['source']==inside['target'] and e['relation']=='inBuilding'];panels=[panel('hbars','Actual RDF entity types',labels=list(types),series=[dict(name='Nodes',y=list(types.values()))],ylabel='Count'),panel('graph','Bounded task-dependency subgraph',graph=subgraph(folder,relations=['dependsOn'],limit=8)),panel('hbars','Actual engineering relations',labels=list(rels),series=[dict(name='Edges',y=list(rels.values()))],ylabel='Count'),panel('graph','Building / storey / space view',graph=subgraph(folder,explicit_edges=hier))]
  figure('K01','A real executable engineering knowledge graph','P0','Knowledge / transformation','C2',panels,'Type and relation inventories come from one actual RDF graph. Bounded views contain only existing objects and triples, verified against authoritative Turtle; short display labels map to full IDs in plot data.','Typed engineering relations and task dependencies are persisted and queryable.','A bounded view is not the full graph; no invented ontology nodes or accuracy advantage.',selection='First C3 building; deterministic stored-order graph neighborhoods.',sources=src)
 if which in (None,'K02'):
  triples=[x['deleted'] for x in check['interventions']];ids=list(dict.fromkeys(v for t in triples for v in [t[0],t[2]]));gg=subgraph(folder,explicit_edges=[dict(source=a,relation=b,target=c) for a,b,c in triples]);faces=physical(folder,ids);panels=[panel('surface','Actual hosted and shared boundaries',faces=faces,roof_off=False),panel('graph','Geometry-linked RDF objects',graph=gg),panel('geom2d','Architectural geometry locator',path=core(j),z=z,case_id=j['case_id']),note('Identity and geometry version',[f'{i+1}. '+n['id'][:40] for i,n in enumerate(gg['nodes'])][:6])]
  figure('K02','Geometry and RDF identity correspondence','P0','Knowledge / transformation','C2',panels,'Actual window, host boundary, zone and paired-boundary objects involved in the C2 checks. The geometry registry versions and full RDF IDs are retained in the scene specification; the local surface view does not invent missing faces.','Geometric objects can be resolved from persistent knowledge identities.','Display indices are labels, not new scientific identifiers.',selection='Actual C2 relation-intervention objects for the first C3 building.',sources=src)
 if which in (None,'K03'):
  a=trace['A_actual_features'];wall=trace['wall_assertion'];edges=graph['edges'];ae=[e for e in edges if e['source']==wall and e['relation']=='usedByDecision'];be=[next(e for e in edges if e['source']==wall and e['relation']=='validatedBy')];group=be[0]['target'];be += [e for e in edges if e['source']==group and e['relation'] in ['consistsOf','supports']][:2];evidence=next((e['target'] for e in be if e['relation']=='consistsOf'),None);be += [e for e in edges if e['source']==evidence and e['relation'] in ['sharesOriginWith','verifiedBy','applicableWhen']][:3]
  ce=[];target=wall
  for prefix in ['architectural:','engineering:','task:']:
   edge=next((e for e in edges if e['target']==target and e['relation']=='dependsOn' and e['source'].startswith(prefix)),None)
   if edge:ce.append(edge);target=edge['source']
  panels=[panel('hbars','A / saved frozen decision features',labels=[k.replace('_',' ') for k in a],series=[dict(name='Saved feature value',y=list(a.values()))],ylabel='Feature value'),panel('graph','A / used by reconstruction decision',graph=subgraph(folder,explicit_edges=ae)),panel('graph','B / later geometric validation',graph=subgraph(folder,explicit_edges=be)),panel('graph','C / engineering dependencies',graph=subgraph(folder,explicit_edges=ce)),panel('geom2d','Actual recovered-wall locator',path=core(j),z=trace['geometry']['z0'],highlight_segment=[trace['geometry']['a'],trace['geometry']['b']],case_id=j['case_id']),note('Decision status is not ground truth',[f'Saved probability = {trace["A_probability"]:.6f}.','AcceptedForReconstruction is an algorithmic state.','Original exact A source-object association: unknown.','B correspondence was computed later; it did not generate the frozen A score.'])]
  figure('K03','Three distinct evidence and dependency roles','P0','Knowledge / transformation','C2',panels,'The saved local trace separates A (actual frozen features/probability), B (post-hoc observed-geometry validation), and C (engineering/task dependencies). The displayed object is the first accepted middle-storey candidate under the saved selection rule.','The graph preserves decision provenance without retroactively attributing B to A.','Acceptance is not truth, and a dependency is not a causal thermal sensitivity.',ncols=3,selection=trace['selection'],sources=src)
 if which in (None,'K04'):
  panels=[bars('Executed query result counts',['Q1','Q2','Q3','Q4'],[dict(name=r['id'].split('_')[0],y=[r['queries'][q]['rows'] for q in ['Q1','Q2','Q3','Q4']]) for r in checks],'Result rows')]
  for query,rels in [('Q1',['usedByDecision']),('Q2',['boundedByPhysical']),('Q3',['bounds','derivedFrom']),('Q4',['dependsOn'])]:
   ex=check['queries'][query]['examples'][0];ids=[unquote(v).split('|',1)[-1] for v in ex if v.startswith('urn:')];panels.append(panel('graph',query+' / actual returned path',graph=subgraph(folder,ids,rels,8)))
  panels.append(panel('geom2d','Queried engineering model',path=core(j),z=z,case_id=j['case_id']))
  figure('K04','Executable queries over real model objects','P1','Knowledge / transformation','C2 Q1-Q4',panels,'Recorded executions of the four C2 SPARQL queries and bounded neighborhoods of their first returned rows. Exact query text, returned IDs and result counts are linked in plot data.','Knowledge relations support executable trace queries.','Q4 is a dependency path, not a measured wall-level causal effect.',ncols=3,sources=src)
 if which in (None,'K05'):
  labels=[];vals=[]
  for r in checks:
   for x in r['interventions']:labels.append(r['id'].split('_')[0]+' / '+x['relation']);vals.append([int(x['actual_failure']),int(x['restored_idf_equal'])])
  panels=[heat('All nine recorded interventions',vals,['Deleted: rejected','Restored: same IDF'],labels,fmt='{:.0f}',vmin=0,vmax=1)]
  for x in check['interventions']:
   a,b,c=x['deleted'];gg=subgraph(folder,explicit_edges=[dict(source=a,relation=b,target=c)]);panels.append(panel('graph','Deleted '+b+' / conversion rejected',graph=gg,deleted_relation=b));faces=physical(folder,[a,c]);
   if faces:panels.append(panel('surface',b+' / actual physical objects',faces=faces,roof_off=False))
  figure('K05','Engineering relations are operational constraints','P0','Knowledge / transformation','C2 deletion checks',panels,'Every recorded hostedBy, bounds and pairedWith deletion across three buildings caused a real conversion rejection; restoration reproduced the original IDF. Red dashed edges identify the actual deleted relation, with its physical objects where geometric representations exist.','These relations are used by conversion rather than decorative graph annotations.','This verifies conversion dependence, not superior structural prediction.',sources=src)
 if which in (None,'K06'):
  rr=[r for r in load(FINAL/'X3_revisions.json') if r['id']==j['id']];panels=[]
  for r in rr:
   obs=BASE/'X3'/j['id']/r['edit']/'observed.geo';panels.append(panel('geom3d',r['edit']+' / actual edited observation',path=obs if obs.exists() else j['path'],case_id=j['case_id']))
   panels.append(note(r['edit']+' / recorded state',[f'Invalidated objects: {r["invalidated_previous_objects"]}',f'Physically unchanged storeys: {r["physically_unaffected_denominator"]}',f'Full / dependency IDF equal: {r["full_dependency_idf_equal"]}',f'NoUpdate IDF equal: {r["no_update_idf_equal"]}','Scope: conservative whole-building recomputation.']))
  figure('K06','Controlled revisions and restored consistency','P1','Knowledge / transformation','X3',panels,'Three saved event types on the fixed historical model. AddDirectWall is a hypothetical controlled observation at a previously selected location; WithdrawEvidenceSupport changes B applicability without inventing a geometry change; cross-storey correspondence edits actual observation geometry.','Invalidation and recomputation restore consistent engineering outputs.','No local incremental speedup was demonstrated; unchanged geometry can coexist with knowledge-state change.',selection='All three events on the first C3 building.',sources=src+[FINAL/'X3_revisions.json'])
 if which in (None,'K07'):
  from energy_figures import task,hourly
  hist=task(j['case_id']);pub=next(r for r in load(FINAL/'C5_energy_execution.json') if r['case_id']=='public_02' and r['condition']=='original' and r['role']=='Integrated-EGKR' and r['regime']=='differential');panels=[]
  for label,t,obs,prepared,inf,gr in [('Historical',hist,j['path'],raw(j,file='prepared.json'),raw(j),folder),('Public 02',pub,pub['observation_path'],BASE/'public/public_02__original__Integrated-EGKR/structural/prepared.json',None,ROOT/pub['directory']/'graph')]:
   model=ROOT/t['directory']/'state.json';s=state(model);zz=floor(s)[0];df=hourly(t);m=df.groupby('Month')[['heating_kwh','cooling_kwh']].sum()/1000;src.append(Path(t['performance']['source_directory'])/'hourly.csv');accepted=[int(f['id'].split('_')[-1]) for f in s['faces'] if f['id'].startswith('v3_candidate_')]
   panels += [panel('geom3d',label+' / 1 observed DM',path=obs,case_id=t['case_id']),panel('candidate',label+' / 2 geometric candidates',path=obs,prepared=prepared,inference=inf,selected_ids=accepted,z=zz,case_id=t['case_id']),panel('geom3d',label+' / 3 recovered structure',path=model,case_id=t['case_id']),panel('geom2d',label+' / 4 architectural spaces',path=model,z=zz,case_id=t['case_id']),panel('graph',label+' / 5 actual RDF dependency',graph=subgraph(gr,relations=['dependsOn','bounds','hostedBy'],limit=7)),panel('geom2d',label+' / 6 thermal-zone boundaries',path=model,thermal=True,z=zz,case_id=t['case_id']),panel('idf',label+' / 7 actual IDF geometry',idf_path=ROOT/t['raw_directory']/'model.idf',case_id=t['case_id']),line(label+' / 8 actual thermal output',[dict(name=ch.title(),x=m.index.tolist(),y=m[ch+'_kwh'].tolist()) for ch in ['heating','cooling']],'Month','Thermal demand (MWh)')]
  figure('K07','Observed geometry to measured thermal output','P0','All','C1-C3 / C5',panels,'Two actual eight-stage chains, for a historical incomplete model and public_02. Geometry, candidate objects, reconstructed architecture, authoritative RDF, canonical zones, exported IDF polygons and measured monthly thermal demand are taken from saved artifacts.','The complete DM–knowledge–BEM–performance chain is evidenced by real outputs.','A successful public conversion/simulation does not establish hidden-structure accuracy. 3D layers are rasterized in vector containers.',selection='First C3 building H3 differential; public_02 original Integrated differential.',ncols=4,sources=src+[FINAL/'C5_energy_execution.json'])
