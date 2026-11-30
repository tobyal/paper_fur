#!/usr/bin/env python3
"""Package key Git deliverables only; never copy raw V4 experiments locally."""
import sys,subprocess,tarfile,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256

PREFIXES=['src/fur_v4/','scripts/v4/','configs/v4/','results/v4/','figures/v4/','reports/v4/','references/v4/']
ROOT_FILES={'.gitignore','AGENTS.md','README.md'}

def main():
    audit=load(ROOT/'results/v4/final_audit.json');assert all(r['passed'] for r in audit)
    assert (ROOT/'reports/v4/EXPERIMENT_REPORT_V4.md').exists()
    candidates=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines()
    excluded={'results/v4/key_files_manifest.json','results/v4/delivery_receipt.json'}
    paths=sorted(set(p for p in candidates if p not in excluded and (p in ROOT_FILES or any(p.startswith(prefix) for prefix in PREFIXES))))
    assert not any(Path(p).is_absolute() or '..' in Path(p).parts for p in paths)
    files=[{'path':p,'bytes':(ROOT/p).stat().st_size,'sha256':sha256(ROOT/p)} for p in paths]
    manifest=ROOT/'results/v4/key_files_manifest.json'
    dump(manifest,{'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'policy':'key code, models, compact metrics, figures and reports only; raw data remain on server',
                   'files':files,'file_count':len(files),'bytes':sum(f['bytes'] for f in files)})
    archive=ROOT/'artifacts/paper_fur_v4_key_delivery.tar.gz';archive.parent.mkdir(exist_ok=True)
    with tarfile.open(archive,'w:gz',compresslevel=6) as tar:
        for p in paths+[str(manifest.relative_to(ROOT))]:tar.add(ROOT/p,arcname=p,recursive=False)
    receipt={'archive':str(archive.relative_to(ROOT)),'archive_bytes':archive.stat().st_size,'archive_sha256':sha256(archive),
             'key_file_count':len(files),'uncompressed_key_bytes':sum(f['bytes'] for f in files),'manifest_sha256':sha256(manifest),
             'server_root':str(ROOT),'raw_policy':'No data/, experiments/, third_party/ or virtual environments in this package.'}
    dump(ROOT/'results/v4/delivery_receipt.json',receipt);print(receipt)

if __name__=='__main__':main()
