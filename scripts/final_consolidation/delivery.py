"""Filtered manifest: source, protocols, compact evidence and actual figures."""
import re,subprocess,datetime
from common import *

def main():
    roots=['src/fur_final','scripts/final_consolidation','configs/final_consolidation','references/final_consolidation','reports/final_consolidation','results/final_consolidation'];files=[]
    for name in roots:files += [p for p in (ROOT/name).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ['.pyc','.upload'] and p.name!='delivery_manifest.json']
    files.append(ROOT/'README.md');forbidden={'.geo','.ttl','.idf','.sql','.gz','.epw','.skp'};assert not any(p.suffix.lower() in forbidden for p in files)
    raw=BASE;rawfiles=[p for p in raw.rglob('*') if p.is_file()]
    dump(RESULTS/'server_inventory.json',{'host':'ubuntuA6000','root':str(ROOT),'raw_directory':str(raw),'files':len(rawfiles),'bytes':sum(p.stat().st_size for p in rawfiles),'local_sync':False,'lookup':{'core':'core/<input>/<role>','energy':'energy/<task>','solver':'energy_cache/<content_signature>','public':'public/<case>__<condition>__<pipeline>','extensions':'X1, X2, X3, X4, X5','implementation_revisions':'evaluation_revision plus attempt_01 files; compact revision manifests in results'}})
    links=0
    for p in (ROOT/'reports/final_consolidation').rglob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if target.startswith(('http://','https://','#')):continue
            q=(p.parent/target.split('#',1)[0]).resolve();assert q.is_relative_to(ROOT) and (q.exists() or q==RESULTS/'delivery_manifest.json'),(str(p),target);links+=1
    inventory=[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':sha256(p)} for p in sorted(set(files))]
    # Inventory is itself part of the compact delivery.
    inventory=[x for x in inventory if x['path']!='results/final_consolidation/server_inventory.json'];p=RESULTS/'server_inventory.json';inventory.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':sha256(p)})
    dump(RESULTS/'delivery_manifest.json',{'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'branch':subprocess.check_output(['git','branch','--show-current'],text=True).strip(),'parent_commit':'0b33a84de20c426c7e630e416c7f2a0abc384092','files':sorted(inventory,key=lambda x:x['path']),'file_count_excluding_manifest':len(inventory),'bytes_excluding_manifest':sum(r['bytes'] for r in inventory),'verified_report_links':links,'raw_files_included':False,'report_count':len(list((ROOT/'reports/final_consolidation').rglob('*.md'))),'figure_count':len(list((RESULTS/'figures').glob('*.png')))})
    print('DELIVERY',len(inventory),'files',sum(r['bytes'] for r in inventory),'bytes',links,'report links',flush=True)

if __name__=='__main__':main()
