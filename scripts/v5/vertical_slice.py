import sys,time,json,argparse,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur_v5.pipeline import run
from fur_v3.evaluation import measure

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--condition',default='I4');p.add_argument('--case',default='4205_4_24_34_118');p.add_argument('--method',default='RAEK-V5');p.add_argument('--intervention');a=p.parse_args()
    job=next(j for j in load(ROOT/'configs/v4/inputs.json') if j['case_id']==a.case and j['condition']==a.condition and j['variant']=='missing_interior_L3_S31')
    assert job['split']!='test'
    out=ROOT/'experiments/v5/vertical_slice'/job['id']/(a.method+('_'+a.intervention if a.intervention else ''));out.mkdir(parents=True,exist_ok=True)
    prepared=load(ROOT/'experiments/v4/prepared'/job['id']/'prepared.json')
    try:
        if a.method=='Topology-Driven-Recovery':
            from fur_v5.topology_control import run
        result=run(prepared,load(ROOT/'configs/v4/models/Horizontal-Robust.json'),load(ROOT/'configs/v5/protocol_development.json'),out,a.method,a.intervention)
        metrics=measure(result['state'],read_geo(ROOT/job['path']),read_geo(ROOT/job['clean']),load(ROOT/job['reference']),result['engineering'])
        report={k:result[k] for k in ['seconds','operation_count','hypothesis_count','new_candidates','rdf_bem_view_error']};report.update(metrics=metrics,levels=[{'operations':[(op['operation'],op['status'],op['result'].get('added')) for op in t['operations']],'groups':len(t['topology']['groups']),'gaps':len(t['topology']['gaps']),'feedback':len(t['feedback'])} for t in result['inference']['levels']]);dump(out/'result.json',report);print(json.dumps(report,indent=2))
    except Exception as e:dump(out/'failure.json',{'error':repr(e),'traceback':traceback.format_exc()});raise
