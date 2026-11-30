import json,collections,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def scan(pattern):
    rows=[]
    for p in ROOT.glob(pattern):
        try:rows.append(json.loads(p.read_text()))
        except (OSError,json.JSONDecodeError):pass
    return rows
if __name__=='__main__':
    matrix=scan('experiments/v5_r3/matrix/*/*/result.json');energy=scan('experiments/v5_r3/energy/*/result.json');times=[r['seconds'] for r in matrix if r['method']=='RAEK-V5'];print(json.dumps({'revision':'R3','results':len(matrix),'expected':9062,'statuses':dict(collections.Counter(r['status'] for r in matrix)),'complete_inputs':len(list(ROOT.glob('experiments/v5_r3/matrix/*/status.json'))),'raek_measured':len(times),'raek_median_wall_seconds':statistics.median(times) if times else None,'shared_inputs':len(list(ROOT.glob('experiments/v5_r3/shared_pool/*/results.json'))),'energy_results':len(energy),'energy_statuses':dict(collections.Counter(r['status'] for r in energy))},indent=2));print('errors',[(r.get('id'),r.get('method'),r.get('error')) for r in matrix if r['status']=='failed'][:8])
