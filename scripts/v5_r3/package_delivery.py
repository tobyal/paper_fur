"""Whitelist key artifacts. Large trace tables and all raw runs stay on the server."""
import sys,json,tarfile,datetime,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256
PREFIXES=['src/fur_v5_r3/','scripts/v5_r3/','src/fur_v5_r2/','scripts/v5_r2/','src/fur_v5/','scripts/v5/','configs/v5/','results/v5/','figures/v5/','reports/v5/','references/v5/']
SERVER_ONLY_TABLES=['results/v5/tables/operations_cases.csv','results/v5/tables/separator_groups_cases.csv','results/v5/tables/diagnosis_cases.csv']
EXCLUDED={'results/v5/key_files_manifest.json','results/v5/delivery_receipt.json',*SERVER_ONLY_TABLES}
def main():
    audit=load(ROOT/'results/v5/final_audit.json');assert audit['status']=='passed' and audit['revision']=='R3';assert (ROOT/'reports/v5/EXPERIMENT_REPORT_V5.md').exists()
    paths=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines();selected=[];omitted=[p for p in SERVER_ONLY_TABLES if (ROOT/p).exists()]
    for p in sorted(set(paths)):
        if p not in ['README.md','AGENTS.md','.gitignore','.gitattributes'] and not any(p.startswith(x) for x in PREFIXES):continue
        if p in EXCLUDED:continue
        if (ROOT/p).stat().st_size>25_000_000:omitted.append(p);continue
        assert not Path(p).is_absolute() and '..' not in Path(p).parts;selected.append(p)
    frozen=load(ROOT/'configs/v5/frozen_protocol_r3.json')['files']
    for p,h in frozen.items():assert sha256(ROOT/p)==h,p
    normalized=[]
    for p in selected:
        if p in frozen:continue
        path=ROOT/p;data=path.read_bytes()
        if path.suffix.lower() not in ['.py','.ps1','.md','.json','.csv','.html','.txt','.yml','.yaml','.toml'] and p not in ['.gitignore','.gitattributes']:continue
        if b'\r\n' in data:path.write_bytes(data.replace(b'\r\n',b'\n'));normalized.append(p)
    for p,h in frozen.items():assert sha256(ROOT/p)==h,p
    manifest=ROOT/'results/v5/key_files_manifest.json';files=[{'path':p,'bytes':(ROOT/p).stat().st_size,'sha256':sha256(ROOT/p)} for p in selected]
    dump(manifest,{'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files,'file_count':len(files),'bytes':sum(f['bytes'] for f in files),'server_only_detailed_tables':sorted(set(omitted)),'lf_normalized_unfrozen_text_files':normalized,'frozen_bytes_preserved_by_git_attributes':True,'policy':'key source, lightweight configurations, compact metrics, qualitative figures and reports only'})
    archive=ROOT/'artifacts/paper_fur_v5_key_delivery.tar.gz';archive.parent.mkdir(exist_ok=True)
    with tarfile.open(archive,'w:gz',compresslevel=6) as tar:
        for p in selected+[str(manifest.relative_to(ROOT))]:tar.add(ROOT/p,arcname=p,recursive=False)
    receipt={'archive':str(archive.relative_to(ROOT)),'archive_sha256':sha256(archive),'archive_bytes':archive.stat().st_size,'key_files':len(files),'uncompressed_bytes':sum(f['bytes'] for f in files),'server_root':str(ROOT),'raw_data_local_sync':False};dump(ROOT/'results/v5/delivery_receipt.json',receipt);print(receipt)
if __name__=='__main__':main()
