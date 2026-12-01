"""Integer-certified separators are hypotheses, never wall-existence evidence."""
import math,copy
from collections import defaultdict
import numpy as np
import networkx as nx
from shapely.geometry import shape,mapping,LineString
from shapely.ops import unary_union
from fur_v3.candidates import line,coverage
from fur_v5_r3.topology_separator import CAPACITY_SCALE
from .cell_view import build,partition,spaces

def separators(arr,candidates,probabilities,goal,graph,prefix,config):
    dual=nx.Graph();dual.add_nodes_from(range(len(arr['cells'])));target=shape(goal['region']);records=[];seeds=[]
    for i,geometry in enumerate(arr['cells']):
        name=prefix+'cell:'+str(i);graph.node(name,'Entity','Inferred',entityType='AtomicCell',topologyState='ComputationalCell');graph.attach(name,geometry);dual.nodes[i]['knowledge_id']=name
    anchors=[shape(e['geometry']) for e in arr['edges'] if e['observed'] and shape(e['geometry']).distance(target)<.04]
    for index,e in enumerate(arr['edges']):
        if e['observed']:continue
        g=shape(e['geometry']);ids=e['candidate_ids'];eligible=[i for i in ids if probabilities[i]>=.1]
        proof=None;capacity=1e9
        if eligible:
            best=max(eligible,key=lambda i:probabilities[i]);capacity=e['length']*(-math.log(max(probabilities[best],1e-9))+.04);proof={'candidate':best}
        elif not ids:
            a,b=np.array(g.coords)[[0,-1]];direction=(b-a)/max(g.length,1e-9)
            for w in anchors:
                u,v=np.array(w.coords)[[0,-1]];d=(v-u)/max(w.length,1e-9)
                if abs(direction@d)>.999 and abs(float(d[0]*(a-u)[1]-d[1]*(a-u)[0]))<.025 and w.distance(g)<config['gap_distance']:
                    capacity=e['length']*2.;proof={'anchor':mapping(w),'kind':'observed_target_related_anchor'};break
        units=max(1,int(round(capacity*CAPACITY_SCALE)));row={**e,'index':index,'capacity_units':units,'support':proof};records.append(row)
        edge=prefix+'dual_edge:'+str(index);graph.node(edge,'TopologicalStructure','Inferred',capacityUnits=units,topologyState='PotentialConnection');graph.attach(edge,e['geometry'])
        graph.link(edge,'connects',prefix+'cell:'+str(e['a']));graph.link(edge,'connects',prefix+'cell:'+str(e['b']))
        a,b=e['a'],e['b']
        if dual.has_edge(a,b):dual[a][b]['capacity']+=units;dual[a][b]['records'].append(row)
        else:dual.add_edge(a,b,capacity=units,records=[row])
        # Actual target-related observation is required; classifier confidence
        # alone neither seeds a cut nor provides an anchor for a virtual gap.
        strength=max([max(candidates[i]['features']['dual_seam'],candidates[i]['features']['actual_continuity'],
            candidates[i]['features']['cross_reliable'],candidates[i]['features']['opening_support']) for i in ids],default=0.)
        if config.get('topology_seed_source')=='probability':
            strength=max([probabilities[i] for i in ids],default=0.)
            if ids and strength>=.55:seeds.append((strength,a,b,index))
        elif ids and strength>=config['topology_seed_support'] and coverage(g,target,.04)>.2:seeds.append((strength,a,b,index))
    groups=[];gaps=[];seen=set()
    for strength,a,b,index in sorted(seeds,reverse=True)[:config['cut_budget']]:
        if not nx.has_path(dual,a,b):continue
        value,(left,right)=nx.minimum_cut(dual,a,b,capacity='capacity')
        cut=[r for u in left for v in dual.neighbors(u) if v in right for r in dual[u][v]['records']]
        assert isinstance(value,int) and sum(r['capacity_units'] for r in cut)==value
        if value>=100_000_000*CAPACITY_SCALE:continue
        assert all(r['support'] is not None for r in cut)
        ids=sorted({r['support']['candidate'] for r in cut if 'candidate' in r['support']});missing=[r for r in cut if 'candidate' not in r['support']]
        key=(tuple(ids),tuple(r['index'] for r in missing))
        if key in seen or not ids:continue
        seen.add(key);name=prefix+'separator:'+str(len(groups));area=sum(arr['areas'][i] for i in left);total=sum(arr['areas']);impact=2*min(area,total-area)/max(total,1e-9)
        group={'id':name,'candidate_ids':ids,'missing_edges':[r['index'] for r in missing],'cut_capacity_units':value,
            'reconstructed_cut_capacity_units':sum(r['capacity_units'] for r in cut),'capacity_scale':CAPACITY_SCALE,'topological_impact':impact,
            'seed_observation_strength':strength,'separates':len(set(partition(arr,ids)['labels']))>len(set(partition(arr,[])['labels']))}
        groups.append(group);graph.node(name,'TopologicalStructure','Inferred',topologyState='PotentialSeparator',decisionState='Alternative',**group)
        graph.link(name,'targets',goal['id'])
        graph.link(name,'separates',prefix+'cell:'+str(a));graph.link(name,'separates',prefix+'cell:'+str(b))
        for r in cut:graph.link(name,'dependsOn',prefix+'dual_edge:'+str(r['index']))
        for i in ids:graph.link(name,'consistsOf',prefix+'candidate:'+str(i))
        for r in missing:
            gapid=prefix+'gap:'+str(len(gaps));graph.node(gapid,'KnowledgeGoal','Unresolved',goalType='SpatialSeparation',topologyState='IncompleteSeparator',evidence=r['support']);graph.attach(gapid,r['geometry']);graph.link(name,'dependsOn',gapid)
            gaps.append({'id':gapid,'geometry':r['geometry'],'evidence':r['support'],'separator':name,'importance':impact})
    return {'groups':groups,'gaps':gaps,'cut_queries':min(len(seeds),config['cut_budget']),'dual_nodes':len(dual),'dual_edges':len(dual.edges),
        'interpretation':'integer-certified feasible separator; no existence-probability bonus'}

def correlation_score(ids,candidates,probabilities):
    groups=defaultdict(list)
    for i in ids:
        c=candidates[i];a,b=np.array(c['a']),np.array(c['b']);d=(b-a)/max(c['length'],1e-9)
        if d[0]<0 or abs(d[0])<1e-9 and d[1]<0:d=-d
        offset=float(d[0]*a[1]-d[1]*a[0]);key=(round(float(d[0]),3),round(float(d[1]),3),round(offset,2))
        groups[key].append(i)
    terms=[]
    for key,indices in groups.items():
        lengths=np.array([candidates[i]['length'] for i in indices]);logits=np.array([math.log(max(probabilities[i],1e-6)/max(1-probabilities[i],1e-6)) for i in indices])
        length=unary_union([line(candidates[i]) for i in indices]).length
        terms.append({'collinear_group':list(key),'candidates':indices,'unique_length_m':length,
            'evidence_cost':-float(np.average(np.clip(logits,-6,6),weights=lengths))*min(3.,math.sqrt(length))})
    return sum(t['evidence_cost'] for t in terms),terms

def search(level,candidates,probabilities,goal,graph,prefix,config,budget,mode='Full'):
    arr=build(level,candidates);topology={'groups':[],'gaps':[],'cut_queries':0}
    if mode not in ['Without-Topology','Independent-Selection','Fixed-pool-Joint']:
        topology=separators(arr,candidates,probabilities,goal,graph,prefix,config)
    ids=arr['candidate_ids'];hypotheses={}
    def evaluate(selection):
        key=tuple(sorted(selection))
        if key in hypotheses:return hypotheses[key]
        if len(hypotheses)>=max(1,budget):return None
        part=partition(arr,key);cost,groups=correlation_score(key,candidates,probabilities)
        lengths=sum(g['unique_length_m'] for g in groups);preservation=config['preservation_weight']*part['preservation_splits']
        relevant=all(coverage(line(candidates[i]),shape(goal['region']),.04)>=config['minimum_target_overlap'] for i in key)
        feasible=part['auxiliary_cut_length']<1e-5 and (not key or min(part['areas'].values(),default=0)>=config['minimum_space_area'])
        if key and goal['type'] in ['StructuralHypothesis','SpatialSeparation']:
            feasible=feasible and part['dangling_length']<.05 and len(part['areas'])>len(partition(arr,[])['areas'])
        score=cost+config['modification_weight']*lengths+preservation
        if not feasible or (mode not in ['Independent-Selection','Topology-guided-Acquisition'] and not relevant):score=1e12
        r={'id':'H0' if not key else 'H'+str(len(hypotheses)),'selected':list(key),'score':float(score),'evidence_cost':float(cost),
            'correlation_groups':groups,'modification_cost':config['modification_weight']*lengths,'preservation_cost':preservation,
            'feasible':feasible,'target_relevant':relevant,'space_count':len(part['areas']),'labels':part['labels'],
            'dangling_length':part['dangling_length'],'realized':part['realized'],'topological_impact_used_in_existence_score':False}
        if not key:r['score']=0.;r['id']='H0'
        hypotheses[key]=r;return r
    evaluate([]) # Always an actual scored competitor, including independent selection.
    selected={i for i in ids if probabilities[i]>=config['evidence_threshold']}
    evaluate(selected)
    if mode!='Independent-Selection':
        for threshold in [.5,.7,.9]:evaluate({i for i in ids if probabilities[i]>=threshold})
        for group in topology['groups']:evaluate(set(group['candidate_ids']));evaluate(selected|set(group['candidate_ids']))
        for group in arr['closure_groups']:evaluate(set(group['candidate_ids']))
        for iteration in range(config['search_rounds']):
            for h in sorted(hypotheses.values(),key=lambda h:h['score'])[:config['beam_width']]:
                for i in sorted(ids,key=lambda i:abs(probabilities[i]-.5)):
                    evaluate(set(h['selected'])^{i})
                    if len(hypotheses)>=budget:break
                if len(hypotheses)>=budget:break
            if len(hypotheses)>=budget:break
    ranked=sorted(hypotheses.values(),key=lambda h:(h['score'],len(h['selected']),h['selected']));best=ranked[0]
    gain=-best['score'];margin=ranked[1]['score']-best['score'] if len(ranked)>1 else 0.
    # H0 is returned as formal unchanged geometry by the caller, not regenerated
    # through an arrangement with a different auxiliary-line inventory.
    proposed=spaces(arr,best['labels'],prefix.replace(':','_')) if best['selected'] else None
    return {'arrangement':arr,'topology':topology,'hypotheses':list(hypotheses.values()),'chosen':best,'proposed_spaces':proposed,
        'evidence_gain_over_H0':gain,'competition_margin':margin,'evaluated_hypotheses':len(hypotheses),'budget':budget}
