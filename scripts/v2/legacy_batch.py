import sys,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
rows=[r for r in json.loads((ROOT/'data/processed/manifest.json').read_text()) if r['core']]
selected=[]
for split in ['development','validation','test']:
    group=sorted([r for r in rows if r['split']==split],key=lambda r:r['zones_idf']);selected.extend([group[0],group[-1]])
for row in selected:
    for method in ['CCR','BTG']:
        log=ROOT/'logs/v2'/f"legacy_{row['case_id']}_{method}.log"
        with log.open('w') as stream:
            try:subprocess.run([sys.executable,str(ROOT/'scripts/v2/legacy_probe.py'),'--case',row['case_id'],'--method',method],stdout=stream,stderr=subprocess.STDOUT,timeout=300)
            except subprocess.TimeoutExpired:print('timeout',row['case_id'],method,flush=True)
        print(row['case_id'],method,flush=True)
