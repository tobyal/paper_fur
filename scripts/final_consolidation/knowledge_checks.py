"""C2: execute RDF queries, actually break and restore transformation relations."""
import traceback,copy
from common import *
from fur_v5_r3.knowledge_graph import engineering_view,K
from fur_v3.simulation import export
from fur.io import read_geo
from fur_final.compatibility import adapters

def one(job):
    folder=BASE/'core'/job['id']/'Integrated-EGKR';g=graph_from(folder/'graph');state=load(folder/'state.json');out=BASE/'knowledge_checks'/job['id'];out.mkdir(parents=True,exist_ok=True)
    queries={
      'Q1':'''SELECT ?wall ?evidence ?role WHERE { ?wall k:usedByDecision ?evidence ; k:selectedInCurrentModel ?selected . FILTER(str(?selected)="true") ?evidence k:evidenceRole ?role . }''',
      'Q2':'''SELECT ?space ?wall WHERE { ?space k:boundedByPhysical ?wall . }''',
      'Q3':'''SELECT ?boundary ?space ?interface WHERE { ?boundary k:bounds ?space ; k:derivedFrom ?interface . }''',
      'Q4':'''SELECT ?task ?thermal ?architectural ?assertion WHERE { ?task k:goalType ?kind . ?task k:dependsOn ?thermal . ?thermal k:dependsOn ?architectural . ?architectural k:dependsOn ?assertion . }'''}
    # Declare actual model/task type for the Q4 query, no performance-sensitive ranking.
    for task in ['annual_heating','annual_cooling']:g.set('task:'+task,'goalType','EngineeringPerformance')
    answers={}
    for name,query in queries.items():
        rr=list(g.rdf.query(query,initNs={'k':K}));answers[name]={'query':query,'rows':len(rr),'examples':[[str(v) for v in r] for r in rr[:5]]}
    records=[]
    with adapters(empty_intersections=False):
        original,_=export(engineering_view(g),read_geo(ROOT/job['path']),out/'original','uniform');original_hash=sha256(original)
        for relation in ['hostedBy','bounds','pairedWith']:
            triples=list(g.rdf.triples((None,K[relation],None)))
            if not triples:records.append({'relation':relation,'status':'not_applicable','denominator':0});continue
            triple=sorted(triples,key=lambda t:tuple(map(str,t)))[0];g.rdf.remove(triple);item={'relation':relation,'deleted':[g.name(triple[0]),relation,g.name(triple[2])]}
            try:
                bad=engineering_view(g);idf,_=export(bad,read_geo(ROOT/job['path']),out/('deleted_'+relation),'uniform');item.update(actual_failure=False,changed_idf=sha256(idf)!=original_hash)
            except Exception as exc:item.update(actual_failure=True,error=repr(exc))
            g.rdf.add(triple);restored,_=export(engineering_view(g),read_geo(ROOT/job['path']),out/('restored_'+relation),'uniform');item['restored_idf_equal']=sha256(restored)==original_hash;records.append(item)
    aa=load(folder/'audit.json');comparison={}
    vv=BASE/'core'/job['id']/'Full-V4/state.json'
    if vv.exists():
        v=load(vv)
        for field in ['architectural_spaces','spaces','boundaries','windows','adjacency']:
            comparison[field]=digest(v[field])==digest(state[field])
    g.save(out/'queried_graph')
    row={'id':job['id'],'queries':answers,'interventions':records,'common_v4_integrated_equality':comparison,'architecture_thermal_mapping_count':len(aa['integration']['architecture_to_thermal']),'semantic':aa['semantic'],'geometry':aa['geometry']}
    dump(out/'result.json',row);return row

if __name__=='__main__':
    jobs=load(CONFIG/'core_inputs.json');cases=load(CONFIG/'protocol.json')['C3']['buildings'];rows=[]
    for j in jobs:
        if j['case_id'] in cases and j['variant']=='missing_interior_L3_S31' and j['condition']=='H3':
            try:rows.append(one(j))
            except Exception as exc:rows.append({'id':j['id'],'status':'failed','error':repr(exc),'traceback':traceback.format_exc()})
    dump(RESULTS/'C2_knowledge_checks.json',rows);print('C2 CHECKS',len(rows),flush=True)
