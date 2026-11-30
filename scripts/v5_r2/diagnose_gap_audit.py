"""Inspect unsupported separator-query records without modifying frozen inference."""
import sys,json,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--first',action='store_true');parser.add_argument('--pattern',default='*');args=parser.parse_args();bad=[]
    for file in sorted((ROOT/'experiments/v5_r2/matrix').glob(args.pattern+'/*/inference.json')):
        r=json.loads(file.read_text())
        for t in r.get('inference',{}).get('levels',[]):
            if 'topology' not in t:continue
            for gap in t['topology']['gaps']:
                if gap.get('evidence') is None:
                    group=next(g for g in t['topology']['groups'] if g['id']==gap['separator'])
                    edges=[e for e in t['topology']['edges'] if e['edge_id'] in group['missing_edges']]
                    row={'file':str(file.relative_to(ROOT)),'storey':t['storey'],'gap':gap,'group':group,'missing_edges':edges}
                    bad.append(row);print(json.dumps(row),flush=True)
                    if args.first:sys.exit(0)
    (ROOT/'results/v5/gap_audit_diagnosis.json').write_text(json.dumps(bad,indent=2),encoding='utf-8')
