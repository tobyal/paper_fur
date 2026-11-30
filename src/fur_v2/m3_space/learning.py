import os,subprocess
import numpy as np
from shapely.geometry import Polygon
from fur.io import ROOT,dump,load
from fur.topology import space_record
from fur_v2.common.geometry import storeys,parts
from fur_v2.common.density import sample_floor

def reconstruct(faces,method,params,workdir):
    levels=storeys(faces);records=[]
    for i,level in enumerate(levels):
        points,density,meta=sample_floor(faces,level,params.get('seed',31)+i,params.get('point_budget',250000))
        np.savez_compressed(workdir/f'floor_{i}.npz',points=points,density=density)
        records.append(dict(meta,file=str(workdir/f'floor_{i}.npz')))
    dump(workdir/'density_manifest.json',records)
    environment=dict(os.environ,CUDA_VISIBLE_DEVICES=str(params.get('gpu',1)),MAX_JOBS='2',CUDA_HOME='/usr/local/cuda-12.4',OMP_NUM_THREADS='1')
    with (workdir/'learning.log').open('w') as log:
        proc=subprocess.run([str(ROOT/'.venv_dl_v2/bin/python'),str(ROOT/'scripts/v2/learning_inference.py'),'--method',method,
           '--manifest',str(workdir/'density_manifest.json'),'--output',str(workdir/'predictions.json')],cwd=ROOT,env=environment,stdout=log,stderr=subprocess.STDOUT,timeout=params.get('timeout',600))
    if proc.returncode:raise RuntimeError(f'{method} inference failed; see {workdir}/learning.log: '+(workdir/'learning.log').read_text(errors='replace')[-1200:])
    result=load(workdir/'predictions.json');spaces=[]
    for level,row,meta in zip(levels,result['floors'],records):
        for poly in row['polygons']:
            xy=np.asarray(poly)/256*(np.array(meta['max_coords'][:2])-np.array(meta['min_coords'][:2]))+np.array(meta['min_coords'][:2])
            # No reference-driven clipping, snapping or room insertion.
            polygon=Polygon(xy).buffer(0)
            for p in parts(polygon,'Polygon'):
                if p.area>=1:spaces.append(space_record(f'space_{len(spaces)}',p,level['z0'],level['z1']))
    return spaces,dict(result['audit'],density_inputs=records,predicted_floor_details=result['floors'])
