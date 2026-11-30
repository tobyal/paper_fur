"""Reference-only data preparation. Reconstruction never imports this module."""
from __future__ import annotations
from collections import defaultdict
import hashlib
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from .io import *
from .topology import space_record, relations, knowledge_graph

def ground_truth(source):
    objects = idf_objects(source / "in.idf")
    zones = {z[0]: z for z in objects["ZONE"]}
    by_zone, surfaces = defaultdict(list), []
    for f in objects["BUILDINGSURFACE:DETAILED"]:
        v = np.round(np.array(list(map(float, f[11:]))).reshape(-1, 3), 6)
        z = zones[f[3]]
        # Supplied cases use world-aligned coordinates and zero zone origins.
        if any(abs(float(z[j] or 0)) > 1e-8 for j in [1,2,3,4]):
            raise ValueError("Nonzero zone origin/rotation needs explicit coordinate transformation")
        row = {"id": f[0], "type": f[1], "construction": f[2], "zone": f[3],
               "outside": f[5], "outside_object": f[6], "vertices": v.tolist()}
        by_zone[f[3]].append(row)
        surfaces.append(row)
    spaces = []
    for name, rows in by_zone.items():
        floors = [Polygon(np.array(r["vertices"])[:, :2]).buffer(0) for r in rows if r["type"].lower() == "floor"]
        polygon = unary_union(floors)
        coords = np.concatenate([np.array(r["vertices"]) for r in rows])
        if polygon.geom_type != "Polygon":
            raise ValueError(f"Reference zone {name} is not a single polygon")
        spaces.append(space_record(name, polygon, coords[:, 2].min(), coords[:, 2].max()))
    graph = relations(spaces)
    return {"spaces": spaces, "adjacency": graph, "surfaces": surfaces,
            "reference_source": "author-supplied Honeybee/OpenStudio IDF 23.1 geometry",
            "geometry_only_truth": True}

def build_dataset(core_per_split=(6, 6, 12)):
    inventory = load(ROOT / "data/raw/case_inventory.json")
    groups = defaultdict(list)
    for c in inventory:
        groups[c["group_id"]].append(c)
    unique = []
    # Group assignment is based only on the source geometry digest.
    for k, values in sorted(groups.items()):
        c = sorted(values, key=lambda d: d["case_id"])[0].copy()
        fraction = int(hashlib.sha256(("fur-v1-split-20261130"+k).encode()).hexdigest()[:8], 16) / 2**32
        c["split"] = "development" if fraction < .6 else "validation" if fraction < .8 else "test"
        c["aliases"] = [v["case_id"] for v in values]
        unique.append(c)
    selected = []
    for split, n in zip(["development", "validation", "test"], core_per_split):
        candidates = sorted([c for c in unique if c["split"] == split], key=lambda d: (d["zones_idf"], d["group_id"]))
        indices = np.unique(np.linspace(0, len(candidates)-1, min(n, len(candidates))).round().astype(int))
        selected += [candidates[i] for i in indices]
    selected_ids = {c["case_id"] for c in selected}
    manifest = []
    for c in unique:
        source = ROOT / c["source_dir"]
        truth = ground_truth(source)
        out = ROOT / "data/ground_truth" / c["case_id"]
        dump(out / "reference.json", truth)
        dump(out / "knowledge.json", knowledge_graph(truth["spaces"], truth["adjacency"]))
        faces = read_geo(source / "in.geo")
        target = ROOT / "data/processed" / c["case_id"] / "clean.geo"
        write_geo(target, faces, anonymize=True)
        manifest.append({**c, "core": c["case_id"] in selected_ids, "clean_path": str(target.relative_to(ROOT)),
                         "truth_path": str((out / "reference.json").relative_to(ROOT)),
                         "floor_area": sum(s["area"] for s in truth["spaces"]),
                         "volume": sum(s["volume"] for s in truth["spaces"])})
    dump(ROOT / "data/processed/manifest.json", manifest)
    return manifest
