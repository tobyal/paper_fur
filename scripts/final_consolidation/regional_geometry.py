"""Reference-only evaluation inside task regions fixed from observed geometry."""
import copy
from shapely.geometry import box,shape
from common import *
from fur.io import read_geo,vertical,wall_line
from fur.topology import space_record,relations
from fur.evaluate import evaluate
from physical_evaluation import wall_area_metrics

def clip_spaces(spaces,region):
    out=[]
    for s in spaces:
        g=shape(s['polygon']).intersection(region);pieces=[g] if g.geom_type=='Polygon' else list(getattr(g,'geoms',[]))
        for i,p in enumerate(pieces):
            if p.geom_type=='Polygon' and p.area>1e-6:out.append(space_record(s['id']+'_clip_'+str(i),p,s['z0'],s['z1']))
    return out

def clip_walls(faces,region):
    out=[]
    for f in faces:
        if f['category']!=0 or not vertical(f):continue
        g=wall_line(f).intersection(region);pieces=[g] if g.geom_type=='LineString' else list(getattr(g,'geoms',[]));z0=min(v[2] for v in f['vertices']);z1=max(v[2] for v in f['vertices'])
        for i,p in enumerate(pieces):
            if p.geom_type!='LineString' or p.length<1e-8:continue
            a,b=list(p.coords)[0],list(p.coords)[-1];out.append({**f,'id':f['id']+'_clip_'+str(i),'vertices':[[*a,z0],[*b,z0],[*b,z1],[*a,z1]],'holes':{}})
    return out

def main():
    jobs=load(CONFIG/'core_inputs.json');rows=[]
    for m in load(RESULTS/'X4_models.json'):
        if m['status']!='ok' or m['state']=='FullReconstruction':continue
        j=next(j for j in jobs if j['case_id']==m['case_id'] and j['condition']=='H3' and j['variant']=='missing_interior_L3_S31');state=load(BASE/'X4'/j['id']/m['state']/'state.json');a=m['acquisition'];mid=a['observed_x_mid'];region=box(-1e9,-1e9,mid,1e9) if a['task_side']=='west' else box(mid,-1e9,1e9,1e9)
        pp=clip_spaces(state['architectural_spaces'],region);tt=clip_spaces(load(ROOT/j['reference'])['spaces'],region);metrics=evaluate({'spaces':pp,'adjacency':relations(pp)},{'spaces':tt,'adjacency':relations(tt)});metrics.update(wall_area_metrics(clip_walls(state['faces'],region),clip_walls(read_geo(ROOT/j['path']),region),clip_walls(read_geo(ROOT/j['clean']),region)))
        rows.append({'case_id':m['case_id'],'role':m['state'],'region':a['task_side'],'metrics':{k:v for k,v in metrics.items() if k!='matching'},'scope':'evaluation clipping at predefined observed-coordinate region; no new physical wall or BEM is generated'})
    dump(RESULTS/'X4_regional_geometry.json',rows);print('REGIONAL GEOMETRY',len(rows),flush=True)

if __name__=='__main__':main()
