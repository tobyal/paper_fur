"""Portable standardized logistic model, trained by the separate evaluation script."""
import numpy as np
from .candidates import FEATURES

def predict(candidates, model):
    if not candidates:return []
    x=np.array([[c['features'][f] for f in FEATURES] for c in candidates])
    z=(x-np.array(model['mean']))/np.array(model['scale'])
    logits=np.clip(z@np.array(model['coef'])+model['intercept'],-30,30)
    return (1/(1+np.exp(-logits))).tolist()
