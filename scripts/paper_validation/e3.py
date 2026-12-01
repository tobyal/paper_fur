"""Dynamic events: identical rules and full reselection for Flat/KG controls."""
import argparse,copy,time,traceback,numpy as np
from common import ROOT,load,dump,workers,digest,sha256
from fur.io import read_geo,vertical,wall_line
from fur_v3.candidates import coverage,line
from fur_v4.recoverability import labels
from fur_v2.common.geometry import add_walls
from fur_v3.simulation import export
from fur_v6.evidence_graph import aggregate
from fur_paper.feature_protocols import original_equations
from fur_paper.dependency_update import compute,incremental,materialize,canonical_signature,fixed_geometry_context,floor_of
from fur_paper.paper_pipeline import probabilities
from e1 import inputs
from shapely.geometry import shape

EVENTS=['Add Horizontal Evidence','Add Cross-storey Evidence','Invalidate Evidence Condition','Remove Observation','Duplicate Evidence','Add Direct Wall Observation']

def one(j,event_index=None):
    out=ROOT/'experiments/paper_validation/e3'/j['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'results.json').exists():return
    p=load(ROOT/'experiments/paper_validation/e1'/j['id']/'prepared.json');model=load(ROOT/'configs/paper_validation/evidence_model.json');target=j['target_floor'];rows=[]
    if model.get('paper_kind')=='original':p=original_equations(p)
    true=labels(p['candidates'],read_geo(ROOT/j['clean']))
    for kind in (EVENTS if event_index is None else [EVENTS[event_index]]):
        event={'kind':kind,'target_floor':target,'scope':'fixed candidate geometry; canonical assembly whole building'};folder=out/kind.replace(' ','_');folder.mkdir(parents=True,exist_ok=True);row={'case_id':j['case_id'],'event':kind,'event_location':'experiment-specified observed floor; dependency propagation automatic'};start=time.perf_counter()
        try:
            before=compute(p,model,event,True);base=materialize(p,model,before,folder/'before');before['graph']=base['graph'];preprocessing_start=time.perf_counter();q=copy.deepcopy(p);affected={target}
            if kind=='Duplicate Evidence':affected=set();event['change_type']='duplicate evidence submission, same physical observation content'
            elif kind=='Remove Observation':
                l=p['levels'][target];walls=[f for f in p['normalized_faces'] if f['category']==0 and vertical(f) and abs(min(v[2] for v in f['vertices'])-l['z0'])<.025 and abs(max(v[2] for v in f['vertices'])-l['z1'])<.025 and coverage(wall_line(f),shape(l['footprint']).boundary)<.1]
                if not walls:raise ValueError('No observed interior wall for predeclared removal event')
                removed=sorted(walls,key=lambda f:digest(f['vertices']))[0];q=fixed_geometry_context(p,[f for f in p['normalized_faces'] if f['id']!=removed['id']]);affected={i for i in [target-1,target,target+1] if 0<=i<len(p['levels'])};event.update(change_type='actual observed wall removal',removed_face_id=removed['id'])
            elif kind=='Add Direct Wall Observation':
                candidates=[i for i,c in enumerate(p['candidates']) if floor_of(p,c)==target and true[i]>=.9]
                if not candidates:raise ValueError('No true missing fixed candidate for controlled direct-observation event')
                chosen=sorted(candidates,key=lambda i:digest(p['candidates'][i]['a']+p['candidates'][i]['b']))[0];new=add_walls(p['normalized_faces'],[p['candidates'][chosen]]);q=fixed_geometry_context(p,new);affected={i for i in [target-1,target,target+1] if 0<=i<len(p['levels'])};event.update(change_type='actual new direct wall observation; evaluation-side controlled acquisition',candidate=chosen)
            else:event['change_type']='evidence access change' if kind.startswith('Add ') else 'explicit evidence applicability invalidation'
            if model.get('paper_kind')=='original':q=original_equations(q)
            shared_preprocessing_seconds=time.perf_counter()-preprocessing_start
            full=compute(q,model,event,False);inc=incremental(p,q,model,before,event,affected)
            # Strict missing V6 control: Flat updates THEN performs the identical
            # selection and actual engineering reassembly, not stale geometry.
            flat=copy.deepcopy(full);flat['vectors']=[aggregate([r for r in rr if r['applicable']],q['candidates'][i]['length']) for i,rr in enumerate(full['records'])]
            flat['probabilities']=probabilities(q,model,set(q['access']),flat['vectors'],flat['ids'])
            ff=materialize(q,model,full,folder/'full');ii=materialize(q,model,inc,folder/'incremental');ft=materialize(q,model,flat,folder/'flat_then_revision')
            signatures={name:canonical_signature(result['state']) for name,result in [('full',ff),('incremental',ii),('flat_then_revision',ft)]}
            def current_knowledge(result):
                graph=result['graph'];return {'model_state':graph.state('engineering_model'),'floor_states':[graph.state('floor_hypothesis:'+str(i)) for i in range(len(q['levels']))],'goals':sorted((g['id'],g['accepted'],graph.state(g['id'])) for g in result['goals']),'assertions':sorted((n,graph.state(n),graph.get(n,'selectedInCurrentModel')) for n in graph.names('WallExistenceAssertion'))}
            knowledge_views={name:current_knowledge(result) for name,result in [('full',ff),('incremental',ii),('flat',ft)]}
            idfs={}
            for name,result in [('full',ff),('incremental',ii),('flat_then_revision',ft)]:
                idf,audit=export(result['state'],q['normalized_faces'],folder/name/'bem','uniform');idfs[name]=sha256(idf)
            changed=[i for i,(a,b) in enumerate(zip(before['probabilities'],full['probabilities'])) if abs(a-b)>1e-10 or digest(before['vectors'][i])!=digest(full['vectors'][i])]
            untouched=[]
            for li in range(len(p['levels'])):
                if li in affected:continue
                def floor_sig(state):return digest(sorted(shape(s['polygon']).normalize().wkb_hex for s in state['architectural_spaces'] if abs(s['z0']-p['levels'][li]['z0'])<.025))
                untouched.append(floor_sig(base['state'])==floor_sig(ii['state']))
            row.update(status='ok',event_record=event,geometry_signatures=signatures,knowledge_states_consistent=len({digest(v) for v in knowledge_views.values()})==1,active_model_state=knowledge_views['incremental']['model_state'],update_consistent=len(set(signatures.values()))==1,probability_max_abs_difference=float(np.max(np.abs(np.asarray(full['probabilities'])-inc['probabilities']),initial=0)),flat_probability_max_abs_difference=float(np.max(np.abs(np.asarray(full['probabilities'])-flat['probabilities']),initial=0)),idf_sha256=idfs,idf_equal=len(set(idfs.values()))==1,unaffected_floors_preserved=all(untouched),unaffected_floors_checked=len(untouched),changed_candidates=changed,affected_candidates=inc['affected_ids'],affected_identification_recall=1. if not changed else len(set(changed)&set(inc['affected_ids']))/len(changed),full_recomputed=full['recomputed_candidates'],incremental_recomputed=inc['recomputed_candidates'],full_evidence_seconds=full['seconds'],incremental_evidence_seconds=inc['seconds'],kg_management_seconds=inc['kg_management_seconds'],shared_preprocessing_seconds=shared_preprocessing_seconds,shared_feature_recomputations=len(p['candidates']) if kind in ['Remove Observation','Add Direct Wall Observation'] else 0,shared_preprocessing_scope='whole-building feature/initial-Cell refresh for physical observation edits; shared by all three controls',full_assembly_seconds=ff['assembly_seconds'],incremental_assembly_seconds=ii['assembly_seconds'],invalidated_objects=len(inc['invalidated_nodes']),invalidated_nodes=inc['invalidated_nodes'],whole_building_assembly=True,provenance_chain=['Observation','Evidence','WallAssertion','FloorHypothesis','ArchitecturalSpace','EngineeringSpace','SharedInterface','Boundary','EngineeringModel'])
            dump(folder/'event.json',row)
        except Exception as exc:row.update(status='failed',error=repr(exc),traceback=traceback.format_exc())
        row['seconds']=time.perf_counter()-start;rows.append(row);dump(folder/'result.json',row)
    if event_index is None:dump(out/'results.json',rows)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--one');ap.add_argument('--cohort',default='development');ap.add_argument('--workers',type=int,default=12);a=ap.parse_args();js=[j for j in inputs(a.cohort) if j['mechanism']=='access' and j['condition']=='R1']
    if a.cohort=='independent':js=js[:4]
    if a.one:
        identifier,index=a.one.rsplit('@@',1) if '@@' in a.one else (a.one,None);one(next(j for j in js if j['id']==identifier),int(index) if index is not None else None)
    else:
        workers(__file__,[j['id']+'@@'+str(i) for j in js for i in range(len(EVENTS))],a.workers,extra=('--cohort',a.cohort));rows=[]
        for j in js:
            out=ROOT/'experiments/paper_validation/e3'/j['id'];case=[load(out/kind.replace(' ','_')/'result.json') for kind in EVENTS];dump(out/'results.json',case);rows+=case
        dump(ROOT/f'results/paper_validation/e3_{a.cohort}.json',rows);print('E3 COMPLETE',len(rows),'consistent',sum(r.get('update_consistent',False) for r in rows),flush=True)
