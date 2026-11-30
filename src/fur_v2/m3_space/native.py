"""Official MOOSAS entry points with the generated spaces separated from topology."""
import sys,copy
import numpy as np
import shapely
from fur.io import write_geo
from fur.topology import space_record

def model_faces(model):
    output=[];seen=set()
    for typ,collection,category in [("wall",model.wallList,0),("slab",model.faceList,0),("glazing",model.glazingList,1)]:
        for element in collection:
            value=element.face
            geometries=[value] if isinstance(value,shapely.Geometry) else list(value)
            for geom in geometries:
                if geom.geom_type!="Polygon":continue
                vertices=np.array(geom.exterior.coords)[:-1]
                key=(category,tuple(sorted(tuple(np.round(p,7)) for p in vertices)))
                if key in seen:continue
                seen.add(key)
                normal=np.cross(vertices[1]-vertices[0],vertices[2]-vertices[0]);norm=np.linalg.norm(normal)
                if norm<1e-8:continue
                output.append({"id":f"native_{typ}_{len(output)}","category":category,"vertices":vertices.tolist(),"normal":(normal/norm).tolist(),
                               "holes":{str(i):np.array(r.coords)[:-1].tolist() for i,r in enumerate(geom.interiors)}})
    return output

def cleanse(faces,workdir):
    from MoosasPy.transform import transform
    path=workdir/"input.geo";write_geo(path,faces)
    capture={}
    class StopAfterCleansing(Exception):pass
    def capture_stage(model):
        capture["faces"]=model_faces(model)
        raise StopAfterCleansing()
    previous=sys.stdout
    try:transform(str(path),method=capture_stage,stdout=previous)
    except StopAfterCleansing:pass
    finally:sys.stdout=previous
    return capture["faces"],{"mechanism":"official transform stopped immediately before space generation","input_faces":len(faces),"output_faces":len(capture["faces"])}

def reconstruct(faces,method,params,workdir):
    from MoosasPy.transform import transform,TransformOptions
    from MoosasPy.transform.stages.generation import CCRSpaceGeneration,BTGSpaceGeneration,VFGSpaceGeneration
    path=workdir/"input.geo";write_geo(path,faces)
    full=method!="ccr_raw"
    options=TransformOptions() if full else TransformOptions(solve_duplicated=False,solve_redundant=False,solve_overlap=False,triangulate_faces=False,break_wall_vertical=False,break_wall_horizontal=False)
    algorithm={"ccr":CCRSpaceGeneration,"ccr_raw":CCRSpaceGeneration,"btg":BTGSpaceGeneration,"vfg":VFGSpaceGeneration}[method]
    previous=sys.stdout
    try:model=transform(str(path),method=algorithm,options=options,stdout=previous)
    finally:sys.stdout=previous
    spaces=[]
    for s in model.spaceList:
        if s.is_void():continue
        polygon=s.force_2d()
        if not polygon.is_valid:polygon=polygon.buffer(0)
        if polygon.geom_type=="Polygon" and polygon.area>=1 and s.topLevel-s.level>=.5:
            spaces.append(space_record(s.id,polygon,s.level,s.topLevel))
    native=workdir/"native_model.ttl"
    if params.get("save_native",False):model.save(str(native))
    return spaces,{"native_model":str(native) if native.exists() else None,"official_algorithm":algorithm.__name__,"upstream_postprocessing":"official assembly retained; V2 topology is recomputed independently"}
