"""The independent test set cannot be generated until this record exists."""
import sys,datetime,subprocess,platform,importlib.metadata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v5_1'))
from fur.io import load,dump,sha256
from experiment import code_signature
from energy_matrix import SPEC

if __name__=='__main__':
    target=ROOT/'configs/v5_1/method_freeze.json';assert not target.exists(),'Method freeze is immutable; document a scientific revision instead'
    assert not (ROOT/'configs/v5_1/test_inputs.json').exists()
    a=load(ROOT/'configs/v5_1/foundation_freeze.json');kernel=['canonical.py','cell_view.py','candidates.py','evidence.py']
    for name in kernel:
        path='src/fur_v5_1/'+name;assert sha256(ROOT/path)==a['files'][path],path
    assert sha256(ROOT/'configs/v5_1/evidence_model.json')==a['evidence_model_sha256']
    selection=load(ROOT/'results/v5_1/fixed_validation_r1.json');assert len(selection)==32 and all(r['status']=='ok' for r in selection)
    old=load(ROOT/'configs/v5_1/revisions/b0/protocol.json');assert load(ROOT/'configs/v5_1/protocol.json')==old,'R1 does not retune B0 parameters'
    regression=load(ROOT/'results/v5_1/regression_r1.json');assert regression['passed'],'R1 regression gate failed'
    probes=load(ROOT/'results/v5_1/controls_probe_matrix.json');assert len(probes)==64 and all(r['status']=='ok' for r in probes)
    from experiment import identity
    jobs={j['id']:j for j in load(ROOT/'configs/v5_1/validation_inputs.json')}
    for r in selection:assert r['signature']==identity(jobs[r['id']],r['method'],r['configuration'],ROOT/'experiments/v5_1/validation_r1')[0]
    files=list((ROOT/'src/fur_v5_1').glob('*.py'))+[ROOT/'scripts/v5_1'/name for name in ['data.py','experiment.py','run_matrix.py','shared_pool.py','energy_matrix.py','select_method.py','identifiability.py']]+[ROOT/'configs/v5_1'/name for name in ['evidence_model.json','protocol.json','foundation_freeze.json']]
    record={'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'parent_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
      'branch':subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip(),'files':{str(p.relative_to(ROOT)):sha256(p) for p in files},'code_signature':code_signature(),
      'python':platform.python_version(),'packages':{p:importlib.metadata.version(p) for p in ['shapely','numpy','networkx','rdflib','scikit-learn','pandas','eppy','pyshacl']},
      'revision':'R1','previous_freeze_sha256':sha256(ROOT/'configs/v5_1/revisions/b0/method_freeze.json'),'previous_test_inspected':True,'parameter_retuning':False,
      'development_buildings':8,'validation_buildings':4,'new_test_buildings':12,'new_test_generated':False,'independent_test_seed_base':5401001,'seed_step':101,
      'grouping':'All corruptions stay with source building; geometric duplicates checked before evaluation','energy_specification':SPEC,
      'original_B0_selection_sha256':sha256(ROOT/'results/v5_1/method_selection.json'),'fixed_validation_result_sha256':sha256(ROOT/'results/v5_1/fixed_validation_r1.json'),'regression_sha256':sha256(ROOT/'results/v5_1/regression_r1.json'),'status':'R1 deterministic implementation corrections frozen before a newly generated independent test; original B0 test retained as diagnostic'}
    dump(target,record);print(record['timestamp_utc'],record['code_signature'],flush=True)
