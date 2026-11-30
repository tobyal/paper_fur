"""Bundle V2 raw evidence and V1 input data, excluding environments and model weights."""
import sys,hashlib,json,tarfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256

def main():
    assert load(ROOT/'results/v2/summary.json')['complete']
    assert load(ROOT/'results/v2/final_audit.json')['passed']
    roots=['src','scripts','configs','tests','reports/v2','results/v2','figures/v2','references/v2',
           'data/processed','data/ground_truth','data/corrupted','data/v2','experiments/v2','logs/v2',
           'requirements.txt','README.md','.gitignore','AGENTS.md','references/reconstruction_frozen_sha256.txt']
    excluded={'references/v2/USER_PROMPT_WITH_CONTEXT.md','results/v2/delivery_manifest.json','results/v2/delivery_files_sha256.json','logs/v2/package.log'}
    files=[]
    for item in roots:
        path=ROOT/item
        if not path.exists():continue
        for p in ([path] if path.is_file() else path.rglob('*')):
            rel=str(p.relative_to(ROOT))
            if not p.is_file() or p.is_symlink() or '__pycache__' in p.parts or '.pytest_cache' in p.parts or p.suffix=='.pyc' or rel in excluded:continue
            files.append(p)
    files=sorted(set(files));records=[];started=time.time()
    for p in files:records.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':sha256(p)})
    hashes=ROOT/'results/v2/delivery_files_sha256.json';dump(hashes,records)
    folder=ROOT/'artifacts';folder.mkdir(exist_ok=True);archive=folder/'paper_fur_v2_full.tar.gz'
    with tarfile.open(archive,'w:gz',compresslevel=1) as tar:
        for p in files+[hashes]:tar.add(p,arcname=str(p.relative_to(ROOT)),recursive=False)
    result={'archive':str(archive.relative_to(ROOT)),'archive_bytes':archive.stat().st_size,'archive_sha256':sha256(archive),
            'files_hashed':len(files),'uncompressed_file_bytes':sum(r['bytes'] for r in records),'hash_manifest':str(hashes.relative_to(ROOT)),
            'scope':'All V2 source/config/results/reports/figures/logs and raw experimental evidence; V1 processed, reference and corrupted inputs included. Excludes virtual environments, public third-party model weights/software, V1 raw experiment outputs, private pasted conversation and delivery manifest itself.',
            'seconds':time.time()-started}
    dump(ROOT/'results/v2/delivery_manifest.json',result);(folder/'paper_fur_v2_full.sha256').write_text(result['archive_sha256']+'  '+archive.name+'\n');print(json.dumps(result,indent=2),flush=True)

if __name__=='__main__':main()
