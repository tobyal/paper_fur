"""Meaningful semantic checks for graph control, epistemic state and invalidation."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import dump
from fur_v5.knowledge_graph import KnowledgeGraph
from fur_v5.operation_registry import OperationRegistry
from fur_v5.dependency_reasoner import DependencyReasoner

def check():
    calls=[];g=KnowledgeGraph('unit');reg=OperationRegistry(g)
    g.node('observed','Evidence','Observed');g.node('absent','Evidence','Unresolved');g.node('goal','KnowledgeGoal')
    reg.register('preferred',['absent'],['goal'],lambda:calls.append('preferred'),availability=1,reliability=1)
    reg.register('alternative',['observed'],['goal'],lambda:calls.append('alternative'),availability=.5,reliability=1)
    reasoner=DependencyReasoner(g,reg);assert reasoner.resolve('goal');assert calls==['alternative']
    g.state('goal','Unresolved');g.unlink('alternative','produces','goal');assert not DependencyReasoner(g,reg).resolve('goal');assert calls==['alternative']
    g.link('preferred','requires','observed');g.unlink('preferred','requires','absent');assert DependencyReasoner(g,reg).resolve('goal');assert calls==['alternative','preferred']
    for n in ['space','boundary','host','bem','unaffected']:g.node(n,'Entity','Verified')
    for a,b in [('boundary','space'),('host','boundary'),('bem','host')]:g.link(a,'dependsOn',b)
    changed=g.invalidate('space','geometry_changed');assert set(changed)=={'space','boundary','host','bem'};assert g.state('unaffected')=='Verified'
    g.node('candidate','Entity','Inferred',entityType='CandidateGeometry');g.node('assertion','KnowledgeAssertion','Unresolved');g.link('assertion','about','candidate')
    assert g.state('candidate')=='Inferred' and g.state('assertion')=='Unresolved'
    g.attach('space',{'polygon':'first'});v1=g.get('space','geometryVersion');g.attach('space',{'polygon':'second'});assert v1!=g.get('space','geometryVersion') and g.geom('space')['polygon']=='second'
    # A failed operation must try the next OR branch, not convert absence to falsehood.
    g.node('retry_goal','KnowledgeGoal');reg.register('empty',['observed'],['retry_goal'],lambda:{'_state':'Unresolved'},reliability=1)
    reg.register('successful',['observed'],['retry_goal'],lambda:{'added':[1]},reliability=.1)
    rr=DependencyReasoner(g,reg);assert rr.resolve('retry_goal');assert [x['operation'] for x in rr.records]==['empty','successful']
    g.invalidate('retry_goal','explicit_retry');assert rr.resolve('retry_goal');assert rr.records[-1]['operation']=='successful'
    # Budget stops are explicit and cannot silently execute a prerequisite-free callback.
    g.state('retry_goal','Unresolved');rr=DependencyReasoner(g,reg,budget=0);assert not rr.resolve('retry_goal') and not rr.records
    return {'status':'passed','checks':['AND preconditions','OR failure fallback','RDF dependency removal changes execution','RDF dependency replacement changes execution','transitive dependsOn invalidation','unaffected entity preservation','candidate/assertion separation','geometry version changes','operation budget enforcement']}
if __name__=='__main__':r=check();dump(ROOT/'results/v5/mechanism_checks.json',r);print(r)
