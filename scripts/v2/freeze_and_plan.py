#!/usr/bin/env python3
"""Lock exploratory configurations after development/validation; select by cases only."""
import sys,json,hashlib,datetime,copy,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
from fur_v2.pipelines.runner import code_digest
from run_matrix import configuration

def main():
    execution=load(ROOT/'results/v2/development_execution.json');assert execution['jobs']==1656
    cases={r['case_id']:r for r in load(ROOT/'data/processed/manifest.json')};variants=load(ROOT/'data/corrupted/manifest.json')
    frozen={'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'code_sha256':code_digest(),'development_execution':execution,
            'interpretation':'Exploratory historical comparison: V1 test data previously inspected; not a new held-out generalization claim.',
            'fixed_defaults':{'m1_snap_tolerance_m':.65,'m1_regularize_angle_degrees':5,'m1_regularize_tolerance_m':.65,'m2_collinear_max_gap_m':3,
                'm2_extension_max_length_m':8,'m2_kinetic_pruning_threshold':1.25,'m2_factor_graph_iterations':30,'m2_factor_graph_damping':.4,
                'm3_cell_wall_threshold':.5,'m3_watershed_resolution':256,'m3_density_point_budget':250000,'m3_density_resolution':256,'m3_density_seed':31,
                'm4_grc_tolerance_m':.025},
            'selection_policy':'Keep distinct mechanisms. Exterior recovery chosen for geometry route from validation missing-wall space F1; factor graph retained as a joint mechanism, not selected as an overall winner. Learning models use published thresholds and pretrained weights only.',
            'frozen_files':{str(p.relative_to(ROOT)):sha256(p) for p in sorted((ROOT/'src/fur_v2').rglob('*.py'))}}
    frozen['frozen_files']['scripts/v2/learning_inference.py']=sha256(ROOT/'scripts/v2/learning_inference.py')
    dump(ROOT/'configs/v2/frozen_protocol.json',frozen)
    # Broad learning replacement/joint test: all 24 core buildings, clean and
    # both L3 missing-wall locations, retaining the original NA interior case.
    learning=[]
    for row in variants:
        if not row['core'] or not (row['defect']=='clean' or (row['defect']=='missing' and row['severity']==3)):continue
        for method in ['cage','polyroom']:
            cfg=configuration('identity','none',method,'projection');meta=cases[row['case_id']]
            learning.append(dict(row,id=row['case_id']+'__'+row['variant']+'__'+method,phase='learning_benchmark',scope='M2+M3 official pretrained joint reconstruction',input=row['path'],reference=meta['truth_path'],clean=meta['clean_path'],config=cfg,stop_after='m4'))
    dump(ROOT/'configs/v2/learning_benchmark.json',learning)
    # Six test buildings at fixed evenly spaced ranks in reference zone count;
    # selection does not consult algorithm outcomes or energy errors.
    test=sorted([r for r in cases.values() if r['core'] and r['split']=='test'],key=lambda r:(r['zones_idf'],r['case_id']))
    indexes=[round(i*(len(test)-1)/5) for i in range(6)];energy_ids=[test[i]['case_id'] for i in indexes]
    pipelines={
        'A_common_thermal':configuration('identity','none','ccr','native'),
        'B_v1_geometry':configuration('snap','short_gap','ccr','v1'),
        'C_exterior_geometry':configuration('regularize','exterior','ccr','projection'),
        'D_cage':configuration('identity','none','cage','projection'),
        'D_polyroom':configuration('identity','none','polyroom','projection'),
        'E_knowledge_feedback':configuration('regularize','exterior','ccr','grc'),
        'F_joint_factor':configuration('snap','factor_graph','cell','projection')}
    for name,cfg in pipelines.items():
        if name=='A_common_thermal':cfg['m3']['params']['save_native']=True
        cfg['m5']={'method':'shacl_repair' if name=='E_knowledge_feedback' else 'shacl','params':{}}
        cfg['m6']={'method':'direct' if name=='B_v1_geometry' else 'kg','params':{}}
        cfg['m7']={'method':'energyplus','params':{'timeout':600}}
    energy=[]
    for row in variants:
        if row['case_id'] not in energy_ids:continue
        if not (row['defect']=='clean' or (row['severity']==3 and row['defect']=='missing') or (row['severity']==3 and row['defect']=='displacement' and row['location']=='exterior')):continue
        for name,cfg in pipelines.items():
            meta=cases[row['case_id']]
            energy.append(dict(row,id=row['case_id']+'__'+row['variant']+'__'+name,phase='full_pipeline',pipeline_id=name,scope='uniform-thermal full information chain',input=row['path'],reference=meta['truth_path'],clean=meta['clean_path'],config=cfg,stop_after='m7'))
    dump(ROOT/'configs/v2/pipelines.json',pipelines);dump(ROOT/'configs/v2/energy_cohort.json',{'case_ids':energy_ids,'selection':'six evenly spaced ranks among test core reference zone counts','jobs':len(energy)})
    dump(ROOT/'configs/v2/full_pipeline.json',energy)
    print(json.dumps({'learning_jobs':len(learning),'energy_jobs':len(energy),'energy_cases':energy_ids,'frozen_code':frozen['code_sha256']}),flush=True)

if __name__=='__main__':main()
