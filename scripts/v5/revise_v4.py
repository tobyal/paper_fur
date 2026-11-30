"""V5-only statistical correction: unique simulation conditions and unique scope tags."""
import sys,json,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts/v4'))
import pandas as pd
from fur.io import load,dump,sha256
from summarize import grouped,bootstrap
if __name__=='__main__':
    source=ROOT/'results/v4/tables/energy_cases.csv';frame=pd.read_csv(source);key=['case_id','variant','condition','regime','method'];duplicate_conditions=int(frame.duplicated(key).sum())
    unique=frame.drop_duplicates(key);expanded=[];old_count=0;duplicates=[]
    for record in unique.to_dict('records'):
        tags=str(record['experiment']).split(';');old_count+=len(tags)
        if len(tags)!=len(set(tags)):duplicates.append({'id':record['id'],'before':tags,'after':sorted(set(tags))})
        for tag in sorted(set(tags)):expanded.append({**record,'experiment':tag})
    out=ROOT/'results/v5/v4_revision';out.mkdir(parents=True,exist_ok=True);fixed=pd.DataFrame(expanded);fixed.to_csv(out/'energy_unique_tags.csv',index=False)
    metrics=[c for c in fixed if c.startswith(('heating_','cooling_'))]+['runtime_seconds'];grouped(fixed,['experiment','regime','condition','method'],metrics).to_csv(out/'energy_summary.csv',index=False)
    paired=[]
    for (experiment,regime),g in fixed[fixed.status=='ok'].groupby(['experiment','regime']):
        for method,baseline in [('GEKR-V3','GeometryEvidence'),('GEKR-V3','Classifier-Cell'),('GEKR-V3','NoFeedback'),('Full-V4','GEKR-V3'),('Full-V4','V4-Evidence')]:
            for metric in ['heating_building_relative_error','cooling_building_relative_error','heating_crosswalk_annual_zone_nmae','cooling_crosswalk_annual_zone_nmae']:
                if metric in g:
                    row=bootstrap(g,method,baseline,metric,['case_id','variant','condition'],str(experiment)+' '+str(regime))
                    if row:paired.append(row)
    pd.DataFrame(paired).to_csv(out/'paired_bootstrap.csv',index=False)
    report={'source':str(source.relative_to(ROOT)),'source_sha256':sha256(source),'unique_simulation_key':key,'source_rows':len(frame),'duplicate_simulation_conditions':duplicate_conditions,'expanded_rows_before':old_count,'expanded_rows_after':len(fixed),'duplicate_tags':duplicates,'original_v4_files_modified':False,'statistical_unit':'paired condition followed by building-cluster bootstrap; seed 41, 2000 resamples'}
    dump(out/'revision_audit.json',report);print(json.dumps(report,indent=2))
