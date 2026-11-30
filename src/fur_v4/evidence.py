"""Observed candidate feature groups and portable predictors; no label access."""
import numpy as np
from fur_v3.candidates import FEATURES
from fur_v3.evidence import predict as logistic_predict

GROUPS={
 'Horizontal-only':['floor_seam','ceiling_seam','dual_seam'],
 'Wall-only':['endpoint_support','continuation'],
 'Cross-storey-only':['repetition','layout_similarity'],
 'Opening-only':['opening_support'],
 'Spatial-only':['ccr_boundary','ccr_reliability','potential_split'],
 'Local-Geometry':['log_length','relative_length','axis_alignment','endpoint_support','continuation'],
 'All-Evidence':FEATURES,
}
for name,removed in [('Without-Horizontal','Horizontal-only'),('Without-Cross-storey','Cross-storey-only'),('Without-Opening','Opening-only'),('Without-Spatial','Spatial-only')]:
    GROUPS[name]=[f for f in FEATURES if f not in GROUPS[removed]]

def rule_scores(candidates,rule):
    out=[]
    for c in candidates:
        f=c['features']
        if rule=='Rule-Dual':p=f['dual_seam']
        elif rule=='Rule-Wall-Split':p=.5*(f['endpoint_support']+f['potential_split'])
        elif rule=='Rule-Horizontal-Cross':p=np.sqrt(f['dual_seam']*f['repetition'])
        elif rule=='Rule-Multi':p=np.mean([f['dual_seam'],f['endpoint_support'],f['repetition'],f['opening_support'],f['potential_split']])
        else:raise KeyError(rule)
        out.append(float(p))
    return out

def predict(candidates,model):
    return rule_scores(candidates,model['rule']) if 'rule' in model else logistic_predict(candidates,model)
