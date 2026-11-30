#!/usr/bin/env python3
"""Verify a key-only server archive and extract it into the local mirror."""
import hashlib,json,tarfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[2]
PREFIXES=['src/fur_v4/','scripts/v4/','configs/v4/','results/v4/','figures/v4/','reports/v4/','references/v4/']
ROOT_FILES={'.gitignore','AGENTS.md','README.md'}
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def main():
    receipt=json.loads((ROOT/'results/v4/delivery_receipt.json').read_text(encoding='utf-8'));archive=ROOT/receipt['archive']
    assert digest(archive)==receipt['archive_sha256'],'Archive transfer checksum mismatch'
    with tarfile.open(archive) as tar:
        names=[]
        for member in tar.getmembers():
            p=PurePosixPath(member.name);target=(ROOT/member.name).resolve()
            assert member.isfile() and not p.is_absolute() and '..' not in p.parts and target.is_relative_to(ROOT.resolve()),'Unsafe archive entry'
            assert member.name in ROOT_FILES or any(member.name.startswith(prefix) for prefix in PREFIXES),'Raw/non-delivery path in archive'
            names.append(member.name)
        assert len(names)==len(set(names))==receipt['key_file_count']+1,'Unexpected or duplicate members'
        for member in tar.getmembers():
            target=ROOT/member.name;target.parent.mkdir(parents=True,exist_ok=True)
            with tar.extractfile(member) as stream:target.write_bytes(stream.read())
    manifest_path=ROOT/'results/v4/key_files_manifest.json';assert digest(manifest_path)==receipt['manifest_sha256']
    manifest=json.loads(manifest_path.read_text(encoding='utf-8'));bad=[r['path'] for r in manifest['files'] if digest(ROOT/r['path'])!=r['sha256']]
    record={'status':'passed' if not bad else 'failed','archive_sha256':receipt['archive_sha256'],'verified_files':len(manifest['files']),'mismatches':bad,'raw_data_transferred':False}
    (ROOT/'artifacts/v4_local_transfer_verification.json').write_text(json.dumps(record,indent=2),encoding='utf-8');print(record)
    assert not bad
if __name__=='__main__':main()
