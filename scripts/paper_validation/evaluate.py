"""Reference-only recovery denominators and localized separation evaluation."""
from shapely.geometry import shape,Point
from shapely.ops import unary_union
import numpy as np
from fur_v2.evaluation.geometry import wall_groups,geometry_metrics
from fur_v3.candidates import line,coverage
from fur_v3.evaluation import measure
from fur.topology import relations
from common import reference_quality

def evaluate(prepared,result,clean,reference,target_floor=None,target_removed_ids=None):
    cs=result.get('candidates',prepared['candidates']);chosen=[cs[i] for i in result.get('selected',[])]
    truth={z:unary_union(ws) for z,ws in wall_groups(clean).items()};observed={z:unary_union(ws) for z,ws in wall_groups(prepared['normalized_faces']).items()}
    predicted={z:unary_union(ws) for z,ws in wall_groups(result['state']['faces']).items()};ss=result['state']['architectural_spaces']
    controlled=None
    if target_removed_ids is not None:
        remaining={z:unary_union(ws) for z,ws in wall_groups([f for f in clean if f['id'] not in set(target_removed_ids)]).items()}
        controlled={z:t.difference(remaining.get(z,unary_union([])).buffer(.03,cap_style=2)) for z,t in truth.items()}
    counts={'missing_global_m2':0.,'missing_in_domain_m2':0.,'candidate_covered_global_m2':0.,'candidate_covered_in_domain_m2':0.,'recovered_missing_m2':0.,'false_added_wall_m2':0.,'target_separations':0,'recovered_separations':0}
    byfloor=[];valid=reference_quality(reference)['valid']
    for z,t in sorted(truth.items()):
        li=next((i for i,l in enumerate(prepared['levels']) if abs(l['z0']-z[0])<.025 and abs(l['z1']-z[1])<.025),None)
        if target_floor is not None and li!=target_floor:continue
        refs=[s for s in reference['spaces'] if abs(s['z0']-z[0])<.025 and abs(s['z1']-z[1])<.025]
        refdomain=unary_union([shape(s['polygon']) for s in refs]);o=observed.get(z,unary_union([]));p=predicted.get(z,unary_union([]))
        target=(controlled[z] if controlled is not None else t.difference(o.buffer(.03,cap_style=2))).difference(refdomain.boundary.buffer(.03))
        domain=shape(prepared['levels'][li]['footprint']) if li is not None else unary_union([])
        c=unary_union([line(c) for c in cs if abs(c['z0']-z[0])<.025 and abs(c['z1']-z[1])<.025]);height=z[1]-z[0]
        r={'z0':z[0],'z1':z[1],'missing_global_m2':target.length*height,'missing_in_domain_m2':target.intersection(domain).length*height,'candidate_covered_global_m2':target.intersection(c.buffer(.03,cap_style=2)).length*height,'candidate_covered_in_domain_m2':target.intersection(domain).intersection(c.buffer(.03,cap_style=2)).length*height,'recovered_missing_m2':target.intersection(p.buffer(.03,cap_style=2)).length*height,'false_added_wall_m2':p.difference(o.buffer(.03,cap_style=2)).difference(t.buffer(.03,cap_style=2)).length*height,'target_separations':0,'recovered_separations':0}
        from fur_v2.common.geometry import line_segments
        for w in line_segments(target):
            if w.length<.2 or not valid:continue
            a,b=np.asarray(w.coords)[[0,-1]];d=(b-a)/w.length;mid=(a+b)/2;u=Point(mid+np.array([-d[1],d[0]])*.08);v=Point(mid-np.array([-d[1],d[0]])*.08)
            aa={s['id'] for s in refs if shape(s['polygon']).covers(u)};bb={s['id'] for s in refs if shape(s['polygon']).covers(v)}
            if not aa or not bb or aa&bb:continue
            r['target_separations']+=1
            floors=[s for s in ss if abs(s['z0']-z[0])<.025];pa={s['id'] for s in floors if shape(s['polygon']).covers(u)};pb={s['id'] for s in floors if shape(s['polygon']).covers(v)}
            r['recovered_separations']+=int(bool(pa and pb and not pa&pb) and coverage(w,p)>=.9)
        for k in counts:counts[k]+=r[k]
        byfloor.append(r)
    result_metrics=geometry_metrics(result['state']['faces'],prepared['normalized_faces'],clean)
    if valid:
        target_ss=ss;target_reference=reference
        if target_floor is not None:
            z0=prepared['levels'][target_floor]['z0'];target_ss=[s for s in ss if abs(s['z0']-z0)<.025];ref_ss=[s for s in reference['spaces'] if abs(s['z0']-z0)<.025];target_reference={**reference,'spaces':ref_ss,'adjacency':relations(ref_ss)}
        result_metrics.update(measure({'spaces':target_ss,'adjacency':relations(target_ss),'faces':result['state']['faces']},prepared['normalized_faces'],clean,target_reference));result_metrics.pop('matching',None)
    return {**result_metrics,**counts,'candidate_coverage_global':counts['candidate_covered_global_m2']/counts['missing_global_m2'] if counts['missing_global_m2']>1e-8 else None,'candidate_coverage_in_domain':counts['candidate_covered_in_domain_m2']/counts['missing_in_domain_m2'] if counts['missing_in_domain_m2']>1e-8 else None,'missing_recovery':counts['recovered_missing_m2']/counts['missing_global_m2'] if counts['missing_global_m2']>1e-8 else None,'separation_recovery':counts['recovered_separations']/counts['target_separations'] if counts['target_separations'] else None,'reference_valid':valid,'floor_denominators':byfloor,'denominator_policy':'all missing reference internal walls, including outside available observed domain; separate in-domain denominator; zero denominator is NA'}
