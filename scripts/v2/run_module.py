#!/usr/bin/env python3
import sys,argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur_v2.pipelines.runner import stage,code_digest
p=argparse.ArgumentParser();p.add_argument('--module',required=True,choices=[f'm{i}' for i in range(1,8)]);p.add_argument('--method',required=True);p.add_argument('--input',required=True);p.add_argument('--params',default='{}');p.add_argument('--output',required=True);a=p.parse_args()
payload={'faces':read_geo(a.input)} if a.input.endswith('.geo') else load(a.input)
if isinstance(payload,dict) and 'state' in payload:payload=payload['state']
elif isinstance(payload,dict) and 'schema' in payload and 'payload' in payload:payload=payload['payload']
if isinstance(payload,list):payload={'faces':payload}
record,hit=stage(a.module,a.method,json.loads(a.params),payload,ROOT/'experiments/v2/cache',code_digest());dump(a.output,dict(record,cache_hit=hit))
