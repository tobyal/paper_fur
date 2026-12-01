"""Collect completed public records and build the filtered factual delivery."""
import argparse
from common import ROOT,load,dump,sha256

def collect():
    rows=[]
    for case in load(ROOT/'configs/paper_validation/public_case_selection.json')['selected']:
        rr=load(ROOT/'experiments/paper_validation/public'/case/'manifest.json');assert len(rr)==2 and {r['condition'] for r in rr}=={'original','controlled_missing'}
        for r in rr:
            r=dict(r)
            if case=='public_10':r.update(execution_revision='configs/paper_validation/public_parallel_revision.json',execution_revision_sha256=sha256(ROOT/'configs/paper_validation/public_parallel_revision.json'),evidence_query_implementation='unchanged frozen function, independent-process scheduling and exact context cache')
            rows.append(r)
    assert len(rows)==8;dump(ROOT/'results/paper_validation/public_models.json',rows);print('PUBLIC MODELS COLLECTED',len(rows),'ok',sum(r['status']=='ok' for r in rows),flush=True)

def main():
    collect();assert len(load(ROOT/'results/paper_validation/energy_execution.json'))==148,'Finish the frozen energy plan before delivery'
    import analyze,qualitative,verify_delivery,report
    analyze.main();qualitative.main();verify_delivery.main();report.main();verify_delivery.manifest()
    print('FINALIZED',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--collect',action='store_true');a=ap.parse_args();(collect if a.collect else main)()
