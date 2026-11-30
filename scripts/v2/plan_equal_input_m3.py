import sys,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump
jobs=[]
for base in load(ROOT/'configs/v2/learning_benchmark.json'):
    if base['config']['m3']['method']!='cage':continue
    for method in ['ccr','polygonize','cell']:
        row=copy.deepcopy(base);row['id']=row['id'].replace('__cage','__'+method);row['config']['m3']['method']=method;row['phase']='raw_m3_benchmark';row['scope']='M3 matched raw observed input alongside CAGE and PolyRoom';jobs.append(row)
dump(ROOT/'configs/v2/raw_m3_benchmark.json',jobs)
