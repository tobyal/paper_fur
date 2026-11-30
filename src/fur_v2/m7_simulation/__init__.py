"""Actual EnergyPlus runs, V2-only exact-input cache and zone-hourly output."""
import hashlib,fcntl,sqlite3,shutil
from pathlib import Path
import pandas as pd
from fur.io import ROOT,load,dump,sha256
from fur.simulation import _run_energy_uncached,ENERGYPLUS,WEATHER

def read_zone_energy(sqlfile,output):
    with sqlite3.connect(sqlfile) as con:
        frame=pd.read_sql_query('''SELECT t.TimeIndex,t.Month,t.Day,t.Hour,d.KeyValue,d.Name,r.Value
         FROM ReportData r JOIN ReportDataDictionary d USING(ReportDataDictionaryIndex)
         JOIN Time t USING(TimeIndex) JOIN EnvironmentPeriods e USING(EnvironmentPeriodIndex)
         WHERE COALESCE(t.WarmupFlag,0)=0 AND e.EnvironmentType=3 AND d.ReportingFrequency='Hourly'
         AND d.Name IN ('Zone Ideal Loads Supply Air Total Heating Energy','Zone Ideal Loads Supply Air Total Cooling Energy')
         ORDER BY t.TimeIndex,d.KeyValue''',con)
    frame['energy_kwh']=frame.pop('Value')/3.6e6
    frame.to_csv(output,index=False,compression='gzip')
    annual=frame.groupby(['KeyValue','Name']).energy_kwh.agg(['sum','max','count']).reset_index()
    annual.to_csv(Path(output).with_name('zone_annual.csv'),index=False)
    if frame.empty or not (annual['count']==8760).all():raise ValueError('Incomplete zone hourly time series')
    return annual.to_dict('records')

def run(state,method,params,workdir):
    if method!='energyplus':raise KeyError(method)
    idf=Path(state['bem']['idf']);signature=hashlib.sha256((sha256(idf)+sha256(WEATHER)+sha256(ENERGYPLUS)+'zone_outputs_v2').encode()).hexdigest()
    cache=ROOT/'experiments/v2/energy_cache'/signature;cache.mkdir(parents=True,exist_ok=True)
    with (cache/'lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        result_path=cache/'simulation_result.json';hit=result_path.exists() and load(result_path).get('status')=='ok' and (cache/'zone_annual.csv').exists()
        if hit:result=load(result_path)
        else:
            shutil.copy2(idf,cache/'in.idf');result=_run_energy_uncached(cache/'in.idf',cache,method=='native',params.get('timeout',600))
            if result['status']=='ok':
                result['zone_annual']=read_zone_energy(cache/'eplusout.sql',cache/'zone_hourly.csv.gz')
                result.update(simulation_executed=True,idf_sha256=sha256(idf),weather_sha256=sha256(WEATHER),engine_sha256=sha256(ENERGYPLUS))
            dump(result_path,result)
    return {'performance':dict(result,source_directory=str(cache),cache_hit=hit)}, {'signature':signature,'cache_hit':hit,'status':result['status']}
