"""New exact-content cache; every inherited cache is read-only."""
import hashlib,fcntl,shutil,os,subprocess
from common import *
from fur.simulation import ENERGYPLUS,WEATHER,_run_energy_uncached
from fur_v2.m7_simulation import read_zone_energy
from fur_v3.simulation import export

def valid(folder,ih,wh,eh):
    path=folder/'simulation_result.json'
    if not path.exists():return None
    r=load(path)
    if not r.get('simulation_executed') or (r.get('idf_sha256'),r.get('weather_sha256'),r.get('engine_sha256'))!=(ih,wh,eh):return None
    if r['status']=='ok':
        if not all((folder/x).exists() for x in ['eplusout.sql','zone_hourly.csv.gz','zone_annual.csv']):return None
        if r.get('zone_hourly_sha256') and sha256(folder/'zone_hourly.csv.gz')!=r['zone_hourly_sha256']:return None
    return r

def simulate(idf,timeout=1800):
    ih,wh,eh=sha256(idf),sha256(WEATHER),sha256(ENERGYPLUS);sig=hashlib.sha256((ih+wh+eh+'v5.1-zone-outputs').encode()).hexdigest()
    for version in ['paper_validation','v6','v5_1']:
        source=ROOT/f'experiments/{version}/energy_cache'/sig;r=valid(source,ih,wh,eh)
        if r is not None:return dict(r,cache_hit=True,cache_source='historical exact IDF/weather/engine',source_directory=str(source))
    cache=BASE/'energy_cache'/sig;cache.mkdir(parents=True,exist_ok=True)
    with (cache/'lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX);r=valid(cache,ih,wh,eh);hit=r is not None
        if not hit:
            shutil.copy2(idf,cache/'in.idf')
            try:r=_run_energy_uncached(cache/'in.idf',cache,timeout=timeout)
            except subprocess.TimeoutExpired as exc:
                # A launched solver reaching its wall-clock limit is an actual
                # solver failure, never an IDF conversion failure.
                r={'status':'timeout','returncode':None,'runtime_seconds':timeout,'error':str(exc),'failure_stage':'EnergyPlus execution','partial_outputs_retained':True}
            if r['status']=='ok':
                try:
                    part=cache/'zone_hourly.partial.csv.gz';r['zone_annual']=read_zone_energy(cache/'eplusout.sql',part);os.replace(part,cache/'zone_hourly.csv.gz');r['zone_hourly_sha256']=sha256(cache/'zone_hourly.csv.gz')
                except Exception as exc:r.update(status='output_incomplete',error=repr(exc),failure_stage='executed solver output extraction')
            r.update(simulation_executed=True,idf_sha256=ih,weather_sha256=wh,engine_sha256=eh);dump(cache/'simulation_result.json',r)
    return dict(r,cache_hit=hit,cache_source='final exact-content reuse' if hit else 'new solver execution',source_directory=str(cache))
