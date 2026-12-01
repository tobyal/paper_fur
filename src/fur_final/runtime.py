"""Exact buffer memoization scoped to one original Cell build invocation."""
import contextlib,types,time,functools
from shapely import get_precision

@contextlib.contextmanager
def candidate_context_cache():
    """Memoize pure immutable observed-geometry operations, not feature values."""
    import fur_v5_1.candidates as candidates
    import fur_paper.paper_pipeline as paper
    import fur_v5_r3.geometry as geometry
    original=candidates.node_pool;old_paper=paper.node_pool;audit=[]
    def node(*args,**kwargs):
        start=time.perf_counter();retained={};counts={'identity_hits':0,'identity_misses':0}
        def identity(fn):
            def cached(obj):
                k=(fn,id(obj))
                if k not in retained:retained[k]=(obj,fn(obj));counts['identity_misses']+=1
                else:counts['identity_hits']+=1
                return retained[k][1]
            return cached
        @functools.lru_cache(maxsize=8192)
        def buffered(g,precision,tol):return g.buffer(tol,cap_style=2)
        def coverage(a,b,tol=.025):
            return min(1.,a.intersection(buffered(b,get_precision(b),tol)).length/max(a.length,1e-12)) if not b.is_empty else 0.
        @functools.lru_cache(maxsize=256)
        def union(key):return geometry.unary_union([g for g,precision in key])
        def unary(values):return union(tuple((g,get_precision(g)) for g in values))
        scope={**geometry.feature_candidate.__globals__,'coverage':coverage,'unary_union':unary,
               **{name:identity(getattr(geometry,name)) for name in ['shape','horizontal_polygon','horizontal','vertical','wall_line']}}
        feature=types.FunctionType(geometry.feature_candidate.__code__,scope)
        features=types.FunctionType(candidates.features.__code__,{**candidates.features.__globals__,'feature_candidate':feature,'coverage':coverage},argdefs=candidates.features.__defaults__)
        fn=types.FunctionType(original.__code__,{**original.__globals__,'coverage':coverage,'features':features},argdefs=original.__defaults__)
        try:return fn(*args,**kwargs)
        finally:audit.append({**counts,'buffer_cache':buffered.cache_info()._asdict(),'union_cache':union.cache_info()._asdict(),'seconds':time.perf_counter()-start})
    candidates.node_pool=node;paper.node_pool=node
    try:yield audit
    finally:candidates.node_pool=original;paper.node_pool=old_paper

@contextlib.contextmanager
def cell_buffer_cache():
    import fur_v5_1.cell_view as cell
    original=cell._build
    audit=[]
    def build(*args,**kwargs):
        cache={};hits=0;misses=0;start=time.perf_counter()
        def coverage(a,b,tol=.025):
            nonlocal hits,misses
            if b.is_empty:return 0.
            key=(id(b),tol)
            if key not in cache:
                # Retain b so an id cannot be recycled during this invocation.
                cache[key]=(b,b.buffer(tol,cap_style=2));misses+=1
            else:hits+=1
            return min(1.,a.intersection(cache[key][1]).length/max(a.length,1e-12))
        fn=types.FunctionType(original.__code__,{**original.__globals__,'coverage':coverage})
        try:return fn(*args,**kwargs)
        finally:audit.append({'buffer_hits':hits,'buffer_misses':misses,'seconds':time.perf_counter()-start})
    cell._build=build
    try:yield audit
    finally:cell._build=original
