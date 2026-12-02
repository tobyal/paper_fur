"""Extract saved geometry, RDF identities and measured outputs for V4 figures.

Only observation, stored model and result readers are used. This module has no
training, structural inference, export, or EnergyPlus execution entry point.
"""
from data import *
from geometry_rendering import lines
from knowledge_rendering import subgraph,physical,dtype
from space_identity import attach
from copy import deepcopy
from shapely.ops import unary_union
from shapely.geometry import LineString
from fur_v2.evaluation.energy import zone_arrays
from urllib.parse import quote
import subprocess

def graph_view(folder,ids,relations=None):
    g=load(folder/'knowledge.json');ids=set(ids)
    ee=[e for e in g['edges'] if e['source'] in ids and e['target'] in ids and (relations is None or e['relation'] in relations)]
    view=subgraph(folder,explicit_edges=ee,limit=max(len(ids),1));view['edges']=ee
    return view
