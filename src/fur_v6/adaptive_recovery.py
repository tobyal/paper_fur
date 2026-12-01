"""Explicit V5.1 function adapters: no mutation of frozen modules or globals."""
import types,copy
from collections import defaultdict
from shapely.geometry import shape,mapping,Point
from shapely.ops import unary_union
from fur.io import vertical,wall_line
from fur_v3.candidates import line,coverage
from fur_v5_1 import pipeline as inherited
from fur_v5_1 import knowledge_transaction as transactions
from fur_v5_1 import knowledge_goals as goals
from fur_v5_1.dependency_reasoner import Reasoner as BaseReasoner
from fur_v5_1.engineering import digest
from fur_v5_1.candidates import features
from fur_v2.common.geometry import line_segments
from .evidence_graph import EvidenceGraph,key,FAMILIES
from .evidence_semantics import EvidenceContext
from .constrained_reasoning import predict
from .evidence_dependency import merge_query_pool,update_evidence
from .hypothesis_reasoning import search

def typed_validation(goal,before,after,chosen,candidates,faces,engineering=None):
    old=transactions.goal_validation(goal,before,after,chosen,candidates,faces,engineering)
    if goal['type'] not in ['StructuralHypothesis','SpatialSeparation']:return old
    target=shape(goal['region']);selected=[candidates[i] for i in chosen.get('selected',[])];checks=[]
    for c in selected:
        w=line(c);a,b=w.coords[0],w.coords[-1];dx,dy=b[0]-a[0],b[1]-a[1];mid=w.interpolate(.5,normalized=True);eps=min(.05,w.length*.1);left=Point(mid.x-dy/w.length*eps,mid.y+dx/w.length*eps);right=Point(mid.x+dy/w.length*eps,mid.y-dx/w.length*eps)
        aa={s['id'] for s in after if shape(s['polygon']).covers(left)};bb={s['id'] for s in after if shape(s['polygon']).covers(right)};bounds=unary_union([shape(s['polygon']).boundary for s in after]);checks.append({'candidate':key(c),'target_coverage':coverage(w,target,.04),'boundary_coverage':coverage(w,bounds,.025),'two_sides_disconnected':bool(aa and bb and not aa&bb)})
    okay=bool(checks) and all(v['target_coverage']>=.25 and v['boundary_coverage']>=.98 and v['two_sides_disconnected'] for v in checks)
    return {'validator':'V6TargetLocatedSeparation','completed':okay,'residual':0. if okay else 1.,'checks':checks,'criterion':'specified supported separator lies on target boundary and its two sides have distinct space memberships; count increase alone is insufficient'}

class Runtime:
    def __init__(self,prepared,model,config,method):
        self.graph=EvidenceGraph(digest(prepared['normalized_faces'])[:16]);self.context=EvidenceContext(prepared['normalized_faces'],prepared['levels'],self.graph);self.model=model;self.config=config;self.prepared=prepared;self.method=method;self.active=defaultdict(lambda:{'horizontal','connection'});self.revision=defaultdict(int);self.latest={};self.updates=[]
        if method in ['V6-AllEvidence','Flat-Fusion','Without-Applicability','Without-Origin','Without-Contradiction','Without-Polarity']:
            for li in range(len(prepared['levels'])):self.active[li]=set(FAMILIES)
    def floor(self,c):return next(i for i,l in enumerate(self.prepared['levels']) if abs(l['z0']-c['z0'])<.025 and abs(l['z1']-c['z1'])<.025)
    def query_raw(self,level,faces,levels,kind,target,all_anchors=False):
        if kind!='cross':return inherited.query_raw(level,faces,levels,kind,target,all_anchors)
        region=shape(target['region']).buffer(.03);raw=[]
        for other in levels:
            if min(abs(other['z1']-level['z0']),abs(other['z0']-level['z1']))>.025:continue
            for geom in other['observed_lines']:
                for w in line_segments(shape(geom).intersection(region)):
                    if w.length<=.04:continue
                    c=features(w,level,faces,levels,['cross'])
                    valid=[e for e in self.context.evidence(c,['cross']) if e['applicable']]
                    if valid:raw.append((w,'cross',{'conditional_local_evidence':valid,'target_excluded_from_layout_test':True}))
        return raw
    def predict(self,cs,model):
        for c in cs:self.latest[key(c)]=c
        return [predict([c],model,self.context,flat=self.method=='Flat-Fusion',ablation=self.method if self.method.startswith('Without-') else None,families=self.active[self.floor(c)])[0] for c in cs]
    def search(self,l,cs,ps,goal,graph,prefix,config,budget,mode):
        if self.method=='Candidate-KG':return inherited.search(l,cs,ps,goal,graph,prefix,config,budget,mode)
        return search(l,cs,ps,goal,graph,prefix,config,budget,mode,self.context,self.model,self.method if self.method.startswith('Without-') else None,self.active[goal['floor']])
    def decide(self,graph,goal,before,proposed,selected_before,cs,result,ps,faces,config,index,policy='Transactional',outside=()):
        # Reuse exact temporary snapshot/RDF bookkeeping. Override observation
        # preservation with actual input faces, excluding uncommitted proposals.
        decision_fn=types.FunctionType(transactions.decide.__code__,{**transactions.decide.__globals__,'goal_validation':typed_validation})
        validation_fn=types.FunctionType(transactions.validate.__code__,{**transactions.validate.__globals__,'goal_validation':typed_validation})
        decision_fn=types.FunctionType(transactions.decide.__code__,{**transactions.decide.__globals__,'validate':validation_fn})
        t=decision_fn(graph,goal,before,proposed,selected_before,cs,result,ps,faces,config,index,policy,outside)
        obs=unary_union([wall_line(f) for f in self.context.faces if f['category']==0 and vertical(f) and min(v[2] for v in f['vertices'])>=goal['z0']-.025 and max(v[2] for v in f['vertices'])<=goal['z1']+.025]);old=unary_union([shape(s['polygon']).boundary for s in list(outside)+before]);new=unary_union([shape(s['polygon']).boundary for s in list(outside)+proposed]);checks=t['validation'];checks['ObservationPreservation']=coverage(obs,new)>=coverage(obs,old)-.002;checks['observation_authority']='input normalized observed faces only'
        hard=all(checks[k] for k in ['TargetRelevance','ObservationPreservation','SpatialConsistency','EngineeringConsistency','ComputationalAdmissibility']);supported=checks['EvidenceConsistency'] and result['evidence_gain_over_H0']>=config['acceptance_margin'] and result['competition_margin']>=config['competition_margin'];domain=goal['type']=='DomainCompatibility' and checks['typed_goal_validation']['completed'] and bool(goal.get('domain_changes') or len(proposed)>len(before));typed=checks['typed_goal_validation']
        t['decision']='Rollback' if not hard or not checks['EvidenceConsistency'] else 'Commit' if domain or supported and (typed['completed'] or goal['type']=='GeometricConnection' and typed['residual']<goal.get('residual',1.)-.02) else 'RetainAlternative'
        graph.set(t['id'],'decisionState',t['decision']);graph.set(t['id']+':validation','checks',checks);return t
    def applicability(self,goal,kind,diagnosis,mode):
        r=goals.applicability(goal,kind,diagnosis,mode)
        if kind=='cross' and r['Availability'] and goal['type'] in ['GeometricConnection','StructuralHypothesis','SpatialSeparation']:
            relevant=[c for c in self.latest.values() if abs(c['z0']-goal['z0'])<.025 and line(c).intersects(shape(goal['region']).buffer(.04))]
            valid=any(e['applicable'] for c in relevant for e in self.context.evidence(c,['cross']));r['Applicability']=valid;r['enabled']=bool(valid and r['Necessity']);r['Reliability']=max(r['Reliability'],.5) if valid else 0.
        return r

def run(prepared,model,config,out,method='V6-Direct'):
    rt=Runtime(prepared,model,config,method)
    class Reasoner(BaseReasoner):
        def __init__(self,graph,active,diagnoses,config,callbacks,mode,intervention):
            old=callbacks['execute'];version=callbacks['version']
            def execute(goal,kind):
                r=old(goal,kind)
                if not kind.startswith('validate_') and r.get('execution_succeeded'):
                    update=update_evidence(rt.context,list(rt.latest.values()),goal,kind,rt.active);rt.updates.append({'goal':goal['id'],'kind':kind,**update})
                    if update['changes']:rt.revision[goal['floor']]+=1
                    r.update(evidence_update=update,evidence_acquired=r.get('evidence_acquired',False) or bool(update['changes']))
                return r
            callbacks={**callbacks,'execute':execute,'version':lambda goal:digest([version(goal),rt.revision[goal['floor']]])}
            super().__init__(graph,active,diagnoses,config,callbacks,mode,intervention)
        def register_goal(self,goal):
            f=types.FunctionType(BaseReasoner.register_goal.__code__,{**BaseReasoner.register_goal.__globals__,'applicability':rt.applicability});return f(self,goal)
    environment={**inherited.run.__globals__,'KnowledgeGraph':lambda scope:rt.graph,'predict':rt.predict,'node_pool':merge_query_pool,'query_raw':rt.query_raw,'search':rt.search,'decide':rt.decide,'goal_validation':typed_validation,'Reasoner':Reasoner}
    adapted=types.FunctionType(inherited.run.__code__,environment);result=adapted(prepared,model,config,out,'RAEK-V5.1',None);result['method']=method;result['evidence_updates']=rt.updates;result['evidence_queries']=rt.context.queries;result['evidence_events']=rt.context.events;result['adapter_base']='V5.1 R1 immutable function code with explicit evidence/search/validator bindings'
    from fur.io import dump
    dump(out/'inference.json',result);rt.graph.save(out/'final_graph');return result
