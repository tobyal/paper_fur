"""Uniform, geometry-driven EnergyPlus 23.1 ideal-load models.

Reference and predicted spaces use the same exporter and thermal specification.
Native author IDFs are simulated separately to distinguish normalized geometry
validation from reproduction of the author's operating assumptions.
"""
from __future__ import annotations
from collections import defaultdict
from io import StringIO
from pathlib import Path
import math
import hashlib
import json
import shutil
import sqlite3
import subprocess
import time
import numpy as np
import pandas as pd
import shapely
from shapely.geometry import Polygon, LineString, Point, shape
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from .io import ROOT, read_geo, vertical, wall_line, dump, sha256

ENERGYPLUS = ROOT / "third_party/energyplus/energyplus"
IDD = ROOT / "third_party/energyplus/Energy+.idd"
WEATHER = ROOT / "third_party/moosas/MoosasPy/db/CHN_BJ_Beijing-Nanyuan.AP.545120_TMYx.epw"

THERMAL = {"version":"23.1","weather":str(WEATHER.relative_to(ROOT)),"timestep_per_hour":6,
           "wall_resistance_m2K_W":2.0,"roof_resistance_m2K_W":3.3,"floor_resistance_m2K_W":2.0,
           "interior_resistance_m2K_W":.5,"window_U_W_m2K":2.7,"window_SHGC":.4,
           "heating_setpoint_C":20,"cooling_setpoint_C":26,"infiltration_ach":.3,
           "lights_W_m2":8,"equipment_W_m2":10,"people_per_m2":.05,
           "activity_W_person":120,"occupancy":"Weekdays 08:00-18:00, weekends off",
           "hvac":"Always available, unlimited ideal loads, no mechanical outdoor-air flow",
           "solar_distribution":"FullExterior","year":2006,
           "opaque_mass":"two 0.10 m concrete layers, k=1.4 W/mK, rho=2200 kg/m3, cp=900 J/kgK",
           "ground_temperature_C":18.0,
           "window_clip_margin_m":.005,
           "interpretation":"Heating/cooling are thermal demands, not HVAC electricity or fuel use."}

def _polys(g):
    if g.is_empty:
        return []
    return [g] if g.geom_type=="Polygon" else [p for p in getattr(g,"geoms",[]) if p.geom_type=="Polygon"]

def _simple_polys(p):
    if p.area < 1e-5:
        return []
    if len(p.interiors) or p.convex_hull.area-p.area>1e-5:
        return [g for g in shapely.constrained_delaunay_triangles(p).geoms if g.area>1e-5]
    return [p]

def _key(vertices):
    return tuple(sorted(tuple(round(v,5) for v in p) for p in vertices))

def make_surfaces(spaces):
    if not spaces:
        raise ValueError("No closed spaces for BEM export")
    polygons=[orient(shapely.set_precision(shape(s["polygon"]),.00001),sign=1) for s in spaces]
    # Overlapping thermal volumes are invalid; reject rather than run a fabricated model.
    for i,a in enumerate(spaces):
        for j in range(i+1,len(spaces)):
            b=spaces[j]
            if min(a["z1"],b["z1"])-max(a["z0"],b["z0"])>.01 and polygons[i].intersection(polygons[j]).area>.01:
                raise ValueError(f"Overlapping reconstructed spaces: {a['id']} and {b['id']}")
    surfaces=[]
    for i,s in enumerate(spaces):
        poly=polygons[i]
        z0,z1=round(s["z0"],5),round(s["z1"],5)
        for side,z,other_side in [("Floor",z0,"z1"),("Roof",z1,"z0")]:
            overlaps=[]
            for j,t in enumerate(spaces):
                if i!=j and abs(t[other_side]-z)<1e-4:
                    overlaps.extend(_polys(poly.intersection(polygons[j])))
            patches=overlaps+_polys(poly.difference(unary_union(overlaps)))
            for patch in patches:
                for piece in _simple_polys(patch):
                    xy=list(orient(piece,sign=1 if side=="Roof" else -1).exterior.coords)[:-1]
                    surfaces.append({"zone":s["id"],"type":side,"vertices":[[x,y,z] for x,y in xy]})
        for ring in [poly.exterior]+list(poly.interiors):
            points=list(ring.coords)
            for a,b in zip(points[:-1],points[1:]):
                line=LineString([a,b])
                if line.length<1e-5:
                    continue
                a,b=np.array(a),np.array(b)
                direction=(b-a)/line.length
                distances=[0.0,line.length]
                heights=[z0,z1]
                for j,t in enumerate(spaces):
                    if i==j or min(z1,t["z1"])-max(z0,t["z0"])<1e-5:
                        continue
                    intersection=line.intersection(polygons[j].boundary)
                    if intersection.is_empty:
                        continue
                    for p in shapely.get_coordinates(intersection):
                        d=float((p-a) @ direction)
                        if 1e-5<d<line.length-1e-5:
                            distances.append(d)
                    heights += [z for z in [t["z0"],t["z1"]] if z0+1e-5<z<z1-1e-5]
                distances=sorted(set(round(d,5) for d in distances))
                heights=sorted(set(round(z,5) for z in heights))
                for d0,d1 in zip(distances[:-1],distances[1:]):
                    aa,bb=a+direction*d0,a+direction*d1
                    for h0,h1 in zip(heights[:-1],heights[1:]):
                        surfaces.append({"zone":s["id"],"type":"Wall","vertices":[[*aa,h0],[*bb,h0],[*bb,h1],[*aa,h1]]})
    buckets=defaultdict(list)
    for i,s in enumerate(surfaces):
        s["name"]=f"Surface_{i}"
        buckets[_key(s["vertices"])].append(i)
    lowest=min(s["z0"] for s in spaces)
    for indices in buckets.values():
        if len(indices)>2:
            raise ValueError("Nonmanifold thermal boundary")
        for i in indices:
            s=surfaces[i]
            if len(indices)==2 and surfaces[indices[0]]["zone"]!=surfaces[indices[1]]["zone"]:
                s["outside"]="Surface"
                s["outside_object"]=surfaces[indices[1] if i==indices[0] else indices[0]]["name"]
            else:
                ground=s["type"]=="Floor" and abs(s["vertices"][0][2]-lowest)<1e-4
                s["outside"]="Ground" if ground else "Outdoors"
                s["outside_object"]=""
            if s["type"]=="Roof" and s["outside"]=="Surface":
                s["type"]="Ceiling"
    return surfaces

def make_windows(surfaces, faces):
    windows=[]
    glazing=[f for f in faces if f["category"]==1 and vertical(f)]
    used=set()
    for s in surfaces:
        if s["type"]!="Wall":
            continue
        v=np.array(s["vertices"])
        a,b=v[0,:2],v[1,:2]
        direction=(b-a)/np.linalg.norm(b-a)
        wall_poly=Polygon([[(p[:2]-a)@direction,p[2]] for p in v]).buffer(-THERMAL["window_clip_margin_m"])
        for i,f in enumerate(glazing):
            g=np.array(f["vertices"])
            distance=np.abs((g[:,:2]-a)[:,0]*direction[1]-(g[:,:2]-a)[:,1]*direction[0])
            if distance.max()>.025:
                continue
            projection=Polygon([[(p[:2]-a)@direction,p[2]] for p in g]).buffer(0)
            for clipped in _polys(projection.intersection(wall_poly)):
                for piece in _simple_polys(clipped):
                    if piece.area<.05:
                        continue
                    coord=list(orient(piece,sign=1).exterior.coords)[:-1]
                    vertices=[[*list(a+direction*t),z] for t,z in coord]
                    windows.append({"name":f"Window_{len(windows)}","surface":s["name"],"vertices":vertices,"outside_object":""})
                    used.add(i)
    buckets=defaultdict(list)
    for i,w in enumerate(windows):
        buckets[_key(w["vertices"])].append(i)
    for ids in buckets.values():
        if len(ids)==2:
            windows[ids[0]]["outside_object"]=windows[ids[1]]["name"]
            windows[ids[1]]["outside_object"]=windows[ids[0]]["name"]
    return windows,{"observed_glazing_faces":len(glazing),"hosted_glazing_faces":len(used),
                    "unhosted_glazing_faces":len(glazing)-len(used),"bem_window_patches":len(windows)}

def _set_vertices(obj, vertices):
    obj.Number_of_Vertices=len(vertices)
    for i,p in enumerate(vertices,1):
        for axis,val in zip("XYZ",p):
            obj[f"Vertex_{i}_{axis}coordinate"]=float(val)

def export_idf(spaces, observed_geo, output):
    from eppy.modeleditor import IDF
    IDF.setiddname(str(IDD))
    model=IDF(StringIO("Version,23.1;"))
    add=model.newidfobject
    add("SimulationControl",Do_Zone_Sizing_Calculation="No",Do_System_Sizing_Calculation="No",
        Do_Plant_Sizing_Calculation="No",Run_Simulation_for_Sizing_Periods="No",Run_Simulation_for_Weather_File_Run_Periods="Yes")
    add("Building",Name="FUR_V1",North_Axis=0,Terrain="City",Solar_Distribution="FullExterior",
        Maximum_Number_of_Warmup_Days=25,Minimum_Number_of_Warmup_Days=6)
    add("Timestep",Number_of_Timesteps_per_Hour=6)
    add("GlobalGeometryRules",Starting_Vertex_Position="UpperLeftCorner",Vertex_Entry_Direction="Counterclockwise",Coordinate_System="World")
    add("HeatBalanceAlgorithm",Algorithm="ConductionTransferFunction")
    add("SurfaceConvectionAlgorithm:Inside",Algorithm="TARP")
    add("SurfaceConvectionAlgorithm:Outside",Algorithm="DOE-2")
    ground=add("Site:GroundTemperature:BuildingSurface")
    for field in ground.fieldnames[1:]:
        ground[field]=18.0
    add("RunPeriod",Name="Annual",Begin_Month=1,Begin_Day_of_Month=1,Begin_Year=2006,
        End_Month=12,End_Day_of_Month=31,End_Year=2006,Day_of_Week_for_Start_Day="Sunday",
        Use_Weather_File_Holidays_and_Special_Days="No",Use_Weather_File_Daylight_Saving_Period="No")
    add("ScheduleTypeLimits",Name="Fraction",Lower_Limit_Value=0,Upper_Limit_Value=1,Numeric_Type="Continuous")
    add("ScheduleTypeLimits",Name="AnyNumber")
    add("Schedule:Constant",Name="Always",Schedule_Type_Limits_Name="Fraction",Hourly_Value=1)
    add("Schedule:Constant",Name="Activity",Schedule_Type_Limits_Name="AnyNumber",Hourly_Value=120)
    schedule=add("Schedule:Compact",Name="Office",Schedule_Type_Limits_Name="Fraction")
    fields=["Through: 12/31","For: Weekdays","Until: 08:00",0,"Until: 18:00",1,"Until: 24:00",0,
            "For: AllOtherDays","Until: 24:00",0]
    for i,val in enumerate(fields,1):
        schedule[f"Field_{i}"]=val
    for name,resistance in [("Wall",2),("Roof",3.3),("Floor",2),("Interior",.5)]:
        add("Material",Name=name+"Mass",Roughness="MediumRough",Thickness=.10,Conductivity=1.4,
            Density=2200,Specific_Heat=900,Thermal_Absorptance=.9,Solar_Absorptance=.7,Visible_Absorptance=.7)
        add("Material:NoMass",Name=name+"Material",Roughness="MediumRough",Thermal_Resistance=resistance-.2/1.4,
            Thermal_Absorptance=.9,Solar_Absorptance=.7,Visible_Absorptance=.7)
        add("Construction",Name=name,Outside_Layer=name+"Mass",Layer_2=name+"Material",Layer_3=name+"Mass")
    add("WindowMaterial:SimpleGlazingSystem",Name="Glazing",UFactor=2.7,Solar_Heat_Gain_Coefficient=.4,Visible_Transmittance=.6)
    add("Construction",Name="Window",Outside_Layer="Glazing")
    add("HVACTemplate:Thermostat",Name="Thermostat",Constant_Heating_Setpoint=20,Constant_Cooling_Setpoint=26)
    for s in spaces:
        zone=s["id"]
        add("Zone",Name=zone,Multiplier=1,Ceiling_Height="autocalculate",Volume="autocalculate",Floor_Area="autocalculate")
        add("HVACTemplate:Zone:IdealLoadsAirSystem",Zone_Name=zone,Template_Thermostat_Name="Thermostat",
            System_Availability_Schedule_Name="Always",Heating_Limit="NoLimit",Cooling_Limit="NoLimit",
            Dehumidification_Control_Type="None",Humidification_Control_Type="None",Outdoor_Air_Method="None")
        add("Lights",Name=zone+"_Lights",Zone_or_ZoneList_or_Space_or_SpaceList_Name=zone,Schedule_Name="Office",
            Design_Level_Calculation_Method="Watts/Area",Watts_per_Zone_Floor_Area=8,Fraction_Radiant=.3,Fraction_Visible=.2)
        add("ElectricEquipment",Name=zone+"_Equipment",Zone_or_ZoneList_or_Space_or_SpaceList_Name=zone,Schedule_Name="Office",
            Design_Level_Calculation_Method="Watts/Area",Watts_per_Zone_Floor_Area=10,Fraction_Radiant=.3)
        add("People",Name=zone+"_People",Zone_or_ZoneList_or_Space_or_SpaceList_Name=zone,Number_of_People_Schedule_Name="Office",
            Number_of_People_Calculation_Method="People/Area",People_per_Floor_Area=.05,Fraction_Radiant=.3,
            Activity_Level_Schedule_Name="Activity")
        add("ZoneInfiltration:DesignFlowRate",Name=zone+"_Infiltration",Zone_or_ZoneList_or_Space_or_SpaceList_Name=zone,
            Schedule_Name="Always",Design_Flow_Rate_Calculation_Method="AirChanges/Hour",Air_Changes_per_Hour=.3,
            Constant_Term_Coefficient=1,Temperature_Term_Coefficient=0,Velocity_Term_Coefficient=0,Velocity_Squared_Term_Coefficient=0)
    surfaces=make_surfaces(spaces)
    windows,window_audit=make_windows(surfaces,read_geo(observed_geo))
    for s in surfaces:
        construction="Interior" if s["outside"]=="Surface" else "Roof" if s["type"] in ["Roof","Ceiling"] else s["type"]
        obj=add("BuildingSurface:Detailed",Name=s["name"],Surface_Type=s["type"],Construction_Name=construction,
                Zone_Name=s["zone"],Outside_Boundary_Condition=s["outside"],Outside_Boundary_Condition_Object=s["outside_object"],
                Sun_Exposure="SunExposed" if s["outside"]=="Outdoors" else "NoSun",
                Wind_Exposure="WindExposed" if s["outside"]=="Outdoors" else "NoWind",View_Factor_to_Ground="autocalculate")
        _set_vertices(obj,s["vertices"])
    for w in windows:
        obj=add("FenestrationSurface:Detailed",Name=w["name"],Surface_Type="Window",Construction_Name="Window",
                Building_Surface_Name=w["surface"],Outside_Boundary_Condition_Object=w["outside_object"],Multiplier=1)
        _set_vertices(obj,w["vertices"])
    for variable in ["Zone Ideal Loads Supply Air Total Heating Energy","Zone Ideal Loads Supply Air Total Cooling Energy",
                     "Zone Lights Electricity Energy","Zone Electric Equipment Electricity Energy"]:
        add("Output:Variable",Key_Value="*",Variable_Name=variable,Reporting_Frequency="Hourly")
    add("Output:Meter",Key_Name="Electricity:Facility",Reporting_Frequency="Hourly")
    add("Output:SQLite",Option_Type="SimpleAndTabular")
    add("OutputControl:Table:Style",Column_Separator="Comma")
    model.saveas(str(output))
    audit={**window_audit,"zones":len(spaces),"surfaces":len(surfaces),
           "paired_boundary_sides":sum(s["outside"]=="Surface" for s in surfaces),"idf_sha256":sha256(output),
           "weather_sha256":sha256(WEATHER),"thermal_settings":THERMAL}
    dump(Path(output).with_name("bem_audit.json"),audit)
    return audit

def read_energy(sqlfile, output):
    con=sqlite3.connect(sqlfile)
    query="""SELECT t.TimeIndex,t.Month,t.Day,t.Hour,t.Minute,d.Name,d.Units,SUM(r.Value) AS Value
             FROM ReportData r JOIN ReportDataDictionary d USING(ReportDataDictionaryIndex)
             JOIN Time t USING(TimeIndex) JOIN EnvironmentPeriods e USING(EnvironmentPeriodIndex)
             WHERE COALESCE(t.WarmupFlag,0)=0 AND e.EnvironmentType=3 AND d.ReportingFrequency='Hourly'
             GROUP BY t.TimeIndex,d.Name,d.Units ORDER BY t.TimeIndex"""
    df=pd.read_sql_query(query,con)
    con.close()
    if df.empty:
        raise ValueError("No weather-run hourly outputs in EnergyPlus SQL")
    names={"Zone Ideal Loads Supply Air Total Heating Energy":"heating_kwh",
           "Zone Ideal Loads Supply Air Total Cooling Energy":"cooling_kwh",
           "Electricity:Facility":"electricity_kwh"}
    frame=df[df.Name.isin(names)].pivot(index="TimeIndex",columns="Name",values="Value").rename(columns=names)/3.6e6
    times=df.drop_duplicates("TimeIndex").set_index("TimeIndex")[["Month","Day","Hour","Minute"]]
    frame=times.join(frame).reset_index()
    if not all(k in frame for k in ["heating_kwh","cooling_kwh"]):
        raise ValueError(f"Requested ideal-load outputs missing; available={sorted(df.Name.unique())}")
    if len(frame)!=8760:
        raise ValueError(f"Expected complete 8760-hour year, got {len(frame)}")
    frame.to_csv(output,index=False)
    return {"hours":len(frame),**{k:float(frame[k].sum()) for k in names.values() if k in frame}}

def _run_energy_uncached(idf, out, native=False, timeout=600):
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    with (out/"process.log").open("w") as log:
        proc=subprocess.run([str(ENERGYPLUS),"-x","-w",str(WEATHER),"-d",str(out),str(Path(idf).resolve())],
                            cwd=out,stdout=log,stderr=subprocess.STDOUT,timeout=timeout)
    err=(out/"eplusout.err").read_text(errors="replace") if (out/"eplusout.err").exists() else ""
    result={"returncode":proc.returncode,"runtime_seconds":time.perf_counter()-start,
            "warnings":err.count("** Warning **"),"severe_errors":err.count("** Severe  **"),
            "fatal_errors":err.count("**  Fatal  **"),"native_reference":native,
            "status":"ok" if proc.returncode==0 and "EnergyPlus Completed Successfully" in err else "failed"}
    if result["status"]=="ok":
        try:
            result.update(read_energy(out/"eplusout.sql",out/"hourly.csv"))
        except Exception as e:
            result.update(status="output_incomplete",error=str(e))
    dump(out/"simulation_result.json",result)
    return result

def resolve_simulation_source(source):
    """Resolve a cache chain to its verified, actually executed EnergyPlus run."""
    source=Path(source)
    source=source if source.is_absolute() else ROOT/source
    expected_idf=sha256(source/"in.idf")
    expected_hourly=sha256(source/"hourly.csv")
    visited=set()
    while True:
        source=source.resolve()
        if source in visited:
            raise ValueError("Cyclic EnergyPlus cache provenance")
        visited.add(source)
        result=json.loads((source/"simulation_result.json").read_text())
        if sha256(source/"in.idf")!=expected_idf or sha256(source/"hourly.csv")!=expected_hourly:
            raise ValueError("EnergyPlus cache chain has inconsistent inputs or outputs")
        if result.get("simulation_executed",True):
            err=source/"eplusout.err"
            if result.get("status")!="ok" or not err.exists() or "EnergyPlus Completed Successfully" not in err.read_text(errors="replace"):
                raise ValueError("EnergyPlus cache source lacks a successful raw completion record")
            return source,result
        source=Path(result["source_simulation_dir"])
        source=source if source.is_absolute() else ROOT/source


def run_energy(idf,out,native=False,timeout=600):
    """Reuse only byte-identical IDFs under the same engine and weather digest."""
    import fcntl
    out=Path(out)
    digest=sha256(idf)
    signature=hashlib.sha256((digest+sha256(WEATHER)+"EnergyPlus23.1.0"+str(native)).encode()).hexdigest()
    cache=ROOT/"experiments/energy_cache"
    cache.mkdir(parents=True,exist_ok=True)
    record=cache/(signature+".json")
    with (cache/(signature+".lock")).open("w") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        cached=None
        if record.exists():
            cached=json.loads(record.read_text())
        else:
            # Adopt completed runs that predate the cache implementation.
            for p in (ROOT/"experiments/energy_v1").glob("*/*/*/result.json"):
                try:
                    r=json.loads(p.read_text())
                    if r.get("status")=="ok" and r.get("native_reference",False)==native and (p.parent/"hourly.csv").exists() and sha256(p.parent/"in.idf")==digest:
                        cached={"source":str(p.parent),"result":json.loads((p.parent/"simulation_result.json").read_text())}
                        break
                except (OSError,ValueError):
                    continue
        if cached:
            source,source_result=resolve_simulation_source(cached["source"])
            cached={"source":str(source),"result":source_result}
        if cached and Path(cached["source"]).resolve()!=out.resolve():
            source=Path(cached["source"])
            out.mkdir(parents=True,exist_ok=True)
            shutil.copy2(source/"hourly.csv",out/"hourly.csv")
            result={**cached["result"],"simulation_executed":False,"cache_key":signature,
                    "source_simulation_dir":str(source.relative_to(ROOT)),
                    "source_runtime_seconds":cached["result"]["runtime_seconds"],"runtime_seconds":0.0}
            dump(out/"simulation_result.json",result)
            return result
        result=_run_energy_uncached(idf,out,native,timeout)
        result.update(simulation_executed=True,cache_key=signature,source_simulation_dir=str(out.relative_to(ROOT)))
        dump(out/"simulation_result.json",result)
        if result["status"]=="ok":
            dump(record,{"source":str(out),"result":result})
        return result

def instrument_native_reference(source_idf, output):
    """Change output requests only, retaining the supplied IDF's physics and controls."""
    from eppy.modeleditor import IDF
    IDF.setiddname(str(IDD))
    model=IDF(str(source_idf))
    for key in ["OUTPUT:VARIABLE","OUTPUT:METER","OUTPUT:SQLITE"]:
        for obj in list(model.idfobjects[key]):
            model.removeidfobject(obj)
    for name in ["Zone Ideal Loads Supply Air Total Heating Energy","Zone Ideal Loads Supply Air Total Cooling Energy"]:
        model.newidfobject("Output:Variable",Key_Value="*",Variable_Name=name,Reporting_Frequency="Hourly")
    model.newidfobject("Output:Meter",Key_Name="Electricity:Facility",Reporting_Frequency="Hourly")
    model.newidfobject("Output:SQLite",Option_Type="SimpleAndTabular")
    model.saveas(str(output))
