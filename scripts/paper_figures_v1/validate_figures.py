"""Artifact and scientific-denominator checks; does not execute experiments."""
from common import *
from PIL import Image
import subprocess,re
from collections import Counter
def main():
 expected=[f'{k}{i:02}' for k,n in [('D',5),('R',6),('Q',7),('K',7),('E',7),('S',5),('L',4),('A',5),('X',6)] for i in range(1,n+1)];rows=[load(p) for p in sorted((OUT/'manifest_parts').glob('*.json'))];assert sorted(r['figure_id'] for r in rows)==sorted(expected)
 files=[];warnings=[];source_count=0
 for r in rows:
  assert r['panel_count']>=1 and len(r['output_paths'])==r['panel_count']+3
  assert all(r[k] for k in ['supported_claim','interpretation_limit','selection_rule','statistical_unit','source_files','caption'])
  d=load(r['plot_data_path']);assert len(d['panels'])==r['panel_count']
  for s in d['sources']:assert path(s['path']).is_file() and sha(s['path'])==s['sha256'],s['path'];source_count+=1
  for out in r['output_paths']:
   p=path(out);assert p.is_file() and p.stat().st_size>500
   if p.suffix=='.png':
    with Image.open(p) as im:
     assert min(im.size)>500 and im.info.get('dpi',(0,0))[0]>299
     im.verify()
   elif p.suffix=='.pdf':assert p.read_bytes().startswith(b'%PDF')
   elif p.suffix=='.svg':assert '<svg' in p.read_text()[:1000]
   files.append(dict(path=out,bytes=p.stat().st_size,sha256=sha(p)))
  for p in d['panels']:
   if p['kind'] in ['line','scatter']:
    for s in p['series']:
     for axis in ['x','y']:
      lim=p.get(axis+'lim');vals=[v for v in s[axis] if v is not None and isinstance(v,(float,int))]
      if lim and any(v<lim[0]-1e-9 or v>lim[1]+1e-9 for v in vals):warnings.append({'figure':r['figure_id'],'title':p['title'],'issue':'explicit '+axis+' limits exclude data'})
 assert not warnings,warnings
 frozen=[]
 for manifest in ['configs/v4/frozen_protocol.json','configs/paper_validation/method_freeze.json','configs/paper_validation/parent_assets.json']:
  x=load(manifest);ff=x['files'] if 'files' in x else x
  if isinstance(ff,dict):pairs=list(ff.items())
  else:pairs=[(r['path'],r['sha256']) for r in ff]
  bad=[p for p,h in pairs if sha(p)!=h];assert not bad,(manifest,bad);frozen.append(dict(manifest=manifest,files=len(pairs),unchanged=True))
 baseline=load(OUT/'source_baseline.json')['frozen_delivery_manifest'];bad=[r['path'] for r in baseline['files'] if sha(r['path'])!=r['sha256']];assert not bad,bad
 # Independent denominator and scientific identity checks.
 c1=load(FINAL/'C1_cases.json');assert len(c1)==46 and len({r['case_id'] for r in c1})==12
 for r in c1:
  mm={m['method']:m['metrics'] for m in r['methods']};assert mm['Full-V4']==mm['Integrated-EGKR']
 x2=load(FINAL/'X2_historical.json');assert len(x2)==11
 for c in ['R1','R2','R3','R4']:assert sum(next(a for a in r['rows'] if a['condition']==c)['candidate_coverage']['candidate_coverage'] is not None for r in x2)==9
 transitions=frame(FINAL/'C3_transitions.csv');assert len(transitions)==96
 assert len(transitions[transitions.baseline=='CCR-Full'])==48 and sum((transitions.baseline=='CCR-Full')&(transitions.transition=='I->S'))==32
 assert sum((transitions.baseline=='Observed-Partial')&(transitions.transition=='I->S'))==4
 w=load(OUT/'plot_data/public_window_fix_count_audit.json');assert len(w)==4 and all(r['total_setter_fix_calls']==52 and r['final_canonical_windows_fixed']==26 and r['temporary_template_windows_fixed']==26 for r in w)
 same_input=load(OUT/'plot_data/L01_same_input_audit.json');assert len(same_input)==2
 for r in same_input:
  assert set(r['roles'])=={'Reconstructed','Reference-Open','Reference-Partitioned'}
  assert all(sha(p)==r['same_observed_sha256'] for p in r['observation_paths'])
 tables=[load(p) for p in sorted((OUT/'table_parts').glob('*.json'))];assert len({r['table_id'].split('_')[0] for r in tables})==12
 for t in tables:
  for p in t['outputs']:assert path(p).is_file()
  for s in t['source_files']:assert sha(s['path'])==s['sha256'],s['path']
 html=(FIG/'index.html').read_text();links=re.findall(r'(?:href|src)="([^"]+)"',html);assert all((FIG/l).resolve().exists() for l in links if not l.startswith(('#','http')))
 allowed=['scripts/paper_figures_v1/','configs/paper_figures_v1/','references/paper_figures_v1/','results/paper_figures_v1/','figures/paper_v1/','reports/paper_figures_v1/']
 changed=subprocess.check_output(['git','diff',PARENT,'--name-only'],cwd=ROOT,text=True).splitlines();assert all(any(p.startswith(a) for a in allowed) for p in changed),changed
 result=dict(status='passed',source_commit=PARENT,figure_groups=len(rows),independent_panels=sum(r['panel_count'] for r in rows),table_families=12,table_files=len(tables),figure_outputs=len(files),priority_counts=dict(Counter(r['priority'] for r in rows)),source_hash_checks=source_count,all_source_hashes_match=True,frozen_assets=frozen,unchanged_parent_delivery_files=len(baseline['files']),all_52_requested_groups=True,raw_experiment_data_exported=False,experiments_rerun=0,scientific_identity_checks='C1 exact architecture, X2 9/11 valid recovery, C3 both baseline transitions, C4 actual shared observation SHA, public window call/object counts',figure_file_bytes=sum(f['bytes'] for f in files),warnings=warnings)
 dump(OUT/'validation.json',result);dump(OUT/'figure_file_checksums.json',files);print(json.dumps(result,indent=2))
if __name__=='__main__':
 from collections import Counter
 main()
