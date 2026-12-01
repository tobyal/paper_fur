"""Post-freeze independent cohort; exact observed-geometry duplicate audit."""
import sys,argparse,copy,numpy as np
from shapely.geometry import box
from shapely.ops import unary_union
from common import ROOT,load,dump,digest,sha256,run_workers
from fur.io import read_geo,write_geo
from fur.topology import space_record,relations
from fur_v4.information import transform,fraction,polygon_faces
from fur_v2.common.geometry import line_segments,add_walls
from fur_v3.candidates import coverage
from fur_v5_1.candidates import prepare
sys.path.insert(0,str(ROOT/'scripts/v5'))
from independent_buildings import build as bsp

SPEC={'buildings':16,'BSP':12,'corridor':4,'seed_base':6401001,'seed_step':101,'conditions':['H0','H3','H5','I4'],'variants':['clean','missing'],'removal_fraction':.35,'corruption_seed':6151,'external_public_buildings':0}

def corridor(seed,index):
    rng=np.random.default_rng(seed);width=float(rng.integers(32,49));depth=float(rng.integers(20,29));cy=depth*.5;cw=float(rng.integers(3,5));count=4+index%3;fractions=np.r_[0,np.cumsum(rng.uniform(.8,1.2,count))];xs=fractions/fractions[-1]*width;foot=box(0,0,width,depth);faces=[];ss=[];interior=[];counts=[]
    for li in range(3+index%2):
        rooms=[box(0,cy-cw/2,width,cy+cw/2)]+[box(xs[i],a,xs[i+1],b) for a,b in [(0,cy-cw/2),(cy+cw/2,depth)] for i in range(count)]
        if index%2 and li==2:rooms=[rooms[0],rooms[1].union(rooms[2])]+rooms[3:]
        z0,z1=round(li*3.2,5),round((li+1)*3.2,5);counts.append(len(rooms))
        for ri,p in enumerate(rooms):ss.append(space_record(f'corridor_{li}_{ri}',p,z0,z1));faces+=polygon_faces(p,z0,1,f'f_{li}_{ri}')+polygon_faces(p,z1,-1,f'c_{li}_{ri}')
        walls=line_segments(unary_union([p.boundary for p in rooms]));generated=add_walls([],[{'a':list(w.coords[0]),'b':list(w.coords[-1]),'z0':z0,'z1':z1} for w in walls])
        for wi,(w,f) in enumerate(zip(walls,generated)):
            f['id']=f'corridor_wall_{li}_{wi}'
            if coverage(w,foot.boundary)<.1:interior.append(f['id'])
            elif w.length>3 and wi%2==0:
                a,b=np.asarray(w.coords)[[0,-1]];u,v=a+.2*(b-a),a+.8*(b-a);vertices=[[*u,z0+1],[*v,z0+1],[*v,z0+2.4],[*u,z0+2.4]];f['holes']={'window':vertices};faces.append({'id':f'window_{li}_{wi}','category':1,'normal':f['normal'],'vertices':vertices,'holes':{}})
            faces.append(f)
    return faces,{'spaces':ss,'adjacency':relations(ss)},{'seed':seed,'mechanism':'central corridor with repeated equal-source floor subdivision; odd-index top floor adjoining-room merge','contour':'rectangle','storeys':3+index%2,'room_counts':counts,'interior_wall_ids':interior,'public_real_building':False}

def geometry_hash(path):
    return digest(sorted([digest([f['category'],sorted(f['vertices']),f.get('holes',{})]) for f in read_geo(path)]))

def generate():
    freeze=ROOT/'configs/v6/method_freeze.json';assert freeze.exists();f=load(freeze)
    for name,h in f['files'].items():assert sha256(ROOT/name)==h,name
    jobs=[];inventory=[]
    for i in range(SPEC['buildings']):
        case=f'v6_test_{i:02}';out=ROOT/'data/v6/test'/case;out.mkdir(parents=True,exist_ok=True);seed=SPEC['seed_base']+SPEC['seed_step']*i;faces,truth,meta=(bsp(seed,i) if i<12 else corridor(seed,i-12));write_geo(out/'clean.geo',faces);dump(out/'reference.json',truth);dump(out/'generation.json',meta)
        inventory.append({'case_id':case,'domain':'bsp' if i<12 else 'corridor','seed':seed,'clean_sha256':sha256(out/'clean.geo'),'geometry_sha256':geometry_hash(out/'clean.geo'),'metadata':meta})
        for variant in SPEC['variants']:
            base=copy.deepcopy(faces)
            if variant=='missing':base=[f for f in base if f['id'] not in meta['interior_wall_ids'] or fraction(f['id'],6151,'v6_removal')>=.35]
            for condition in SPEC['conditions']:
                ident=case+'__'+variant+'__'+condition;obs,audit=transform(base,condition,6151);path=out/ident/'observed.geo';write_geo(path,obs);dump(path.parent/'audit.json',audit);jobs.append({'id':ident,'case_id':case,'cohort':'v6_independent','domain':'bsp' if i<12 else 'corridor','split':'test','variant':variant,'condition':condition,'path':str(path.relative_to(ROOT)),'clean':str((out/'clean.geo').relative_to(ROOT)),'reference':str((out/'reference.json').relative_to(ROOT)),'preparation':f'experiments/v6/prepared/{ident}/prepared.json'})
    assert len({r['geometry_sha256'] for r in inventory})==len(inventory)
    old=[]
    for name in ['configs/v6/learning_inputs.json','configs/v5_1/existing_inputs.json','configs/v5_1/test_inputs.json','configs/v5_1/b0_inputs.json']:
        if (ROOT/name).exists():old+=load(ROOT/name)
    hashes={geometry_hash(ROOT/j['clean']):j['case_id'] for j in {j['case_id']:j for j in old}.values()};overlaps=[r for r in inventory if r['geometry_sha256'] in hashes];assert not overlaps,overlaps
    dump(ROOT/'configs/v6/test_inputs.json',jobs);dump(ROOT/'results/v6/test_inventory.json',{'specification':SPEC,'buildings':inventory,'freeze_sha256':sha256(freeze),'no_exact_geometry_duplicates_with_prior_cases':True,'prior_unique_buildings_checked':len(hashes),'limitation':'exact canonical surface comparison, not a claim of morphologically independent real-world distributions'})
    return jobs

def one(j):
    path=ROOT/j['preparation'];path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():assert load(path)['input_sha256']==sha256(ROOT/j['path']);return
    p=prepare(read_geo(ROOT/j['path']),path.parent);p['input_sha256']=sha256(ROOT/j['path']);dump(path,p)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--one');p.add_argument('--workers',type=int,default=32);a=p.parse_args();js=load(ROOT/'configs/v6/test_inputs.json') if (ROOT/'configs/v6/test_inputs.json').exists() else generate()
    if a.one:one(next(j for j in js if j['id']==a.one))
    else:run_workers(__file__,[j['id'] for j in js],a.workers)
