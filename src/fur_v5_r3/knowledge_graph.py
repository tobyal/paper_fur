"""RDF is authoritative; JSON geometry and NetworkX are referenced computational views."""
import json, copy, hashlib
from urllib.parse import quote
from rdflib import Graph, Namespace, Literal, RDF
from .knowledge_state import STATES, VALID, KINDS

K=Namespace('https://paper-fur.example/v5/'); U=Namespace('urn:paper-fur:v5:')

class KnowledgeGraph:
    def __init__(self,scope):
        self.scope=scope;self.rdf=Graph();self.rdf.bind('raek',K);self.geometry={};self.updates=[]
    def uri(self,name):return U[quote(self.scope+'|'+str(name),safe='')]
    def node(self,name,kind='KnowledgeAssertion',state='Unresolved',**attributes):
        assert kind in KINDS and state in STATES
        uri=self.uri(name)
        if (uri,RDF.type,None) not in self.rdf:
            self.rdf.add((uri,RDF.type,K[kind]));self.rdf.add((uri,K.identifier,Literal(str(name))));self.rdf.add((uri,K.scope,Literal(self.scope)));self.rdf.add((uri,K.state,K[state]))
        for key,value in attributes.items():self.set(name,key,value)
        return name
    def set(self,name,key,value):
        self.rdf.set((self.uri(name),K[key],Literal(json.dumps(value,ensure_ascii=False,sort_keys=True),datatype=K.JSON)))
    def get(self,name,key,default=None):
        value=self.rdf.value(self.uri(name),K[key]);return json.loads(str(value)) if value is not None else default
    def state(self,name,value=None,source=None):
        previous=self.rdf.value(self.uri(name),K.state);old=str(previous).removeprefix(str(K)) if previous else None
        if value is None:return old
        assert value in STATES
        self.rdf.set((self.uri(name),K.state,K[value]))
        if old!=value:self.updates.append({'node':name,'from':old,'to':value,'source':source})
    def available(self,name):return self.state(name) in VALID
    def link(self,source,relation,target):self.rdf.add((self.uri(source),K[relation],self.uri(target)))
    def unlink(self,source,relation,target):self.rdf.remove((self.uri(source),K[relation],self.uri(target)))
    def clear_links(self,source,relation):self.rdf.remove((self.uri(source),K[relation],None))
    def name(self,uri):return str(self.rdf.value(uri,K.identifier))
    def targets(self,source,relation):return sorted(self.name(x) for x in self.rdf.objects(self.uri(source),K[relation]))
    def sources(self,target,relation):return sorted(self.name(x) for x in self.rdf.subjects(K[relation],self.uri(target)))
    def names(self,kind):return sorted(self.name(x) for x in self.rdf.subjects(RDF.type,K[kind]))
    def attach(self,name,geometry):
        version=hashlib.sha256(json.dumps(geometry,sort_keys=True).encode()).hexdigest();ref=name+'@'+version
        self.geometry[ref]=copy.deepcopy(geometry);self.set(name,'geometryRef',ref);self.set(name,'geometryVersion',version);return ref
    def geom(self,name):return copy.deepcopy(self.geometry[self.get(name,'geometryRef')])
    def invalidate(self,name,reason):
        self.node(reason,'ValidationResult','Conflicting');queue=[name];seen=set()
        while queue:
            n=queue.pop(0)
            if n in seen:continue
            seen.add(n);self.state(n,'Invalidated',reason);self.link(reason,'invalidates',n)
            # dependsOn and operation I/O are the only authoritative propagation paths.
            queue+=self.sources(n,'dependsOn')+self.sources(n,'requires')+self.targets(n,'produces')
        return sorted(seen)
    def snapshot(self):
        nodes=[];edges=[]
        for s in self.rdf.subjects(K.identifier,None):
            name=self.name(s);kind=str(self.rdf.value(s,RDF.type)).removeprefix(str(K));row={'id':name,'kind':kind,'state':self.state(name)}
            for p,o in self.rdf.predicate_objects(s):
                key=str(p).removeprefix(str(K))
                if isinstance(o,Literal) and o.datatype==K.JSON:row[key]=json.loads(str(o))
                elif (o,K.identifier,None) in self.rdf:edges.append({'source':name,'relation':key,'target':self.name(o)})
            nodes.append(row)
        return {'scope':self.scope,'nodes':sorted(nodes,key=lambda n:n['id']),'edges':sorted(edges,key=lambda e:(e['source'],e['relation'],e['target'])),'updates':self.updates}
    def save(self,folder):
        from fur.io import dump
        folder.mkdir(parents=True,exist_ok=True);self.rdf.serialize(folder/'knowledge.ttl',format='turtle');dump(folder/'geometry_registry.json',self.geometry);dump(folder/'knowledge.json',self.snapshot())

def import_engineering(graph, state):
    """Register the geometric module's result, then discard it as an authority."""
    for n in state['knowledge']['nodes']:
        name='engineering:'+n['id'];graph.node(name,'Entity','Inferred',engineeringType=n['type'],originalId=n['id'])
        graph.attach(name,{k:v for k,v in n.items() if k not in ['id','type']})
    relation_attributes={}
    for e in state['knowledge']['edges']:
        a,b='engineering:'+e['source'],'engineering:'+e['target']
        if graph.state(a) is not None and graph.state(b) is not None:
            graph.link(a,e['relation'],b);relation_attributes.setdefault(a,[]).append(e)
    for name,values in relation_attributes.items():graph.set(name,'relationAttributes',values)
    for f in state['faces']:
        name='face:'+f['id'];graph.node(name,'Entity','Inferred' if f['id'].startswith(('v3_','v2_inferred_','v5_')) else 'Observed',engineeringType='Face',originalId=f['id']);graph.attach(name,f)

def engineering_view(graph):
    """BEM input obtained exclusively by querying RDF entities and relations."""
    nodes=[];edges=[];faces=[];names={}
    for name in graph.names('Entity'):
        typ=graph.get(name,'engineeringType')
        if typ is None or not graph.available(name):continue
        if typ=='Face':faces.append(graph.geom(name));continue
        identifier=graph.get(name,'originalId');names[name]=identifier;nodes.append({'id':identifier,'type':typ,**graph.geom(name)})
    for name,identifier in names.items():
        metadata=graph.get(name,'relationAttributes',[])
        for predicate,obj in graph.rdf.predicate_objects(graph.uri(name)):
            target=graph.name(obj)
            if target not in names:continue
            relation=str(predicate).removeprefix(str(K));attributes=next(({k:v for k,v in e.items() if k not in ['source','relation','target']} for e in metadata if e['relation']==relation and e['target']==names[target]),{})
            edges.append({'source':identifier,'relation':relation,'target':names[target],**attributes})
    kg={'nodes':nodes,'edges':edges}
    from fur_v2.m6_transformation import kg_geometry
    spaces,boundaries,windows=kg_geometry(kg)
    from fur.topology import relations
    return {'faces':faces,'spaces':spaces,'boundaries':boundaries,'windows':windows,'adjacency':relations(spaces),'knowledge':kg}
