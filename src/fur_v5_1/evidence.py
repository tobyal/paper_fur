"""Portable evidence existence models; no labels or reference data in inference."""
import numpy as np
from fur_v3.candidates import FEATURES
from .candidates import EXTRA

def predict(candidates,model):
    if not candidates:return []
    keys=model.get('features',FEATURES)
    x=np.array([[c['features'].get(k,0.) for k in keys] for c in candidates]);z=(x-model['mean'])/model['scale']
    return (1/(1+np.exp(-np.clip(z@np.asarray(model['coef'])+model['intercept'],-30,30)))).tolist()
