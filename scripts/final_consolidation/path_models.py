"""X5 and X4 fixed plans; evaluation after observation-only selection."""
import argparse,traceback,time
from common import *
from core import save
from fur.io import read_geo
from fur.topology import relations
from fur_v3.evaluation import measure
from fur_v2.m4_topology import surface_area
from fur_final.structural import historical
from fur_final.recovery_path import groups,fixed_context,model,path,acquire

def inventory(state):
    b=state['boundaries'];return {'volume_m3':sum(s['volume'] for s in state['spaces']),'floor_area_m2':sum(s['area'] for s in state['spaces']),'outdoor_boundary_area_m2':sum(surface_area(x['vertices']) for x in b if x.get('outside')=='Outdoors'),'window_area_m2':sum(surface_area(x['vertices']) for x in state['windows']),'architectural_spaces':len(state['architectural_spaces']),'thermal_spaces':len(state['spaces']),'faces_digest':digest(sorted(state['faces'],key=lambda x:x['id']))}

def one(job,study):
    out=BASE/study/job['id'];out.mkdir(parents=True,exist_ok=True);p,r,aa,prov=historical(job);group_list=groups(p,r,aa);q,qa=fixed_context(p);models=[];tasks=[]
    dump(out/'frozen_path.json',{'groups':group_list,'probabilities':r['probabilities'],'candidate_digest':digest(p['candidates']),'selection_uses_truth_or_energy':False})
    choices=[(name,ids,{'path_index':int(name[1])}) for name,ids in path(group_list).items()] if study=='X5' else []
    if study=='X4':
        for side in ['west','east']:
            for fraction in [.25,.5]:
                for strategy in ['Confidence','Geometry-Topology','Task-aware']:
                    ids,audit=acquire(p,r,group_list,side,fraction,strategy);choices.append((side+'_'+str(fraction)+'_'+strategy,ids,audit))
        choices.append(('FullReconstruction',path(group_list)['K3'],{'control':'full actual internal recovery; exceeds partial budget'}))
    for name,ids,info in choices:
        folder=out/name;row={'id':job['id']+'__'+name,'case_id':job['case_id'],'state':name,'study':study,'selection':ids,'acquisition':info,'fixed_envelope':True}
        try:
            ss,faces=model(q,qa,ids);state,audit,g=save(folder,ss,faces,{'source':prov,'selection':ids,'fixed_observed_envelope':True,'groups':group_list})
            metrics=measure({'spaces':ss,'faces':faces,'adjacency':relations(ss)},read_geo(ROOT/job['path']),read_geo(ROOT/job['clean']),load(ROOT/job['reference']))
            row.update(status='ok',geometry_valid=audit['geometry']['valid'],semantic_valid=audit['semantic']['conforms'],inventory=inventory(state),metrics={k:v for k,v in metrics.items() if k!='matching'})
        except Exception as exc:row.update(status='failed',error=repr(exc),traceback=traceback.format_exc())
        models.append(row)
        for regime in ['uniform','differential']:tasks.append({'id':study+'__'+job['id']+'__'+name+'__'+regime,'case_id':job['case_id'],'condition':'H3','role':name,'regime':regime,'study':study,'directory':str(folder.relative_to(ROOT)),'observation_path':job['path'],'reference_id':job['case_id']+'__Reference__'+regime,'acquisition':info})
    dump(out/'models.json',models);dump(out/'energy_plan.json',tasks)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--one');ap.add_argument('--study',required=True,choices=['X4','X5']);ap.add_argument('--workers',type=int,default=3);a=ap.parse_args();cases=load(CONFIG/'protocol.json')['C3']['buildings'][:2 if a.study=='X4' else 3];jobs=[j for j in load(CONFIG/'core_inputs.json') if j['case_id'] in cases and j['variant']=='missing_interior_L3_S31' and j['condition']=='H3']
    if a.one:one(next(j for j in jobs if j['id']==a.one),a.study)
    else:
        workers(__file__,[j['id'] for j in jobs],a.workers,extra=('--study',a.study));models=[r for j in jobs for r in load(BASE/a.study/j['id']/'models.json')];tasks=[r for j in jobs for r in load(BASE/a.study/j['id']/'energy_plan.json')];dump(RESULTS/(a.study+'_models.json'),models);dump(CONFIG/('energy_plan_'+a.study+'.json'),tasks);print(a.study,'models',len(models),'energy memberships',len(tasks),flush=True)
