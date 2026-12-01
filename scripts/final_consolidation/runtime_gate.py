"""Check exact Cell output equality before enabling computation-only caching."""
from common import *
from fur_final.runtime import cell_buffer_cache,candidate_context_cache
from fur_v5_1.cell_view import build

def main():
    from shapely.geometry import Polygon,LineString,mapping
    level={'z0':0.,'z1':3.,'footprint':mapping(Polygon([(0,0),(9,0),(9,6),(0,6)])),
           'observed_lines':[mapping(LineString(x)) for x in [[(0,0),(9,0)],[(9,0),(9,6)],[(9,6),(0,6)],[(0,6),(0,0)],[(3,0),(3,3)]]],
           'candidate_ids':[0,1],'initial_spaces':[],'initial_reliability':{}}
    cs=[{'a':[3,3],'b':[3,6],'dual_support':1.},{'a':[0,3],'b':[9,3],'dual_support':.5}]
    checks=[]
    for l,c in [(level,cs),({**level,'candidate_ids':[]},[])]:
        a=build(l,c)
        with cell_buffer_cache() as audit:b=build(l,c)
        assert a==b
        checks.append({'exact_equal':True,'cells':len(a['cells']),'edges':len(a['edges']),'digest':digest(a),'cache':audit})
    # Real frozen observed geometry, using one historical development floor.
    paths=sorted((BASE/'development').glob('**/prepared.json'))
    if not paths:paths=sorted((ROOT/'experiments/paper_validation').glob('**/prepared.json'))
    for path in paths:
        p=load(path)
        levels=p.get('levels',[])
        eligible=[l for l in levels if len(l.get('observed_lines',[]))<=40 and len(l.get('candidate_ids',[]))<=40]
        if not eligible:continue
        l=eligible[0];a=build(l,p['candidates'])
        with cell_buffer_cache() as audit:b=build(l,p['candidates'])
        assert a==b
        checks.append({'source':str(path.relative_to(ROOT)),'source_sha256':sha256(path),'exact_equal':True,'cells':len(a['cells']),'edges':len(a['edges']),'digest':digest(a),'cache':audit});break
    assert len(checks)==3,'A real frozen floor is required in addition to mechanism cases'
    dump(RESULTS/'C5_runtime_equivalence.json',{'method':'same original build code and coverage formula; cache immutable support.buffer(tol,cap_style=2) per build; no spatial prefilter, thresholds or geometry changes','checks':checks})
    import fur_v5_1.candidates as candidates
    from fur_v3.candidates import line
    raw=[(line(p['candidates'][i]),'horizontal',{'runtime_equivalence_case':True}) for i in l['candidate_ids'][:8]]
    a=candidates.node_pool(l,[],p['normalized_faces'],p['levels'],raw)
    with candidate_context_cache() as cache:b=candidates.node_pool(l,[],p['normalized_faces'],p['levels'],raw)
    assert a and a==b
    dump(RESULTS/'C5_candidate_runtime_equivalence.json',{'exact_equal':True,'candidate_count':len(a),'all_features_sources_proofs_geometry_equal':True,'digest':digest(a),'source':str(path.relative_to(ROOT)),'source_sha256':sha256(path),'cache':cache,'scope':'pure operation memoization within one original node_pool invocation; identical source bytecode and unchanged feature formulas'})
    print('Exact Cell equivalence:',len(checks),flush=True)

if __name__=='__main__':main()
