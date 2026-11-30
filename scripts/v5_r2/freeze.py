"""Explicit R2 implementation correction; retain original freeze and all raw runs."""
import sys,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
if __name__=='__main__':
    path=ROOT/'configs/v5/frozen_protocol_r2.json';assert not path.exists();parent=load(ROOT/'configs/v5/frozen_protocol.json');assert load(ROOT/'results/v5/revision_checks_r2.json')['status']=='passed'
    for file,digest in parent['files'].items():assert sha256(ROOT/file)==digest,file
    additions=list((ROOT/'src/fur_v5_r2').glob('*.py'))+[ROOT/'scripts/v5_r2'/s for s in ['run_matrix.py','shared_pool.py','run_energy.py']]
    for file,digest in load(ROOT/'results/v5/revision_checks_r2.json')['implementation_files'].items():assert sha256(ROOT/file)==digest,file
    assert (ROOT/'results/v5/revision_checks_r2.json').stat().st_mtime>=max(p.stat().st_mtime for p in (ROOT/'src/fur_v5_r2').glob('*.py')),'Revision checks must follow the latest implementation edit'
    files={**parent['files'],**{str(f.relative_to(ROOT)):sha256(f) for f in additions}}
    record={**parent,'method':'RAEK-V5 R2','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files,'original_freeze_sha256':sha256(ROOT/'configs/v5/frozen_protocol.json'),'original_freeze_created_utc':parent['created_utc'],'revision':'R2 distinct operation/artifact nodes, globally unique executions, explicit unbound-operation rejection, recomputation budget reservation for repeated-recovery control','parameter_reselection':False,'independent_data_already_inspected':True,'interpretation':'Implementation correction after initial frozen evaluation; retain all R0 measured outcomes; R2 is not an untouched blind test','independent_manifest_sha256':sha256(ROOT/'configs/v5/independent_inputs.json'),'protocol_sha256':sha256(ROOT/'configs/v5/protocol.json')}
    record['revision_checks_sha256']=sha256(ROOT/'results/v5/revision_checks_r2.json');dump(path,record);print('R2 frozen',sha256(path),len(files))
