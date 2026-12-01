"""Isolated V5.1 exact-content cache; failures retained; no V5 cache writes."""
import hashlib,fcntl,shutil,re,gzip,os
from pathlib import Path
from fur.io import ROOT,sha256,load,dump
from fur.simulation import ENERGYPLUS,WEATHER,_run_energy_uncached
from fur_v2.m7_simulation import read_zone_energy
from fur_v3.simulation import export

def simulate(idf,timeout=900):
    signature=hashlib.sha256((sha256(idf)+sha256(WEATHER)+sha256(ENERGYPLUS)+'v5.1-zone-outputs').encode()).hexdigest()
    cache=ROOT/'experiments/v5_1/energy_cache'/signature;cache.mkdir(parents=True,exist_ok=True)
    with (cache/'lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX);path=cache/'simulation_result.json';hit=path.exists();recovery=None
        if hit:
            r=load(path)
            hit=bool(r.get('simulation_executed') and r.get('idf_sha256')==sha256(idf))
            if hit and r['status']=='ok':
                try:
                    if 'zone_hourly_sha256' in r:hit=sha256(cache/'zone_hourly.csv.gz')==r['zone_hourly_sha256']
                    else:
                        with gzip.open(cache/'zone_hourly.csv.gz','rb') as f:
                            while f.read(1024*1024):pass
                        hit=bool(r.get('zone_annual')) and (cache/'zone_annual.csv').exists()
                except (OSError,EOFError):hit=False
            if not hit:
                backup=cache/'incomplete_attempt';backup.mkdir(exist_ok=True)
                for f in list(cache.iterdir()):
                    if f.is_file() and f.name!='lock':shutil.copy2(f,backup/f.name)
                recovery='incomplete prior cache retained; solver executed afresh'
        if hit:pass
        else:
            shutil.copy2(idf,cache/'in.idf');r=_run_energy_uncached(cache/'in.idf',cache,timeout=timeout)
            if r['status']=='ok':
                temporary=cache/'zone_hourly.partial.csv.gz';r['zone_annual']=read_zone_energy(cache/'eplusout.sql',temporary)
                os.replace(temporary,cache/'zone_hourly.csv.gz');r['zone_hourly_sha256']=sha256(cache/'zone_hourly.csv.gz')
            r.update(simulation_executed=True,idf_sha256=sha256(idf),weather_sha256=sha256(WEATHER),engine_sha256=sha256(ENERGYPLUS))
            if recovery:r['cache_recovery']=recovery
            dump(path,r)
    return dict(r,cache_hit=hit,source_directory=str(cache))

def failure_links(performance,state):
    err=Path(performance['source_directory'])/'eplusout.err'
    if not err.exists():return []
    text=err.read_text(errors='replace');rows=[]
    for b in state['boundaries']:
        if re.search(r'\b'+re.escape(b['name'])+r'\b',text,re.I):
            rows.append({'idf_surface':b['name'],'shared_interface':b['derived_from'],'space':b['zone'],
                'affected_dependencies':['BoundaryPairing','SpaceClosure','ComputationalAdmissibility'],
                'log_lines':[l for l in text.splitlines() if re.search(r'\b'+re.escape(b['name'])+r'\b',l,re.I)]})
    return rows
