"""Controlled geometry corruption. Labels are stored outside inference inputs."""
from __future__ import annotations
import copy
import hashlib
import numpy as np
from shapely.geometry import shape
from .io import *

SEVERITIES = {1: {"offset_m": .10, "missing_fraction": .05},
              2: {"offset_m": .30, "missing_fraction": .15},
              3: {"offset_m": .60, "missing_fraction": .30}}

def classify_location(f, truth):
    line = wall_line(f)
    verts = np.array(f["vertices"])
    midpoint_z = np.mean([verts[:, 2].min(), verts[:, 2].max()])
    neighbors = sum(shape(s["polygon"]).boundary.intersection(line).length > .45*line.length
                    for s in truth["spaces"] if s["z0"] < midpoint_z < s["z1"])
    return "interior" if neighbors >= 2 else "exterior"

def corrupt(faces, truth, defect, severity, location, seed):
    out = copy.deepcopy(faces)
    eligible = [i for i,f in enumerate(faces) if f["category"] == 0 and vertical(f)
                and classify_location(f, truth) == location]
    rng = np.random.default_rng(seed)
    rng.shuffle(eligible)
    fraction = SEVERITIES[severity]["missing_fraction"] if defect == "missing" else .20
    chosen = eligible[:max(1, int(np.ceil(len(eligible)*fraction)))]
    if not chosen:
        return None, {"status": "no_eligible_surfaces", "eligible": 0}
    events = []
    for i in chosen:
        f = out[i]
        v = np.asarray(f["vertices"])
        line = wall_line(f)
        ends = np.array(line.coords)
        tangent = (ends[1]-ends[0])/line.length
        delta = SEVERITIES[severity]["offset_m"]
        if defect == "gaps":
            center = ends.mean(axis=0)
            projection = (v[:, :2]-center) @ tangent
            v[:, :2] -= np.sign(projection)[:, None]*tangent[None, :]*min(delta/2, line.length*.20)
        elif defect == "displacement":
            shift = np.array([-tangent[1], tangent[0]]) * delta * rng.choice([-1,1])
            v[:, :2] += shift
            for key, ring in f["holes"].items():
                rv = np.array(ring)
                rv[:, :2] += shift
                f["holes"][key] = rv.tolist()
        f["vertices"] = v.tolist()
        events.append({"surface_index": i, "source_id": f["id"], "storey_elevation": float(v[:,2].min()),
                       "operation": defect, "before": faces[i]["vertices"],
                       "after": None if defect == "missing" else f["vertices"]})
    if defect == "missing":
        out = [f for i,f in enumerate(out) if i not in chosen]
    return out, {"status":"ok", "eligible":len(eligible), "affected":len(chosen),
                 "fraction": fraction, "offset_m": SEVERITIES[severity]["offset_m"], "events":events}

def generate(manifest, seeds=(31,97)):
    records = []
    for c in manifest:
        records.append({"case_id":c["case_id"], "split":c["split"], "variant":"clean", "defect":"clean",
                        "severity":0, "location":"none", "seed":0, "path":c["clean_path"], "core":c["core"]})
        if not c["core"]:
            continue
        faces = read_geo(ROOT/c["clean_path"])
        truth = load(ROOT/c["truth_path"])
        for defect in ["gaps","missing","displacement"]:
            for location in ["exterior","interior"]:
                for seed in seeds:
                    stable_seed = int(hashlib.sha256(f"{c['case_id']}:{defect}:{location}:{seed}".encode()).hexdigest()[:8],16)
                    for severity in [1,2,3]:
                        name = f"{defect}_{location}_L{severity}_S{seed}"
                        out, meta = corrupt(faces, truth, defect, severity, location, stable_seed)
                        folder = ROOT/"data/corrupted"/c["case_id"]/name
                        dump(folder/"corruption.json", meta)
                        if out is None:
                            continue
                        write_geo(folder/"observed.geo", out, anonymize=True)
                        records.append({"case_id":c["case_id"],"split":c["split"],"variant":name,"defect":defect,
                                        "severity":severity,"location":location,"seed":seed,
                                        "path":str((folder/"observed.geo").relative_to(ROOT)),"core":True})
    dump(ROOT/"data/corrupted/manifest.json",records)
    return records
