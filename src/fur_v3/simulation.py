"""KG-driven EnergyPlus export and observed-coordinate operating programmes."""
import hashlib,fcntl,shutil
from pathlib import Path
import numpy as np
from shapely.geometry import box,shape,mapping
from shapely.ops import unary_union
from fur.io import ROOT,load,dump,sha256,horizontal
from fur.simulation import _run_energy_uncached,ENERGYPLUS,WEATHER
from fur_v2.m7_simulation import read_zone_energy
from fur_v2.m6_transformation import run as transform
from .candidates import horizontal_polygon

PROGRAMS=[
 {'name':'southwest_office','hours':[8,18],'heating':21.,'cooling':24.,'people':.07,'lights':12.,'equipment':15.,'weekend':0.},
 {'name':'southeast_evening','hours':[16,23],'heating':18.,'cooling':28.,'people':.02,'lights':4.,'equipment':5.,'weekend':1.},
 {'name':'northwest_morning','hours':[6,14],'heating':20.,'cooling':26.,'people':.04,'lights':8.,'equipment':10.,'weekend':.5},
 {'name':'northeast_continuous','hours':[0,24],'heating':16.,'cooling':30.,'people':.01,'lights':2.,'equipment':3.,'weekend':1.}]

def regions(observed):
    footprint=unary_union([horizontal_polygon(f) for f in observed if horizontal(f)])
    x0,y0,x1,y1=footprint.bounds;xm=(x0+x1)/2;ym=(y0+y1)/2;pad=max(x1-x0,y1-y0)*10+100
    polygons=[box(x0-pad,y0-pad,xm,ym),box(xm,y0-pad,x1+pad,ym),box(x0-pad,ym,xm,y1+pad),box(xm,ym,x1+pad,y1+pad)]
    return {'source':'observed horizontal geometry bounding box midpoint; independent of reference room IDs',
            'observed_bounds':list(footprint.bounds),'x_mid':xm,'y_mid':ym,'programs':PROGRAMS,'polygons':[mapping(p) for p in polygons],
            'aggregation':'zone area fractions; density-weighted hourly people/light/equipment schedules; area-weighted heating/cooling setpoints; no zone splitting'}

def apply_differential(idf_path,spaces,region_record):
    from eppy.modeleditor import IDF
    model=IDF(str(idf_path));programs=region_record['programs'];polygons=[shape(p) for p in region_record['polygons']];rows=[]
    def schedule(name,weekday,weekend):
        obj=model.newidfobject('Schedule:Compact',Name=name,Schedule_Type_Limits_Name='AnyNumber')
        fields=['Through: 12/31','For: Weekdays']
        for h,value in enumerate(weekday,1):fields += [f'Until: {h:02d}:00',float(value)]
        fields += ['For: AllOtherDays']
        for h,value in enumerate(weekend,1):fields += [f'Until: {h:02d}:00',float(value)]
        for i,value in enumerate(fields,1):obj[f'Field_{i}']=value
        return name
    profiles=np.array([[float(p['hours'][0]<=h<p['hours'][1]) for h in range(24)] for p in programs])
    weekend=profiles*np.array([p['weekend'] for p in programs])[:,None]
    for s in spaces:
        p=shape(s['polygon']);w=np.array([p.intersection(g).area/p.area for g in polygons]);assert abs(w.sum()-1)<1e-6
        name=s['id'];schedules={};densities={}
        for kind in ['people','lights','equipment']:
            d=np.array([q[kind] for q in programs]);density=float(w@d);densities[kind]=density
            daily=(w*d)@profiles/density;week=(w*d)@weekend/density
            schedules[kind]=schedule(name+'_'+kind+'_programme',daily,week)
        temps={}
        for kind,setback in [('heating',16.),('cooling',30.)]:
            t=np.array([q[kind] for q in programs])[:,None]
            daily=w@(profiles*t+(1-profiles)*setback);week=w@(weekend*t+(1-weekend)*setback)
            temps[kind]=schedule(name+'_'+kind+'_programme',daily,week)
        thermostat=model.newidfobject('HVACTemplate:Thermostat',Name=name+'_Thermostat',Heating_Setpoint_Schedule_Name=temps['heating'],Cooling_Setpoint_Schedule_Name=temps['cooling'])
        for obj in model.idfobjects['HVACTEMPLATE:ZONE:IDEALLOADSAIRSYSTEM']:
            if obj.Zone_Name==name:obj.Template_Thermostat_Name=thermostat.Name
        for kind,objtype,density_field,schedule_field in [('people','PEOPLE','People_per_Floor_Area','Number_of_People_Schedule_Name'),('lights','LIGHTS','Watts_per_Zone_Floor_Area','Schedule_Name'),('equipment','ELECTRICEQUIPMENT','Watts_per_Zone_Floor_Area','Schedule_Name')]:
            for obj in model.idfobjects[objtype]:
                if obj.Zone_or_ZoneList_or_Space_or_SpaceList_Name==name:obj[density_field]=densities[kind];obj[schedule_field]=schedules[kind]
        rows.append({'zone':name,'region_weights':w.tolist(),'densities':densities,'schedules':schedules,'setpoints':temps})
    model.saveas(str(idf_path));return rows

def export(state,observed,out,regime='uniform'):
    out.mkdir(parents=True,exist_ok=True);bem,audit=transform(state,'kg',{},out);idf=Path(bem['bem']['idf'])
    if regime=='differential':
        region_record=regions(observed);region_record['zones']=apply_differential(idf,state['spaces'],region_record)
        dump(out/'operating_regions.json',region_record)
    mapping_rows=[{'entity':n['id'],'idf_type':{'Space':'Zone','Boundary':'BuildingSurface:Detailed','Window':'FenestrationSurface:Detailed'}[n['type']],
                   'idf_name':n.get('name',n['id'])} for n in state['knowledge']['nodes'] if n['type'] in ['Space','Boundary','Window']]
    dump(out/'entity_idf_mapping.json',{'entities':mapping_rows,'relations_used':['bounds','pairedWith','hostedBy'],'idf_sha256':sha256(idf),'regime':regime})
    audit.update(idf_sha256=sha256(idf),regime=regime);dump(out/'export_audit.json',audit)
    return idf,audit

def simulate(idf,timeout=900):
    signature=hashlib.sha256((sha256(idf)+sha256(WEATHER)+sha256(ENERGYPLUS)+'zone_outputs_v2').encode()).hexdigest()
    # V2 is read-only; byte-identical outputs may be reused with original provenance.
    old=ROOT/'experiments/v2/energy_cache'/signature
    if (old/'simulation_result.json').exists() and (old/'zone_annual.csv').exists():
        r=load(old/'simulation_result.json')
        if r['status']=='ok':return dict(r,source_directory=str(old),cache_hit=True,cache_source='V2 exact IDF/weather/engine SHA256')
    cache=ROOT/'experiments/v3/energy_cache'/signature;cache.mkdir(parents=True,exist_ok=True)
    with (cache/'lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX);rp=cache/'simulation_result.json';hit=rp.exists() and load(rp).get('status')=='ok' and (cache/'zone_annual.csv').exists()
        if hit:r=load(rp)
        else:
            shutil.copy2(idf,cache/'in.idf');r=_run_energy_uncached(cache/'in.idf',cache,timeout=timeout)
            if r['status']=='ok':r['zone_annual']=read_zone_energy(cache/'eplusout.sql',cache/'zone_hourly.csv.gz')
            r.update(simulation_executed=True,idf_sha256=sha256(idf),weather_sha256=sha256(WEATHER),engine_sha256=sha256(ENERGYPLUS))
            dump(rp,r)
    return dict(r,source_directory=str(cache),cache_hit=hit)
