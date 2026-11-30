"""Freeze actual inference, selection, manifests and independent generator before evaluation."""
import sys,subprocess,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
if __name__=='__main__':
    target=ROOT/'configs/v5/frozen_protocol.json';assert not target.exists();assert load(ROOT/'results/v5/mechanism_checks.json')['status']=='passed';assert (ROOT/'results/v5/model_selection.json').exists()
    files=sorted([p for module in ['fur','fur_v2','fur_v3','fur_v4','fur_v5'] for p in (ROOT/'src'/module).rglob('*.py')]+[ROOT/'configs/v5/protocol.json',ROOT/'configs/v5/existing_inputs.json',ROOT/'configs/v4/models/Horizontal-Robust.json',ROOT/'configs/v3/evidence_model.json',ROOT/'configs/v3/protocol.json']+[ROOT/'scripts/v5'/name for name in ['independent_buildings.py','prepare.py','run_matrix.py','shared_pool.py','run_energy.py']])
    parent=load(ROOT/'configs/v4/frozen_protocol.json')
    for path,digest in parent['files'].items():assert sha256(ROOT/path)==digest,'V4 modified: '+path
    record={'method':'RAEK-V5','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'parent_commit':'2be1247790f4dcfed7a59b4d46d44f31edc6f498','files':{str(p.relative_to(ROOT)):sha256(p) for p in files},'selection':load(ROOT/'results/v5/model_selection.json'),
       'evaluation_plan':{'existing_conditions':282,'existing_buildings':24,'independent_buildings':12,'independent_conditions':144,'independent_generator':'independent BSP floors, random neighboring-room merging, L/U/courtyard/open contours; seeds 91001+101*i','conditions':['H0','H3','H4','H5','I1','I4'],'strict_controls':'all severe-interior H0/H3/H5/I4 conditions','energy':'three inherited energy buildings plus all twelve independent buildings; H0/I4 severe and clean H0, uniform+differential, Full-V4/Local-Routing/Without-Dependency/Without-Topology/Without-Refinement/RAEK-V5'},
       'packages':subprocess.check_output([str(ROOT/'.venv_v2/bin/python'),'-m','pip','freeze'],text=True).splitlines()}
    dump(target,record);print('frozen',sha256(target),len(files))
