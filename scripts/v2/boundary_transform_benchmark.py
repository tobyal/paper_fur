#!/usr/bin/env python3
"""Isolated reference-space M4/M6 and native official-route probes."""
import sys,json,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur.evaluate import evaluate
from fur_v2.m3_space import run as spaces_run
from fur_v2.m4_topology import run as boundary_run
from fur_v2.m5_knowledge import run as knowledge_run
from fur_v2.m6_transformation import run as transform_run

def main():
    rows=[r for r in load(ROOT/'data/processed/manifest.json') if r['core']];results=[]
    for row in rows:
        ref=load(ROOT/row['truth_path']);faces=read_geo(ROOT/row['clean_path']);base=ROOT/'experiments/v2/boundary_transform'/row['case_id'];base.mkdir(parents=True,exist_ok=True)
        for method in ['v1','projection','grc','native']:
            p=base/method;p.mkdir(parents=True,exist_ok=True);started=time.perf_counter();record={'case_id':row['case_id'],'split':row['split'],'method':method,'input_scope':'reference spaces' if method!='native' else 'official CCR-predicted spaces'}
            try:
                spaces=ref['spaces'];native=None
                if method=='native':spaces,native_audit=spaces_run(faces,'ccr',{'save_native':True},p);native=native_audit['native_model'];record['native_space_audit']=native_audit
                state,audit=boundary_run(spaces,faces,method,{},p,native);state.update(faces=faces,native_model=native)
                record.update(status='ok',audit=audit,metrics=evaluate(state,ref));dump(p/'engineering_relations.json',state)
                if method in ['projection','native']:
                    kg,ka=knowledge_run(state,'shacl',{},p);state.update(kg);record['knowledge_validation']=ka
                    transformations=[]
                    for conversion in (['direct','kg'] if method=='projection' else ['native']):
                        cp=p/conversion;cp.mkdir(parents=True,exist_ok=True)
                        try:
                            output,ca=transform_run(state,conversion,{},cp);transformations.append({'method':conversion,'status':'ok','bem':output['bem'],'audit':ca})
                        except Exception as error:transformations.append({'method':conversion,'status':'failed','error':str(error),'traceback':traceback.format_exc()})
                    record['transformations']=transformations
            except Exception as error:record.update(status='failed',error=str(error),traceback=traceback.format_exc())
            record['seconds']=time.perf_counter()-started;dump(p/'result.json',record);results.append(record)
            print(json.dumps({'case_id':row['case_id'],'method':method,'status':record['status'],'conversions':[(r['method'],r['status']) for r in record.get('transformations',[])]}),flush=True)
    dump(ROOT/'results/v2/boundary_transform_results.json',results)

if __name__=='__main__':main()
