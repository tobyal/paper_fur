"""Uniform thermal templates, with authoritative KG geometry on the KG route."""
from pathlib import Path
from io import StringIO
import subprocess,sys,re
from fur.io import sha256,write_geo
from fur import simulation as thermal

def kg_geometry(kg):
    nodes={n['id']:n for n in kg['nodes']};by={}
    for e in kg['edges']:by.setdefault((e['source'],e['relation']),[]).append(e['target'])
    spaces=[{k:v for k,v in n.items() if k!='type'} for n in nodes.values() if n['type']=='Space']
    surfaces=[];windows=[]
    for n in nodes.values():
        if n['type']=='Boundary':
            owner=by.get((n['id'],'bounds'),[])
            if len(owner)!=1 or nodes.get(owner[0],{}).get('type')!='Space':raise ValueError('KG boundary requires one valid space owner: '+n['id'])
            b={k:n[k] for k in ['name','vertices','outside','outside_object']};b['type']=n['surface_type'];b['zone']=owner[0]
            pairs=by.get((n['id'],'pairedWith'),[])
            if b['outside']=='Surface':
                if len(pairs)!=1 or by.get((pairs[0],'pairedWith'))!=[n['id']]:raise ValueError('KG pair is missing or nonreciprocal: '+n['id'])
                b['outside_object']=pairs[0]
            elif pairs:raise ValueError('KG exterior boundary cannot have an internal pair')
            surfaces.append(b)
        elif n['type']=='Window':
            hosts=by.get((n['id'],'hostedBy'),[])
            if len(hosts)!=1 or nodes.get(hosts[0],{}).get('type')!='Boundary':raise ValueError('KG window requires one boundary host: '+n['id'])
            windows.append({'name':n['name'],'vertices':n['vertices'],'surface':hosts[0],'outside_object':n.get('outside_object','')})
    if not surfaces:raise ValueError('KG has no thermal boundaries')
    return spaces,surfaces,windows

def export_kg(kg,observed_path,path):
    from eppy.modeleditor import IDF
    spaces,surfaces,windows=kg_geometry(kg)
    template=path.with_name('thermal_template.idf')
    template_audit=thermal.export_idf(spaces,observed_path,template)
    model=IDF(str(template))
    # Only the schedules, constructions, zones and HVAC template are inherited.
    # Every final boundary and host is read from KG nodes/edges above.
    for kind in ['BUILDINGSURFACE:DETAILED','FENESTRATIONSURFACE:DETAILED']:
        for obj in list(model.idfobjects[kind]):model.removeidfobject(obj)
    for s in surfaces:
        construction='Interior' if s['outside']=='Surface' else 'Roof' if s['type'] in ['Roof','Ceiling'] else s['type']
        obj=model.newidfobject('BuildingSurface:Detailed',Name=s['name'],Surface_Type=s['type'],Construction_Name=construction,
             Zone_Name=s['zone'],Outside_Boundary_Condition=s['outside'],Outside_Boundary_Condition_Object=s['outside_object'],
             Sun_Exposure='SunExposed' if s['outside']=='Outdoors' else 'NoSun',Wind_Exposure='WindExposed' if s['outside']=='Outdoors' else 'NoWind',View_Factor_to_Ground='autocalculate')
        thermal._set_vertices(obj,s['vertices'])
    for w in windows:
        obj=model.newidfobject('FenestrationSurface:Detailed',Name=w['name'],Surface_Type='Window',Construction_Name='Window',Building_Surface_Name=w['surface'],Outside_Boundary_Condition_Object=w['outside_object'],Multiplier=1)
        thermal._set_vertices(obj,w['vertices'])
    model.saveas(str(path))
    return dict(template_audit,idf_sha256=sha256(path),geometry_source='KG Boundary.vertices, bounds, pairedWith and hostedBy',template_geometry_discarded=True)

def run(state,method,params,workdir):
    path=workdir/'model.idf';observed=workdir/'observed.geo';write_geo(observed,state['faces'])
    if method=='direct':audit=thermal.export_idf(state['spaces'],observed,path)
    elif method=='kg':audit=export_kg(state['knowledge'],observed,path)
    elif method=='native':
        if not state.get('native_model'):raise ValueError('Native KG-to-IDF requires an official MOOSAS TTL model')
        # Official current MOOSAS binds eppy to its bundled 26.1 IDD. Isolate
        # this global setting from the uniform-thermal 23.1 exporter.
        script='import sys; from MoosasPy.model import MoosasModel; MoosasModel.load(sys.argv[1]).save(sys.argv[2])'
        with (workdir/'native_export.log').open('w') as log:
            proc=subprocess.run([sys.executable,'-c',script,state['native_model'],str(path)],stdout=log,stderr=subprocess.STDOUT,timeout=180)
        if proc.returncode:raise RuntimeError('Official native export failed: '+(workdir/'native_export.log').read_text(errors='replace')[-1500:])
        audit={'idf_sha256':sha256(path),'idf_version':'26.1','thermal_policy':'upstream native defaults; requires EnergyPlus 26.1; not a uniform-thermal comparison'}
    else:raise KeyError(method)
    return {'bem':{'idf':str(path),'method':method,'idf_sha256':sha256(path)}},audit
