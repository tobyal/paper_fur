"""Content-addressed module execution; accepts observed inputs only."""
import hashlib,importlib,json,time,fcntl,os
from pathlib import Path
from fur.io import ROOT,read_geo,write_geo,dump,load,sha256
from fur_v2.common.schema import SCHEMAS

MODULES={'m1':'m1_geometry','m2':'m2_recovery','m3':'m3_space','m4':'m4_topology','m5':'m5_knowledge','m6':'m6_transformation','m7':'m7_simulation'}

def code_digest():
    h=hashlib.sha256()
    for directory in [ROOT/'src/fur_v2',ROOT/'src/fur']:
        for p in sorted(directory.rglob('*.py')):h.update(str(p.relative_to(ROOT)).encode());h.update(p.read_bytes())
    p=ROOT/'scripts/v2/learning_inference.py'
    if p.exists():h.update(p.read_bytes())
    return h.hexdigest()

def stage(stage,method,params,payload,cache,code):
    signature=hashlib.sha256(json.dumps([stage,method,params,payload,code],sort_keys=True).encode()).hexdigest()
    folder=cache/stage/signature;folder.mkdir(parents=True,exist_ok=True)
    with (folder/'lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        result=folder/'result.json'
        if result.exists():return load(result),True
        module=importlib.import_module('fur_v2.'+MODULES[stage]);start=time.perf_counter()
        if stage in ['m1','m2','m3']:data,audit=module.run(payload['faces'],method,params,folder)
        elif stage=='m4':data,audit=module.run(payload['spaces'],payload['faces'],method,params,folder,payload.get('native_model'))
        elif stage=='m5':data,audit=module.run(payload,method,params,folder)
        elif stage=='m6':data,audit=module.run(payload,method,params,folder)
        else:data,audit=module.run(payload,method,params,folder)
        record={'schema':SCHEMAS[stage],'method':method,'params':params,'payload':data,'audit':audit,
                'runtime_seconds':time.perf_counter()-start,'code_sha256':code,'signature':signature,'directory':str(folder)}
        if stage in ['m1','m2']:write_geo(folder/'output.geo',data)
        dump(result,record)
        return record,False

def run_pipeline(observed_path,config,workdir,stop_after='m4',cache=None):
    workdir=Path(workdir);workdir.mkdir(parents=True,exist_ok=True)
    cache=Path(cache or ROOT/'experiments/v2/cache');code=code_digest()
    faces=read_geo(observed_path);state={'faces':faces,'observed_path':str(Path(observed_path).resolve())};stages={}
    start=time.perf_counter()
    for name in MODULES:
        if name not in config:break
        cfg=config[name];method=cfg['method'];params=cfg.get('params',{})
        # Stage signatures contain only dependencies, not unrelated upstream audits.
        payload={'faces':state['faces']} if name in ['m1','m2','m3'] else state
        record,hit=stage(name,method,params,payload,cache,code)
        stages[name]={k:record[k] for k in ['method','params','signature','directory','runtime_seconds','audit']};stages[name]['cache_hit']=hit
        if name in ['m1','m2']:state['faces']=record['payload']
        elif name=='m3':state.update(spaces=record['payload'],native_model=record['audit'].get('native_model'))
        else:state.update(record['payload'])
        dump(workdir/(name+'.json'),record)
        if name==stop_after:break
    result={'input':str(observed_path),'input_sha256':sha256(observed_path),'config':config,'code_sha256':code,
            'state':state,'stages':stages,'elapsed_seconds':time.perf_counter()-start}
    dump(workdir/'pipeline.json',result)
    return result
