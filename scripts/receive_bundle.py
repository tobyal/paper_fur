"""Verify and unpack the research archive into this local project directory."""
from pathlib import Path
import hashlib,json,tarfile
root=Path(__file__).resolve().parents[1]
archive=root/"artifacts/paper_fur_v1_full.tar.gz"
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    return h.hexdigest()
expected=(root/"artifacts/paper_fur_v1_full.sha256").read_text().split()[0]
actual=digest(archive)
if actual!=expected:raise RuntimeError("Archive transfer checksum mismatch")
with tarfile.open(archive) as tf:
    for member in tf.getmembers():
        target=(root/member.name).resolve()
        if not target.is_relative_to(root.resolve()) or not (member.isfile() or member.isdir()):
            raise ValueError(f"Unsafe archive member: {member.name}")
    tf.extractall(root)
records=json.loads((root/"artifacts/files_v1_sha256.json").read_text())
bad=[]
for r in records:
    if digest(root/r["path"])!=r["sha256"]:bad.append(r["path"])
result={"archive_sha256":actual,"verified_files":len(records),"mismatches":bad,"status":"passed" if not bad else "failed"}
(root/"artifacts/local_transfer_verification.json").write_text(json.dumps(result,indent=2))
print(result,flush=True)
if bad:raise RuntimeError("Extracted file verification failed")
