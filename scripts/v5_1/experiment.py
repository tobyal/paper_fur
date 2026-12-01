"""Reference-only measurements and immutable content-addressed execution records."""
import sys,time,copy,traceback,resource,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from shapely.geometry import shape
from shapely.ops import unary_union
from fur.io import load,dump,read_geo,sha256
from fur.topology import relations
from fur_v3.evaluation import measure
from fur_v2.evaluation.geometry import geometry_metrics,wall_groups
from fur_v2.common.geometry import add_walls
from fur_v4.recoverability import labels
from fur_v5_1.engineering import digest
from fur_v5_1.pipeline import run as full_run
from fur_v5_1.baselines import run as baseline_run

BASELINES=['CCR-Full','GeometryEvidence','Repaired-Full-V4','Adaptive-Routing','Repaired-RAEK-V5']

def code_signature():return digest({str(p.relative_to(ROOT)):sha256(p) for p in sorted((ROOT/'src/fur_v5_1').glob('*.py'))})

def identity(job,method,config,root,intervention=None):
    model=load(ROOT/'configs/v5_1/evidence_model.json');signature=digest({'code':code_signature(),'evaluation':sha256(__file__),'preparation':sha256(ROOT/job['preparation']),'model':model,'configuration':config,'method':method,'intervention':intervention})
    return signature,Path(root)/job['id']/method/signature[:16]

def execute(job,method,config,root,intervention=None):
    model=load(ROOT/'configs/v5_1/evidence_model.json');signature,out=identity(job,method,config,root,intervention);out.mkdir(parents=True,exist_ok=True);rp=out/'result.json'
    if rp.exists():return load(rp)
    row={k:job[k] for k in ['id','case_id','cohort','split','variant','condition']};row.update(method=method,signature=signature,inference_directory=str(out.relative_to(ROOT)),configuration=config,intervention=intervention)
    start=time.perf_counter()
    try:
        prepared=load(ROOT/job['preparation']);run=baseline_run if method in BASELINES else full_run
        result=run(prepared,model,config,out,method,**({'intervention':intervention} if method not in BASELINES else {}))
        state=result['state'];physical={**state,'spaces':state['architectural_spaces'],'adjacency':relations(state['architectural_spaces'])};observed=read_geo(ROOT/job['path']);clean=read_geo(ROOT/job['clean']);truth=load(ROOT/job['reference'])
        metrics=measure(physical,observed,clean,truth,engineering=result['engineering']);metrics.pop('matching',None)
        row.update(status='ok',metrics=metrics,operation_count=result['operation_count'],hypothesis_count=result.get('hypothesis_count'),inference_seconds=result['seconds'],new_candidates=result.get('new_candidates'),
            semantic_valid=result['engineering']['semantic']['conforms'],computational_precheck_valid=result['engineering']['geometry']['valid'])
        if method not in BASELINES:
            goals=[g for g in result['goals'] if g['type']!='ComputationalAdmissibility'];ops=result['inference']['reasoning']['records'];transactions=result['transactions'];ys=labels(result['candidates'],clean)
            row.update(goals=len(goals),completed_goals=sum(g['completed'] for g in goals),recovered_goals=sum(g.get('recovered',False) for g in goals),partial_goals=sum(g['status']=='PartiallySatisfied' for g in goals),
                unresolved_goals=sum(not g['completed'] for g in goals),acquisition_calls=sum(not r['prerequisite'] for r in ops),prerequisite_calls=sum(r['prerequisite'] for r in ops),
                committed_transactions=sum(t['decision']=='Commit' for t in transactions),alternative_transactions=sum(t['decision']=='RetainAlternative' for t in transactions),rollback_transactions=sum(t['decision']=='Rollback' for t in transactions),
                selected_wall_support_mean=sum(ys[i] for i in result['selected'])/max(len(result['selected']),1),exact_rollback_failures=sum(not t['rollback_exact'] for t in transactions),unaffected_preservation_failures=sum(not t['unaffected_spaces_unchanged'] for t in transactions))
            graph=load(out/'final_graph/knowledge.json');nodes={n['id']:n for n in graph['nodes']}
            row['inapplicable_acquisition_calls']=sum(not nodes.get(r['operation'],{}).get('informationState',{}).get('Applicability',False) for r in ops if not r['prerequisite'])
            row['rdf_nodes']=len(graph['nodes']);row['rdf_edges']=len(graph['edges']);row['rdf_dependency_edges']=sum(e['relation'] in ['requires','dependsOn','produces','canBeAddressedBy'] for e in graph['edges'])
            truth_lines={z:unary_union(ls) for z,ls in wall_groups(clean).items()};obs_lines={z:unary_union(ls) for z,ls in wall_groups(observed).items()};hits=[];regions={}
            for g in goals:
                if g['type'] not in ['GeometricConnection','StructuralHypothesis','SpatialSeparation','EngineeringRelation']:continue
                z=(round(g['z0'],3),round(g['z1'],3));missing=truth_lines.get(z,unary_union([])).difference(obs_lines.get(z,unary_union([])).buffer(.03,cap_style=2));target=shape(g['region']);hit=missing.intersection(target.buffer(.03,cap_style=2)).length
                hits.append({'goal':g['id'],'hit_missing_wall_length_m':hit,'target_length_m':target.length});regions.setdefault(z,[]).append(target)
            missing_total=hit_total=0.
            for z,t in truth_lines.items():
                missing=t.difference(obs_lines.get(z,unary_union([])).buffer(.03,cap_style=2));missing_total+=missing.length;hit_total+=missing.intersection(unary_union(regions.get(z,[])).buffer(.03,cap_style=2)).length
            row['localized_structural_goals']=len(hits);row['false_structural_goals']=sum(h['hit_missing_wall_length_m']<.04 for h in hits);row['missing_wall_target_recall']=hit_total/missing_total if missing_total>.04 else None
            dump(out/'goal_localization_evaluation.json',hits)
            tx=[]
            for t in transactions:
                before={'spaces':t['full_before_spaces'],'adjacency':relations(t['full_before_spaces']),'faces':add_walls(observed,t['formal_walls_before'])};after={'spaces':t['full_proposed_spaces'],'adjacency':relations(t['full_proposed_spaces']),'faces':add_walls(observed,t['formal_walls_proposed'])}
                a=measure(before,observed,clean,truth);b=measure(after,observed,clean,truth);ds=b['space_f1']-a['space_f1'];dw=b['wall_surface_f1']-a['wall_surface_f1'];df=b['false_added_wall_area_m2']-a['false_added_wall_area_m2']
                quality='harmful' if ds< -1e-9 or (abs(ds)<1e-9 and dw< -1e-9) else 'beneficial' if ds>1e-9 or dw>1e-9 else 'neutral'
                tx.append({'transaction':t['id'],'decision':t['decision'],'quality':quality,'space_f1_delta':ds,'wall_f1_delta':dw,'false_added_area_delta_m2':df,'reference_used_for_evaluation_only':True})
            dump(out/'transaction_evaluation.json',tx)
            for quality in ['beneficial','harmful','neutral']:
                rows=[t for t in tx if t['quality']==quality];row[quality+'_proposals']=len(rows);row[quality+'_accepted']=sum(t['decision']=='Commit' for t in rows)
    except Exception as exc:row.update(status='failed',error=repr(exc),traceback=traceback.format_exc())
    row['seconds']=time.perf_counter()-start;row['peak_rss_mib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024;dump(rp,row);return row
