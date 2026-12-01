"""Portable constrained confidence scores; evidence polarity never learned freely."""
import numpy as np
from .evidence_semantics import CONTEXT,EVIDENCE_FEATURES
from .evidence_graph import FAMILIES

FEATURES=CONTEXT+EVIDENCE_FEATURES

def probabilities(rows,model):
    if not rows:return []
    x=np.array([[r.get(k,0.) for k in model['features']] for r in rows]);z=(x-np.asarray(model['mean']))/np.asarray(model['scale'])
    return (1/(1+np.exp(-np.clip(z@np.asarray(model['coef'])+model['intercept'],-30,30)))).tolist()

def contribution(features,model):
    z=(np.array([features.get(k,0) for k in model['features']])-model['mean'])/model['scale'];terms=z*np.asarray(model['coef'])
    return {'intercept':model['intercept'],'terms':dict(zip(model['features'],map(float,terms))),'logit':float(terms.sum()+model['intercept'])}

def predict(candidates,model,context,flat=False,ablation=None,families=None):
    rows=[context.candidate_features(c,flat=flat,ablation=ablation,families=families) for c in candidates];p=probabilities(rows,model)
    for c,r,prob in zip(candidates,rows,p):
        name,_=context.register(c,families);context.graph.set(name,'confidenceScore',prob);context.graph.set(name,'contribution',contribution(r,model));context.graph.set(name,'existenceState','Supported' if prob>=model['threshold'] else 'Unknown');context.graph.state(name,'Supported' if prob>=model['threshold'] else 'Unresolved','evidence recomputation')
    return p
