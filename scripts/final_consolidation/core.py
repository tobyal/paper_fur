"""C1 paired audit and common canonical models; references only in this driver."""
import argparse,traceback,time,copy
from common import *
from fur.io import read_geo
from fur.topology import relations
from fur_v3.pipeline import add_selected
from fur_v3.spatial_hypotheses import build,partition,spaces
from fur_final.structural import historical,architectural,run
from fur_final.knowledge import integrate
from fur_v5_1.engineering import assemble
from fur_v5_r3.knowledge_graph import engineering_view

def save(folder,ss,faces,provenance,p=None,r=None):
    folder.mkdir(parents=True,exist_ok=True)
    state,audit,g=integrate(p,r,ss) if p is not None else assemble(ss,faces)
    dump(folder/'state.json',state);dump(folder/'audit.json',audit);dump(folder/'provenance.json',provenance);g.save(folder/'graph')
    return state,audit,g

def one(job):
    out=BASE/'core'/job['id'];out.mkdir(parents=True,exist_ok=True);start=time.perf_counter();row={'id':job['id'],'case_id':job['case_id'],'condition':job['condition'],'variant':job['variant']}
    if (out/'result.json').exists():return load(out/'result.json')
    try:
        p,r,aa,prov=historical(job);ss=architectural(p,aa,r['selected']);folder=out/'Integrated-EGKR'
        state,audit,g=save(folder,ss,r['state']['faces'],prov,p,r)
        view=engineering_view(graph_from(folder/'graph'))
        checks={'input_hash':p['input_sha256']==sha256(ROOT/job['path']),'physical_faces':digest(sorted(state['faces'],key=lambda x:x['id']))==digest(sorted(r['state']['faces'],key=lambda x:x['id'])),
          'architectural_spaces':digest(state['architectural_spaces'])==digest(ss),'raw_adjacency':digest(relations(state['architectural_spaces']))==digest(relations(ss)),
          'rdf_boundary_roundtrip':digest(sorted(view['boundaries'],key=lambda x:x['name']))==digest(sorted([{k:v for k,v in b.items() if k!='derived_from'} for b in state['boundaries']],key=lambda x:x['name']))}
        # Stable physical/exterior/opening signatures are independent of thermal tiling.
        checks['exterior_and_windows']=digest([f for f in sorted(state['faces'],key=lambda x:x['id']) if not f['id'].startswith('v3_candidate_')])==digest([f for f in sorted(r['state']['faces'],key=lambda x:x['id']) if not f['id'].startswith('v3_candidate_')])
        measured=[]
        for method in ['CCR-Full','GeometryEvidence','Full-V4']:
            path=ROOT/'experiments/v4/matrix'/job['id']/method/'result.json';old=load(path);measured.append({'method':method,'status':old['status'],'metrics':old.get('metrics'),'source':str(path.relative_to(ROOT)),'source_sha256':sha256(path)})
        measured.append({**measured[-1],'method':'Integrated-EGKR','metric_reuse_basis':'same physical walls and original architectural partition; common thermal model assessed separately'})
        row.update(status='ok',checks=checks,provenance=prov,methods=measured,candidates=len(p['candidates']),selected=len(r['selected']),architectural_spaces=len(ss),thermal_spaces=len(state['spaces']),geometry_valid=audit['geometry']['valid'],semantic_valid=audit['semantic']['conforms'],posthoc_validation_count=audit['integration']['queried_posthoc_candidates'])
        if job['case_id'] in load(CONFIG/'protocol.json')['C3']['buildings'] and job['variant']=='missing_interior_L3_S31':
            save(out/'Full-V4',ss,r['state']['faces'],{**prov,'role':'common canonical Full-V4 without candidate assertion layer'})
            old=load(ROOT/'experiments/v4/matrix'/job['id']/'CCR-Full/inference.json');save(out/'CCR-Full',old['state']['spaces'],old['state']['faces'],{'source':'frozen original CCR measured geometry'})
            # Observed-only cells, no recovered walls and no CCR automatic fill.
            from fur_v3.candidates import generate
            _,levs=generate(p['normalized_faces'],[]);oa=[build({**l,'candidate_ids':[]},[]) for l in levs];oss=[s for i,a in enumerate(oa) for s in spaces(a,partition(a,[])['labels'],f'observed_{i}')]
            save(out/'Observed-Partial',oss,p['normalized_faces'],{'role':'direct observed walls; observed footprint; zero inferred candidates'})
    except Exception as exc:row.update(status='failed',error=repr(exc),traceback=traceback.format_exc())
    row['seconds']=time.perf_counter()-start;dump(out/'result.json',row);return row

def gate(job):
    p,old,aa,prov=historical(job);out=BASE/'development'/job['id'];newp,r,newa=run(read_geo(ROOT/job['path']),out)
    checks={k:digest(p[k])==digest(newp[k]) for k in ['faces','candidates','levels']};checks.update(probabilities=digest(old['probabilities'])==digest(r['probabilities']),selected=sorted(old['selected'])==sorted(r['selected']),architectural=digest(architectural(p,aa,old['selected']))==digest(architectural(newp,newa,r['selected'])))
    dump(out/'gate.json',{'checks':checks,'all_equal':all(checks.values()),'old':prov});print(job['id'],checks,flush=True)
    assert all(checks.values()),'Frozen structural replay mismatch'

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--one');ap.add_argument('--gate',action='store_true');ap.add_argument('--finish',action='store_true');ap.add_argument('--workers',type=int,default=8);a=ap.parse_args()
    jobs=load(CONFIG/'development_inputs.json' if a.gate else CONFIG/'core_inputs.json')
    if a.gate:
        for j in jobs:gate(j)
    elif a.one:print(one(next(j for j in jobs if j['id']==a.one))['status'],flush=True)
    else:
        if not a.finish:workers(__file__,[j['id'] for j in jobs],a.workers)
        rows=[load(BASE/'core'/j['id']/'result.json') for j in jobs];dump(RESULTS/'C1_cases.json',rows);csvfile(RESULTS/'C1_cases.csv',[{k:v for k,v in r.items() if k not in ['methods','provenance','traceback']} for r in rows]);print('C1',len(rows),sum(r['status']=='ok' for r in rows),flush=True)
