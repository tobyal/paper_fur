"""Independent X1/X2; frozen model, fixed finite controls, evaluation-only truth."""
import argparse,traceback,time,copy
from common import *
from fur.io import read_geo,write_geo
from fur.topology import relations
from fur_v3.pipeline import add_selected
from fur_v3.spatial_hypotheses import build,partition,spaces
from fur_v4.evidence import predict
from fur_v3.evaluation import measure,pool_metrics
from fur_final.structural import historical,prepare,parameters,run,architectural
from fur_final.representations import fragmented
from fur_paper.information_intervention import horizontal_expression,remove_remote_internal_walls
from fur_v6.evidence_graph import EvidenceGraph,aggregate
from fur_v6.evidence_semantics import EvidenceContext
from physical_evaluation import wall_area_metrics

def metric(job,p,aa,ids):
    ss=architectural(p,aa,ids);state={'spaces':ss,'faces':add_selected(p['faces'],p['candidates'],ids),'adjacency':relations(ss)}
    m=measure(state,read_geo(ROOT/job['path']),read_geo(ROOT/job['clean']),load(ROOT/job['reference']))
    m.update(wall_area_metrics(state['faces'],read_geo(ROOT/job['path']),read_geo(ROOT/job['clean'])))
    return {k:v for k,v in m.items() if k!='matching'}

def x1(job,out):
    rows=[];p0,r0,a0,prov=historical(job);model,_,_=parameters();raw=read_geo(ROOT/job['path'])
    for expression in ['Room','Merged','Arbitrary','Fragmented']:
        folder=out/expression;folder.mkdir(parents=True,exist_ok=True)
        prior=[folder/(g+'.json') for g in ['Statistical-only','Support','Conflict','Both']]
        if all(x.exists() for x in prior):
            cached=load(folder/'prepared.json');existing=[load(x) for x in prior]
            assert all(x['pool_digest']==digest(cached['candidates']) and x['probabilities_digest']==digest(predict(cached['candidates'],model)) for x in existing)
            rows+=existing;continue
        if expression=='Room':faces=raw;audit={'identity':True};p=p0;aa=a0
        else:
            faces,audit=fragmented(raw) if expression=='Fragmented' else horizontal_expression(raw,expression.lower())
            p=prepare(faces,folder/'preparation');aa=[build(l,p['candidates']) for l in p['levels']]
        write_geo(folder/'observed.geo',faces);dump(folder/'representation_audit.json',audit);dump(folder/'prepared.json',p)
        ps=predict(p['candidates'],model);g=EvidenceGraph(digest(faces)[:16]);ctx=EvidenceContext(p['normalized_faces'],p['levels'],g);vectors=[];flat=[];records=[]
        for c in p['candidates']:
            rr=ctx.evidence(c);n,_=g.merge(c,rr);vectors.append(g.vector([n],c['length']));flat.append(aggregate([r for r in rr if r['applicable']],c['length']));records.append(rr)
        max_delta=max([abs(v[k]-f[k]) for v,f in zip(vectors,flat) for k in v]+[0.])
        assert max_delta<=1e-12;g.save(folder/'evidence_graph');dump(folder/'records.json',records)
        for guard in ['Statistical-only','Support','Conflict','Both']:
            selected=[]
            for i,(v,prob) in enumerate(zip(vectors,ps)):
                support=max(v.get(k,0) for k in ['horizontal','connection','cross','opening']);conflict=v.get('conflict',0)
                if prob>=model['threshold'] and (guard not in ['Support','Both'] or support>=.5) and (guard not in ['Conflict','Both'] or conflict<=.02):selected.append(i)
            flat_selected=[i for i,(v,prob) in enumerate(zip(flat,ps)) if prob>=model['threshold'] and (guard not in ['Support','Both'] or max(v.get(k,0) for k in ['horizontal','connection','cross','opening'])>=.5) and (guard not in ['Conflict','Both'] or v.get('conflict',0)<=.02)]
            assert selected==flat_selected
            row={'id':job['id'],'expression':expression,'guard':guard,'candidate_count':len(ps),'selected':len(selected),'pool_digest':digest(p['candidates']),'probabilities_digest':digest(ps),'flat_rdf_equal':selected==flat_selected and max_delta<=1e-12,'flat_rdf_max_numerical_delta':max_delta,'metrics':metric(job,p,aa,selected),'guard_scope':'same V4 classifier + V3 Cell partition; controlled mechanism adapter, not Full-V4 joint inference','valid_support_records':sum(r['applicable'] and r['polarity']>0 for rr in records for r in rr),'inapplicable_records':sum(not r['applicable'] for rr in records for r in rr)}
            rows.append(row);dump(folder/(guard+'.json'),{**row,'selected_ids':selected})
    return rows

def x2(job,out):
    # The target floor is chosen from observed storeys, never defect/truth labels.
    p0,_,_,_=historical(job);target=min(len(p0['levels'])-1,len(p0['levels'])//2);rows=[]
    for label,condition,remove in [('R1','H0',False),('R2','H0',True),('R3','H3',False),('R4','H3',True)]:
        j={**job,'id':job['id'].rsplit('__',1)[0]+'__'+condition}
        alljobs=load(ROOT/'configs/v4/inputs.json');j=next(x for x in alljobs if x['id']==j['id']);faces=read_geo(ROOT/j['path']);folder=out/label
        if remove:
            faces,audit=remove_remote_internal_walls(faces,target);p,r,aa=run(faces,folder/'structural')
        else:p,r,aa,prov=historical(j);audit={'identity':True,'input_sha256':sha256(ROOT/j['path'])}
        # Horizontal carrier comes from actual V4 H0/H3; X manipulation is a
        # physical remote-storey intervention, not just a zeroed feature vector.
        write_geo(folder/'observed.geo',faces);dump(folder/'intervention.json',audit)
        z0=p0['levels'][target]['z0'];levs=[l for l in p['levels'] if abs(l['z0']-z0)<.025];ids=[i for i in r['selected'] if abs(p['candidates'][i]['z0']-z0)<.025]
        targetp={**p,'levels':levs};ta=[a for a in aa if abs(a['z0']-z0)<.025];targetss=architectural(targetp,ta,ids)
        from fur_v2.evaluation.geometry import geometry_metrics
        from fur.evaluate import evaluate
        from fur.io import vertical
        truth=load(ROOT/j['reference']);targetspaces=[s for s in truth['spaces'] if abs(s['z0']-z0)<.025];targettruth={**truth,'spaces':targetspaces,'adjacency':relations(targetspaces)}
        state={'spaces':targetss,'faces':add_selected(p['faces'],p['candidates'],ids),'adjacency':relations(targetss)}
        metrics=evaluate(state,targettruth);pools=pool_metrics(p['candidates'],targetp,read_geo(ROOT/j['clean']))
        def floorfaces(fs):return [f for f in fs if f['category']==0 and vertical(f) and abs(min(v[2] for v in f['vertices'])-z0)<.025]
        metrics.update(geometry_metrics(floorfaces(state['faces']),floorfaces(read_geo(ROOT/j['path'])),floorfaces(read_geo(ROOT/j['clean']))))
        rows.append({'id':job['id'],'condition':label,'target_floor':target,'target_z0':z0,'target_observed_unchanged':audit.get('target_floor_unchanged',True),'candidate_coverage':next(x for x in pools if x['pool']=='V3_all'),'metrics':{k:v for k,v in metrics.items() if k!='matching'},'selected_target_candidates':len(ids),'intervention':audit,'scope':'actual H0/H3 horizontal expression and remote internal-wall removal; target geometry unchanged; other remote physical structures deliberately changed; not pure feature ablation'})
    return rows

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--study',choices=['X1','X2'],required=True);ap.add_argument('--one');ap.add_argument('--development',action='store_true');ap.add_argument('--workers',type=int,default=4);a=ap.parse_args()
    jobs=load(CONFIG/('development_inputs.json' if a.development else 'core_inputs.json'));jobs=[j for j in jobs if j['variant']=='missing_interior_L3_S31' and j['condition']=='H0'];phase='development' if a.development else 'historical'
    if a.one:
        job=next(j for j in jobs if j['id']==a.one);out=BASE/a.study/phase/job['id'];out.mkdir(parents=True,exist_ok=True)
        if not (out/'result.json').exists():
            try:rows=(x1 if a.study=='X1' else x2)(job,out);r={'status':'ok','rows':rows}
            except Exception as exc:r={'status':'failed','error':repr(exc),'traceback':traceback.format_exc()}
            dump(out/'result.json',r)
        print(load(out/'result.json')['status'],flush=True)
    else:
        workers(__file__,[j['id'] for j in jobs],a.workers,extra=('--study',a.study,*(['--development'] if a.development else [])))
        rows=[{'id':j['id'],**load(BASE/a.study/phase/j['id']/'result.json')} for j in jobs];dump(RESULTS/(a.study+'_'+phase+'.json'),rows);print(a.study,phase,len(rows),flush=True)
