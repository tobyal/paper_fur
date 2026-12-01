"""Physical origins, actual task RDF queries, and frozen selection replay."""
from shapely.geometry import shape,box,mapping
import shutil
from common import *
from fur_final.structural import historical
from fur_final.recovery_path import groups,acquire
from fur_v6.evidence_graph import EvidenceGraph,key,aggregate
from fur_v5_r3.knowledge_graph import K,engineering_view

def task_graph(p,g,side):
    foot=shape(p['levels'][0]['footprint']);x0,y0,x1,y1=foot.bounds;mid=(x0+x1)/2;region=foot.intersection(box(x0-1,y0-1,mid,y1+1) if side=='west' else box(mid,y0-1,x1+1,y1+1));task='regional_task:'+side;rn='task_region:'+side
    g.node(task,'KnowledgeGoal','Unresolved',goalType='RegionalAnnualDemand',notExistenceEvidence=True);g.node(rn,'Entity','Observed',entityType='ObservedCoordinateRegion');g.attach(rn,mapping(region));g.link(task,'dependsOn',rn)
    for i,c in enumerate(p['candidates']):
        n='wall:'+key(c);g.node(n,'KnowledgeAssertion','Unresolved',candidateIndex=i);g.attach(n,c)
        if ((c['a'][0]+c['b'][0])/2<=mid)==(side=='west'):g.link(rn,'containsCandidateMidpoint',n)
    query='SELECT ?wall WHERE { <'+str(g.uri(task))+'> k:dependsOn/k:containsCandidateMidpoint ?wall . }'
    ids={g.get(g.name(row[0]),'candidateIndex') for row in g.rdf.query(query,initNs={'k':K})};return ids,query

def main():
    x1=[]
    for result in ([] if '--task-only' in sys.argv else load(RESULTS/'X1_historical.json')):
        base=BASE/'X1/historical'/result['id']
        for expression in ['Room','Merged','Arbitrary','Fragmented']:
            path=base/expression/'records.json'
            if not path.exists():continue
            p=load(base/expression/'prepared.json');rr=load(path);naive=unique=0.;origins=set();inapplicable=0
            for c,records in zip(p['candidates'],rr):
                valid=[r for r in records if r['applicable']];naive+=sum(shape(r['geometry']).length*r['reliability'] for r in valid);unique+=sum(aggregate(valid,c['length']).values())*c['length'];origins.update(r['origin'] for r in records);inapplicable+=sum(not r['applicable'] for r in records)
            record={'id':result['id'],'expression':expression,'naive_record_weighted_length_m':naive,'family_union_weighted_length_m':unique,'duplicate_overlap_not_added_m':naive-unique,'record_origins':len(origins),'inapplicable_records':inapplicable,'physical_object_count_not_inferred_from_fragments':True,'scope':'union integrates overlapping support within each evidence family; different families remain separate channels, never independent vote counts'}
            if expression=='Fragmented':
                a=load(base/expression/'representation_audit.json');record.update(physical_origin_count=a['physical_origin_count'],fragment_count=a['output_fragment_count'],coverage_preserved=all(r['coverage_difference_m2']<1e-7 and abs(r['overlap_m2'])<1e-7 for r in a['surfaces']),windows_unchanged=a['windows_unchanged'],parent_origin_map_saved=True,parent_origin_mapping_used_as_truth_label=False)
            x1.append(record)
    if x1:dump(RESULTS/'X1_origin_and_coverage_audit.json',x1)
    prior=RESULTS/'X4_task_query_audit.json';archive=BASE/'task_query_semantics_revision'
    if prior.exists() and not (archive/'original_query_audit.json').exists():dump(archive/'original_query_audit.json',load(prior))
    records=[];models=load(RESULTS/'X4_models.json');jobs=load(CONFIG/'core_inputs.json')
    for j in jobs:
        own=[m for m in models if m['case_id']==j['case_id']]
        if not own or j['condition']!='H3' or j['variant']!='missing_interior_L3_S31':continue
        p,r,aa,prov=historical(j);gg=groups(p,r,aa)
        for side in ['west','east']:
            g=graph_from(BASE/'core'/j['id']/'Integrated-EGKR/graph');ids,query=task_graph(p,g,side);checks=[]
            for fraction in [.25,.5]:
                for strategy in ['Confidence','Geometry-Topology','Task-aware']:
                    selected,ac=acquire(p,r,gg,side,fraction,strategy,relevant_ids=ids);name=side+'_'+str(fraction)+'_'+strategy;old=next(m for m in own if m['state']==name);assert selected==old['selection'];checks.append({'role':name,'selected_geometry_unchanged':True,**ac})
                    old['acquisition']=ac
            folder=BASE/'X4'/j['id']/('task_query_'+side);old=archive/j['id']/side
            if folder.exists() and not old.exists():shutil.copytree(folder,old)
            g.save(folder);records.append({'id':j['id'],'side':side,'query':query,'regional_association':'candidate midpoint in observed x half; not full line/region intersection','rdf_relevant_candidate_count':len(ids),'replayed_selection_checks':checks,'scope':'actual task-to-observed-region-to-current-assertion query consumed by the frozen ranking formula; exact equality to original arithmetic predicate checked; no new evidence acquisition or preprocessing speed claim'})
    dump(RESULTS/'X4_models.json',models);dump(RESULTS/'X4_task_query_audit.json',records)
    dump(RESULTS/'X4_relation_semantics_revision.json',{'before_predicate':'intersectsCandidate','after_predicate':'containsCandidateMidpoint','reason':'the actual frozen ranking predicate uses midpoint-side assignment, not full segment/region intersection','selection_geometry_energy_unchanged':True,'prior_graphs_and_queries_preserved':str(archive.relative_to(ROOT)),'actual_query_replays':len(records)})
    # Correct cost terminology in compact plans/results without altering model,
    # IDF, solver membership, or task-region/length-budget choices.
    by={(r['case_id'],r['state']):r['acquisition'] for r in models}
    for path in [CONFIG/'energy_plan_X4.json',RESULTS/'X4_energy_execution.json',RESULTS/'X4_comparisons.json']:
        rows=load(path)
        for row in rows:row['acquisition']=by[(row['case_id'],row['role'])]
        dump(path,rows)
    print('EXTENSION AUDITS',len(x1),'representations',len(records),'actual RDF task queries',flush=True)

if __name__=='__main__':main()
