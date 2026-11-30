"""Freeze a disclosed numerical correction after checking the real R2 failure."""
import sys,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
if __name__=='__main__':
    path=ROOT/'configs/v5/frozen_protocol_r3.json';assert not path.exists()
    parent=load(ROOT/'configs/v5/frozen_protocol_r2.json');checks=load(ROOT/'results/v5/revision_checks_r3.json');assert checks['status']=='passed'
    for file,digest in parent['files'].items():assert sha256(ROOT/file)==digest,file
    for file,digest in checks['implementation_files'].items():assert sha256(ROOT/file)==digest,file
    additions=list((ROOT/'src/fur_v5_r3').glob('*.py'))+[ROOT/'scripts/v5_r3'/s for s in ['run_matrix.py','shared_pool.py','run_energy.py']]
    record={**parent,'method':'RAEK-V5 R3','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':{**parent['files'],**{str(p.relative_to(ROOT)):sha256(p) for p in additions}},'parent_r2_freeze_sha256':sha256(ROOT/'configs/v5/frozen_protocol_r2.json'),'revision':'R3 exact integer min-cut capacities and cut-partition certificate; preserve all R0/R2 data','capacity_scale':1000000,'parameter_reselection':False,'independent_data_already_inspected':True,'interpretation':'R2 numerical invariant failure corrected after inspecting results; not an untouched blind test','revision_checks_sha256':sha256(ROOT/'results/v5/revision_checks_r3.json')}
    dump(path,record);print('R3 frozen',sha256(path),len(record['files']))
