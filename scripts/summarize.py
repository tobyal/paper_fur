"""Produce auditable case-level tables and building-level aggregate statistics."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import numpy as np
import pandas as pd
from fur.io import *

OUT=ROOT/"results/v1"
TABLES=OUT/"tables"
TABLES.mkdir(parents=True,exist_ok=True)
METHODS=["CCR-Raw","CCR-Full","Geometry","Knowledge-Static","Ours-V1","Ours-NoHost","BTG","VFG"]
METRICS=["space_f1","adjacency_f1","boundary_1lsb_area_f1","shared_2lsb_area_f1","aligned_graph_similarity",
         "area_relative_error","volume_relative_error","envelope_relative_error","conversion_success",
         "pipeline_seconds","peak_rss_mb"]

def safe_records(frame):
    return frame.astype(object).where(pd.notna(frame),None).to_dict("records")

def aggregate(df,groups):
    # First average conditions within each building; then average buildings.
    numeric=[m for m in METRICS if m in df]
    means=df.groupby(groups+["case_id"],dropna=False)[numeric].mean().reset_index()
    out=means.groupby(groups,dropna=False)[numeric].mean().reset_index()
    counts=df.groupby(groups,dropna=False).agg(runs=("case_id","size"),buildings=("case_id","nunique"),
                                              successful_runs=("conversion_success","sum")).reset_index()
    return counts.merge(out,on=groups)

def bootstrap(df):
    rng=np.random.default_rng(20261130)
    rows=[]
    means=df.groupby(["method","case_id"])[METRICS].mean().reset_index()
    for method,sub in means.groupby("method"):
        for metric in ["space_f1","adjacency_f1","aligned_graph_similarity","conversion_success"]:
            values=sub[metric].dropna().to_numpy()
            samples=rng.choice(values,(2000,len(values)),replace=True).mean(axis=1)
            rows.append({"method":method,"metric":metric,"mean":float(values.mean()),
                         "ci_low":float(np.quantile(samples,.025)),"ci_high":float(np.quantile(samples,.975)),
                         "independent_buildings":len(values),"resampling_unit":"building"})
    return pd.DataFrame(rows)

def energy_tables(metrics):
    files=sorted((ROOT/"experiments/energy_v1").glob("*/*/*/result.json"))
    if not files:
        return pd.DataFrame(),pd.DataFrame()
    rows=[load(p) for p in files]
    refs={r["case_id"]:r for r in rows if r["method"]=="Ground-Truth" and r["status"]=="ok"}
    metric_lookup={(r["case_id"],r["variant"],r["method"]):r for r in metrics.to_dict("records")}
    monthly=[]
    for r in rows:
        ref=refs.get(r["case_id"])
        if r["method"] in ["Ground-Truth","Native-Reference"] or r["status"]!="ok" or not ref:
            continue
        row=metric_lookup.get((r["case_id"],r["variant"],r["method"]),{})
        for key in ["space_f1","adjacency_f1","area_relative_error","volume_relative_error","envelope_relative_error"]:
            r[key]=row.get(key)
        p=pd.read_csv(ROOT/r["output"]/"hourly.csv")
        t=pd.read_csv(ROOT/ref["output"]/"hourly.csv")
        if not p[["Month","Day","Hour","Minute"]].equals(t[["Month","Day","Hour","Minute"]]):
            raise ValueError(f"Time axes disagree: {r['output']}")
        area=r["reference_area_m2"]
        for key in ["heating_kwh","cooling_kwh","electricity_kwh"]:
            if key not in p or key not in t:
                continue
            a,b=p[key].to_numpy()/area,t[key].to_numpy()/area
            error=a-b
            sst=((b-b.mean())**2).sum()
            r[key+"_m2"]=float(a.sum())
            r["reference_"+key+"_m2"]=float(b.sum())
            r[key+"_relative_error"]=float(abs(error.sum())/abs(b.sum())) if abs(b.sum())>1e-10 else None
            r[key+"_hourly_mae_m2"]=float(np.abs(error).mean())
            r[key+"_hourly_rmse_m2"]=float(np.sqrt(np.mean(error**2)))
            r[key+"_hourly_r2"]=float(1-np.sum(error**2)/sst) if sst>1e-12 else None
            for month in range(1,13):
                mask=p.Month.to_numpy()==month
                monthly.append({"case_id":r["case_id"],"variant":r["variant"],"method":r["method"],"quantity":key,
                                "month":month,"predicted_kwh_m2":float(a[mask].sum()),"reference_kwh_m2":float(b[mask].sum())})
    df=pd.DataFrame(rows)
    drop=[c for c in ["thermal_settings"] if c in df]
    df.drop(columns=drop).to_csv(OUT/"energy_case_metrics.csv",index=False)
    dump(OUT/"energy_case_metrics.json",safe_records(df.drop(columns=drop)))
    monthly=pd.DataFrame(monthly)
    monthly.to_csv(OUT/"energy_monthly.csv",index=False)
    comparison=df[~df.method.isin(["Ground-Truth","Native-Reference"])].copy()
    comparison["simulation_success"]=comparison.status.eq("ok")
    keys=["heating_kwh_relative_error","cooling_kwh_relative_error","heating_kwh_hourly_rmse_m2","cooling_kwh_hourly_rmse_m2",
          "heating_kwh_hourly_r2","cooling_kwh_hourly_r2","runtime_seconds"]
    keys=[k for k in keys if k in comparison]
    result=comparison.groupby(["method","defect","location"],dropna=False).agg(
        planned=("case_id","size"),successful=("simulation_success","sum"),**{k:(k,"mean") for k in keys}).reset_index()
    result.to_csv(TABLES/"table06_energy.csv",index=False)
    df[df.method.isin(["Ground-Truth","Native-Reference"])].drop(columns=drop).to_csv(TABLES/"table06_reference_status.csv",index=False)
    # Annual fidelity across buildings and conditions, always normalized by reference floor area.
    overall=[]
    for method,sub in comparison.groupby("method"):
        for quantity in ["heating_kwh","cooling_kwh"]:
            pred=quantity+"_m2"
            true="reference_"+quantity+"_m2"
            if pred not in sub:
                continue
            valid=sub[[pred,true]].dropna()
            a,b=valid[pred].to_numpy(),valid[true].to_numpy()
            if not len(a):
                continue
            sst=((b-b.mean())**2).sum()
            overall.append({"method":method,"quantity":quantity,"paired_runs":len(a),
                            "mae_kwh_m2":float(np.abs(a-b).mean()),"rmse_kwh_m2":float(np.sqrt(np.mean((a-b)**2))),
                            "r2":float(1-((a-b)**2).sum()/sst) if sst else None})
    pd.DataFrame(overall).to_csv(TABLES/"table06_annual_fidelity.csv",index=False)
    return df,monthly

def main():
    records=[load(p) for p in sorted((ROOT/"experiments/v1").glob("*/*/*/metrics.json"))]
    df=pd.DataFrame(records)
    df.to_csv(OUT/"case_metrics.csv",index=False)
    dump(OUT/"case_metrics.json",safe_records(df))
    inventory=pd.DataFrame(load(ROOT/"data/processed/manifest.json"))
    inventory.to_csv(TABLES/"table01_buildings.csv",index=False)
    stats=inventory.groupby("split").agg(unique_buildings=("case_id","size"),core_buildings=("core","sum"),
                                         min_zones=("zones_idf","min"),max_zones=("zones_idf","max"),
                                         total_zones=("zones_idf","sum"),total_input_faces=("faces","sum"))
    stats.to_csv(TABLES/"table01_dataset.csv")
    clean=df[(df.variant=="clean") & df.method.isin(["CCR-Raw","CCR-Full","BTG","VFG"])]
    aggregate(clean,["method"]).to_csv(TABLES/"table02_clean_baselines.csv",index=False)
    test=df[(df.split=="test") & (df.defect!="clean")]
    aggregate(test,["method"]).to_csv(TABLES/"table03_main_comparison.csv",index=False)
    aggregate(test,["method","defect","severity","location"]).to_csv(TABLES/"table04_robustness.csv",index=False)
    aggregate(test[test.method.isin(["CCR-Full","Geometry","Knowledge-Static","Ours-NoHost","Ours-V1"])],["method"]).to_csv(TABLES/"table05_ablation.csv",index=False)
    aggregate(df[df.variant=="clean"],["method"]).to_csv(TABLES/"table07_runtime.csv",index=False)
    bootstrap(test).to_csv(OUT/"bootstrap_building_ci.csv",index=False)
    df[~df.conversion_success.astype(bool)].to_csv(OUT/"conversion_failures.csv",index=False)
    energy,monthly=energy_tables(df)
    summary={"conversion_runs":len(df),"status_counts":df.status.value_counts().to_dict(),
             "unique_buildings":int(df.case_id.nunique()),"core_buildings":int(inventory.core.sum()),
             "heldout_test_buildings":int(test.case_id.nunique()),"energy_runs":len(energy),
             "energy_status_counts":energy.status.value_counts().to_dict() if len(energy) else {},
             "statistical_unit":"building; conditions averaged within building; 2000 bootstrap draws"}
    dump(OUT/"summary.json",summary)
    print(summary,flush=True)

if __name__=="__main__":
    main()
