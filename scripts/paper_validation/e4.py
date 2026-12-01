"""Reference-side paired defect design; inference never sees criticality labels."""
import argparse,copy,itertools,traceback
import numpy as np
from common import ROOT,load,dump,workers,digest
from fur.io import read_geo,vertical,wall_line,write_geo
from fur_v3.candidates import storeys,coverage
from fur_v5_1.cell_view import from_faces
from fur_v2.common.geometry import add_walls
from fur_paper.paper_pipeline import prepare
from fur_paper.feature_protocols import original_equations
from fur_paper.topological_criticality import recover
from evaluate import evaluate
from e1 import inputs

def pairs(j):
    faces=read_geo(ROOT/j['clean']);ls=storeys(faces);target=min(1,len(ls)-1);l=ls[target];walls=[f for f in faces if f['category']==0 and vertical(f) and abs(min(v[2] for v in f['vertices'])-l['z0'])<.025 and abs(max(v[2] for v in f['vertices'])-l['z1'])<.025 and coverage(wall_line(f),l['footprint'].boundary)<.1]
    walls=sorted(walls,key=lambda f:digest(f['vertices']))[:18];baseline,_=from_faces(faces);n0=len(baseline);rows=[]
    # Evaluate one-wall deletions only; retain a negative pairing result rather
    # than expand into a search for a favorable topology experiment.
    for f in walls:
        obs=[q for q in faces if q['id']!=f['id']];ss,_=from_faces(obs);area=wall_line(f).length*(l['z1']-l['z0']);merges=n0-len(ss);big=max((s['area'] for s in ss if abs(s['z0']-l['z0'])<.025),default=0);rows.append({'face_id':f['id'],'area_m2':area,'merged_spaces':merges,'largest_affected_floor_space_m2':big})
    eligible=[]
    for a,b in itertools.combinations(rows,2):
        mismatch=abs(a['area_m2']-b['area_m2'])/max(a['area_m2'],b['area_m2'])
        if mismatch<=.15:
            effect=abs(a['merged_spaces']-b['merged_spaces']);areaeffect=abs(a['largest_affected_floor_space_m2']-b['largest_affected_floor_space_m2']);eligible.append((effect,areaeffect,-mismatch,a,b))
    if not eligible:return {'case_id':j['case_id'],'status':'no_pair_within_15_percent','screened':rows},[]
    winner=max(eligible,key=lambda x:x[:3]);a,b=sorted(winner[-2:],key=lambda r:(r['merged_spaces'],r['largest_affected_floor_space_m2']))
    chosen=[{**j,'pair_condition':name,'target_floor':target,'delete_face_id':r['face_id'],'effect_evaluation_only':r} for name,r in [('lower',a),('critical',b)]]
    return {'case_id':j['case_id'],'status':'paired','relative_area_difference':-winner[2],'count_effect_difference':winner[0],'area_effect_difference_m2':winner[1],'screened':rows,'pair':chosen,'selection_uses_reference_only_for_controlled_defect_design':True},chosen

def one(j):
    out=ROOT/'experiments/paper_validation/e4'/j['case_id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'results.json').exists():return
    pairing,tasks=pairs(j);dump(out/'pairing.json',pairing);model=load(ROOT/'configs/paper_validation/evidence_model.json');rows=[]
    for task in tasks:
        clean=read_geo(ROOT/j['clean']);obs=[f for f in clean if f['id']!=task['delete_face_id']];p=prepare(obs)
        if model.get('paper_kind')=='original':p=original_equations(p)
        for strategy in ['Confidence-first','Geometry-first','Joint-Reconstruction','Topology-aware']:
            r={'case_id':j['case_id'],'condition':task['pair_condition'],'strategy':strategy,'controlled_effect':task['effect_evaluation_only']}
            try:
                selected,ss,trace=recover(p,model,strategy);result={'candidates':p['candidates'],'selected':selected,'state':{'architectural_spaces':ss,'faces':add_walls(p['normalized_faces'],[p['candidates'][i] for i in selected])}};r.update(status='ok',metrics=evaluate(p,result,clean,load(ROOT/j['reference']),task['target_floor'],[task['delete_face_id']]),trace=trace)
            except Exception as exc:r.update(status='failed',error=repr(exc),traceback=traceback.format_exc())
            rows.append(r)
    dump(out/'results.json',{'pairing':pairing,'results':rows})

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--one');ap.add_argument('--workers',type=int,default=4);a=ap.parse_args();js=list({j['case_id']:j for j in inputs('development')}.values())
    if a.one:one(next(j for j in js if j['case_id']==a.one))
    else:
        workers(__file__,[j['case_id'] for j in js],a.workers);dump(ROOT/'results/paper_validation/e4_diagnostics.json',[load(ROOT/'experiments/paper_validation/e4'/j['case_id']/'results.json') for j in js]);print('E4 COMPLETE',len(js),flush=True)
