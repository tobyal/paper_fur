"""Stage exactly the key delivery and independently verify Git blob fingerprints."""
import sys,subprocess,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,sha256
if __name__=='__main__':
    manifest=load(ROOT/'results/v5/key_files_manifest.json');files=manifest['files']
    for record in files:assert sha256(ROOT/record['path'])==record['sha256'],record['path']
    extra=['results/v5/key_files_manifest.json','results/v5/delivery_receipt.json'];paths=[r['path'] for r in files]+extra
    subprocess.run(['git','add','--pathspec-from-file=-','--pathspec-file-nul'],cwd=ROOT,input=('\0'.join(paths)+'\0').encode(),check=True)
    indexed=set(subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().rstrip('\0').split('\0'))
    assert indexed.issubset(set(paths)),sorted(indexed-set(paths))
    for record in files:
        payload=subprocess.check_output(['git','show',':'+record['path']],cwd=ROOT)
        assert hashlib.sha256(payload).hexdigest()==record['sha256'],'Git transformed delivery bytes: '+record['path']
    frozen=load(ROOT/'configs/v5/frozen_protocol_r3.json')['files']
    for path,digest in frozen.items():assert hashlib.sha256(subprocess.check_output(['git','show',':'+path],cwd=ROOT)).hexdigest()==digest,'Git changed frozen bytes: '+path
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    print('Staged',len(indexed),'changed files; verified',len(files),'manifest blobs and',len(frozen),'frozen blobs byte-for-byte')
