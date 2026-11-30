"""Portable triangulated OBJ derivatives of the actual observed geometry inputs."""
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import numpy as np
import shapely
from shapely.geometry import Polygon
from fur.io import *

def export(v):
    source=ROOT/v["path"]
    target=source.with_suffix(".obj")
    lines=["# Units: metre; derived from author GEO geometry", "# Source: Figshare 10.6084/m9.figshare.30693461.v1 (CC BY 4.0)","mtllib surfaces.mtl"]
    index=1
    for i,f in enumerate(read_geo(source)):
        points=np.array(f["vertices"])
        normal=np.array(f["normal"],dtype=float)
        normal/=np.linalg.norm(normal)
        u=points[1]-points[0];u/=np.linalg.norm(u)
        vv=np.cross(normal,u);vv/=np.linalg.norm(vv)
        def project(r):
            a=np.asarray(r)-points[0]
            return np.column_stack([a@u,a@vv])
        poly=Polygon(project(points),[project(r) for r in f.get("holes",{}).values()]).buffer(0)
        lines += [f"g surface_{i}","usemtl glazing" if f["category"]==1 else "usemtl opaque"]
        for tri in shapely.constrained_delaunay_triangles(poly).geoms:
            coords=list(tri.exterior.coords)[:-1]
            for x,y in coords:
                point=points[0]+u*x+vv*y
                lines.append("v "+" ".join(f"{t:.7f}" for t in point))
            lines.append(f"f {index} {index+1} {index+2}")
            index+=3
    target.write_text("\n".join(lines)+"\n")
    (target.parent/"surfaces.mtl").write_text("newmtl opaque\nKd 0.68 0.76 0.82\nd 1.0\n\nnewmtl glazing\nKd 0.15 0.65 0.76\nd 0.40\n")
    return {"source":v["path"],"obj":str(target.relative_to(ROOT)),"source_sha256":sha256(source),"obj_sha256":sha256(target),"triangles":(index-1)//3}

with ThreadPoolExecutor(max_workers=4) as pool:
    records=list(pool.map(export,load(ROOT/"data/corrupted/manifest.json")))
dump(ROOT/"data/processed/obj_exports.json",records)
print("Exported",len(records),"OBJ models",flush=True)
