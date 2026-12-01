"""Evaluation-only gross vertical-wall coverage independent of height fragments.

Retains the inherited line-extrusion/gross-wall metric and 0.03 m tolerance,
but intersects all three representations with one common height partition.
Never used by generation, scoring, guards or structural selection.
"""
from shapely.ops import unary_union
from fur.io import vertical,wall_line

def wall_area_metrics(predicted,observed,reference,tolerance=.03):
    sets=[[f for f in fs if f['category']==0 and vertical(f)] for fs in [predicted,observed,reference]]
    records=[[(min(v[2] for v in f['vertices']),max(v[2] for v in f['vertices']),wall_line(f)) for f in fs] for fs in sets]
    heights=sorted({round(z,6) for rs in records for a,b,g in rs for z in [a,b]});tp=tt=mp=mt=added=missing=recovered=false_added=0.
    for z0,z1 in zip(heights,heights[1:]):
        h=z1-z0;mid=(z0+z1)/2
        if h<=1e-6:continue
        p,o,t=[unary_union([g for a,b,g in rs if a-1e-6<mid<b+1e-6]) for rs in records]
        pb,ob,tb=[g.buffer(tolerance,cap_style=2) for g in [p,o,t]];new=p.difference(ob);lost=t.difference(ob)
        tp+=p.length*h;tt+=t.length*h;mp+=p.intersection(tb).length*h;mt+=t.intersection(pb).length*h;added+=new.length*h;missing+=lost.length*h;recovered+=lost.intersection(pb).length*h;false_added+=new.difference(tb).length*h
    return {'wall_precision':mp/max(tp,1e-12),'wall_recall':mt/max(tt,1e-12),'wall_surface_f1':(mp+mt)/max(tp+tt,1e-12),'added_wall_area_m2':added,'missing_wall_area_m2':missing,'recovered_missing_wall_area_m2':recovered,'missing_wall_recall':recovered/missing if missing>1e-6 else None,'false_added_wall_area_m2':false_added,'new_wall_precision':1-false_added/added if added>1e-6 else None,'evaluation_tolerance_m':tolerance,'wall_area_definition':'inherited gross vertical line-extrusion coverage on common height intervals; union of fragments, not fragment counts'}

def checks():
    def wall(z0,z1,x=0):return {'id':'test','category':0,'vertices':[[x,0,z0],[x,2,z0],[x,2,z1],[x,0,z1]],'normal':[1,0,0],'holes':{}}
    full=[wall(0,4)];split=[wall(0,2),wall(2,4)]
    r=wall_area_metrics(split,full,full);assert r['added_wall_area_m2']==r['false_added_wall_area_m2']==0 and abs(r['wall_surface_f1']-1)<1e-12
    r=wall_area_metrics(full,[wall(0,2)],full);assert abs(r['missing_wall_area_m2']-4)<1e-8 and abs(r['recovered_missing_wall_area_m2']-4)<1e-8
    r=wall_area_metrics(full+[wall(0,4,2)],full,full);assert abs(r['false_added_wall_area_m2']-8)<1e-8
    return {'height_fragment_invariance':True,'partial_height_recovery':True,'extra_parallel_wall_area':True,'scope':'metric unit checks, not experimental measurements'}
