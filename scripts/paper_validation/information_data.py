"""Evaluation-only controlled defects; truth never enters fur_paper inference."""
import sys,copy,argparse,numpy as np
from pathlib import Path
from shapely.geometry import box
from shapely.ops import unary_union
from common import ROOT,load,dump,sha256,digest
from fur.io import read_geo,write_geo,vertical,wall_line
from fur.topology import space_record,relations
from fur_v3.candidates import storeys,coverage
from fur_v2.common.geometry import line_segments,add_walls
from fur_v4.information import polygon_faces,fraction
from fur_paper.information_intervention import horizontal_expression,remove_remote_internal_walls,FAMILIES

SPEC={'buildings':12,'seed_base':9201001,'seed_step':103,'generator':'4 repeated orthogonal grid + 4 repeated corridor + 2 locally varying corridor + 2 weakly repeating grid','storeys':3,'removal_fraction':.3,'target_floor':1,'interventions':['actual_R1','actual_R2','actual_R3','actual_R4','actual_Arbitrary','access_R1','access_R2','access_R3','access_R4'],'representation_seed':9151}

def building(seed,index):
    rng=np.random.default_rng(seed);width=float(rng.integers(25,43));depth=float(rng.integers(19,29));height=3.2;faces=[];spaces=[];interior=[];mode='grid' if index<4 or index>=10 else 'corridor'
    nx=int(rng.integers(3,6));xx=np.r_[0,np.cumsum(rng.uniform(.8,1.2,nx))];xx=xx/xx[-1]*width
    for li in range(3):
        xs=xx.copy()
        if index>=10 and li!=1:xs[1:-1]+=rng.uniform(-1.5,1.5,len(xs)-2)
        if mode=='grid':
            cut=depth*.5+(rng.uniform(-2,2) if index>=10 and li!=1 else 0)
            rooms=[box(xs[i],a,xs[i+1],b) for a,b in [(0,cut),(cut,depth)] for i in range(nx)]
        else:
            cy=depth*.5;cw=3.5;rooms=[box(0,cy-cw/2,width,cy+cw/2)]+[box(xs[i],a,xs[i+1],b) for a,b in [(0,cy-cw/2),(cy+cw/2,depth)] for i in range(nx)]
            if index in [8,9] and li!=1:rooms=[rooms[0],rooms[1].union(rooms[2])]+rooms[3:]
        z0,z1=li*height,(li+1)*height
        for ri,p in enumerate(rooms):
            spaces.append(space_record(f'room_{li}_{ri}',p,z0,z1));faces+=polygon_faces(p,z0,1,f'floor_{li}_{ri}')+polygon_faces(p,z1,-1,f'ceiling_{li}_{ri}')
        walls=line_segments(unary_union([p.boundary for p in rooms]));foot=box(0,0,width,depth)
        for wi,w in enumerate(walls):
            f=add_walls([],[{'a':list(w.coords[0]),'b':list(w.coords[-1]),'z0':z0,'z1':z1}])[0];f['id']=f'wall_{li}_{wi}'
            if coverage(w,foot.boundary)<.1:interior.append(f['id'])
            elif w.length>3:
                a,b=np.asarray(w.coords)[[0,-1]];u=a+.25*(b-a);v=a+.75*(b-a);vertices=[[*u,z0+1],[*v,z0+1],[*v,z0+2.2],[*u,z0+2.2]];f['holes']={'aperture':vertices};faces.append({'id':f'opening_{li}_{wi}','category':1,'normal':f['normal'],'vertices':vertices,'holes':{}})
            faces.append(f)
    return faces,{'spaces':spaces,'adjacency':relations(spaces)},{'seed':seed,'mechanism':mode,'local_variation':index>=8,'interior_wall_ids':interior,'public_real_building':False}

def defect(faces,seed,target_floor=1):
    ls=storeys(faces);target_floor=min(target_floor,len(ls)-1);l=ls[target_floor]
    eligible=[f for f in faces if f['category']==0 and vertical(f) and abs(min(v[2] for v in f['vertices'])-l['z0'])<.025 and abs(max(v[2] for v in f['vertices'])-l['z1'])<.025 and coverage(wall_line(f),l['footprint'].boundary)<.1]
    eligible=sorted(eligible,key=lambda f:digest([seed,sorted(f['vertices'])]));count=max(1,int(np.ceil(len(eligible)*SPEC['removal_fraction']))) if eligible else 0;ids={f['id'] for f in eligible[:count]}
    return [copy.deepcopy(f) for f in faces if f['id'] not in ids],{'target_floor':target_floor,'removed_face_ids':sorted(ids),'eligible_internal_faces':len(eligible),'removed_count':len(ids),'seed':seed,'reference_used_only_for_controlled_defect':True}

def generate_cases(cohort):
    if cohort=='independent':
        freeze=load(ROOT/'configs/paper_validation/method_freeze.json')
        for name,h in freeze['files'].items():assert sha256(ROOT/name)==h,name
        sources=[]
        for i in range(SPEC['buildings']):
            case=f'paper_test_{i:02}';out=ROOT/'data/paper_validation/independent'/case;out.mkdir(parents=True,exist_ok=True);faces,truth,meta=building(SPEC['seed_base']+i*SPEC['seed_step'],i);write_geo(out/'clean.geo',faces);dump(out/'reference.json',truth);dump(out/'generation.json',meta);sources.append({'case_id':case,'clean':str((out/'clean.geo').relative_to(ROOT)),'reference':str((out/'reference.json').relative_to(ROOT)),'generator':meta['mechanism'],'seed':meta['seed']})
        # Exact source duplicates are checked against all historically touched sets.
        def geomhash(path):return digest(sorted(digest([f['category'],sorted(f['vertices']),f.get('holes',{})]) for f in read_geo(ROOT/path)))
        old=[]
        for name in ['configs/v6/learning_inputs.json','configs/v6/test_inputs.json','configs/v5_1/existing_inputs.json','configs/v5_1/test_inputs.json','configs/v5_1/b0_inputs.json']:
            if (ROOT/name).exists():old+=load(ROOT/name)
        previous={geomhash(j['clean']) for j in {j['clean']:j for j in old}.values()};new=[geomhash(s['clean']) for s in sources];assert len(set(new))==len(new) and not set(new)&previous
        dump(ROOT/'results/paper_validation/new_building_inventory.json',{'spec':SPEC,'sources':sources,'geometry_sha256':new,'previous_unique_checked':len(previous),'freeze_sha256':sha256(ROOT/'configs/paper_validation/method_freeze.json'),'generated_after_freeze':True})
    else:
        js=load(ROOT/'configs/v6/learning_inputs.json');original=sorted({j['case_id']:j for j in js if j['domain']=='original' and j['split']=='development'}.values(),key=lambda j:j['case_id']);chosen=[original[0],original[len(original)//2]]
        known=load(ROOT/'configs/v6/test_inputs.json');chosen+=[next(j for j in known if j['case_id']==c) for c in ['v6_test_12','v6_test_13']]
        sources=[{k:j[k] for k in ['case_id','clean','reference']} for j in chosen]
    jobs=[]
    for source in sources:
        clean=read_geo(ROOT/source['clean']);obs,da=defect(clean,9151);target=da['target_floor'];base=ROOT/'data/paper_validation'/cohort/source['case_id'];base.mkdir(parents=True,exist_ok=True);dump(base/'defect.json',da)
        for intervention in SPEC['interventions']:
            mechanism,condition=intervention.split('_',1);x=condition in ['R1','R3','Arbitrary'];h=condition in ['R1','R2','Arbitrary'];audit={};faces=copy.deepcopy(obs)
            allowed=list(FAMILIES)
            if mechanism=='actual':
                if not x:faces,audit['cross']=remove_remote_internal_walls(faces,target)
                if not h or condition=='Arbitrary':faces,audit['horizontal']=horizontal_expression(faces,'arbitrary' if condition=='Arbitrary' else 'merged',SPEC['representation_seed'])
            else:allowed=[f for f in FAMILIES if (f!='horizontal' or h) and (f!='cross' or x)]
            folder=base/intervention;folder.mkdir(parents=True,exist_ok=True);write_geo(folder/'observed.geo',faces,anonymize=True);dump(folder/'audit.json',audit)
            jobs.append({**source,'id':source['case_id']+'__'+intervention,'cohort':cohort,'condition':condition,'mechanism':mechanism,'path':str((folder/'observed.geo').relative_to(ROOT)),'target_floor':target,'allowed':allowed,'defect':str((base/'defect.json').relative_to(ROOT)),'audit':str((folder/'audit.json').relative_to(ROOT)),'observed_sha256':sha256(folder/'observed.geo')})
        # Complete geometry protection is planned for every new building.
        if cohort=='independent':jobs.append({**source,'id':source['case_id']+'__clean','cohort':cohort,'condition':'clean','mechanism':'protection','path':source['clean'],'target_floor':target,'allowed':list(FAMILIES),'observed_sha256':sha256(ROOT/source['clean'])})
    dump(ROOT/f'configs/paper_validation/{cohort}_inputs.json',jobs);print('GENERATED',cohort,len(sources),'buildings',len(jobs),'inputs',flush=True)
    return jobs

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--cohort',choices=['development','independent'],default='development');args=a.parse_args();generate_cases(args.cohort)
