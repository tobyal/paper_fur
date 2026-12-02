"""Scientific acceptance checks for the explicit V5 corrections."""
from common import *
from data import C3CASES
from geometry_rendering import state,spaces

def walk(x):
    if isinstance(x,dict):
        yield x
        for v in x.values():yield from walk(v)
    elif isinstance(x,list):
        for v in x:yield from walk(v)

def additional_checks(rr):
    r=load(OUT/'extracted/Fig_17_common_geometry.json');assert 'display_faces' not in r
    assert next(x['actual_id'] for x in r['mapping'] if x['display_id']=='F1')=='face:v3_candidate_44'
    assert not any('candidate_42' in str(x.get('actual_id','')) for x in r['mapping'])
    assert np.allclose(np.array(r['geometries']['B1']['vertices'])[::-1],r['geometries']['B2']['vertices'])
    central=load(OUT/'extracted/Fig_18_assertion.json');edges=central['central_graph']['edges'];ids=central['display_identities']
    assert any(e['source']==central['node_id'] and e['relation']=='usedByDecision' for e in edges)
    assert any(e['source']==central['node_id'] and e['relation']=='validatedBy' and ids[e['target']]=='VG1' for e in edges)
    assert len(central['decision'][0]['frozenFeatures'])==14 and len(central['bnodes'])==2
    ops=load(OUT/'extracted/Fig_19_actual_operations.json');identitychecks=[]
    for rec in ops['interventions']:
        m=rec['display_identities'];assert all(n['display_id']==m[n['id']] for n in rec['graph']['nodes']);assert all(f['display_label']==m[f['id']] for f in rec['faces'])
        identitychecks.append(dict(relation=rec['deleted'][1],mapping=m))
    assert ops['interventions'][0]['display_identities']=={'engineering:Window_00bd4d705d7b5c6907ae':'W1','engineering:Boundary_e01a6fe768ee5c6f7dbc':'B1'}
    for fid in ['Fig_19',*[f'Query_Q{i}' for i in range(1,5)]]:
        a=load(OUT/'plot_data'/(fid+'.json'))
        for p in walk(a['panels']):
            if p.get('query_identity_mapping') and p.get('faces'):assert all(f['display_label']==p['query_identity_mapping'][f['id']] for f in p['faces'])
    limits=[]
    for case,fid in [(C3CASES[0],'Fig_24'),(C3CASES[1],'Spatial_2193_Complete')]:
        s=load(OUT/'plot_data'/(fid+'.json'));a=load(OUT/'extracted'/f'{case}_displayed_floor_color_limits.json');limits.append(a)
        loadmax=errmax=0
        for i,p in enumerate(s['panels']):
            if p['kind']!='spatial':continue
            ss={t['id'] for t in spaces(state(p['path']),True) if abs(t['z0']-13.5)<.01};vals=[v for k,v in p['values'].items() if k in ss]
            # A saved failed/empty native partition can have no zone on this floor.
            assert len(vals)==len(ss), (fid,i,'Displayed zone lacks saved energy')
            if i<8:loadmax=max(loadmax,max(vals,default=0));assert p['clim']==a['load_limits']
            else:errmax=max(errmax,max(map(abs,vals),default=0));assert p['clim']==a['error_limits']
        assert loadmax==a['load_limits'][1] and errmax==a['error_limits'][1]
        full=load(OUT/'extracted'/f'C3_{case}_cooling_crosswalk.json');prior=load(f'results/paper_figures_v4/extracted/C3_{case}_cooling_crosswalk.json');assert full==prior
        for i,p in enumerate(s['panels']):
            if i>=4 and i%4 and p['kind']=='spatial':
                rec=full['records'][i%4];assert set(p.get('uncovered_ids',[]))=={k for k,v in zip(rec['reference_ids'],rec['coverage']) if v<1e-8}
    assert abs(limits[0]['error_limits'][1]-1.691777)<1e-5
    c=rr[25-7]['panels'][3]['chains'];assert c==[['A1','T1','R13','v3_3_11_0'],['A2','T2','R14','v3_3_2_0']]
    from shapely.geometry import shape
    spec=rr[25-7];part=spec['panels'][1];region=spec['panels'][4];a={x['id']:x for x in spaces(state(part['path']))};b={x['id']:x for x in spaces(state(region['path']))}
    matches=[]
    for A,T,R,nid in c:
        rid=next(k for k,v in region['display_ids'].items() if v==R);overlap=shape(a[nid]['polygon']).intersection(shape(b[rid]['polygon'])).area
        assert overlap>0;assert part['space_colors'][nid]==region['space_colors'][rid];matches.append(dict(architecture=nid,thermal=nid,reference=rid,display_region=R,overlap_m2=overlap))
    reuse=[]
    for n in [22,30]:
        s=rr[n-7];assert s['reuse_exact_v4']
        for a in s['reuse_hashes']:assert sha(a['source'])==sha(a['destination'])==a['sha256']
        reuse.append(dict(figure=n,exact_files=len(s['reuse_hashes'])))
    from fur.io import idf_objects
    idfchecks=[]
    for n,index in [(20,6),(29,3)]:
        p=rr[n-7]['panels'][index];obj=idf_objects(path(p['idf_path']));count=sum(len(obj.get(t,[])) for t in ['BUILDINGSURFACE:DETAILED','FENESTRATIONSURFACE:DETAILED']);assert count>0
        for key,g in p['local']['geometries'].items():
            name=g.get('idf_name',g.get('id','')).removeprefix('engineering:');typ='FENESTRATIONSURFACE:DETAILED' if key.startswith('W') else 'BUILDINGSURFACE:DETAILED';row=next(r for r in obj[typ] if r[0]==name);offset,nidx=(9,8) if key.startswith('W') else (11,10);v=np.array(list(map(float,row[offset:offset+3*int(float(row[nidx]))]))).reshape(-1,3)
            assert np.allclose(np.sort(v,axis=0),np.sort(np.array(g['vertices']),axis=0));idfchecks.append(dict(figure=n,key=key,idf_name=name,total_exported_surfaces=count))
    t=load(OUT/'tables/Table_12_provenance.json');assert (t['rows'],t['models_completed'],t['tasks_completed'],t['tasks_not_reached'])==(16,6,12,20)
    return dict(c44_legacy_field_removed=True,actual_AB_C_connections=True,relation_identities=identitychecks,display_floor_limits=[{k:x[k] for k in ['case_id','z','load_limits','error_limits']} for x in limits],whole_building_arrays_unchanged=True,AT_R_correspondence=matches,byte_exact_reuse=reuse,saved_idf_identity_checks=idfchecks,table12=t)
