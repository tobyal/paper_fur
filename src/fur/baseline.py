"""Pinned official MOOSAS adapters; inference accepts only a geometry path."""
from __future__ import annotations
import sys
import numpy as np
from .topology import space_record, relations

def reconstruct(path, method="CCR", full=True, export_native=None):
    from MoosasPy.transform import transform, TransformOptions
    from MoosasPy.transform.stages.generation import CCRSpaceGeneration, BTGSpaceGeneration, VFGSpaceGeneration
    algorithms = {"CCR": CCRSpaceGeneration, "BTG": BTGSpaceGeneration, "VFG": VFGSpaceGeneration}
    options = TransformOptions() if full else TransformOptions(
        solve_duplicated=False, solve_redundant=False, solve_overlap=False,
        triangulate_faces=False, break_wall_vertical=False, break_wall_horizontal=False)
    previous_stdout = sys.stdout
    try:
        model = transform(str(path), method=algorithms[method], options=options, stdout=previous_stdout)
    finally:
        sys.stdout = previous_stdout
    spaces = []
    for s in model.spaceList:
        if s.is_void():
            continue
        p = s.force_2d()
        if not p.is_valid:
            p = p.buffer(0)
        if p.geom_type != "Polygon" or p.area < 1.0 or s.topLevel-s.level < 0.5:
            continue
        spaces.append(space_record(s.id, p, s.level, s.topLevel))
    if export_native:
        model.save(str(export_native))
    return {"spaces": spaces, "adjacency": relations(spaces)}
