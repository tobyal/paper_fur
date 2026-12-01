"""Actual EnergyPlus, isolated cache; historical caches are read-only."""
import hashlib,fcntl,shutil,gzip,os
from pathlib import Path
from common import ROOT,load,dump,sha256
from fur.simulation import ENERGYPLUS,WEATHER,_run_energy_uncached
from fur_v2.m7_simulation import read_zone_energy
from fur_v3.simulation import export

def valid(folder,idfhash,weatherhash,enginehash):
    path=folder/'simulation_result.json'
    if not path.exists():return None
    r=load(path)
    if not r.get('simulation_executed') or (r.get('idf_sha256'),r.get('weather_sha256'),r.get('engine_sha256'))!=(idfhash,weatherhash,enginehash):return None
    if r['status']=='ok':
        hourly=folder/'zone_hourly.csv.gz'
        if not hourly.exists():return None
        if r.get('zone_hourly_sha256') and sha256(hourly)!=r['zone_hourly_sha256']:return None
        if not (folder/'zone_annual.csv').exists():return None
    return r

def simulate(idf,timeout=900):
    ih,wh,eh=sha256(idf),sha256(WEATHER),sha256(ENERGYPLUS);signature=hashlib.sha256((ih+wh+eh+'v5.1-zone-outputs').encode()).hexdigest()
    for version in ['v6','v5_1']:
        source=ROOT/f'experiments/{version}/energy_cache'/signature;r=valid(source,ih,wh,eh)
        if r is not None:return dict(r,cache_hit=True,cache_source='historical exact IDF/weather/engine',source_directory=str(source))
    cache=ROOT/'experiments/paper_validation/energy_cache'/signature;cache.mkdir(parents=True,exist_ok=True)
    with (cache/'lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX);r=valid(cache,ih,wh,eh);hit=r is not None
        if not hit:
            shutil.copy2(idf,cache/'in.idf');r=_run_energy_uncached(cache/'in.idf',cache,timeout=timeout)
            if r['status']=='ok':
                partial=cache/'zone_hourly.partial.csv.gz';r['zone_annual']=read_zone_energy(cache/'eplusout.sql',partial);os.replace(partial,cache/'zone_hourly.csv.gz');r['zone_hourly_sha256']=sha256(cache/'zone_hourly.csv.gz')
            r.update(simulation_executed=True,idf_sha256=ih,weather_sha256=wh,engine_sha256=eh);dump(cache/'simulation_result.json',r)
    return dict(r,cache_hit=hit,cache_source='paper exact-content cache' if hit else 'new solver execution',source_directory=str(cache))

def design_option(idf,option):
    if option=='Base':return {'option':'Base','modified':[]}
    from eppy.modeleditor import IDF
    model=IDF(str(idf));name,newR=('WallMaterial',4.-.2/1.4) if option=='A_WallInsulation' else ('RoofMaterial',6.6-.2/1.4)
    obj=next(x for x in model.idfobjects['MATERIAL:NOMASS'] if x.Name==name);old=float(obj.Thermal_Resistance);obj.Thermal_Resistance=newR;model.saveas(str(idf));return {'option':option,'material':name,'old_insulation_resistance':old,'new_insulation_resistance':newR,'scope':'all corresponding exterior constructions; interior walls unchanged; no cost equivalence claimed'}
