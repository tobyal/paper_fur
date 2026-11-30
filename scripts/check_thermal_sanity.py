"""Diagnostic run with unchanged physics, adding temperature/humidity outputs."""
import sys,sqlite3
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from eppy.modeleditor import IDF
from fur.io import *
from fur.simulation import IDD,run_energy

IDF.setiddname(str(IDD))
source=ROOT/"experiments/energy_pilot_mass/in.idf"
out=ROOT/"experiments/energy_pilot_diagnostic"
out.mkdir(exist_ok=True)
model=IDF(str(source))
for name in ["Zone Mean Air Temperature","Zone Air Relative Humidity"]:
    model.newidfobject("Output:Variable",Key_Value="*",Variable_Name=name,Reporting_Frequency="Hourly")
model.saveas(str(out/"in.idf"))
result=run_energy(out/"in.idf",out)
if result["status"]=="ok":
    con=sqlite3.connect(out/"eplusout.sql")
    query="""SELECT d.Name,MIN(r.Value),MAX(r.Value) FROM ReportData r
             JOIN ReportDataDictionary d USING(ReportDataDictionaryIndex)
             JOIN Time t USING(TimeIndex) JOIN EnvironmentPeriods e USING(EnvironmentPeriodIndex)
             WHERE e.EnvironmentType=3 AND d.Name IN ('Zone Mean Air Temperature','Zone Air Relative Humidity')
             GROUP BY d.Name"""
    result["diagnostics"]=[{"variable":name,"min":lo,"max":hi} for name,lo,hi in con.execute(query)]
    con.close()
result["scope"]="Four-space development pilot only; hourly state check, not proof for every batch case"
dump(ROOT/"results/v1/thermal_sanity_pilot.json",result)
print(result,flush=True)
