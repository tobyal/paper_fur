#!/usr/bin/env python3
"""Export explicit KG second-level boundaries and probe bim2sim prerequisites."""
import sys,json,traceback,importlib.util,subprocess
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump
from fur_v2.m6_transformation import kg_geometry

def export_ifc(kg,path):
    import ifcopenshell,ifcopenshell.guid,ifcopenshell.validate
    from shapely.geometry import shape
    f=ifcopenshell.file(schema='IFC4');entity=f.create_entity
    def root(typ,**args):return entity(typ,GlobalId=ifcopenshell.guid.new(),**args)
    def point(v):return entity('IfcCartesianPoint',Coordinates=[float(x) for x in v])
    def direction(v):return entity('IfcDirection',DirectionRatios=[float(x) for x in v])
    def placement(origin,normal=(0,0,1),xaxis=(1,0,0)):return entity('IfcAxis2Placement3D',Location=point(origin),Axis=direction(normal),RefDirection=direction(xaxis))
    def polyline(coords):return entity('IfcPolyline',Points=[point(v) for v in coords])
    context=entity('IfcGeometricRepresentationContext',ContextIdentifier='Model',ContextType='Model',CoordinateSpaceDimension=3,Precision=1e-5,WorldCoordinateSystem=placement((0,0,0)))
    units=entity('IfcUnitAssignment',Units=[entity('IfcSIUnit',UnitType='LENGTHUNIT',Name='METRE'),entity('IfcSIUnit',UnitType='AREAUNIT',Name='SQUARE_METRE'),entity('IfcSIUnit',UnitType='VOLUMEUNIT',Name='CUBIC_METRE')])
    project=root('IfcProject',Name='FUR V2 KG interchange',RepresentationContexts=[context],UnitsInContext=units)
    site=root('IfcSite',Name='Site',CompositionType='ELEMENT');building=root('IfcBuilding',Name='Building',CompositionType='ELEMENT')
    root('IfcRelAggregates',RelatingObject=project,RelatedObjects=[site]);root('IfcRelAggregates',RelatingObject=site,RelatedObjects=[building])
    spaces,boundaries,windows=kg_geometry(kg);levels={};zones={};elements={};connections={}
    for s in spaces:
        if s['z0'] not in levels:
            level=root('IfcBuildingStorey',Name=f"Storey {s['z0']}",CompositionType='ELEMENT',Elevation=s['z0']);levels[s['z0']]=level;root('IfcRelAggregates',RelatingObject=building,RelatedObjects=[level])
        polygon=shape(s['polygon']);profile=entity('IfcArbitraryClosedProfileDef',ProfileType='AREA',OuterCurve=polyline(polygon.exterior.coords))
        if polygon.interiors:profile=entity('IfcArbitraryProfileDefWithVoids',ProfileType='AREA',OuterCurve=polyline(polygon.exterior.coords),InnerCurves=[polyline(h.coords) for h in polygon.interiors])
        solid=entity('IfcExtrudedAreaSolid',SweptArea=profile,Position=placement((0,0,s['z0'])),ExtrudedDirection=direction((0,0,1)),Depth=s['z1']-s['z0'])
        rep=entity('IfcShapeRepresentation',ContextOfItems=context,RepresentationIdentifier='Body',RepresentationType='SweptSolid',Items=[solid])
        zone=root('IfcSpace',Name=s['id'],CompositionType='ELEMENT',PredefinedType='INTERNAL',Representation=entity('IfcProductDefinitionShape',Representations=[rep]))
        zones[s['id']]=zone;root('IfcRelAggregates',RelatingObject=levels[s['z0']],RelatedObjects=[zone])
    for b in boundaries:
        key=min(b['name'],b['outside_object']) if b['outside']=='Surface' else b['name']
        if key not in elements:elements[key]=root('IfcWall' if b['type']=='Wall' else 'IfcSlab',Name=key)
        v=np.asarray(b['vertices']);x=v[1]-v[0];x=x/np.linalg.norm(x);normal=np.cross(x,v[2]-v[0]);normal/=np.linalg.norm(normal);y=np.cross(normal,x)
        xy=np.column_stack(((v-v[0])@x,(v-v[0])@y));xy=np.vstack([xy,xy[0]])
        plane=entity('IfcPlane',Position=placement(v[0],normal,x));surface=entity('IfcCurveBoundedPlane',BasisSurface=plane,OuterBoundary=polyline(xy),InnerBoundaries=[])
        connection=entity('IfcConnectionSurfaceGeometry',SurfaceOnRelatingElement=surface)
        relation=root('IfcRelSpaceBoundary2ndLevel',Name=b['name'],Description='2a',RelatingSpace=zones[b['zone']],RelatedBuildingElement=elements[key],ConnectionGeometry=connection,
                      PhysicalOrVirtualBoundary='PHYSICAL',InternalOrExternalBoundary='INTERNAL' if b['outside']=='Surface' else 'EXTERNAL')
        connections[b['name']]=relation
    for b in boundaries:
        if b['outside']=='Surface':connections[b['name']].CorrespondingBoundary=connections[b['outside_object']]
    f.write(str(path));log=ifcopenshell.validate.json_logger();ifcopenshell.validate.validate(f,log)
    return {'ifc_schema':f.schema,'spaces':len(zones),'second_level_boundaries':len(connections),'corresponding_boundary_sides':sum(b['outside']=='Surface' for b in boundaries),
            'validation_errors':log.statements,'omitted_information':['construction thickness and layers','material properties','HVAC and operation schedules','opening entities (hosted windows retained in source KG)'],
            'scope':'geometry/topology interchange pilot; not a complete bim2sim-ready input'}

def main():
    path=ROOT/'experiments/v2/integration/kg_roundtrip/knowledge.ttl'
    # Use the full graph saved by the independent reference-space benchmark.
    candidates=sorted((ROOT/'experiments/v2/boundary_transform').glob('*/projection/engineering_relations.json'))
    from fur_v2.m5_knowledge import build_kg
    state=load(candidates[0]);kg=build_kg(state);out=ROOT/'experiments/v2/ifc_compatibility';out.mkdir(parents=True,exist_ok=True)
    report=export_ifc(kg,out/'reference_geometry.ifc')
    try:
        from OCC.Core.BRep import BRep_Tool
        report['pythonocc_probe']='available'
    except Exception as e:report['pythonocc_probe']={'status':'unavailable','error':str(e)}
    report['bim2sim_commit']=subprocess.check_output(['git','-C',str(ROOT/'third_party/v2/bim2sim'),'rev-parse','HEAD'],text=True).strip()
    report['bim2sim_scope']='IFC compatibility and prerequisite probe only; external simulation pipeline not claimed'
    dump(ROOT/'results/v2/ifc_compatibility.json',report);print(json.dumps(report),flush=True)

if __name__=='__main__':main()
