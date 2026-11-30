"""Compact read-only monitor, tolerant of an in-progress JSON write."""
import json,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def scan(pattern):
    rows=[]
    for p in ROOT.glob(pattern):
        try:rows.append(json.loads(p.read_text()))
        except (json.JSONDecodeError,OSError):pass
    return rows
if __name__=='__main__':
    matrix=scan('experiments/v5/matrix/*/*/result.json');energy=scan('experiments/v5/energy/*/result.json');shared=scan('experiments/v5/shared_pool/*/results.json')
    print(json.dumps({'matrix_results':len(matrix),'matrix_status':dict(collections.Counter(r['status'] for r in matrix)),'completed_inputs':len(list(ROOT.glob('experiments/v5/matrix/*/status.json'))),'independent_manifest_ready':(ROOT/'configs/v5/independent_inputs.json').exists(),'prepared_independent_conditions':len(list(ROOT.glob('experiments/v5/prepared/independent*/prepared.json'))),'shared_pool_inputs':len(shared),'energy_results':len(energy),'energy_status':dict(collections.Counter(r['status'] for r in energy))},indent=2))
    errors=[(r.get('id'),r.get('method'),r.get('error')) for r in matrix if r['status']=='failed'];print('execution_errors',errors[:8])
