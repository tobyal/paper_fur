#!/usr/bin/env python3
import sys,hashlib,datetime,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
from fur_v2.pipelines.runner import code_digest

def main():
    assert code_digest()==load(ROOT/'configs/v2/frozen_protocol.json')['code_sha256']
    checks=load(ROOT/'results/v3/mechanism_checks.json');assert all(c['passed'] for c in checks)
    pilot=load(ROOT/'results/v3/pilot.json');assert len(pilot)==6 and all(r['status']=='ok' for r in pilot)
    files=sorted((ROOT/'src/fur_v3').glob('*.py'))+[ROOT/'configs/v3/protocol.json',ROOT/'configs/v3/evidence_model.json']
    hashes={str(p.relative_to(ROOT)):sha256(p) for p in files};digest=hashlib.sha256(str(sorted(hashes.items())).encode()).hexdigest()
    jobs=load(ROOT/'configs/v3/inputs.json');core=[j for j in jobs if j['core']]
    dump(ROOT/'configs/v3/frozen_protocol.json',{'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'v3_sha256':digest,'files':hashes,'v2_sha256':code_digest(),'parent_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'core_conditions':len(core),'training_conditions':sum(j['training'] for j in jobs),
        'pilot_conditions':[r['id'] for r in pilot],'policy':'Pilot development only; classifier C/threshold selected on validation only; objective weights fixed before historical evaluation; historical test was examined in V1/V2.'})
    print('frozen',digest,'core',len(core))

if __name__=='__main__':main()
