"""Reference-only candidate analysis; never imported by the inference engine."""
from shapely.ops import unary_union
from shapely.geometry import shape
from fur_v2.evaluation.geometry import wall_groups
from fur_v2.common.geometry import parts
from fur_v3.candidates import line,coverage
SOURCES=['v1_horizontal','wall_extension','collinear_gap','adjacent_storey','opening_host','initial_ccr']

def labels(candidates,clean):
    groups={z:unary_union(ls) for z,ls in wall_groups(clean).items()}
    return [coverage(line(c),groups.get((round(c['z0'],3),round(c['z1'],3)),unary_union([])),.03) for c in candidates]

def sources(prepared,clean):
    cs=prepared['candidates'];truth={z:unary_union(ls) for z,ls in wall_groups(clean).items()};observed={z:unary_union(ls) for z,ls in wall_groups(prepared['normalized_faces']).items()};rows=[]
    for source in ['all']+SOURCES:
        n=area=false=missing=covered=exclusive=0.
        for lev in prepared['levels']:
            z=(round(lev['z0'],3),round(lev['z1'],3));height=z[1]-z[0];foot=shape(lev['footprint']);t=truth.get(z,unary_union([]));o=observed.get(z,unary_union([]))
            target=t.difference(o.buffer(.03,cap_style=2)).difference(foot.boundary.buffer(.03,cap_style=2))
            subset=[c for c in cs if abs(c['z0']-z[0])<.02 and (source=='all' or source in c['sources'])]
            g=unary_union([line(c) for c in subset]);other=unary_union([line(c) for c in cs if abs(c['z0']-z[0])<.02 and source not in c['sources']])
            # Other-source union includes multi-source candidates: exclusive means no alternative source can cover it.
            if source!='all':other=unary_union([line(c) for c in cs if abs(c['z0']-z[0])<.02 and any(s!=source for s in c['sources'])])
            hit=unary_union(parts(target.intersection(g.buffer(.03,cap_style=2),grid_size=1e-7),'LineString'));n+=len(subset);area+=g.length*height;false+=g.difference(t.buffer(.03,cap_style=2)).length*height
            missing+=target.length*height;covered+=hit.length*height;exclusive+=(hit if source=='all' else hit.difference(other.buffer(.03,cap_style=2))).length*height
        rows.append({'source':source,'candidates':int(n),'candidate_area_m2':area,'false_candidate_area_m2':false,'missing_wall_area_m2':missing,
                     'covered_wall_area_m2':covered,'coverage':covered/missing if missing>1e-6 else None,'exclusive_coverage':exclusive/missing if missing>1e-6 else None})
    # Pairwise source overlap is measured on the missing-wall reference, not candidate counts.
    overlaps=[]
    for ai,a in enumerate(SOURCES):
        for b in SOURCES[ai+1:]:
            area=0.
            for lev in prepared['levels']:
                z=(round(lev['z0'],3),round(lev['z1'],3));foot=shape(lev['footprint'])
                target=truth.get(z,unary_union([])).difference(observed.get(z,unary_union([])).buffer(.03,cap_style=2)).difference(foot.boundary.buffer(.03,cap_style=2))
                ga=unary_union([line(c) for c in cs if abs(c['z0']-z[0])<.02 and a in c['sources']]);gb=unary_union([line(c) for c in cs if abs(c['z0']-z[0])<.02 and b in c['sources']])
                hit=unary_union(parts(target.intersection(ga.buffer(.03,cap_style=2),grid_size=1e-7),'LineString'))
                area+=hit.intersection(gb.buffer(.03,cap_style=2),grid_size=1e-7).length*(z[1]-z[0])
            overlaps.append({'source_a':a,'source_b':b,'shared_covered_area_m2':area})
    return {'sources':rows,'overlaps':overlaps,'overlap_precision_grid_m':1e-7,'scope':'line-length overlap; isolated point contacts excluded'}
