"""Archive source, public inputs and all actual experiment outputs without the venv."""
import hashlib,json,tarfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
artifact=root/"artifacts"
artifact.mkdir(exist_ok=True)
names=["README.md","AGENTS.md","requirements.txt","src","scripts","tests","configs","references","data","experiments","results","figures","reports","logs","third_party/moosas"]
def excluded(path):
    return "__pycache__" in path.parts or ".pytest_cache" in path.parts or path.suffix==".pyc"
def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1024*1024),b""):h.update(block)
    return h.hexdigest()
records=[]
for name in names:
    p=root/name
    files=[p] if p.is_file() else sorted(p.rglob("*"))
    for f in files:
        if f.is_file() and not excluded(f.relative_to(root)):
            records.append({"path":str(f.relative_to(root)),"bytes":f.stat().st_size,"sha256":digest(f)})
(artifact/"files_v1_sha256.json").write_text(json.dumps(records,indent=2))
target=artifact/"paper_fur_v1_full.tar.gz"
with tarfile.open(target,"w:gz",compresslevel=3) as tf:
    def filter_member(member):
        return None if excluded(Path(member.name)) else member
    for name in names:tf.add(root/name,arcname=name,filter=filter_member)
    tf.add(artifact/"files_v1_sha256.json",arcname="artifacts/files_v1_sha256.json")
sha=digest(target)
(artifact/"paper_fur_v1_full.sha256").write_text(sha+"  paper_fur_v1_full.tar.gz\n")
print(json.dumps({"archive":str(target),"bytes":target.stat().st_size,"sha256":sha,"files":len(records)},indent=2),flush=True)
