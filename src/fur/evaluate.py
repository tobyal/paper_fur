"""Independent reference comparisons; no metrics are used by reconstruction."""
from __future__ import annotations
import numpy as np
from scipy.optimize import linear_sum_assignment
from shapely.geometry import shape
from .topology import envelope_area

def f1(tp, predicted, reference):
    return 2*tp/(predicted+reference) if predicted+reference else 1.0

def evaluate(prediction, reference):
    p, t = prediction["spaces"], reference["spaces"]
    pp, tt = [shape(s["polygon"]) for s in p], [shape(s["polygon"]) for s in t]
    iou = np.zeros((len(p),len(t)))
    for i,a in enumerate(p):
        for j,b in enumerate(t):
            dz = max(0,min(a["z1"],b["z1"])-max(a["z0"],b["z0"]))
            intersection = pp[i].intersection(tt[j]).area*dz
            iou[i,j] = intersection/max(a["volume"]+b["volume"]-intersection,1e-10)
    pairs = []
    if p and t:
        ii,jj = linear_sum_assignment(-iou)
        pairs = [(int(i),int(j)) for i,j in zip(ii,jj) if iou[i,j] >= .5]
    matching = {p[i]["id"]:t[j]["id"] for i,j in pairs}
    def edges_key(edges, remap=None):
        remap = remap or {}
        return {(tuple(sorted([remap.get(e["source"],"pred:"+e["source"]) if remap else e["source"],
                              remap.get(e["target"],"pred:"+e["target"]) if remap else e["target"]])),e["kind"]):e["area"] for e in edges}
    # Even an empty alignment must use prediction-only IDs.
    p_edges = {(tuple(sorted([matching.get(e["source"],"pred:"+e["source"]),matching.get(e["target"],"pred:"+e["target"])])),e["kind"]):e["area"] for e in prediction["adjacency"]}
    t_edges = edges_key(reference["adjacency"])
    common = set(p_edges) & set(t_edges)
    pa,ta = sum(s["area"] for s in p),sum(s["area"] for s in t)
    pv,tv = sum(s["volume"] for s in p),sum(s["volume"] for s in t)
    pe,te = envelope_area(p,prediction["adjacency"]),envelope_area(t,reference["adjacency"])
    boundary_p = sum(g.length*(s["z1"]-s["z0"])+2*g.area for s,g in zip(p,pp))
    boundary_t = sum(g.length*(s["z1"]-s["z0"])+2*g.area for s,g in zip(t,tt))
    common_boundary = 0
    for i,j in pairs:
        a,b=p[i],t[j]
        common_boundary += pp[i].boundary.intersection(tt[j].boundary).length*max(0,min(a["z1"],b["z1"])-max(a["z0"],b["z0"]))
        for zkey in ["z0","z1"]:
            if abs(a[zkey]-b[zkey]) < .025:
                common_boundary += pp[i].intersection(tt[j]).area
    edit_count = len(p)+len(t)-2*len(pairs)+len(p_edges)+len(t_edges)-2*len(common)
    denom = len(p)+len(t)+len(p_edges)+len(t_edges)
    return {"space_precision":len(pairs)/len(p) if p else 0.0,
            "space_recall":len(pairs)/len(t) if t else 1.0,"space_f1":f1(len(pairs),len(p),len(t)),
            "mean_matched_iou":float(np.mean([iou[i,j] for i,j in pairs])) if pairs else 0.0,
            "adjacency_f1":f1(len(common),len(p_edges),len(t_edges)),
            "boundary_1lsb_area_f1":f1(common_boundary,boundary_p,boundary_t),
            "shared_2lsb_area_f1":f1(sum(min(p_edges[e],t_edges[e]) for e in common),sum(p_edges.values()),sum(t_edges.values())),
            "aligned_graph_edit_count":edit_count,"aligned_graph_similarity":1-edit_count/max(denom,1),
            "area_recovery_ratio":pa/ta,"area_relative_error":abs(pa-ta)/ta,
            "volume_relative_error":abs(pv-tv)/tv,"envelope_relative_error":abs(pe-te)/te,
            "predicted_spaces":len(p),"reference_spaces":len(t),
            "predicted_adjacencies":len(p_edges),"reference_adjacencies":len(t_edges),
            "predicted_area_m2":pa,"reference_area_m2":ta,"predicted_volume_m3":pv,"reference_volume_m3":tv,
            "predicted_envelope_m2":pe,"reference_envelope_m2":te,
            "matching":[{"prediction":p[i]["id"],"reference":t[j]["id"],"iou":float(iou[i,j])} for i,j in pairs]}
