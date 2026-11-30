from __future__ import annotations
import hashlib
import json
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon, LineString

ROOT = Path(__file__).resolve().parents[2]

def dump(path, value):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read_geo(path):
    faces, cur = [], None
    for raw in Path(path).read_text(encoding="utf-8-sig").splitlines():
        row = [v.strip() for v in raw.strip().split(",")]
        if row[0] == "f":
            cur = {"id": row[2], "category": int(row[1]), "vertices": [], "holes": {}}
        elif row[0] == "fn":
            cur["normal"] = list(map(float, row[1:4]))
        elif row[0] == "fv":
            cur["vertices"].append(list(map(float, row[1:4])))
        elif row[0] == "fh":
            cur["holes"].setdefault(row[1], []).append(list(map(float, row[2:5])))
        elif row[0] == ";" and cur:
            if len(cur["vertices"]) >= 3:
                faces.append(cur)
            cur = None
    return faces

def write_geo(path, faces, anonymize=False):
    lines = []
    for i, f in enumerate(faces):
        lines += [f"f,{f['category']},{'surface_' + str(i) if anonymize else f['id']}",
                  "fn," + ",".join(map(str, f["normal"]))]
        lines += ["fv," + ",".join(f"{v:.8f}" for v in p) for p in f["vertices"]]
        for j, ring in enumerate(f.get("holes", {}).values()):
            lines += [f"fh,{j}," + ",".join(f"{v:.8f}" for v in p) for p in ring]
        lines.append(";")
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lines) + "\n")

def horizontal(f):
    return np.ptp(np.asarray(f["vertices"])[:, 2]) < 0.015 and f["category"] == 0

def vertical(f):
    return abs(f["normal"][2]) < 0.05 and np.ptp(np.asarray(f["vertices"])[:, 2]) > 0.1

def plan(f):
    return Polygon(np.asarray(f["vertices"])[:, :2]).buffer(0)

def wall_line(f):
    p = np.unique(np.round(np.asarray(f["vertices"])[:, :2], 7), axis=0)
    d = np.sum((p[:, None] - p[None, :]) ** 2, axis=2)
    i, j = np.unravel_index(np.argmax(d), d.shape)
    return LineString([p[i], p[j]])

def idf_objects(path):
    # The public files use unquoted scalar fields; comments are removed first.
    text = "\n".join(l.split("!", 1)[0] for l in Path(path).read_text(errors="replace").splitlines())
    result = {}
    for obj in text.split(";"):
        fields = [f.strip() for f in obj.split(",")]
        if fields[0]:
            result.setdefault(fields[0].upper(), []).append(fields[1:])
    return result

def geometry_fingerprint(faces):
    records = sorted((f["category"], sorted(tuple(round(v, 5) for v in p) for p in f["vertices"])) for f in faces)
    return hashlib.sha256(json.dumps(records).encode()).hexdigest()
