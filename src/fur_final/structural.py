"""No reference/defect-label arguments. Original V4 functions and parameters."""
import copy,time
from pathlib import Path
from fur.io import load,dump,read_geo,sha256
from fur_v3.candidates import normalize,generate
from fur_v3.pipeline import add_selected
from fur_v3.spatial_hypotheses import build,partition,spaces
from fur_v4.exterior import prepare_variant
from fur_v4.reasoning import improved
from fur_v4.evidence import predict
from fur_v5_1.engineering import digest

ROOT=Path(__file__).resolve().parents[2]

def parameters():
    name=load(ROOT/'configs/v4/model_selection.json')['selected_adapted_model']
    return load(ROOT/f'configs/v4/models/{name}.json'),load(ROOT/'configs/v3/protocol.json'),load(ROOT/'configs/v4/reasoning_selection.json')['selected_config']

def architectural(prepared,arrangements,selected):
    return [s for i,a in enumerate(arrangements) for s in spaces(a,partition(a,selected)['labels'],f'v3_{i}')]

def prepare(faces,out):
    # EvidenceAware recomputes original native CCR and original V3 candidates.
    norm,na=normalize(faces)
    p=prepare_variant({'normalized_faces':norm},out,'EvidenceAware')
    p['normalization']=na;return p

def run(faces,out):
    out.mkdir(parents=True,exist_ok=True);p=prepare(faces,out/'preparation');aa=[build(l,p['candidates']) for l in p['levels']]
    model,protocol,config=parameters();r=improved(p,model,protocol,aa,out/'inference',config)
    dump(out/'prepared.json',p);dump(out/'arrangements.json',aa)
    return p,r,aa

def historical(job):
    folder=ROOT/'experiments/v4/matrix'/job['id']/'Full-V4'
    p=load(folder/'prepared.json');r=load(folder/'inference.json');aa=load(folder/'arrangements.json')
    assert p['input_sha256']==sha256(ROOT/job['path'])
    model,_,_=parameters();ps=predict(p['candidates'],model)
    assert len(ps)==len(r['probabilities']) and max([abs(a-b) for a,b in zip(ps,r['probabilities'])]+[0])<1e-12
    faces=add_selected(p['faces'],p['candidates'],r['selected'])
    assert digest(faces)==digest(r['state']['faces'])
    provenance={'reuse':'frozen measured Full-V4 inference; probabilities and selected physical faces independently recomputed',
        'input_sha256':sha256(ROOT/job['path']),'prepared_sha256':sha256(folder/'prepared.json'),
        'inference_sha256':sha256(folder/'inference.json'),'arrangements_sha256':sha256(folder/'arrangements.json'),
        'candidate_pool_digest':digest(p['candidates']),'probabilities_digest':digest(ps),'physical_faces_digest':digest(faces)}
    return p,r,aa,provenance
