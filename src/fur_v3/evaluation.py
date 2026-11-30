"""Reference-only measurements; this module is never imported by inference."""
import numpy as np
from shapely.geometry import shape
from shapely.ops import unary_union
from fur.evaluate import evaluate
from fur.simulation import make_surfaces
from fur_v2.evaluation.geometry import geometry_metrics,wall_groups
from .knowledge_reasoning import correspondence,SurfaceIndex
from .candidates import line,coverage

def measure(state,observed,clean,reference,engineering=None):
    metrics=evaluate(state,reference);metrics.update(geometry_metrics(state['faces'],observed,clean))
    pp=[shape(s['polygon']) for s in state['spaces']];tt=[shape(s['polygon']) for s in reference['spaces']]
    overlap=np.zeros((len(pp),len(tt)))
    for i,p in enumerate(pp):
        for j,t in enumerate(tt):
            a,b=state['spaces'][i],reference['spaces'][j]
            overlap[i,j]=p.intersection(t).area*max(0,min(a['z1'],b['z1'])-max(a['z0'],b['z0']))
    pv=np.array([s['volume'] for s in state['spaces']]);tv=np.array([s['volume'] for s in reference['spaces']])
    substantial=overlap>np.maximum(.01,.01*np.minimum(pv[:,None],tv[None,:]))
    metrics.update(split_reference_spaces=int((substantial.sum(axis=0)>1).sum()),merged_prediction_spaces=int((substantial.sum(axis=1)>1).sum()),
                   omitted_reference_spaces=int((overlap.sum(axis=0)<.01).sum()),unmatched_prediction_spaces=int((overlap.sum(axis=1)<.01).sum()))
    if engineering:
        ka=engineering['knowledge'];metrics.update({k:ka[k] for k in ['boundary_coverage','uncovered_boundaries','unhosted_openings','geometry_constraint_violation_rate','node_count','edge_count']})
        matching={m['prediction']:m['reference'] for m in metrics['matching']};ref_surfaces=make_surfaces(reference['spaces']);by={}
        for s in ref_surfaces:by.setdefault(s['zone'],[]).append({'id':s['name'],'vertices':s['vertices']})
        by={k:SurfaceIndex(v) for k,v in by.items()}
        faces={f['id']:f for f in state['faces']};clean_opaque=SurfaceIndex([f for f in clean if f['category']==0]);element_correct={}
        def correctness(identifier):
            if identifier not in element_correct:element_correct[identifier]=correspondence(faces[identifier]['vertices'],clean_opaque)[1]
            return element_correct[identifier]
        boundary_dict={s['name']:s for s in state['boundaries']};num=den=0.
        for r in ka['boundary_element_links']:
            b=boundary_dict[r['boundary']];refcov=correspondence(b['vertices'],by.get(matching.get(b['zone']),[]))[1]
            elementcov=min(1.,sum(l['fraction']*correctness(l['element']) for l in r['links']))
            num+=r['area']*min(refcov,elementcov);den+=r['area']
        metrics['boundary_element_accuracy']=num/den if den else None
        # A host link is correct only if its predicted host is supported by clean geometry.
        values=[]
        for r in ka['opening_host_links']:
            truecov=correspondence(faces[r['opening']]['vertices'],clean_opaque)[1]
            if truecov>=.9:values.append(min(1.,sum(l['fraction']*correctness(l['element']) for l in r['links'])))
        metrics['opening_host_accuracy']=float(np.mean(values)) if values else None
        metrics['opening_host_reference_eligible']=len(values)
    return metrics

def pool_metrics(candidates,prepared,clean):
    truth={z:unary_union(ls) for z,ls in wall_groups(clean).items()};observed={z:unary_union(ls) for z,ls in wall_groups(prepared['normalized_faces']).items()}
    sources=sorted({s for c in candidates for s in c['sources']});rows=[]
    for name in ['V1_horizontal','V3_all']+sources:
        subset=[c for c in candidates if name=='V3_all' or ('v1_horizontal' in c['sources'] if name=='V1_horizontal' else name in c['sources'])]
        pool_area=false_area=missing_area=covered=0.
        for level in prepared['levels']:
            z=round(level['z0'],3),round(level['z1'],3);height=z[1]-z[0];foot=shape(level['footprint']);t=truth.get(z,unary_union([]));o=observed.get(z,unary_union([]))
            missing=t.difference(o.buffer(.03,cap_style=2)).difference(foot.boundary.buffer(.03,cap_style=2))
            g=unary_union([line(c) for c in subset if abs(c['z0']-z[0])<.01]);pool_area+=g.length*height
            false_area+=g.difference(t.buffer(.03,cap_style=2)).length*height;missing_area+=missing.length*height
            covered+=missing.intersection(g.buffer(.03,cap_style=2)).length*height
        rows.append({'pool':name,'candidates':len(subset),'pool_area_m2':pool_area,'false_candidate_area_m2':false_area,
                     'missing_interior_area_m2':missing_area,'covered_missing_interior_area_m2':covered,
                     'candidate_coverage':covered/missing_area if missing_area>1e-6 else None})
    return rows
