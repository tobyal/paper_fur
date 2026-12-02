"""Read saved measurements only. This module never calls inference or a simulator."""
from common import *
from copy import deepcopy

def extract():
    target=OUT/'extracted';target.mkdir(parents=True,exist_ok=True)
    paths=['candidate_pool_cases','source_overlap_cases','geometry_cases','feature_spatial_cases','classifier_cases','paired_building_bootstrap','constraint_counterfactual_cases']
    dfs={k:frame(f'results/v4/tables/{k}.csv') for k in paths}
    for key,df in dfs.items():
        # Keep all historical test strata for transparent denominator checks.
        keep=df[df['split']=='test'].copy() if 'split' in df else df.copy()
        keep.to_csv(target/(key+'.csv'),index=False,na_rep='NA')
    frame('results/v4/graph_changes.csv').to_csv(target/'graph_changes.csv',index=False,na_rep='NA')
    def severe(d):return d[(d.split=='test')&(d.variant=='missing_interior_L3_S31')&d.condition.isin(['H0','H3'])].copy()
    pool=severe(dfs['candidate_pool_cases']);overlap=severe(dfs['source_overlap_cases'])
    denom=pool[pool.source=='all'][['id','missing_wall_area_m2']]
    assert not denom.id.duplicated().any() and (denom.missing_wall_area_m2>0).all()
    overlap=overlap.merge(denom,on='id',validate='many_to_one')
    overlap['shared_coverage']=overlap.shared_covered_area_m2/overlap.missing_wall_area_m2
    metrics=['coverage','exclusive_coverage','false_candidate_area_m2','candidate_area_m2']
    summary=pool.groupby(['condition','source'])[metrics].mean().reset_index()
    summary['buildings']=pool.groupby(['condition','source']).case_id.nunique().values
    assert (summary.buildings==11).all()
    pool.to_csv(target/'Fig_09_source_buildings.csv',index=False,na_rep='NA')
    summary.to_csv(target/'Fig_09_source_means.csv',index=False,na_rep='NA')
    overlap.to_csv(target/'Fig_09_overlap_buildings.csv',index=False,na_rep='NA')
    overlap.groupby(['condition','source_a','source_b']).shared_coverage.mean().reset_index().to_csv(target/'Fig_09_overlap_means.csv',index=False)
    geometry=dfs['geometry_cases'];strict=severe(geometry)
    methods=['Classifier-Cell','V4-Classifier-Cell','GEKR-Adapted','Full-V4']
    strict[strict.method.isin(methods)].to_csv(target/'Fig_15_16_severe_common_pool.csv',index=False,na_rep='NA')
    # Audit the actual common input, cell file and frozen probabilities. Pool equality
    # follows the saved execution's shared arguments, not equality of candidate counts.
    ids=sorted(strict.id.unique());audit=[]
    for key in ids:
        folder=ROOT/'experiments/v4/matrix'/key
        prep_path=ROOT/'experiments/v4/prepared'/key/'prepared.json'
        arr_path=folder/'arrangements.json';prep=load(prep_path);arr=load(arr_path)
        records={m:load(folder/m/'inference.json') for m in methods[:3]}
        a,b=records['V4-Classifier-Cell'],records['GEKR-Adapted']
        assert a['probabilities']==b['probabilities']
        assert len(a['probabilities'])==len(prep['candidates'])
        audit.append(dict(id=key,prepared_path=rel(prep_path),prepared_sha256=sha(prep_path),
            arrangements_path=rel(arr_path),arrangements_sha256=sha(arr_path),
            candidate_count=len(prep['candidates']),cell_count=sum(len(x['cells']) for x in arr),
            common_adapted_probabilities=True,direct_threshold=0.5,
            inference_sha256={m:sha(folder/m/'inference.json') for m in records},
            common_pool_code='scripts/v4/run_matrix.py: execute_locked passes prep/arrs to all three methods',
            selected_counts={m:len(r['selected']) for m,r in records.items()}))
    dump(target/'Fig_15_16_common_pool_audit.json',audit)
    # Select a nonzero structural comparison in fixed lexicographic case/floor order.
    left=geometry[(geometry.split=='test')&(geometry.method=='GEKR-Adapted')&(geometry.status=='ok')]
    right=geometry[(geometry.split=='test')&(geometry.method=='V4-Classifier-Cell')&(geometry.status=='ok')]
    pair=left.merge(right,on='id',suffixes=('_joint','_direct'),validate='one_to_one')
    changed=pair[(pair.space_f1_joint-pair.space_f1_direct).abs()>1e-8].sort_values('id')
    key=changed.iloc[0]['id'];folder=ROOT/'experiments/v4/matrix'/key
    direct=load(folder/'V4-Classifier-Cell/inference.json');joint=load(folder/'GEKR-Adapted/inference.json')
    prep=load(ROOT/'experiments/v4/prepared'/key/'prepared.json');arr=load(folder/'arrangements.json')
    assert direct['probabilities']==joint['probabilities']
    delta=set(direct['selected'])^set(joint['selected'])
    levels=[a for a in sorted(arr,key=lambda a:a['z0']) if delta.intersection(a['candidate_ids'])]
    assert levels
    z=levels[0]['z0'];case=next(j for j in load('configs/v4/inputs.json') if j['id']==key)
    dump(target/'Fig_16_actual_example.json',dict(id=key,z=z,job=case,
        rule='First historical test input with nonzero Space F1 change in lexicographic ID order; first floor with changed selected candidates.',
        direct_path=rel(folder/'V4-Classifier-Cell/inference.json'),joint_path=rel(folder/'GEKR-Adapted/inference.json'),
        prepared_path=f'experiments/v4/prepared/{key}/prepared.json',arrangements_path=rel(folder/'arrangements.json'),
        direct_selected=direct['selected'],joint_selected=joint['selected'],changed_candidates=sorted(delta),
        same_probabilities=True,metrics=changed.iloc[0].to_dict(),atomic_arrangement=levels[0]))
    c1=load(FINAL/'C1_cases.json');arch=load(FINAL/'C1_independent_architectural_check.json')
    rows=[]
    for r in c1:
        aa=next(x for x in arch if x['id']==r['id'])
        rows.append(dict(id=r['id'],case_id=r['case_id'],condition=r['condition'],variant=r['variant'],
            architecture=aa['raw_architecture_matches_old_state'],physical_faces=r['checks']['physical_faces'],
            adjacency=r['checks']['raw_adjacency'],geometry_valid=r['geometry_valid'],
            semantic_valid=r['semantic_valid'],rdf_readback=r['checks']['rdf_boundary_roundtrip']))
    csvfile(target/'Fig_19_equivalence_46.csv',rows)
    dump(target/'Fig_19_query_and_relation_audit.json',load(FINAL/'C2_knowledge_checks.json'))
    dump(target/'Fig_19_idf_equivalence_12.json',load(FINAL/'C3_IDF_equivalence.json'))
    dump(target/'provenance.json',dict(source_commit=PARENT,mode='Readonly extraction and deterministic reaggregation of saved results',
        source_files=[dict(path=p,sha256=sha(p)) for p in sorted(SOURCES)],
        classifier_model=load('configs/v4/model_selection.json'),
        effective_buildings_per_severe_condition=11,common_pool_audited_inputs=len(audit),
        no_inference_or_simulation=True))
    print('EXTRACTED',len(audit),'common-pool inputs;',len(rows),'equivalence records',flush=True)

if __name__=='__main__':extract()
