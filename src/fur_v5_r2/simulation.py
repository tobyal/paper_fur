"""V5 EnergyPlus cache; all prior simulation caches remain immutable."""
import hashlib,fcntl,shutil
from fur.io import ROOT,load,dump,sha256
from fur.simulation import _run_energy_uncached,WEATHER,ENERGYPLUS
from fur_v2.m7_simulation import read_zone_energy
from .knowledge_graph import KnowledgeGraph,engineering_view

def read_final_graph(folder):
    snapshot=load(folder/'knowledge.json');g=KnowledgeGraph(snapshot['scope']);g.rdf.parse(folder/'knowledge.ttl',format='turtle');g.geometry=load(folder/'geometry_registry.json');return engineering_view(g)

def simulate(idf,timeout=1200):
    signature=hashlib.sha256((sha256(idf)+sha256(WEATHER)+sha256(ENERGYPLUS)+'zone_outputs_v2').encode()).hexdigest()
    for version in ['v5','v4','v3','v2']:
        old=ROOT/f'experiments/{version}/energy_cache'/signature
        if (old/'simulation_result.json').exists() and (old/'zone_annual.csv').exists():
            r=load(old/'simulation_result.json')
            if r['status']=='ok':return dict(r,source_directory=str(old),cache_hit=True,cache_source=version+' exact IDF/weather/engine hashes')
    cache=ROOT/'experiments/v5_r2/energy_cache'/signature;cache.mkdir(parents=True,exist_ok=True)
    with (cache/'lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX);rp=cache/'simulation_result.json';hit=rp.exists() and load(rp).get('status')=='ok' and (cache/'zone_annual.csv').exists()
        if hit:r=load(rp)
        else:
            shutil.copy2(idf,cache/'in.idf');r=_run_energy_uncached(cache/'in.idf',cache,timeout=timeout)
            if r['status']=='ok':r['zone_annual']=read_zone_energy(cache/'eplusout.sql',cache/'zone_hourly.csv.gz')
            r.update(simulation_executed=True,idf_sha256=sha256(idf),weather_sha256=sha256(WEATHER),engine_sha256=sha256(ENERGYPLUS));dump(rp,r)
    return dict(r,source_directory=str(cache),cache_hit=hit)
