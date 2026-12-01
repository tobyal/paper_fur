"""E2 interventions, E4 fixed geometry, E5 fixed hypothesis comparisons.

Truth is accessed only by metric evaluation, never by evidence construction.
Controlled interventions use evidence extracted from recorded observations.
"""
import argparse,copy,math,collections
import numpy as np
from shapely.geometry import shape,LineString,mapping
from common import ROOT,load,dump,digest,run_workers,write_csv
from fur.io import read_geo
from fur.topology import relations
from fur_v3.candidates import line
from fur_v3.evaluation import measure
from fur_v2.common.geometry import add_walls
from fur_v5_1.candidates import features
from fur_v5_1.evidence import predict as frozen_predict
from fur_v5_1.cell_view import build,partition,spaces
from fur_v5_1.hypotheses import search,correlation_score
from fur_v5_1.knowledge_goals import make,register
from fur_v6.evidence_graph import EvidenceGraph,key,FAMILIES
from fur_v6.evidence_semantics import EvidenceContext,scale_context,conditional_channels
from fur_v6.constrained_reasoning import predict,probabilities,contribution
from fur_v6.hypothesis_reasoning import score_structure

def evaluated(j,p,cs,ids,ss):
    r=measure({'spaces':ss,'adjacency':relations(ss),'faces':add_walls(p['normalized_faces'],[cs[i] for i in ids])},read_geo(ROOT/j['path']),read_geo(ROOT/j['clean']),load(ROOT/j['reference']));r.pop('matching',None);return r

def interventions():
    model=load(ROOT/'configs/v6/kg_evidence_model.json');jobs=load(ROOT/'configs/v5_1/identifiability_inputs.json');rows=[];checks=[]
    for case in sorted({j['case_id'] for j in jobs}):
        js=[j for j in jobs if j['case_id']==case and j['variant']=='partitioned'];stage1=load(ROOT/next(j['preparation'] for j in js if j['stage']==1));l=stage1['levels'][0];foot=shape(l['footprint']);interior=[shape(w) for w in l['observed_lines'] if shape(w).intersection(foot.boundary.buffer(.03)).length<shape(w).length*.5];anchor=max(interior,key=lambda g:g.length);x=anchor.coords[0][0];_,y0,_,y1=foot.bounds;fixed=LineString([(x,y0+(y1-y0)*.2),(x,y0+(y1-y0)*.8)])
        for j in js:
            p=load(ROOT/j['preparation']);context=EvidenceContext(p['normalized_faces'],p['levels']);c=features(fixed,p['levels'][0],context.faces,context.levels,['controlled_fixed_target']);v=context.candidate_features(c);prob=predict([c],model,context)[0];out=ROOT/'experiments/v6/interventions'/case/f'stage_{j["stage"]}';context.graph.save(out)
            rows.append({'case_id':case,'stage':j['stage'],'condition':j['condition'],'candidate_geometry_sha256':key(c),'confidence':prob,'frozen_v51_confidence':frozen_predict([c],load(ROOT/'configs/v5_1/evidence_model.json'))[0],'features':v,'contribution':contribution(v,model),'counts':dict(collections.Counter(r['family'] for r in context.evidence(c) if r['applicable'])),'actual_observation_sha256':digest(p['normalized_faces']),'new_external_observation':j['stage']>0})
            if j['stage']!=3:continue
            copied=[{**copy.deepcopy(f),'id':'duplicate:'+str(f['id'])} for f in p['normalized_faces']];duplicate_context=EvidenceContext(p['normalized_faces']+copied,p['levels']);duplicate_p=predict([c],model,duplicate_context)[0];checks.append({'case_id':case,'test':'duplicate_observation_identifiers','before':prob,'after':duplicate_p,'passed':abs(prob-duplicate_p)<1e-10})
            # Exact intervention: keep all context and geometry fixed and vary
            # only one RDF evidence family, extracted from the same observations.
            records=context.evidence(c);positives=[r for r in records if r['applicable'] and r['polarity']>0];g=EvidenceGraph(case+':intervention');n=g.assertion(c);ctx={**c['features'],**scale_context(c,p['levels'])}
            def score():return probabilities([{**ctx,**conditional_channels(g.vector([n],c['length']),ctx)}],model)[0]
            before=score();g.merge(c,positives);supported=score();g.merge(c,positives);duplicated=score();duplicate_records=[{**r,'origin':r['origin']+':duplicated_id'} for r in positives];g.merge(c,duplicate_records);alias_duplicate=score()
            checks.append({'case_id':case,'test':'valid_support_and_duplicate','before':before,'supported':supported,'duplicate':duplicated,'alias_duplicate':alias_duplicate,'passed':supported>=before-1e-12 and abs(duplicated-supported)<1e-12 and abs(alias_duplicate-supported)<1e-12})
            e=next(r for r in positives if r['family']=='cross');eid=next(r['evidence_node'] for r in g.records([n]) if r['family']=='cross');condition=g.targets(eid,'applicableWhen')[0];pre=score();affected=g.change_condition(condition,False);post=score();checks.append({'case_id':case,'test':'applicability_invalidation','before':pre,'after':post,'affected':affected,'passed':post<=pre+1e-12 and n in affected})
            # Remove all duplicated aliases of this physical observation, using
            # graph dependencies rather than rebuilding the feature dictionary.
            obs=e['observations'][0];pre=score();invalidated=g.invalidate(obs,'remove_observation');post=score();checks.append({'case_id':case,'test':'source_removal','before':pre,'after':post,'affected_count':len(invalidated),'wall_invalidated':n in invalidated,'passed':post<=pre+1e-12 and n in invalidated})
            # Actual synthetic observed aperture crosses the target transversely.
            mid=fixed.interpolate(.5,normalized=True);ap={'id':'controlled_transverse_aperture','category':1,'normal':[0,1,0],'vertices':[[mid.x-1,mid.y,.5],[mid.x+1,mid.y,.5],[mid.x+1,mid.y,2.5],[mid.x-1,mid.y,2.5]],'holes':{}}
            cc=EvidenceContext(p['normalized_faces']+[ap],p['levels']);conflict=[r for r in cc.evidence(c) if r['family']=='conflict'];gg=EvidenceGraph(case+':conflict');nn,_=gg.merge(c,positives)
            def cp():return probabilities([{**ctx,**conditional_channels(gg.vector([nn],c['length']),ctx)}],model)[0]
            pre=cp();gg.merge(c,conflict);post=cp();checks.append({'case_id':case,'test':'actual_controlled_aperture_conflict','before':pre,'after':post,'conflict_records':len(conflict),'passed':bool(conflict) and post<=pre+1e-12,'strict_decrease':post<pre-1e-12,'fixture':ap})
            s1=score_structure([c],p['levels'][0],context,model,math.sqrt(foot.area))['score'];mid=fixed.interpolate(.5,normalized=True);pieces=[features(w,p['levels'][0],context.faces,context.levels,['fragment']) for w in [LineString([fixed.coords[0],mid.coords[0]]),LineString([mid.coords[0],fixed.coords[-1]])]];s2=score_structure(pieces,p['levels'][0],context,model,math.sqrt(foot.area))['score'];checks.append({'case_id':case,'test':'candidate_fragmentation','whole':s1,'fragments':s2,'passed':abs(s1-s2)<1e-10});g.save(out/'intervened_graph');gg.save(out/'conflict_graph')
    dump(ROOT/'results/v6/evidence_interventions.json',{'stages':rows,'interventions':checks,'passed':all(r['passed'] for r in checks),'fixed_target_protocol':'geometry chosen from stage-1 observed anchor, held fixed for diagnostic scoring; not used to seed production inference'})
    print('INTERVENTIONS',len(checks),all(r['passed'] for r in checks),flush=True)

def one(j):
    p=load(ROOT/j['preparation']);cs=p['candidates'];model=load(ROOT/'configs/v6/kg_evidence_model.json');config={**load(ROOT/'configs/v5_1/protocol.json'),'evidence_threshold':model['threshold']};out=ROOT/'experiments/v6/mechanisms'/j['id'];out.mkdir(parents=True,exist_ok=True);context=EvidenceContext(p['normalized_faces'],p['levels']);pool_hash=digest(cs);initial=predict(cs,model,context,families=['horizontal','connection']);arrs=[build(l,cs) for l in p['levels']]
    def partitioned(ps):
        ids=[i for i,v in enumerate(ps) if v>=model['threshold']];ss=[s for li,a in enumerate(arrs) for s in spaces(a,partition(a,ids)['labels'],f'fixed_{li}')];return ids,ss
    ids0,ss0=partitioned(initial);formal_hash=digest([ids0,ss0]);events0=len(context.events);updated=predict(cs,model,context);flat=predict(cs,model,context,flat=True);ids1,ss1=partitioned(updated);assert np.allclose(updated,flat,rtol=0,atol=1e-10);events=context.events[events0:]
    rows=[]
    for name,ps,ids,ss in [('Fixed-Evidence',initial,ids0,ss0),('Feature-Recalculation',flat,ids0,ss0),('KG-Evidence-Update',updated,ids0,ss0),('KG-Update-Then-Revision',updated,ids1,ss1)]:
        rows.append({'id':j['id'],'case_id':j['case_id'],'domain':j['domain'],'variant':j['variant'],'condition':j['condition'],'method':name,'pool_sha256':pool_hash,'formal_structure_sha256':digest([ids,ss]),'formal_changed':digest([ids,ss])!=formal_hash,'new_geometry':0,'same_observations':True,'external_information_added':False,'candidate_count':len(cs),'confidence_change_count':sum(abs(a-b)>1e-10 for a,b in zip(initial,ps)),'mean_absolute_confidence_change':float(np.mean(np.abs(np.asarray(initial)-ps))) if ps else 0.,'new_evidence':sum(len(e['changes']) for e in events) if name!='Fixed-Evidence' else 0,'query_budget':len(cs)*2,'metrics':evaluated(j,p,cs,ids,ss)})
    assert digest(cs)==pool_hash;dump(out/'evidence_updates.json',{'rows':rows,'events':events,'initial':initial,'updated':updated});context.graph.save(out/'updated_graph');dump(out/'e4.json',rows)
    # Restrict expensive hypothesis diagnostics to preselected buildings.
    if j['case_id'] not in selected_cases():return
    records=[];selected_by_method=collections.defaultdict(list);spaces_by_method=collections.defaultdict(list);traces=[]
    for li,l in enumerate(p['levels']):
        goal=make(l,li,'StructuralHypothesis',l['footprint'],[{'family':'observed','purpose':'same hypothesis comparison'}]);register(context.graph,goal)
        common=search(l,cs,updated,goal,context.graph,f'L{li}:',config,config['hypothesis_budget'],'Full');hs=common['hypotheses'];hh=digest([h['selected'] for h in hs]);norm=max(1,math.sqrt(shape(l['footprint']).area))
        for h in hs:h['kg_score']=score_structure([cs[i] for i in h['selected']],l,context,model,norm,graph_name=f'L{li}:compare:'+h['id'])
        for name in ['Same-Hypothesis-Candidate-Joint','Same-Hypothesis-KG']:
            chosen=min(hs,key=lambda h:((h['score'] if name.endswith('Joint') else -h['kg_score']['score']) if h['feasible'] and h['target_relevant'] else 1e12,len(h['selected'])))
            selected_by_method[name]+=chosen['selected'];spaces_by_method[name]+=spaces(common['arrangement'],chosen['labels'],f'hyp_{li}');records.append({'floor':li,'method':name,'hypothesis_set_sha256':hh,'hypothesis_count':len(hs),'chosen':chosen['id'],'selected':chosen['selected'],'cut_queries':common['topology']['cut_queries']})
        traces.append({'floor':li,'same_hypotheses':hs,'records':records[-2:]})
        for mode in ['Independent-Selection','Fixed-pool-Joint','Separator-set-Reasoning']:
            rr=search(l,cs,updated,goal,context.graph,f'L{li}:{mode}:',config,config['hypothesis_budget'],mode);chosen=rr['chosen'];selected_by_method[mode]+=chosen['selected'];spaces_by_method[mode]+=spaces(rr['arrangement'],chosen['labels'],f'hyp_{li}');records.append({'floor':li,'method':mode,'hypothesis_count':len(rr['hypotheses']),'hypothesis_set_sha256':digest([h['selected'] for h in rr['hypotheses']]),'chosen':chosen['id'],'cut_queries':rr['topology']['cut_queries']})
    rr=[{'id':j['id'],'case_id':j['case_id'],'domain':j['domain'],'variant':j['variant'],'condition':j['condition'],'method':m,'pool_sha256':pool_hash,'probabilities_sha256':digest(updated),'hypothesis_budget_per_floor':config['hypothesis_budget'],'metrics':evaluated(j,p,cs,ids,spaces_by_method[m]),'trace':[r for r in records if r['method']==m]} for m,ids in selected_by_method.items()];dump(out/'e5.json',rr);dump(out/'hypothesis_traces.json',traces);context.graph.save(out/'hypothesis_graph')

def selected_cases():
    js=load(ROOT/'configs/v6/learning_inputs.json');return {c for d in sorted({j['domain'] for j in js}) for c in sorted({j['case_id'] for j in js if j['domain']==d and j['split']=='validation'})[:3]}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--interventions',action='store_true');p.add_argument('--workers',type=int,default=24);a=p.parse_args();jobs=[j for j in load(ROOT/'configs/v6/learning_inputs.json') if j['split']=='validation']
    if a.interventions:interventions()
    elif a.one:one(next(j for j in jobs if j['id']==a.one))
    else:
        run_workers(__file__,[j['id'] for j in jobs],a.workers)
        for e in ['e4','e5']:
            rows=[r for j in jobs if (ROOT/'experiments/v6/mechanisms'/j['id']/(e+'.json')).exists() for r in load(ROOT/'experiments/v6/mechanisms'/j['id']/(e+'.json'))];dump(ROOT/f'results/v6/{e}.json',rows);write_csv(ROOT/f'results/v6/{e}.csv',rows);print(e,len(rows),flush=True)
