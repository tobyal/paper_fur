"""Geometry callbacks registered in the RDF AND-OR graph, scoped to one storey."""
import copy,hashlib,json
import numpy as np
from shapely.geometry import shape
from shapely.ops import unary_union
from fur.io import vertical,wall_line
from fur_v2.common.geometry import add_walls
from .cell_view import build
from fur_v3.spatial_hypotheses import partition,spaces
from fur_v3.candidates import line,coverage
from fur_v4.evidence import predict
from .knowledge_graph import KnowledgeGraph
from .operation_registry import OperationRegistry
from .dependency_reasoner import DependencyReasoner
from .geometry import diagnose,domain_check,envelope,query
from .topology_separator import discover,update_separation
from .spatial_search import optimize

class StoreyContext:
    def __init__(self,prepared,index,model,config,method='RAEK-V5',scope='building'):
        self.prefix=f'L{index}:';self.index=index;self.config=config;self.method=method;self.model=model
        self.all_levels=copy.deepcopy(prepared['levels']);self.level=self.all_levels[index];self.faces=copy.deepcopy(prepared['normalized_faces'])
        # Authoritative observed walls exclude any previously inferred envelope.
        for lev in self.all_levels:
            lev['observed_lines']=[{'type':'LineString','coordinates':list(wall_line(f).coords)} for f in self.faces if f['category']==0 and vertical(f) and min(max(v[2] for v in f['vertices']),lev['z1'])-max(min(v[2] for v in f['vertices']),lev['z0'])>.8*(lev['z1']-lev['z0'])]
        self.candidates=copy.deepcopy(prepared['candidates']);self.initial_count=len(self.candidates);self.additions=[];self.spaces=[];self.selected=[];self.probabilities=[];self.topology={'groups':[],'gaps':[]};self.hypotheses={};self.history=[];self.target_geometries=None
        self.graph=KnowledgeGraph(scope);self.registry=OperationRegistry(self.graph);self.reasoner=DependencyReasoner(self.graph,self.registry,config['operation_budget'],config['max_dependency_depth'])
        self.node('observed','Evidence','Observed');self.graph.attach(self.key('observed'),{'faces':[f['id'] for f in self.faces],'z0':self.level['z0'],'z1':self.level['z1']})
        for f in self.faces:
            if max(v[2] for v in f['vertices'])<self.level['z0']-.01 or min(v[2] for v in f['vertices'])>self.level['z1']+.01:continue
            name=self.key('observed_face:'+f['id']);self.graph.node(name,'Entity','Observed',entityType='ObservedSurface',provenance='normalized observation',source_sha256=prepared.get('input_sha256'))
            self.graph.attach(name,f);self.graph.link(self.key('observed'),'supportedBy',name)
        self.node('validity','KnowledgeGoal');self.register_core()
    def key(self,name):return self.prefix+name
    def node(self,name,kind='KnowledgeAssertion',state='Unresolved',**attrs):return self.graph.node(self.key(name),kind,state,**attrs)
    def register(self,name,requires,produces,callback,**attrs):self.registry.register(self.key(name),[self.key(n) for n in requires],[self.key(n) for n in produces],callback,**attrs)
    def register_core(self):
        from .blueprints import instantiate
        instantiate(self)
        for downstream,upstream in [('probabilities','pool'),('cells','pool'),('topology','cells'),('spaces','cells'),('boundaries','spaces'),('hosts','spaces'),('bem','boundaries'),('bem','hosts')]:
            self.node(downstream);self.node(upstream);self.graph.link(self.key(downstream),'dependsOn',self.key(upstream))
    def op_diagnose(self):
        self.diagnosis=diagnose(self.level,self.faces,self.all_levels,self.level['initial_spaces'])
        for name,value in self.diagnosis['information'].items():self.node('information:'+name,'Evidence',value['state'],diagnostic=value)
        return self.diagnosis
    def op_domain(self):
        self.level,self.domain_changes=domain_check(self.level,self.diagnosis);self.all_levels[self.index]=self.level
        self.graph.attach(self.key('domain'),self.level['footprint']);return {'changes':self.domain_changes}
    def op_envelope(self):
        added,self.envelope_records=envelope(self.level,self.faces,self.diagnosis);self.faces=add_walls(self.faces,added)
        self.level['observed_lines'] += [{'type':'LineString','coordinates':[c['a'],c['b']]} for c in added]
        return {'accepted':len(added),'records':self.envelope_records}
    def op_seed(self):
        for i in self.level['candidate_ids']:self.register_candidate(i)
        self.graph.attach(self.key('pool'),[self.candidates[i] for i in self.level['candidate_ids']]);return {'candidate_count':len(self.level['candidate_ids']),'provenance':'inherited V4 initial candidate geometry; observed-only'}
    def register_candidate(self,i):
        c=self.candidates[i];self.node(f'candidate:{i}','Entity','Inferred',entityType='CandidateGeometry');self.graph.attach(self.key(f'candidate:{i}'),c)
        self.node(f'assertion:{i}','KnowledgeAssertion','Unresolved',predicate='interior_wall_exists');self.node(f'evidence:{i}','Evidence','Observed' if i<self.initial_count else 'Supported',features=c['features'],sources=c['sources'],provenance=c.get('provenance',{}))
        self.graph.link(self.key(f'assertion:{i}'),'about',self.key(f'candidate:{i}'));self.graph.link(self.key(f'assertion:{i}'),'supportedBy',self.key(f'evidence:{i}'))
        self.graph.link(self.key(f'assertion:{i}'),'dependsOn',self.key('probabilities'))
    def op_classify(self):
        self.probabilities=predict(self.candidates,self.model)
        for i in self.level['candidate_ids']:
            c=self.candidates[i]
            if i>=self.initial_count and 'v5_cross' in c['sources']:
                similarity=c['provenance']['evidence']['similarity'];local=max(c['features']['endpoint_support'],c['features']['continuation'])
                self.probabilities[i]=max(self.probabilities[i],self.config['distant_support_weight']*similarity*local)
            self.graph.set(self.key(f'assertion:{i}'),'probability',float(self.probabilities[i]));self.graph.state(self.key(f'assertion:{i}'),'Supported' if self.probabilities[i]>=self.config['threshold'] else 'Unresolved','evidence_classifier')
            assertion=self.key(f'assertion:{i}');self.graph.clear_links(assertion,'contradictedBy')
            positive=max(c['dual_support'],c['window_support'],c['continuation_support'],c['repetition_support'])
            if positive>=.8 and self.probabilities[i]<.15:
                negative=self.key(f'classifier_conflict:{i}');self.graph.node(negative,'Evidence','Supported',probability=float(self.probabilities[i]),meaning='classifier contradicts a strong individual geometric cue')
                self.graph.link(assertion,'contradictedBy',negative);self.graph.state(assertion,'Conflicting','evidence_classifier')
        return {'candidate_count':len(self.level['candidate_ids'])}
    def op_cells(self):
        self.arrangement=build(self.level,self.candidates);self.graph.attach(self.key('cells'),self.arrangement)
        return {'cells':len(self.arrangement['cells']),'coverage_error_m2':self.arrangement['coverage_error_m2']}
    def op_topology(self):
        self.dual,self.topology=discover(self.arrangement,self.candidates,self.probabilities,self.graph,self.prefix,self.config)
        return {'groups':len(self.topology['groups']),'gaps':len(self.topology['gaps']),'cut_queries':self.topology['cut_queries']}
    def op_partition(self):
        # Read current assertion values and separator membership from RDF.
        # These are executable facts; interventions on consistsOf affect group moves.
        for i in self.level['candidate_ids']:
            assertion=self.key(f'assertion:{i}');self.probabilities[i]=self.graph.get(assertion,'probability')
            for evidence in self.graph.targets(assertion,'contradictedBy'):self.probabilities[i]=min(self.probabilities[i],self.graph.get(evidence,'probability'))
        groups=[]
        for group in self.topology['groups']:
            ids=[int(n.rsplit(':',1)[-1]) for n in self.graph.targets(group['id'],'consistsOf')]
            groups.append({**group,'candidate_ids':ids})
        clean_support=self.diagnosis['information']['spatial']['coverage']>.995 and not self.diagnosis['information']['wall']['dangling_endpoints'] and not self.diagnosis['information']['opening']['unhosted']
        mode='independent' if self.method=='Independent-Selection' or (clean_support and self.config['adaptive_selection']) else 'topology' if self.method not in ['Without-Topology','Dependency-Reasoning','Adaptive-Operations','Fixed-pool-GEKR'] else 'joint'
        chosen,self.hypotheses=optimize(self.arrangement,self.candidates,self.probabilities,groups,self.config,mode)
        self.selected=chosen['selected'];self.spaces=spaces(self.arrangement,chosen['labels'],f'v5_{self.index}')
        if self.topology.get('edges'):update_separation(self.graph,self.prefix,self.arrangement,self.selected)
        self.graph.attach(self.key('spaces'),self.spaces)
        for space in self.spaces:
            name=self.key('space:'+space['id']);self.graph.node(name,'Entity','Inferred',entityType='SpaceGeometry');self.graph.state(name,'Inferred','partition');self.graph.attach(name,space);self.graph.link(name,'dependsOn',self.key('spaces'))
        for i in self.level['candidate_ids']:
            assertion=self.key(f'assertion:{i}');self.graph.state(assertion,'Inferred' if i in self.selected else 'Conflicting' if self.graph.targets(assertion,'contradictedBy') else 'Unresolved','partition')
        return {'selected':self.selected,'spaces':len(self.spaces),'mode':mode,'hypotheses':self.hypotheses['evaluated_hypotheses']}
    def op_boundaries(self):
        from fur.simulation import make_surfaces
        self.boundaries=make_surfaces(self.spaces);by={b['name']:b for b in self.boundaries}
        self.pairing_failures=[b['name'] for b in self.boundaries if b['outside']=='Surface' and (b['outside_object'] not in by or by[b['outside_object']]['outside_object']!=b['name'])]
        self.graph.attach(self.key('boundaries'),self.boundaries)
        for boundary in self.boundaries:
            name=self.key('boundary:'+boundary['name']);self.graph.node(name,'Entity','Inferred',entityType='BoundaryGeometry');self.graph.state(name,'Inferred','boundary_rebuild');self.graph.attach(name,boundary);self.graph.link(name,'dependsOn',self.key('boundaries'))
        return {'boundaries':len(self.boundaries),'pairing_failures':self.pairing_failures,'scope':'within-storey geometry; cross-storey pairing checked by final whole-building engineering operation'}
    def op_hosts(self):
        bounds=unary_union([shape(s['polygon']).boundary for s in self.spaces]);records=[]
        for f in self.faces:
            if f['category']==1 and vertical(f) and self.level['z0']<np.mean(np.asarray(f['vertices'])[:,2])<self.level['z1']:records.append({'opening':f['id'],'coverage':coverage(wall_line(f),bounds)})
        self.graph.attach(self.key('hosts'),records);return {'host_queries':len(records),'unresolved':sum(r['coverage']<.9 for r in records)}
    def op_validate(self):
        pp=partition(self.arrangement,self.selected);bounds=unary_union([shape(s['polygon']).boundary for s in self.spaces]);unhosted=[]
        for f in self.faces:
            if f['category']==1 and vertical(f) and self.level['z0']<np.mean(np.asarray(f['vertices'])[:,2])<self.level['z1'] and coverage(wall_line(f),bounds)<.9:unhosted.append(f['id'])
        overlap=sum(shape(a['polygon']).intersection(shape(b['polygon'])).area for i,a in enumerate(self.spaces) for b in self.spaces[i+1:])
        self.validation={'dangling_length':pp['dangling_length'],'unhosted_openings':unhosted,'space_overlap_m2':overlap,'empty':not self.spaces,'topology_gaps':len(self.topology['gaps'])}
        self.validation['conflicting_assertions']=[i for i in self.level['candidate_ids'] if self.graph.targets(self.key(f'assertion:{i}'),'contradictedBy')]
        state='Conflicting' if not self.spaces or overlap>1e-5 else 'Verified'
        self.node('validation_result','ValidationResult',state,**self.validation);self.graph.link(self.key('validation_result'),'resolves',self.key('validity'))
        return {**self.validation,'_state':state}
    def availability(self,kind):
        d=self.diagnosis['information']
        if kind=='horizontal':return min(1,d['horizontal']['seam_length']/max(1,sum(c['length'] for c in self.candidates if c['id'] in self.level['candidate_ids'])))
        if kind=='cross':return d['cross_storey']['layout_similarity']
        if kind=='continuity':return min(1,len(d['wall']['dangling_endpoints'])/2)
        if kind=='opening':return min(1,len(d['opening']['unhosted']))
        return max([x['importance'] for x in self.topology['gaps']],default=0)
    def acquire(self,kind):
        if self.reasoner.budget-self.reasoner.spent<12:
            return {'added':[],'source':kind,'reason':'reserve downstream recomputation budget','_state':'Unresolved'}
        focus=sorted({i for g in self.topology['gaps'] for i in g['candidate_ids']}) if kind=='topology' else None
        result=query(self,kind,focus);self.additions.append(result)
        for i in result['added']:self.register_candidate(i)
        if result['added']:
            self.graph.attach(self.key('pool'),[self.candidates[i] for i in self.level['candidate_ids']]);self.graph.invalidate(self.key('pool'),self.key('update:'+str(len(self.additions))));self.graph.state(self.key('pool'),'Inferred','candidate_acquisition')
        return {**result,'_state':'Supported' if result['added'] else 'Unresolved'}
    def op_cross(self):return self.acquire('cross')
    def op_continuity(self):return self.acquire('continuity')
    def op_horizontal(self):return self.acquire('horizontal')
    def op_opening(self):return self.acquire('opening')
    def op_gap(self):return self.acquire('topology')
    def recovery_goal(self,name,kinds,importance=1):
        self.node(name,'KnowledgeGoal',targetType='AcquireCandidateEvidence',importance=importance)
        for kind in kinds:
            estimate=self.config.get('operation_estimates',{}).get(kind,{'cost':1,'reliability':.5})
            self.register(name+':'+kind,['diagnosis','pool'],[name],getattr(self,'op_'+('gap' if kind=='topology' else kind)),cost=estimate['cost'],availability=self.availability(kind),reliability=estimate['reliability'],importance=importance,blueprint='separator_recovery' if kind=='topology' else 'internal_structure')
        return self.key(name)
    def state_signature(self):return hashlib.sha256(json.dumps({'pool':[self.candidates[i] for i in self.level['candidate_ids']],'selected':self.selected},sort_keys=True).encode()).hexdigest()
