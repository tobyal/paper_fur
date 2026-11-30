import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from fur.io import *
from collections import Counter

cases = []
for p in sorted((ROOT / "data/raw/extracted").glob("*/__temp/in.geo")):
    objects = idf_objects(p.with_name("in.idf"))
    faces = read_geo(p)
    nodes = load(p.with_name("nodes.json"))
    cases.append({"case_id": p.parents[1].name, "source_dir": str(p.parent.relative_to(ROOT)),
                  "geometry_sha256": sha256(p), "group_id": geometry_fingerprint(faces),
                  "zones_idf": len(objects.get("ZONE", [])), "faces": len(faces),
                  "node_types": dict(Counter(n["type"] for n in nodes.values())),
                  "idf_version": objects["VERSION"][0][0]})
dump(ROOT / "data/raw/case_inventory.json", cases)
print("Cases", len(cases), "unique geometry", len(set(c["group_id"] for c in cases)))
print("Zone range", min(c["zones_idf"] for c in cases), max(c["zones_idf"] for c in cases))
p = ROOT / cases[0]["source_dir"] / "in.idf"
o = idf_objects(p)
for key in ["GLOBALGEOMETRYRULES", "ZONE", "BUILDINGSURFACE:DETAILED", "FENESTRATIONSURFACE:DETAILED", "SIMULATIONCONTROL", "SIZINGPERIOD:DESIGNDAY", "RUNPERIOD"]:
    print(key, len(o.get(key, [])), o.get(key, [])[:1])
