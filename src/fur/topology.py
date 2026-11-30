"""Geometry-derived spatial relations, shared by all methods and the evaluator."""
from __future__ import annotations
import numpy as np
from shapely.geometry import Polygon, mapping, shape
from shapely.ops import unary_union

def space_record(name, polygon, z0, z1):
    return {"id": str(name), "polygon": mapping(polygon), "z0": float(z0), "z1": float(z1),
            "area": float(polygon.area), "volume": float(polygon.area * (z1-z0))}

def relations(spaces, tolerance=0.025):
    edges = []
    polys = [shape(s["polygon"]) for s in spaces]
    for i, a in enumerate(spaces):
        for j in range(i+1, len(spaces)):
            b = spaces[j]
            dz = min(a["z1"], b["z1"]) - max(a["z0"], b["z0"])
            common = polys[i].boundary.intersection(polys[j].boundary).length
            if dz > 0.05 and common > 0.05:
                edges.append({"source": a["id"], "target": b["id"], "kind": "wall", "area": float(common*dz)})
            elif abs(a["z1"]-b["z0"]) < tolerance or abs(b["z1"]-a["z0"]) < tolerance:
                common_area = polys[i].intersection(polys[j]).area
                if common_area > 0.05:
                    edges.append({"source": a["id"], "target": b["id"], "kind": "slab", "area": float(common_area)})
    return edges

def envelope_area(spaces, edges=None):
    total = sum(shape(s["polygon"]).length*(s["z1"]-s["z0"])+2*s["area"] for s in spaces)
    return total - 2*sum(e["area"] for e in (relations(spaces) if edges is None else edges))

def knowledge_graph(spaces, edges, evidence=None):
    nodes = [{"id": "building", "type": "Building"}]
    links = []
    levels = sorted(set(s["z0"] for s in spaces))
    for z in levels:
        sid = f"storey_{z:.4f}"
        nodes.append({"id": sid, "type": "Storey", "elevation": z})
        links.append({"source": "building", "relation": "hasStorey", "target": sid})
    for s in spaces:
        nodes.append({**s, "type": "Space"})
        links.append({"source": f"storey_{s['z0']:.4f}", "relation": "hasSpace", "target": s["id"]})
    for k, e in enumerate(edges):
        boundary = f"shared_{k}"
        nodes.append({"id": boundary, "type": "SharedBoundary", "surface_kind": e["kind"], "area": e["area"]})
        for side in ["source", "target"]:
            links.append({"source": e[side], "relation": "boundedBy", "target": boundary})
        links.append({"source": e["source"], "relation": "adjacentZone", "target": e["target"]})
    return {"ontology": {"bot": "https://w3id.org/bot#", "fur": "https://example.org/paper-fur/v1#"},
            "nodes": nodes, "edges": links, "evidence": evidence or {}}
