"""Development-only end-to-end checks of the explicitly repaired baselines."""
import sys,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,read_geo
from fur.topology import relations
from fur_v3.evaluation import measure
from fur_v5_1.baselines import run

if __name__=='__main__':
    js=load(ROOT/'configs/v5_1/development_inputs.json');model=load(ROOT/'configs/v5_1/evidence_model.json');rows=[]
    for suffix in ['clean__H0','missing__I4']:
        j=next(j for j in js if j['id']=='v51_development_00__'+suffix);prep=load(ROOT/j['preparation'])
        for method in ['CCR-Full','GeometryEvidence','Repaired-Full-V4','Adaptive-Routing','Repaired-RAEK-V5']:
            out=ROOT/'experiments/v5_1/baseline_probe'/j['id']/method;out.mkdir(parents=True,exist_ok=True)
            try:
                r=run(prep,model,{'operation_budget':48,'hypothesis_budget':192},out,method);s=r['state'];physical={**s,'spaces':s['architectural_spaces'],'adjacency':relations(s['architectural_spaces'])}
                m=measure(physical,read_geo(ROOT/j['path']),read_geo(ROOT/j['clean']),load(ROOT/j['reference']));row={'input':j['id'],'method':method,'status':'ok','space_f1':m['space_f1'],'wall_f1':m['wall_surface_f1'],'geometry_valid':r['engineering']['geometry']['valid']}
            except Exception as exc:row={'input':j['id'],'method':method,'status':'failed','error':repr(exc),'traceback':traceback.format_exc()}
            rows.append(row);dump(out/'result.json',row);print(row,flush=True)
    dump(ROOT/'results/v5_1/baseline_probe.json',rows)
