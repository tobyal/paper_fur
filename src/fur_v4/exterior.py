"""Observed-only exterior candidate support and preservation alternatives."""
import copy
import numpy as np
from shapely.geometry import Point,shape
from shapely.ops import unary_union
from fur.io import wall_line
from fur_v3.candidates import storeys,line,coverage,generate
from fur_v2.m2_recovery import exterior_candidates
from fur_v2.common.geometry import add_walls
from fur_v2.m3_space.native import reconstruct

def prepare_variant(prepared,out,policy):
    normalized=prepared['normalized_faces'];levels=storeys(normalized);rawspaces,rawaudit=reconstruct(normalized,'ccr',{},out/'raw_ccr');selected=[];records=[]
    for li,lev in enumerate(levels):
        observed=unary_union(lev['lines']);glass=unary_union([wall_line(f) for f in lev['glass']]);neighbor=unary_union([w for j in [li-1,li+1] if 0<=j<len(levels) for w in levels[j]['lines']])
        existing=unary_union([shape(s['polygon']) for s in rawspaces if abs(s['z0']-lev['z0'])<.02]);area_coverage=existing.intersection(lev['footprint']).area/max(lev['footprint'].area,1e-9)
        for c in exterior_candidates(lev):
            g=line(c);endpoints=sum(observed.distance(Point(p))<.03 for p in [c['a'],c['b']]);opening=coverage(g,glass);adjacent=coverage(g,neighbor)
            support=endpoints>=1 or opening>=.5 or adjacent>=.5
            accept=policy=='Original' or support
            if policy=='StructurePreserving' and area_coverage>=.98 and opening<.1:accept=False
            records.append({'candidate':c,'endpoints':endpoints,'opening_support':opening,'adjacent_support':adjacent,'raw_ccr_footprint_coverage':area_coverage,'accepted':accept})
            if accept:selected.append(c)
    faces=add_walls(normalized,selected)
    for f in faces[len(normalized):]:f['id']=f['id'].replace('v2_inferred_','v3_exterior_')
    initial,ca=reconstruct(faces,'ccr',{},out/'selected_ccr');cs,levs=generate(faces,initial)
    variant={**prepared,'faces':faces,'initial_spaces':initial,'candidates':cs,'levels':levs,'ccr':ca,'exterior':{'policy':policy,'candidates':selected,'support_records':records,'raw_ccr':rawaudit}}
    return variant
