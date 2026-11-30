"""Observed-only preparation and frozen-source data manifests. Truth is a separate path."""
import sys,argparse,time,copy,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo,write_geo,sha256
from fur_v3.candidates import normalize,exterior,generate
from fur_v2.m3_space.native import reconstruct
CONDITIONS=['H0','H3','H4','H5','I1','I4']

def existing_manifest():
    jobs=[{**j,'cohort':'historical' if j['split']=='test' else j['split'],'preparation':f"experiments/v4/prepared/{j['id']}/prepared.json"} for j in load(ROOT/'configs/v4/inputs.json') if j['formal'] and j['condition'] in CONDITIONS and j['variant'] in ['clean','missing_interior_L3_S31']]
    dump(ROOT/'configs/v5/existing_inputs.json',jobs);return jobs

def prepare(job):
    out=ROOT/'experiments/v5/prepared'/job['id'];out.mkdir(parents=True,exist_ok=True);start=time.perf_counter()
    faces=read_geo(ROOT/job['path']);norm,na=normalize(faces);repaired,ea=exterior(norm);initial,ca=reconstruct(repaired,'ccr',{},out);cs,levels=generate(repaired,initial)
    result={'input':job['path'],'input_sha256':sha256(ROOT/job['path']),'normalized_faces':norm,'faces':repaired,'initial_spaces':initial,'candidates':cs,'levels':levels,'normalization':na,'exterior':ea,'ccr':ca,'seconds':time.perf_counter()-start}
    dump(out/'prepared.json',result);return result
if __name__=='__main__':print(collections.Counter(j['cohort'] for j in existing_manifest()))
