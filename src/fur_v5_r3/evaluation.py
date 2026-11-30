"""Reference-only evaluation. Never imported by V5 inference or operation callbacks."""
import numpy as np
from shapely.geometry import shape
from shapely.ops import unary_union
from fur_v2.evaluation.geometry import wall_groups
from fur_v3.candidates import line,storeys,coverage
from fur_v4.recoverability import labels
from .cell_view import build
from fur_v3.spatial_hypotheses import partition,spaces
from fur.topology import relations
from fur.evaluate import evaluate

def candidate_coverage(candidates,levels,observed,clean):
    truth={z:unary_union(ls) for z,ls in wall_groups(clean).items()};seen={z:unary_union(ls) for z,ls in wall_groups(observed).items()};reference=storeys(clean)
    rows=[]
    for lev in reference:
        z=(round(lev['z0'],3),round(lev['z1'],3));height=z[1]-z[0];t=truth.get(z,unary_union([]));o=seen.get(z,unary_union([]));missing=t.difference(o.buffer(.03,cap_style=2))
        current=next((l for l in levels if abs(l['z0']-z[0])<.01 and abs(l['z1']-z[1])<.01),None);domain=shape(current['footprint']) if current else unary_union([])
        domain_missing=missing.intersection(domain.buffer(.03));pool=unary_union([line(c) for c in candidates if abs(c['z0']-z[0])<.01 and abs(c['z1']-z[1])<.01]);covered=missing.intersection(pool.buffer(.03,cap_style=2))
        rows.append({'z0':z[0],'z1':z[1],'reference_domain_area':lev['footprint'].area,'observed_domain_covered':lev['footprint'].intersection(domain).area,
          'global_missing_area':missing.length*height,'domain_missing_area':domain_missing.length*height,'covered_global_missing_area':covered.length*height,'covered_domain_missing_area':domain_missing.intersection(pool.buffer(.03,cap_style=2)).length*height,'false_candidate_area':pool.difference(t.buffer(.03,cap_style=2)).length*height,'candidate_area':pool.length*height})
    total={key:sum(r[key] for r in rows) for key in rows[0] if key not in ['z0','z1']} if rows else {}
    for key,num,den in [('domain_coverage','observed_domain_covered','reference_domain_area'),('within_domain_candidate_coverage','covered_domain_missing_area','domain_missing_area'),('global_candidate_coverage','covered_global_missing_area','global_missing_area')]:total[key]=total.get(num,0)/total[den] if total.get(den,0)>1e-6 else None
    return {'totals':total,'levels':rows}

def evaluate_inference(result,prepared,observed,clean,truth):
    levels=[];all_candidates=result['candidates'];newids=set(range(len(prepared['candidates']),len(all_candidates)));predlabels=labels(all_candidates,clean);diagnosis=[];groups=[];feedback=[]
    oracle_spaces=[];localization=[]
    for t in result['inference']['levels']:
        li=t['storey'];d=t['diagnosis'];initial=prepared['levels'][li];level={**t.get('final_level',initial),'footprint':t.get('final_level',{}).get('footprint',d['region'])}
        for change in t['domain_changes']:
            from shapely.geometry import mapping
            level['footprint']=mapping(shape(level['footprint']).union(shape(change['polygon'])))
        mapping_ids={int(k):int(v) for k,v in t['candidate_global_ids'].items()};level['candidate_ids']=[mapping_ids[i] for i in t['final_candidates']];levels.append(level)
        local_candidates=t['candidates'];ys=labels(local_candidates,clean);yby={c['id']:v for c,v in zip(local_candidates,ys)}
        for group in t['topology']['groups']:
            values=[yby[i] for i in group['candidate_ids']];groups.append({'storey':li,'id':group['id'],'group_correct':all(v>=.9 for v in values),'candidate_count':len(values),'critical_candidates':len(group['critical_candidates']),'missing_edges':len(group['missing_edges']),'selected_complete':set(group['candidate_ids']).issubset(set(t['selected'])),'importance':group['topological_importance']})
        for f in t['feedback']:
            before=evaluate({'spaces':f['before']['spaces'],'adjacency':relations(f['before']['spaces'])},{'spaces':[s for s in truth['spaces'] if abs(s['z0']-initial['z0'])<.01],'adjacency':relations([s for s in truth['spaces'] if abs(s['z0']-initial['z0'])<.01])})
            after=evaluate({'spaces':f['after']['spaces'],'adjacency':relations(f['after']['spaces'])},{'spaces':[s for s in truth['spaces'] if abs(s['z0']-initial['z0'])<.01],'adjacency':relations([s for s in truth['spaces'] if abs(s['z0']-initial['z0'])<.01])})
            feedback.append({'storey':li,'iteration':f['iteration'],'new_candidates':f['new_candidates'],'before_space_f1':before['space_f1'],'after_space_f1':after['space_f1'],'delta_space_f1':after['space_f1']-before['space_f1'],'changed_selection':f['before']['selected']!=f['after']['selected']})
        cs=[c for c in all_candidates if c['id'] in level['candidate_ids']];cov=candidate_coverage(cs,[level],observed,clean)['levels'];row=next((r for r in cov if abs(r['z0']-initial['z0'])<.01),{})
        relevant_truth=[s for s in truth['spaces'] if abs(s['z0']-initial['z0'])<.01]
        from shapely.geometry import Point
        z=(round(initial['z0'],3),round(initial['z1'],3));tg=unary_union(wall_groups(clean).get(z,[]));og=unary_union(wall_groups(observed).get(z,[]));missing=tg.difference(og.buffer(.03,cap_style=2))
        predicted_regions=[Point(p).buffer(2.) for p in d['information']['wall']['dangling_endpoints']]+[shape(g['geometry']).buffer(.25) for g in t['topology']['gaps']]
        region=unary_union(predicted_regions);covered=missing.intersection(region).length
        localization.append({'storey':li,'missing_wall_length':missing.length,'localized_missing_length':covered,'localized_recall':covered/missing.length if missing.length>1e-6 else None,'diagnosed_region_area':region.area,
            'reference_gap_present':missing.length>.05,'predicted_gap_present':bool(predicted_regions),'correct_storey_gap_flag':(missing.length>.05)==bool(predicted_regions),
            'domain_gap_supported':len(t['domain_changes']),'topological_query_gaps':len(t['topology']['gaps'])})
        for ctype,available in [('horizontal',d['information']['horizontal']['seam_length']>.1),('cross_storey',d['information']['cross_storey']['layout_similarity']>=.6),('wall',bool(d['information']['wall']['dangling_endpoints'])),('opening',bool(d['information']['opening']['unhosted']))]:
            source={'horizontal':'v1_horizontal','cross_storey':'adjacent_storey','wall':'wall_extension','opening':'opening_host'}[ctype]
            supported=[c for c,y in zip(local_candidates,ys) if y>=.9 and source in c['sources']]
            diagnosis.append({'storey':li,'information':ctype,'observed_flag':available,'reference_candidate_support':bool(supported),'agreement':available==bool(supported),'evaluation_scope':'proxy: observed cue availability versus whether its candidate source contains a true wall; not truth of wall absence'})
        arr=build(level,all_candidates);selected=[i for i in level['candidate_ids'] if predlabels[i]>=.9];oracle_spaces+=spaces(arr,partition(arr,selected)['labels'],f'oracle_{li}')
    initialcov=candidate_coverage(prepared['candidates'],prepared['levels'],observed,clean);finalcov=candidate_coverage(all_candidates,levels,observed,clean);newcov=candidate_coverage([c for c in all_candidates if c['id'] in newids],levels,observed,clean)
    oracle=evaluate({'spaces':oracle_spaces,'adjacency':relations(oracle_spaces)},truth)
    actual=evaluate(result['state'],truth)['space_f1'];bottleneck='candidate_or_domain' if oracle['space_f1']<.999 else 'selection_or_partition' if actual<oracle['space_f1']-.001 else 'none_at_space_F1_threshold'
    predicted='candidate_or_domain' if any(t['topology']['gaps'] for t in result['inference']['levels']) else 'selection_or_partition' if any(.35<p<.65 for t in result['inference']['levels'] for p in t['probabilities']) else 'none_at_space_F1_threshold'
    exclusive_gain=finalcov['totals'].get('covered_global_missing_area',0)-initialcov['totals'].get('covered_global_missing_area',0)
    return {'initial_coverage':initialcov,'final_coverage':finalcov,'new_coverage':newcov,'exclusive_new_correct_area':exclusive_gain,'candidate_labels':predlabels,'diagnosis':diagnosis,'localization':localization,'bottleneck':{'predicted':predicted,'reference':bottleneck,'correct':predicted==bottleneck},'separator_groups':groups,'feedback':feedback,'oracle':{k:v for k,v in oracle.items() if k!='matching'}}
