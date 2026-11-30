"""Download the author's public dataset, retaining checksums and provenance."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import tarfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/figshare"
RAW.mkdir(parents=True, exist_ok=True)
meta = json.loads((ROOT / "references/figshare_metadata.json").read_text())

def download(f):
    p = RAW / f["name"]
    expected = f["computed_md5"]
    for attempt in range(3):
        if p.exists() and hashlib.md5(p.read_bytes()).hexdigest() == expected:
            break
        with urllib.request.urlopen(f["download_url"], timeout=120) as r:
            p.write_bytes(r.read())
    actual = hashlib.md5(p.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"Checksum mismatch: {p}")
    dest = ROOT / "data/raw/extracted" / p.name.removesuffix(".tar.gz")
    if p.name.endswith(".tar.gz"):
        dest.mkdir(parents=True, exist_ok=True)
        with tarfile.open(p) as tf:
            for m in tf.getmembers():
                target = (dest / m.name).resolve()
                if not target.is_relative_to(dest.resolve()) or m.issym() or m.islnk():
                    raise ValueError(f"Unsafe archive member: {m.name}")
            tf.extractall(dest)
    if p.name == "MoosasPy.zip":
        dest = ROOT / "third_party/moosas_paper"
        dest.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(p) as z:
            for name in z.namelist():
                if not (dest / name).resolve().is_relative_to(dest.resolve()):
                    raise ValueError(name)
            z.extractall(dest)
    return {**f, "local_path": str(p.relative_to(ROOT)), "verified_md5": actual,
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}

with ThreadPoolExecutor(max_workers=8) as pool:
    records = list(pool.map(download, meta["files"]))
(ROOT / "data/raw/download_manifest.json").write_text(json.dumps(records, indent=2))
print(f"Verified {len(records)} downloads, {sum(r['size'] for r in records):,} bytes", flush=True)
