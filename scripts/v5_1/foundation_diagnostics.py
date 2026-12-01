"""Phase A D1-D7: reference access is confined to this evaluation driver."""
import sys,json,time,copy,traceback,argparse,subprocess,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo,vertical,sha256
from fur.evaluate import evaluate
from fur.topology import relations
from fur_v3.candidates import storeys
from fur_v4.recoverability import labels
from fur_v5_r3.cell_view import build,partition,spaces
from shapely.geometry import mapping

HISTORICAL=['2193_19_54_128_409','1196_26_63_131_358','5914_33_53_142_380']

def cell_from_faces(faces, module='original'):
    if module=='repaired':
        from fur_v5_1.cell_view import from_faces
        return from_faces(faces)
    out=[];records=[]
    for li,l in enumerate(storeys(faces)):
        level={'z0':l['z0'],'z1':l['z1'],'footprint':mapping(l['footprint']),
            'observed_lines':[mapping(w) for w in l['lines']], 'candidate_ids':[],
            'initial_spaces':[],'initial_reliability':{}}
        arr=build(level,[]);part=partition(arr,[]);out+=spaces(arr,part['labels'],f'diagnostic_cell_{li}');records.append({'cells':len(arr['cells']),'coverage_error_m2':arr['coverage_error_m2']})
    return out,records

def one(case_id,revision='original'):
    jobs=load(ROOT/'configs/v5/independent_inputs.json')+load(ROOT/'configs/v5/existing_inputs.json')
    cleanjob=next(j for j in jobs if j['case_id']==case_id and j['condition']=='H0' and j['variant']=='clean')
    truth=load(ROOT/cleanjob['reference']);clean=read_geo(ROOT/cleanjob['clean']);out=ROOT/f'experiments/v5_1/foundation/{revision}'/case_id;out.mkdir(parents=True,exist_ok=True)
    if (out/'results.json').exists():return
    rows=[]
    def record(name,callback):
        target=out/name;target.mkdir(parents=True,exist_ok=True);start=time.perf_counter()
        row={'case_id':case_id,'cohort':'known_bsp' if case_id.startswith('independent') else 'historical','experiment':name,'revision':revision}
        try:
            ss,faces,details=callback(target);state={'spaces':ss,'faces':faces,'adjacency':relations(ss)}
            row.update(status='ok',metrics=evaluate(state,truth),details=details)
            from fur.simulation import make_surfaces
            try:row['old_boundary_count']=len(make_surfaces(ss));row['old_boundary_status']='constructed_not_solver_validated'
            except Exception as exc:row['old_boundary_status']='failed';row['old_boundary_error']=repr(exc)
            dump(target/'state.json',state)
        except Exception as exc:row.update(status='failed',error=repr(exc),traceback=traceback.format_exc())
        row['seconds']=time.perf_counter()-start;dump(target/'result.json',row);rows.append(row);print(case_id,name,row['status'],row.get('metrics',{}).get('space_f1'),flush=True)
    def ccr(faces,target):
        from fur_v2.m3_space.native import reconstruct
        ss,audit=reconstruct(faces,'ccr',{},target);return ss,faces,audit
    def cell(faces,target):
        ss,audit=cell_from_faces(faces,revision);return ss,faces,{'construction':audit}
    record('D1-reference',lambda p:(truth['spaces'],clean,{'reference_only':True}))
    record('D2-full-walls-CCR',lambda p:ccr(clean,p))
    record('D3-full-walls-Cell',lambda p:cell(clean,p))
    for condition in ['H0','H3']:
        job=next(j for j in jobs if j['case_id']==case_id and j['condition']==condition and j['variant']!='clean')
        observed=read_geo(ROOT/job['path']);existing={f['id'] for f in observed};missing=[f for f in clean if f['category']==0 and vertical(f) and f['id'] not in existing]
        # A restoration control must remove residual shortened/corrupted wall
        # fragments as well. ID-only appending was not an exact-wall control.
        restored=[f for f in observed if not (f['category']==0 and vertical(f))]+[f for f in clean if f['category']==0 and vertical(f)]
        record('D4-'+condition+'-true-restoration-CCR',lambda p:ccr(restored,p))
        record('D4-'+condition+'-true-restoration-Cell',lambda p:cell(restored,p))
        prep=load(ROOT/job['preparation']);raw=load(ROOT/'experiments/v5_r3/matrix'/job['id']/'RAEK-V5/inference.json')
        def oracle(final,target):
            cs=raw['candidates'] if final else prep['candidates'];ys=labels(cs,clean);selected=[i for i,y in enumerate(ys) if y>=.9];ss=[]
            levels=[]
            if final:
                for t in raw['inference']['levels']:
                    l=copy.deepcopy(t['final_level']);l['candidate_ids']=[int(t['candidate_global_ids'][str(i)]) for i in t['final_candidates']];levels.append(l)
            else:levels=prep['levels']
            builder=build
            if revision=='repaired':
                from fur_v5_1.cell_view import build as builder
            for li,l in enumerate(levels):
                a=builder(l,cs);ss+=spaces(a,partition(a,selected)['labels'],f'oracle_{li}')
            return ss,observed,{'pool':'final' if final else 'initial','pool_candidates':len(cs),'selected':selected,
                'oracle_definition':'evaluation-only >=0.9 reference-wall support selection; not an optimization upper bound','source_sha256':sha256(ROOT/job['preparation']) if not final else sha256(ROOT/'experiments/v5_r3/matrix'/job['id']/'RAEK-V5/inference.json')}
        record('D5-'+condition+'-initial-oracle',lambda p:oracle(False,p))
        record('D6-'+condition+'-final-oracle',lambda p:oracle(True,p))
        same=raw['state']['faces']
        record('D7-'+condition+'-same-walls-CCR',lambda p:ccr(same,p))
        record('D7-'+condition+'-same-walls-Cell',lambda p:cell(same,p))
    dump(out/'results.json',rows)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--one');parser.add_argument('--revision',default='original');parser.add_argument('--workers',type=int,default=8);args=parser.parse_args()
    cases=[f'independent_bsp_{i:02}' for i in range(1,13)]+HISTORICAL
    if args.one:one(args.one,args.revision)
    else:
        def launch(case):
            folder=ROOT/f'experiments/v5_1/foundation/{args.revision}'/case;folder.mkdir(parents=True,exist_ok=True)
            with (folder/'process.log').open('a') as stream:return subprocess.run([sys.executable,__file__,'--one',case,'--revision',args.revision],stdout=stream,stderr=subprocess.STDOUT,cwd=ROOT).returncode
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            for case,rc in zip(cases,pool.map(launch,cases)):print(case,rc,flush=True)
        rows=[r for case in cases for r in load(ROOT/f'experiments/v5_1/foundation/{args.revision}'/case/'results.json')]
        dump(ROOT/f'results/v5_1/foundation_{args.revision}.json',rows)
