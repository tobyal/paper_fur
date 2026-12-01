"""C2-D/X3: real observation revisions and explicit validation-only revision."""
import argparse,copy,time,traceback
import numpy as np
from shapely.geometry import shape
from common import *
from core import save
from fur.io import read_geo,write_geo,vertical,wall_line
from fur_v3.candidates import coverage
from fur_v2.common.geometry import add_walls
from fur_final.structural import historical,run,architectural
from fur_v3.simulation import export
from fur_final.compatibility import adapters

def geometry_signature(ss,z):
    return sorted((round(s['z0'],5),round(s['z1'],5),shape(s['polygon']).normalize().wkt) for s in ss if abs(s['z0']-z)<.025)

def one(job,core=False):
    p0,r0,aa0,prov=historical(job);oldss=architectural(p0,aa0,r0['selected']);oldfolder=BASE/'core'/job['id']/'Integrated-EGKR';oldstate=load(oldfolder/'state.json');middle=len(p0['levels'])//2;target=p0['levels'][middle];eligible=[i for i in r0['selected'] if i in target['candidate_ids']];chosen=(eligible or r0['selected'])[0];c=p0['candidates'][chosen];targetz=c['z0'];oldfaces=read_geo(ROOT/job['path']);rows=[]
    assert len(p0['levels'])>=3,'X3 requires physically unaffected storeys'
    for edit in (['AddDirectWall','WithdrawEvidenceSupport'] if core else ['AddDirectWall','WithdrawEvidenceSupport','ChangeCrossStoreyCorrespondence']):
        out=BASE/('C2_revision' if core else 'X3')/job['id']/edit;out.mkdir(parents=True,exist_ok=True);faces=copy.deepcopy(oldfaces);changed_z=[];event={'kind':edit,'truth_access':False}
        if edit=='AddDirectWall':
            wall=add_walls([], [c])[0];wall['id']='acquired_direct_wall';faces.append(wall);changed_z=[targetz];event.update(acquisition='controlled hypothetical direct observation at an existing method-selected wall; not independently measured truth',candidate=chosen)
        elif edit=='ChangeCrossStoreyCorrespondence':
            neighboring=next(l for l in p0['levels'] if abs(l['z0']-targetz)>1e-3 and min(abs(l['z1']-targetz),abs(l['z0']-c['z1']))<.025)
            candidates=[f for f in faces if f['category']==0 and vertical(f) and abs(min(v[2] for v in f['vertices'])-neighboring['z0'])<.025 and coverage(wall_line(f),shape(neighboring['footprint']).boundary)<.1]
            if not candidates:
                rows.append({'id':job['id'],'edit':edit,'status':'not_applicable','reason':'No adjacent observed internal wall; no replacement case selected'});continue
            f=sorted(candidates,key=lambda f:f['id'])[0];a,b=np.asarray(wall_line(f).coords)[[0,-1]];direction=(b-a)/np.linalg.norm(b-a);delta=np.array([-direction[1],direction[0]])*.25
            f['vertices']=[[v[0]+delta[0],v[1]+delta[1],v[2]] for v in f['vertices']];f['holes']={k:[[v[0]+delta[0],v[1]+delta[1],v[2]] for v in h] for k,h in f.get('holes',{}).items()};changed_z=[neighboring['z0']];event.update(source_wall=f['id'],translation_xy=delta.tolist(),physical_observation_changed=True)
        else:event.update(physical_observation_changed=False,scope='B post-reconstruction support applicability only; frozen A features/selection do not use this condition')
        write_geo(out/'observed.geo',faces);dump(out/'event.json',event);g=graph_from(oldfolder/'graph')
        conditions=g.names('KnowledgeAssertion');conditions=[n for n in conditions if n.endswith(':condition')]
        if conditions:invalidated=g.invalidate(conditions[0],'revision:'+edit)
        else:invalidated=[]
        g.save(out/'invalidated_previous_graph')
        row={'id':job['id'],'edit':edit,'event':event,'invalidated_previous_objects':len(invalidated),'physical_changed_storeys':changed_z,'total_storeys':len(p0['levels']),'dependency_scope':'conservative whole-building recomputation; no local incremental saving claim'}
        try:
            outputs={}
            for mode in ['FullRecomputation','Dependency-aware']:
                start=time.perf_counter();p,r,aa=run(faces,out/mode/'structural');ss=architectural(p,aa,r['selected']);state,audit,newg=save(out/mode/'model',ss,r['state']['faces'],{'revision':event,'previous_input':prov['input_sha256']},p,r)
                if edit=='WithdrawEvidenceSupport':
                    cc=[n for n in newg.names('KnowledgeAssertion') if n.endswith(':condition')]
                    if cc:
                        newg.set(cc[0],'holds',False);newg.invalidate(cc[0],'controlled_posthoc_applicability_withdrawal');newg.state(cc[0],'Unresolved','controlled posthoc applicability withdrawal')
                        newg.set('input','validationRevision','B evidence withdrawn; A reconstruction independently recomputed')
                    newg.save(out/mode/'model/graph')
                with adapters(empty_intersections=False):idf,_=export(state,faces,out/mode/'export','uniform')
                unaffected=[l['z0'] for l in p0['levels'] if all(abs(l['z0']-z)>.025 for z in changed_z)]
                outputs[mode]={'seconds':time.perf_counter()-start,'idf_sha256':sha256(idf),'selected':r['selected'],'physical_geometry_digest':digest(sorted([sorted(f['vertices']) for f in r['state']['faces']])),'spaces_signature':digest(sorted((s['z0'],s['z1'],shape(s['polygon']).normalize().wkt) for s in ss)),'candidate_pool_digest':digest(p['candidates']),'candidate_count':len(p['candidates']),'recomputed_storeys':len(p['levels']),'physically_unaffected_storeys':len(unaffected),'unaffected_architectural_geometry_equal':all(geometry_signature(oldss,z)==geometry_signature(ss,z) for z in unaffected),'stale_dependency_edges':sum(newg.available(e['source']) and newg.state(e['target'])=='Invalidated' for e in newg.snapshot()['edges'] if e['relation']=='dependsOn')}
            with adapters(empty_intersections=False):oldidf,_=export(oldstate,oldfaces,out/'NoUpdate','uniform')
            row.update(status='ok',outputs=outputs,full_dependency_idf_equal=outputs['FullRecomputation']['idf_sha256']==outputs['Dependency-aware']['idf_sha256'],full_dependency_structure_equal=outputs['FullRecomputation']['spaces_signature']==outputs['Dependency-aware']['spaces_signature'],no_update_idf_equal=sha256(oldidf)==outputs['FullRecomputation']['idf_sha256'],physically_unaffected_denominator=outputs['FullRecomputation']['physically_unaffected_storeys'])
        except Exception as exc:row.update(status='failed',error=repr(exc),traceback=traceback.format_exc())
        dump(out/'result.json',row);rows.append(row)
    dump(BASE/('C2_revision' if core else 'X3')/job['id']/'results.json',rows)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--one');ap.add_argument('--core',action='store_true');ap.add_argument('--workers',type=int,default=3);a=ap.parse_args();cases=load(CONFIG/'protocol.json')['C3']['buildings'][:1 if a.core else 3];jobs=[j for j in load(CONFIG/'core_inputs.json') if j['case_id'] in cases and j['variant']=='missing_interior_L3_S31' and j['condition']=='H3']
    if a.one:one(next(j for j in jobs if j['id']==a.one),a.core)
    else:
        workers(__file__,[j['id'] for j in jobs],a.workers,extra=('--core',) if a.core else ());rows=[r for j in jobs for r in load(BASE/('C2_revision' if a.core else 'X3')/j['id']/'results.json')];dump(RESULTS/('C2_revisions.json' if a.core else 'X3_revisions.json'),rows);print('revisions',len(rows),flush=True)
