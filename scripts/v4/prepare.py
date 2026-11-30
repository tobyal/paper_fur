#!/usr/bin/env python3
"""Build paired information conditions, then prepare observed-only V3 candidates."""
import sys,argparse,time,traceback,subprocess,concurrent.futures,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo,write_geo,sha256
from fur_v4.information import transform,CONDITIONS
from fur_v3.candidates import normalize,exterior,generate
from fur_v2.m3_space.native import reconstruct

CORE_VARIANTS=['clean','missing_interior_L1_S31','missing_interior_L3_S31','missing_exterior_L3_S31']
TRAIN_VARIANTS=['clean','missing_interior_L3_S31']

def manifest():
    assert not (ROOT/'configs/v4/frozen_protocol.json').exists(),'Do not overwrite the frozen data manifest/protocol'
    v3=load(ROOT/'configs/v3/inputs.json');jobs=[];energy={j['case_id']+'__'+j['variant'] for j in load(ROOT/'configs/v2/full_pipeline.json')}
    for source in v3:
        basic=source['core'] and source['variant'] in CORE_VARIANTS
        training=source['split']!='test' and source['variant'] in TRAIN_VARIANTS
        if not (basic or training or source['id'] in energy):continue
        conditions=['H0','H1','H2','H3'] if basic or training else ['H0']
        if source['core'] and source['variant'] in TRAIN_VARIANTS:conditions+=['H4','H5','I1','I2','I3','I4']
        for condition in conditions:
            job={**source,'id':source['id']+'__'+condition,'source_id':source['id'],'source_path':source['path'],
                 'condition':condition,'training':training,'formal':bool(source['core']),
                 'path':source['path'] if condition=='H0' else f'data/v4/observations/{source["id"]}__{condition}/observed.geo'}
            jobs.append(job)
    dump(ROOT/'configs/v4/inputs.json',jobs)
    dump(ROOT/'configs/v4/data_protocol.json',{'parent_commit':'30075f71d9c5b98a56723bfaf7dfb8368bd036fe','seed':31,
        'core_variants':CORE_VARIANTS,'training_variants':TRAIN_VARIANTS,'conditions':CONDITIONS,
        'selection':'All 24 original core buildings; clean and missing internal L1/L3 and exterior L3 for H0-H3; H4/H5/I1-I4 clean and internal L3; noncore development/validation training clean/internal L3 H0-H3; all 23 V3 energy inputs retained in H0.',
        'counts':dict(collections.Counter(j['condition'] for j in jobs)),'formal_count':sum(j['formal'] for j in jobs),'training_count':sum(j['training'] for j in jobs)})
    return jobs

def prepare(job):
    out=ROOT/'experiments/v4/prepared'/job['id'];out.mkdir(parents=True,exist_ok=True);start=time.perf_counter()
    source=read_geo(ROOT/job['source_path']);faces,information=transform(source,job['condition'],31)
    auditdir=ROOT/'data/v4/geometry_audits';dump(auditdir/(job['id']+'.json'),information)
    if job['condition']!='H0':write_geo(ROOT/job['path'],faces)
    input_hash=sha256(ROOT/job['path'])
    if job['condition']=='H0':
        original=ROOT/'experiments/v3/prepared'/job['source_id']/'prepared.json';record=load(original)
        assert record['input_sha256']==input_hash
        record={**record,'v3_reuse':{'path':str(original.relative_to(ROOT)),'sha256':sha256(original)}}
    else:
        faces=read_geo(ROOT/job['path']);norm,na=normalize(faces);repaired,ea=exterior(norm)
        initial,ca=reconstruct(repaired,'ccr',{},out);cs,levels=generate(repaired,initial)
        record={'input':job['path'],'input_sha256':input_hash,'normalized_faces':norm,'faces':repaired,'initial_spaces':initial,
                'candidates':cs,'levels':levels,'normalization':na,'exterior':ea,'ccr':ca,'seconds':time.perf_counter()-start}
    record['information']={'condition':job['condition'],'audit_path':str((auditdir/(job['id']+'.json')).relative_to(ROOT)),
                           'source_sha256':sha256(ROOT/job['source_path']),'input_sha256':input_hash}
    dump(out/'prepared.json',record)
    return {'status':'ok','candidates':len(record['candidates']),'spaces':len(record['initial_spaces']),'seconds':time.perf_counter()-start,'input_sha256':input_hash}

def launch(job):
    out=ROOT/'experiments/v4/prepared'/job['id'];out.mkdir(parents=True,exist_ok=True)
    if (out/'prepared.json').exists():return job['id'],'cached'
    try:
        with (out/'process.log').open('w') as log:r=subprocess.run([sys.executable,__file__,'--one',job['id']],stdout=log,stderr=subprocess.STDOUT,timeout=900,cwd=ROOT)
        return job['id'],load(out/'status.json')['status'] if (out/'status.json').exists() else 'process_failed'
    except subprocess.TimeoutExpired:return job['id'],'timeout'

def main():
    p=argparse.ArgumentParser();p.add_argument('--generate',action='store_true');p.add_argument('--one');p.add_argument('--phase',default='all',choices=['pilot','training','development','historical','all']);p.add_argument('--workers',type=int,default=12);a=p.parse_args()
    jobs=manifest() if a.generate else load(ROOT/'configs/v4/inputs.json')
    if a.one:
        job=next(j for j in jobs if j['id']==a.one)
        try:r=prepare(job)
        except Exception as e:r={'status':'failed','error':str(e),'traceback':traceback.format_exc()}
        dump(ROOT/'experiments/v4/prepared'/job['id']/'status.json',r);print(r);return
    if a.phase=='pilot':jobs=[j for j in jobs if j['case_id'] in ['1482_28_51_136_388','4205_4_24_34_118'] and j['variant'] in TRAIN_VARIANTS and j['condition'] in ['H0','H1','H2','H3']]
    elif a.phase=='training':jobs=[j for j in jobs if j['training']]
    elif a.phase=='development':jobs=[j for j in jobs if j['split']!='test']
    elif a.phase=='historical':jobs=[j for j in jobs if j['split']=='test']
    counts=collections.Counter();start=time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
        for i,f in enumerate(concurrent.futures.as_completed([pool.submit(launch,j) for j in jobs]),1):
            name,status=f.result();counts[status]+=1;print(i,len(jobs),name,status,dict(counts),flush=True)
    dump(ROOT/f'results/v4/preparation_{a.phase}.json',{'conditions':len(jobs),'status':dict(counts),'seconds':time.perf_counter()-start})

if __name__=='__main__':main()
