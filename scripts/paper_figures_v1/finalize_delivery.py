"""Finalize the read-only figure delivery after rendering and visual review."""
from common import *
import atlas,validate_figures,reporting

def main():
 roots=['scripts/paper_figures_v1','configs/paper_figures_v1','references/paper_figures_v1','results/paper_figures_v1','figures/paper_v1','reports/paper_figures_v1']
 atlas.make()
 # Hash the same LF text bytes stored by Git; CSV's default CRLF would make
 # a fresh checkout fail a byte-level delivery check despite identical data.
 for root in roots:
  for p in (ROOT/root).rglob('*'):
   if p.is_file() and p.suffix in ['.py','.json','.md','.csv','.tex','.html','.svg']:
    data=p.read_bytes()
    if b'\r\n' in data:p.write_bytes(data.replace(b'\r\n',b'\n'))
 validate_figures.main();reporting.make()
 target=OUT/'delivery_manifest.json';files=[]
 for root in roots:
  for p in sorted((ROOT/root).rglob('*')):
   if not p.is_file() or p==target or '__pycache__' in p.parts or p.suffix=='.pyc':continue
   assert p.suffix.lower() not in ['.geo','.ttl','.idf','.sql','.gz'],p
   files.append(dict(path=rel(p),bytes=p.stat().st_size,sha256=sha(p)))
 result=dict(delivery='paper_figures_v1',date='2026-12-02',timezone='Asia/Shanghai',source_commit=PARENT,branch='research/paper-figures-v1',roots=roots,file_count=len(files),total_bytes=sum(r['bytes'] for r in files),manifest_itself_excluded=True,raw_assets_remain_on_server=True,experiments_rerun=0,files=files)
 dump(target,result);print('DELIVERY',len(files),result['total_bytes'],flush=True)

if __name__=='__main__':main()
