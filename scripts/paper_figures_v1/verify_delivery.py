"""Verify the lightweight delivery on any mirror with Python standard library."""
from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parents[2]
m=json.loads((root/'results/paper_figures_v1/delivery_manifest.json').read_text(encoding='utf-8'))
for r in m['files']:
 p=root/r['path'];assert p.is_file(),r['path']
 assert p.stat().st_size==r['bytes'],r['path']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],r['path']
assert sum(r['bytes'] for r in m['files'])==m['total_bytes']
print(json.dumps({'status':'passed','files':len(m['files']),'bytes':m['total_bytes'],'source_commit':m['source_commit']}))
