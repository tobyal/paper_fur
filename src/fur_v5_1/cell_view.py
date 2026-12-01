"""R3 arrangement with common 1mm input precision and complete adjacency edges.

A0 revealed false parallel walls from three-decimal CCR boundaries. The frozen
R3 source is reused via an explicit helper binding, never modified on disk.
"""
import copy,types
from shapely import set_precision
from shapely.geometry import mapping,shape,LineString
from fur_v3.candidates import storeys
from fur_v5_r3.cell_view import build as inherited_build,partition,spaces
from fur_v2.common.geometry import parts

def complete_segments(g):
    return [LineString([a,b]) for p in parts(g,'LineString') for a,b in zip(p.coords,list(p.coords)[1:]) if a!=b]

_build=types.FunctionType(inherited_build.__code__,{**inherited_build.__globals__,'line_segments':complete_segments})

def build(level,candidates):
    l=copy.deepcopy(level);cs=copy.deepcopy(candidates)
    l['footprint']=mapping(set_precision(shape(l['footprint']),.001))
    l['observed_lines']=[mapping(set_precision(shape(g),.001)) for g in l['observed_lines'] if set_precision(shape(g),.001).length>1e-8]
    for i in l['candidate_ids']:
        g=set_precision(LineString([cs[i]['a'],cs[i]['b']]),.001)
        if g.is_empty:raise ValueError('Candidate collapsed at common inference precision')
        cs[i]['a']=list(g.coords[0]);cs[i]['b']=list(g.coords[-1])
    result=_build(l,cs);result['numerical_protocol']='common 0.001m arrangement input; no short adjacency deletion'
    return result

def from_faces(faces):
    out=[];audit=[]
    for i,l in enumerate(storeys(faces)):
        level={'z0':l['z0'],'z1':l['z1'],'footprint':mapping(l['footprint']),
            'observed_lines':[mapping(g) for g in l['lines']],'candidate_ids':[],
            'initial_spaces':[],'initial_reliability':{}}
        a=build(level,[]);out+=spaces(a,partition(a,[])['labels'],f'cell_{i}')
        audit.append({'cells':len(a['cells']),'coverage_error_m2':a['coverage_error_m2']})
    return out,audit
