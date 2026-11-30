"""Verify and safely extract only the explicitly manifested V5 deliverables."""
import json,hashlib,tarfile,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('archive');parser.add_argument('--sha256',required=True);a=parser.parse_args();archive=Path(a.archive)
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==a.sha256
    with tarfile.open(archive,'r:gz') as tar:
        manifest=json.load(tar.extractfile('results/v5/key_files_manifest.json'));allowed={f['path'] for f in manifest['files']}|{'results/v5/key_files_manifest.json'}
        assert {m.name for m in tar.getmembers()}==allowed
        for member in tar.getmembers():
            assert member.isfile() and member.name in allowed;target=(ROOT/member.name).resolve();assert target.is_relative_to(ROOT.resolve());target.parent.mkdir(parents=True,exist_ok=True)
            payload=tar.extractfile(member).read()
            if member.name!='results/v5/key_files_manifest.json':assert hashlib.sha256(payload).hexdigest()==next(f['sha256'] for f in manifest['files'] if f['path']==member.name)
            target.write_bytes(payload)
    print('Verified key delivery:',manifest['file_count'],'files;',manifest['bytes'],'bytes; no raw data')
