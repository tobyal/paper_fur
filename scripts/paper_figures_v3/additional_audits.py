"""Additional figure evidence: geometric correspondences, no experimental reruns."""
from data import *
from specifications import old
from shapely.ops import unary_union
from shapely.geometry import Polygon
from fur.io import horizontal,idf_objects
from knowledge_rendering import subgraph,physical

def run():
    out=OUT/'extracted';out.mkdir(parents=True,exist_ok=True)
    # H0 and H3: compare actual unions, not only equal total area.
    ps=old('D03');h0,h3=ps[5],ps[6];z=h0['z'];unions=[];rows=[]
    for p in [h0,h3]:
        fs=state(p['path'])['faces'];polys=[Polygon(np.asarray(f['vertices'])[:,:2],[np.asarray(v)[:,:2] for v in f.get('holes',{}).values()]).buffer(0) for f in fs if horizontal(f) and abs(f['vertices'][0][2]-z)<.03]
        unions.append(unary_union(polys));rows.append(dict(path=p['path'],sha256=sha(p['path']),z=z,polygons=len(polys),union_area_m2=unions[-1].area))
    symmetric_difference=unions[0].symmetric_difference(unions[1]).area
    dump(out/'Fig_08_horizontal_union_audit.json',dict(records=rows,symmetric_difference_m2=symmetric_difference,equal_geometry=symmetric_difference<1e-7))
    # Full crosswalk weights, coverage and load conservation for the displayed C3 case.
    ps=old('E04');ref=spaces(state(ps[0]['path']),True);refvalues=ps[0]['values'];records=[]
    for p in ps[:4]:
        pred=spaces(state(p['path']),True);over=np.asarray([[shape(a['polygon']).intersection(shape(b['polygon'])).area*max(0,min(a['z1'],b['z1'])-max(a['z0'],b['z0'])) for b in ref] for a in pred]);weights=over/np.asarray([a['volume'] for a in pred])[:,None]
        native=np.asarray([p['values'][a['id']] for a in pred]);mapped=weights.T@native;coverage=over.sum(0)/np.asarray([b['volume'] for b in ref]);unmapped=native*(1-weights.sum(1))
        assert np.max(weights.sum(1))<=1.00001
        assert abs(native.sum()-mapped.sum()-unmapped.sum())<1e-6
        records.append(dict(model=p['title'].split(' / ')[0],native_ids=[a['id'] for a in pred],reference_ids=[a['id'] for a in ref],native_MWh=native.tolist(),weights=weights.tolist(),intersection_m3=over.tolist(),coverage=coverage.tolist(),mapped_MWh=mapped.tolist(),signed_error_MWh=(mapped-np.asarray([refvalues[b['id']] for b in ref])).tolist(),unmapped_MWh=unmapped.tolist(),native_sum_MWh=native.sum(),mapped_sum_MWh=mapped.sum(),unmapped_sum_MWh=unmapped.sum()))
    dump(out/'Fig_24_crosswalk_weights.json',dict(case_id=C3CASES[0],condition='H3',regime='differential',channel='cooling',records=records,color_limits=load('results/paper_figures_v2/plot_data/E04_conserved_mapping.json')))
    # The repaired canonical window must be the same object shown in the RDF view.
    ee=load(FINAL/'C5_energy_execution.json');er=next(r for r in ee if r['case_id']=='public_10' and r['condition']=='original' and r['role']=='Paper-compatible' and r['regime']=='differential')
    root=path(er['raw_directory']);s=load(root/'state.json');repairs=load(root/'compatibility.json');ids={w['name'] for w in s['windows']};actual=[x for x in repairs if x['name'] in ids];fix=actual[0]
    window=next(w for w in s['windows'] if w['name']==fix['name']);obj=idf_objects(root/'model.idf');idf=next(r for r in obj['FENESTRATIONSURFACE:DETAILED'] if r[0]==fix['name']);count=int(idf[8]);after=np.asarray(list(map(float,idf[9:9+3*count]))).reshape(-1,3);before=np.asarray(window['vertices'])
    model=next(r for r in load(FINAL/'C5_models.json') if r['case_id']=='public_10' and r['condition']=='original' and r['pipeline']=='Paper-compatible');folder=path(model['directory'])/'graph';g=load(folder/'knowledge.json');wn=next(n for n in g['nodes'] if n['id']=='engineering:'+fix['name']);edge=next(e for e in g['edges'] if e['source']==wn['id'] and e['relation']=='hostedBy');gg=subgraph(folder,explicit_edges=[edge],limit=2)
    assert edge['target']=='engineering:'+idf[3]
    u=before[1]-before[0];u/=np.linalg.norm(u);_,_,vh=np.linalg.svd(before-before.mean(0));v=np.cross(vh[-1],u);a=np.column_stack([(before-before[0])@u,(before-before[0])@v]);b=np.column_stack([(after-before[0])@u,(after-before[0])@v]);diff=Polygon(a).symmetric_difference(Polygon(b)).area
    assert diff<1e-7 and len(before)==6 and len(after)==4
    dump(out/'S12_same_window_identity.json',dict(window_id=fix['name'],window_uri=wn.get('full_uri'),host_id=idf[3],hosted_by_edge=edge,graph=gg,faces=physical(folder,[n['id'] for n in gg['nodes']]),before_3d=before.tolist(),after_3d=after.tolist(),before_2d=a.tolist(),after_2d=b.tolist(),symmetric_difference_area_m2=diff,canonical_windows=len(ids),final_canonical_repairs=len(actual),setter_calls=len(repairs),repair_record=fix,raw_idf=rel(root/'model.idf'),state_path=rel(root/'state.json')))
    dump(out/'additional_audit_sources.json',[dict(path=p,sha256=sha(p)) for p in sorted(SOURCES)])
    print('ADDITIONAL AUDITS passed; H0/H3 union difference',symmetric_difference,'; same repaired window',fix['name'],flush=True)

if __name__=='__main__':run()
