#!/usr/bin/env python3
"""Freeze the selected V4 method before historical reconstruction."""
import sys,hashlib,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256

def main():
    assert all(r['passed'] for r in load(ROOT/'results/v4/mechanism_checks.json'))
    from develop import jobs
    assert all(load(ROOT/'experiments/v4/development'/j['id']/'result.json')['status']=='ok' for j in jobs())
    from exterior_trials import jobs as exterior_jobs
    assert all(all(r['status']=='ok' for r in load(ROOT/'experiments/v4/exterior'/j['id']/'result.json')['rows']) for j in exterior_jobs() if j['split']!='test')
    required=['configs/v4/data_protocol.json','configs/v4/inputs.json','configs/v4/model_selection.json','configs/v4/reasoning_selection.json','configs/v4/exterior_selection.json','configs/v4/energy_jobs.json']
    paths=[p for folder in ['src/fur','src/fur_v2','src/fur_v3','src/fur_v4'] for p in (ROOT/folder).rglob('*.py')]+list((ROOT/'configs/v4/models').glob('*.json'))+[ROOT/p for p in required]+[ROOT/'configs/v3/evidence_model.json',ROOT/'configs/v3/protocol.json']
    files={str(p.relative_to(ROOT)):sha256(p) for p in sorted(paths)};digest=hashlib.sha256(''.join(k+v for k,v in files.items()).encode()).hexdigest()
    target=ROOT/'configs/v4/frozen_protocol.json';assert not target.exists(),'Do not overwrite an existing scientific freeze'
    dump(target,{'parent_commit':'30075f71d9c5b98a56723bfaf7dfb8368bd036fe','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':digest,'files':files,
                 'adapted_model':load(ROOT/'configs/v4/model_selection.json'),'reasoning':load(ROOT/'configs/v4/reasoning_selection.json'),'exterior':load(ROOT/'configs/v4/exterior_selection.json'),
                 'historical_scope':'12 previously used core historical buildings; exploratory paired comparisons, not new blind generalization'})
    print('frozen',digest,len(files))
if __name__=='__main__':main()
