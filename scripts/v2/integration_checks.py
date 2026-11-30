#!/usr/bin/env python3
"""Behavioral checks of adapters, leakage boundaries, feedback and IDF consumption."""
import sys,copy,time,json,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo,write_geo,sha256
from fur.knowledge import repair
from fur.baseline import reconstruct
from fur_v2.common.geometry import canonical_spaces
from fur_v2.m1_geometry import run as m1
from fur_v2.m2_recovery import run as m2
from fur_v2.m3_space import run as m3
from fur_v2.m4_topology import run as m4
from fur_v2.m5_knowledge import run as m5,validate
from fur_v2.m6_transformation import run as m6
from fur_v2.m7_simulation import run as m7

def main():
    out=ROOT/'experiments/v2/integration';out.mkdir(parents=True,exist_ok=True);records=[]
    manifest=load(ROOT/'data/corrupted/manifest.json');case=sorted({r['case_id'] for r in manifest if r['core'] and r['split']=='development'},key=lambda x:int(x.split('_')[1]))[0]
    rows=[r for r in manifest if r['case_id']==case and (r['variant']=='clean' or (r['defect']=='missing' and r['severity']==3 and r['location']=='exterior'))]
    def folder(label):
        p=out/label;p.mkdir(parents=True,exist_ok=True);return p
    for row in rows:
        faces=read_geo(ROOT/row['path'])
        for method,old in [('short_gap','geometry'),('v1_static','knowledge_static'),('v1_milp','ours')]:
            p=folder(row['variant']+'_'+method);original,audit=repair(faces,old,{'snap_tolerance_m':.65})
            snapped,_=m1(faces,'snap',{},p);split,_=m2(snapped,method,{},p)
            write_geo(p/'v1.geo',original);write_geo(p/'v2.geo',split)
            same=sha256(p/'v1.geo')==sha256(p/'v2.geo');records.append({'check':'split V1 adapter geometry','case':row['variant'],'method':method,'passed':same})
        p=folder(row['variant']+'_native');spaces,audit=m3(faces,'ccr',{'save_native':True},p)
        previous=reconstruct(ROOT/row['path'],'CCR',full=True)
        records.append({'check':'CCR space adapter','case':row['variant'],'passed':canonical_spaces(spaces)==canonical_spaces(previous['spaces'])})
    # Use an independently sourced reference only for M4/M6/M7 isolation tests.
    meta=next(r for r in load(ROOT/'data/processed/manifest.json') if r['case_id']==case)
    reference=load(ROOT/meta['truth_path']);faces=read_geo(ROOT/meta['clean_path']);p=folder('kg_roundtrip')
    state,audit=m4(reference['spaces'],faces,'projection',{},p);state['faces']=faces
    kgout,_=m5(state,'shacl',{},p);state.update(kgout)
    direct,da=m6(state,'direct',{},folder('direct'));knowledge,ka=m6(state,'kg',{},folder('kg'))
    records.append({'check':'uniform direct/KG byte-identical model','passed':da['idf_sha256']==ka['idf_sha256']})
    hosts=[e for e in state['knowledge']['edges'] if e['relation']=='hostedBy'];assert hosts
    damaged=copy.deepcopy(state);damaged['knowledge']['edges'].remove(hosts[0]);validation,_=validate(damaged['knowledge'])
    rejected=False
    try:m6(damaged,'kg',{},folder('missing_host'))
    except ValueError:rejected=True
    records.append({'check':'missing KG host changes validation and blocks export','passed':not validation['conforms'] and rejected})
    repaired,fix=m5(damaged,'shacl_repair',{},folder('repaired'));damaged.update(repaired)
    restored,ra=m6(damaged,'kg',{},folder('restored'))
    records.append({'check':'SHACL geometry feedback restores KG host and exact IDF','passed':ra['idf_sha256']==ka['idf_sha256'],'feedback':fix})
    performance,_=m7(dict(state,bem=knowledge['bem']),'energyplus',{},folder('energy'))
    records.append({'check':'actual annual zone simulation','passed':performance['performance']['status']=='ok','performance':performance['performance']})
    dump(ROOT/'results/v2/integration_checks.json',records)
    print(json.dumps({'checks':len(records),'passed':sum(r['passed'] for r in records),'case':case}),flush=True)
    if not all(r['passed'] for r in records):raise SystemExit(1)

if __name__=='__main__':main()
