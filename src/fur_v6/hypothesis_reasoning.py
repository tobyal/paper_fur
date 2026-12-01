"""Hypothesis comparison on fixed region and unique observed-source coverage."""
import math,copy
from collections import defaultdict
import numpy as np
from shapely.geometry import shape,mapping,LineString
from shapely.ops import unary_union,linemerge
from fur_v3.candidates import line,coverage
from fur_v5_1.candidates import features
from fur_v5_1.hypotheses import search as generate_hypotheses
from fur_v5_1.cell_view import spaces
from fur_v5_1.engineering import digest
from .evidence_graph import key
from .constrained_reasoning import contribution
from .evidence_semantics import CONTEXT,scale_context,conditional_channels

def canonical_walls(candidates):
    groups=defaultdict(list)
    for c in candidates:
        g=line(c);a,b=np.asarray(g.coords)[[0,-1]];d=(b-a)/g.length
        if d[0]<0 or abs(d[0])<1e-9 and d[1]<0:d=-d
        groups[(round(c['z0'],4),round(c['z1'],4),round(float(d[0]),4),round(float(d[1]),4),round(float(d[0]*a[1]-d[1]*a[0]),3))].append(g)
    out=[]
    for (z0,z1,*_),gs in groups.items():
        merged=unary_union(gs);merged=linemerge(merged) if merged.geom_type=='MultiLineString' else merged
        for g in ([merged] if merged.geom_type=='LineString' else merged.geoms):
            if g.length>.04:out.append({'a':list(g.coords[0]),'b':list(g.coords[-1]),'z0':z0,'z1':z1,'length':g.length})
    return out

def score_structure(candidates,level,context,model,normalization,ablation=None,graph_name=None,families=None):
    cs=canonical_walls(candidates);assertions=[];background=0.;length=0.;coef=dict(zip(model['features'],model['coef']));scale=dict(zip(model['features'],model['scale']));mean=dict(zip(model['features'],model['mean']))
    intercept=model['intercept']-sum(mean[k]/scale[k]*coef[k] for k in model['features'])
    for c in cs:
        observed_level=next(l for l in context.levels if abs(l['z0']-c['z0'])<.025 and abs(l['z1']-c['z1'])<.025)
        full=features(line(c),observed_level,context.faces,context.levels,['hypothesis_structure']);n,_=context.register(full,families);assertions.append(n);length+=c['length']
        ctx={**full['features'],**scale_context(full,context.levels)}
        bg=intercept+sum(ctx[k]/scale[k]*coef[k] for k in CONTEXT if k in coef)
        background+=bg*c['length']/normalization
    evidence=context.graph.vector(assertions,normalization,ablation);original=next(l for l in context.levels if abs(l['z0']-level['z0'])<.025 and abs(l['z1']-level['z1'])<.025);logarea=math.log(max(shape(original['footprint']).area,1.));small=1/(1+math.exp(max(-30,min(30,2*(logarea-7.)))));channels=conditional_channels(evidence,{'small_scale':small});terms={k:channels[k]*coef.get(k,0.)/scale.get(k,1.) for k in channels};total=background+sum(terms.values())
    result={'score':float(total),'background':float(background),'evidence_contributions':terms,'unique_inferred_length_m':length,'normalization_m':normalization,'candidate_assertions':assertions,'topology_existence_bonus':0.,'candidate_probabilities_added_again':False}
    if graph_name:
        g=context.graph;g.node(graph_name,'StructuralHypothesis','Inferred',score=result,decisionState='Alternative');g.attach(graph_name,cs)
        for n in assertions:
            g.link(graph_name,'consistsOf',n);g.link(graph_name,'dependsOn',n)
            for group in g.targets(n,'dependsOn'):
                relation='contradictedBy' if n in g.targets(group,'contradicts') else 'supportedBy';g.link(graph_name,relation,group)
                for e in g.targets(group,'consistsOf'):
                    for observation in g.targets(e,'derivedFrom'):
                        if g.get(observation,'evidenceType')=='Observation':g.link(graph_name,'explains',observation)
    return result

def search(level,candidates,probabilities,goal,graph,prefix,config,budget,mode,context,model,ablation=None,families=None):
    result=generate_hypotheses(level,candidates,probabilities,goal,graph,prefix,config,budget,mode)
    norm=max(1.,math.sqrt(shape(level['footprint']).area));hyps=result['hypotheses']
    for h in hyps:
        h['proposal_generation_score']=h['score'];name=prefix+'structural:'+h['id'];sc=score_structure([candidates[i] for i in h['selected']],level,context,model,norm,ablation,name,families)
        h['evidence_graph_score']=sc;h['score']=-sc['score'] if h['feasible'] and h['target_relevant'] else 1e12
        if h['id']=='H0':h['score']=0.
        graph.link(name,'targets',goal['id']);v=name+':conditions';graph.node(v,'ApplicabilityCondition','Verified' if h['feasible'] else 'Conflicting',geometricallyFeasible=h['feasible'],targetRelevant=h['target_relevant']);graph.link(name,'requires',v)
        for other in hyps:
            if other is not h:graph.link(name,'conflictsWith',prefix+'structural:'+other['id'])
    ranked=sorted(hyps,key=lambda h:(h['score'],len(h['selected']),h['selected']));best=ranked[0];result.update(chosen=best,evidence_gain_over_H0=-best['score'],competition_margin=ranked[1]['score']-best['score'] if len(ranked)>1 else 0.,proposed_spaces=spaces(result['arrangement'],best['labels'],prefix.replace(':','_')) if best['selected'] else None,comparison_scale='unique source geometry / common sqrt(target area)')
    return result
