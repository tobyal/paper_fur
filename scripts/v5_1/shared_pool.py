"""E4: exact same candidates/features/geometry, different selection mechanisms."""
import sys,argparse,subprocess,concurrent.futures,traceback,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load,dump,read_geo
from fur.topology import relations
from fur_v3.pipeline import add_selected
from fur_v3.evaluation import measure
from fur_v5_r3.knowledge_graph import KnowledgeGraph
from fur_v5_1.cell_view import build,partition,spaces
from fur_v5_1.hypotheses import search
from fur_v5_1.knowledge_goals import make,register
from fur_v5_1.knowledge_transaction import validate
from fur_v5_1.evidence import predict
from fur_v5_1.engineering import assemble,digest
from run_matrix import inputs,REPRESENTATIVE

METHODS=['Independent-Selection','Fixed-pool-Joint','Separator-set-Reasoning','Full-Shared-Pool']

def one(j):
    p=load(ROOT/j['preparation']);config=load(ROOT/'configs/v5_1/protocol.json');model=load(ROOT/'configs/v5_1/evidence_model.json');config['evidence_threshold']=model['threshold'];cs=p['candidates'];probs=predict(cs,model);pool_sha=digest([cs,p['levels']]);rows=[]
    for method in METHODS:
        out=ROOT/'experiments/v5_1/shared_pool'/j['id']/method;out.mkdir(parents=True,exist_ok=True);start=time.perf_counter()
        try:
            graph=KnowledgeGraph(digest(p['normalized_faces'])[:16]);selected=[];ss=[];traces=[]
            for li,l in enumerate(p['levels']):
                for c,prob in zip(cs,probs):
                    name=f'L{li}:candidate:'+str(c['id']);graph.node(name,'Entity','Inferred',entityType='CandidateWall',probability=prob);graph.attach(name,c)
                    graph.node(name+':evidence','Evidence','Observed',features=c['features'],families=c.get('evidence_families',[]));graph.link(name,'supportedBy',name+':evidence')
                goal=make(l,li,'StructuralHypothesis',l['footprint'],[{'family':'geometry','purpose':'same-pool controlled selection'}]);register(graph,goal)
                mode=method if method in ['Independent-Selection','Fixed-pool-Joint'] else 'Full';r=search(l,cs,probs,goal,graph,f'L{li}:',config,config['hypothesis_budget'],mode);a=r['arrangement'];base=spaces(a,partition(a,[])['labels'],f'base_{li}');chosen=r['chosen'];proposed=r['proposed_spaces'] or base;ids=chosen['selected']
                if method=='Full-Shared-Pool' and ids:
                    checks=validate(goal,base,proposed,cs,chosen,probs,add_selected(p['faces'],cs,ids),config)
                    accept=all(checks[k] for k in ['TargetRelevance','EvidenceConsistency','ObservationPreservation','SpatialConsistency','EngineeringConsistency','ComputationalAdmissibility']) and r['evidence_gain_over_H0']>=config['acceptance_margin'] and r['competition_margin']>=config['competition_margin']
                    if not accept:ids=[];proposed=base
                    r['acceptance_validation']=checks;r['accepted']=accept
                selected+=ids;ss+=proposed;traces.append(r)
            state,audit,graph=assemble(ss,add_selected(p['faces'],cs,selected),graph);graph.save(out/'final_graph');physical={**state,'spaces':ss,'adjacency':relations(ss)}
            metrics=measure(physical,read_geo(ROOT/j['path']),read_geo(ROOT/j['clean']),load(ROOT/j['reference']),audit);metrics.pop('matching',None)
            record={'state':state,'selected':selected,'candidates':cs,'traces':traces,'pool_sha256':pool_sha};dump(out/'inference.json',record)
            row={'input':j['id'],'case_id':j['case_id'],'method':method,'status':'ok','pool_sha256':pool_sha,'metrics':metrics,'hypotheses':sum(r['evaluated_hypotheses'] for r in traces),'cuts':sum(r['topology'].get('cut_queries',0) for r in traces)}
        except Exception as exc:row={'input':j['id'],'case_id':j['case_id'],'method':method,'status':'failed','pool_sha256':pool_sha,'error':repr(exc),'traceback':traceback.format_exc()}
        row['seconds']=time.perf_counter()-start;dump(out/'result.json',row);rows.append(row)
    assert len({r['pool_sha256'] for r in rows})==1;return rows

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--workers',type=int,default=12);a=p.parse_args();js=[j for j in inputs().values() if j['case_id'] in REPRESENTATIVE and ((j['variant']=='clean' and j['condition']=='H0') or (j['variant']!='clean' and j['condition'] in ['H0','H3','H5','I4']))]
    if a.one:one(next(j for j in js if j['id']==a.one))
    else:
        def launch(j):
            out=ROOT/'experiments/v5_1/shared_pool'/j['id'];out.mkdir(parents=True,exist_ok=True)
            with (out/'process.log').open('w') as log:return subprocess.run([sys.executable,__file__,'--one',j['id']],stdout=log,stderr=subprocess.STDOUT).returncode
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
            for j,rc in zip(js,pool.map(launch,js)):print(j['id'],rc,flush=True)
        dump(ROOT/'results/v5_1/shared_pool.json',[load(ROOT/'experiments/v5_1/shared_pool'/j['id']/m/'result.json') for j in js for m in METHODS])
