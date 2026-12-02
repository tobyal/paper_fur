"""Connected directed views of authoritative RDF; no synthetic semantic edges."""
from data import *
from urllib.parse import quote,unquote
from rdflib import Graph,Namespace
import networkx as nx
import subprocess,shlex
K=Namespace('https://paper-fur.example/v5/');U=Namespace('urn:paper-fur:v5:')
def dtype(n):
 if n.get('evidenceType')=='Observation':return 'Observation'
 return n.get('engineeringType',n.get('entityType',n['kind']))
@lru_cache(maxsize=16)
def rdf(p):return Graph().parse(p,format='turtle')
def subgraph(folder,seeds=None,relations=None,limit=16,explicit_edges=None):
 folder=path(folder);g=load(folder/'knowledge.json');ns={n['id']:n for n in g['nodes']};edges=g['edges'];net=nx.Graph();net.add_edges_from((e['source'],e['target']) for e in edges)
 if explicit_edges:seeds=list(dict.fromkeys(v for e in explicit_edges for v in [e['source'],e['target']]))
 seeds=seeds or [next(n['id'] for n in g['nodes'] if n['id'].startswith('task:'))]
 chosen={seeds[0]};unreachable=[]
 for seed in seeds[1:]:
  if seed not in net or not nx.has_path(net,seeds[0],seed):unreachable.append(seed);continue
  route=min((nx.shortest_path(net,n,seed) for n in chosen),key=len)
  if len(chosen|set(route))<=limit:chosen.update(route)
 if explicit_edges is None:
  for e in edges:
   if relations and e['relation'] not in relations:continue
   if (e['source'] in chosen or e['target'] in chosen) and len(chosen|{e['source'],e['target']})<=limit:chosen.update([e['source'],e['target']])
 ee=[e for e in edges if e['source'] in chosen and e['target'] in chosen];nn=[dict(ns[n]) for n in sorted(chosen)];rr=rdf(str(folder/'knowledge.ttl'));uri=lambda n:U[quote(g['scope']+'|'+n,safe='')]
 for n in nn:n['full_uri']=str(uri(n['id']))
 assert all((uri(e['source']),K[e['relation']],uri(e['target'])) in rr for e in ee)
 assert nx.is_connected(net.subgraph(chosen)) if len(chosen)>1 else True
 return dict(nodes=nn,edges=ee,graph_path=rel(folder/'knowledge.json'),rdf_path=rel(folder/'knowledge.ttl'),geometry_registry=rel(folder/'geometry_registry.json'),rdf_verified=True,connected=True,omitted_unreachable_seeds=unreachable,layout='Graphviz dot; each identity appears once')
def repair_graph(old,limit=14):
 seeds=[n['id'] for n in old['nodes']];return subgraph(Path(old['graph_path']).parent,seeds,limit=max(limit,len(seeds)+4),explicit_edges=old['edges'])
def legacy_draw_graph(ax,p):
 gg=p['graph'];SOURCES.update(gg[k] for k in ['graph_path','rdf_path','geometry_registry'] if k in gg);nn={n['id']:n for n in gg['nodes']};idx={n:'n'+str(i) for i,n in enumerate(nn)};short={'KnowledgeAssertion':'Assertion','EvidenceAssertion':'Evidence','EvidenceGroup':'Validation group','ApplicabilityCondition':'Applicability','EvidenceValidation':'Validation','ArchitecturalSpace':'Arch. space','SharedInterface':'Interface','KnowledgeGoal':'Task','EvidenceOrigin':'Origin'}
 labels={n:short.get(dtype(v),dtype(v))+'\n'+str(i+1) for i,(n,v) in enumerate(nn.items())}
 dot='digraph G { graph [rankdir=LR, nodesep=.35, ranksep=.9]; node [shape=box, fontsize=12, margin=".10,.08"]; '
 for n in nn:dot+=idx[n]+' [label='+json.dumps(labels[n])+'];'
 for e in gg['edges']:dot+=idx[e['source']]+' -> '+idx[e['target']]+' [label='+json.dumps(e['relation'])+', fontsize=10];'
 result=subprocess.run(['dot','-Tplain'],input=dot+'}',text=True,capture_output=True,check=True).stdout;pos={};edgepaths=[]
 for row in result.splitlines():
  a=shlex.split(row)
  if a and a[0]=='node':pos[a[1]]=tuple(map(float,a[2:6]))
  elif a and a[0]=='edge':
   count=int(a[3]);coords=np.array(list(map(float,a[4:4+2*count]))).reshape(-1,2);tail=a[4+2*count:];edgepaths.append((a[1],a[2],coords,tail))
 colors={'Entity':'#dfede9','KnowledgeAssertion':'#f4debb','EvidenceAssertion':'#dfe6f4','EvidenceGroup':'#e8dfee','KnowledgeGoal':'#e4d7ee','ApplicabilityCondition':'#f0e4d0'}
 for u,v,coords,tail in edgepaths:
  relname=tail[0] if len(tail)>=5 else '';c='#ba5849' if relname==p.get('deleted_relation') else '#71828a';ls='--' if relname==p.get('deleted_relation') else '-';ax.plot(coords[:,0],coords[:,1],c=c,lw=.8,ls=ls);ax.annotate('',coords[-1],coords[-2],arrowprops=dict(arrowstyle='-|>',color=c,lw=.8,mutation_scale=9))
  if len(tail)>=5:ax.text(float(tail[1]),float(tail[2]),relname,ha='center',va='center',fontsize=6.7,color=c,bbox=dict(fc='white',ec='none',pad=.25))
 for n,v in nn.items():
  x,y,w,h=pos[idx[n]];kind=v['kind'];c=colors.get(dtype(v),colors.get(kind,'#e6edf0'));box='round,pad=.3' if kind=='Entity' else 'square,pad=.3';ax.text(x,y,labels[n],ha='center',va='center',fontsize=7.2,bbox=dict(boxstyle=box,fc=c,ec='#6e818c',lw=.7))
 xs=[x[0] for x in pos.values()];ys=[x[1] for x in pos.values()];ax.set_xlim(min(xs)-.85,max(xs)+.85);ax.set_ylim(min(ys)-.6,max(ys)+.6);ax.axis('off')
def dot_source(p):
 gg=p['graph'];nn=gg['nodes'];idx={n['id']:'n'+str(i) for i,n in enumerate(nn)};short={'KnowledgeAssertion':'Assertion','EvidenceAssertion':'Evidence','EvidenceGroup':'Validation group','ApplicabilityCondition':'Applicability','EvidenceValidation':'Validation','ArchitecturalSpace':'Arch. space','SharedInterface':'Shared interface','KnowledgeGoal':'Task','EvidenceOrigin':'Origin'}
 colors={'Entity':'#dfede9','KnowledgeAssertion':'#f4debb','EvidenceAssertion':'#dfe6f4','EvidenceGroup':'#e8dfee','KnowledgeGoal':'#e4d7ee','ApplicabilityCondition':'#f0e4d0','Building':'#dededb','Storey':'#ece9dd','ArchitecturalSpace':'#d8ead3','Space':'#d7eee9','Window':'#cce9f4','Boundary':'#f5dfc8','SharedInterface':'#edd4df','ObservedWall':'#ccd5dd','InferredWall':'#bedde9','Face':'#d8d6cd'}
 dot='digraph G { graph [rankdir=TB, nodesep=.36, ranksep=.55, bgcolor="white", pad=.15, dpi=300]; node [fontname="DejaVu Sans", fontsize=11, margin=".12,.08", color="#6e818c", style=filled]; edge [fontname="DejaVu Sans", fontsize=9, color="#71828a", fontcolor="#465a66", arrowsize=.7];'
 for i,n in enumerate(nn):
  typ=dtype(n);label=short.get(typ,typ)+(' ('+n['evidenceRole']+')' if n.get('evidenceRole') else '')+'\n'+str(i+1);color=n.get('display_color',colors.get(typ,colors.get(n['kind'],'#e6edf0')));label+= '\nInvalidated' if n.get('state')=='Invalidated' else '';shape='box' if n['kind']=='Entity' else 'ellipse' if typ in ['KnowledgeAssertion','EvidenceAssertion'] else 'hexagon';dot+=idx[n['id']]+' [label='+json.dumps(label)+',shape='+shape+',fillcolor='+json.dumps(color)+'];'
 groups={}
 for e in gg['edges']:groups.setdefault((e['source'],e['target']),[]).append(e['relation'])
 grouped=[]
 for (a,b),rels in groups.items():
  deleted=p.get('deleted_edge')
  if deleted is not None and deleted[0]==a and deleted[2]==b and deleted[1] in rels and len(rels)>1:
   grouped.extend([(a,b,[r for r in rels if r!=deleted[1]]),(a,b,[deleted[1]])])
  else:grouped.append((a,b,rels))
 for a,b,rels in grouped:
  deleted=p.get('deleted_edge');removed=deleted is not None and deleted[0]==a and deleted[2]==b and deleted[1] in rels
  if deleted is None:removed=bool(p.get('deleted_relation') in rels)
  labels=[r+(' [removed]' if removed and (deleted is None or r==deleted[1]) else '') for r in rels]
  if groups.get((b,a))==rels and a>b and deleted is None:labels=[]
  extra=',style=dashed,color="#ba5849",fontcolor="#ba5849"' if removed else '';dot+=idx[a]+' -> '+idx[b]+' [label='+json.dumps('\n'.join(labels))+extra+'];'
 return dot+'}'
@lru_cache(maxsize=120)
def graph_png(dot):
 from PIL import Image
 from io import BytesIO
 return np.asarray(Image.open(BytesIO(subprocess.run(['dot','-Tpng'],input=dot.encode(),capture_output=True,check=True).stdout)).convert('RGB'))
def draw_graph(ax,p):
 gg=p['graph'];SOURCES.update(gg[k] for k in ['graph_path','rdf_path','geometry_registry'] if k in gg);ax.imshow(graph_png(dot_source(p)));ax.axis('off')
def export_graph(p,dest):
 dot=dot_source(p);data=subprocess.run(['dot','-T'+dest.suffix[1:]],input=dot.encode(),capture_output=True,check=True).stdout;dest.write_bytes(data)
def physical(folder,node_ids):
 g=load(path(folder)/'knowledge.json');reg=load(path(folder)/'geometry_registry.json');ns={n['id']:n for n in g['nodes']};faces=[]
 for index,name in enumerate(node_ids):
  v=reg.get(ns[name].get('geometryRef'),{})
  if all(k in v for k in ['a','b','z0','z1']):v={**v,'vertices':[[*v['a'],v['z0']],[*v['b'],v['z0']],[*v['b'],v['z1']],[*v['a'],v['z1']]]}
  if 'vertices' in v:
   a=np.array(v['vertices']);faces.append(dict(id=name,display_index=index+1,category=int('Window' in name),vertices=v['vertices'],holes=v.get('holes',{}),normal=[0,0,1] if np.ptp(a[:,2])<.015 else [1,0,0]))
 return faces
