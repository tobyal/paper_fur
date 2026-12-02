"""V4 narrative-led specifications, exclusively from existing measured evidence."""
from baseline import old,identity,flow_panel
from data import *
from copy import deepcopy
from geometry_rendering import lines,plotlines
from shapely.geometry import shape,LineString
from shapely.ops import unary_union
from space_identity import attach

def base(n):
    s=deepcopy(load(f'results/paper_figures_v3/plot_data/Fig_{n:02}.json'))
    s['source_paths']=[r['path'] for r in s['source_files']]
    for k in ['output_paths','source_files','panel_definitions','rendered_text_audit','display_identity_mapping']:s.pop(k,None)
    s.update(source_commit=PARENT,selection_rule='Quantitative cohorts remain complete and unchanged. Qualitative choices and alternatives are audited in case_selection/review.json.',geometry_object_mapping='Actual IDs, geometry versions and display/evaluation correspondences are retained in panel records.',paper_section=s['section'],scientific_question=s['title'])
    for p in s['panels']:
        p.pop('slot',None);p.pop('row_label',None)
    s.pop('height_ratios',None);s.pop('width_ratios',None);s.pop('rows',None)
    return s

def title(p,t):p['title']=p['short_title']=t;return p
def pp(kind,t,**kw):return dict(kind=kind,title=t,short_title=t,**kw)
def slots(s,panels,cols,rows,height,placements=None):
    s.update(panels=panels,cols=cols,rows=rows,height_mm=height,width_mm=180)
    for p in panels:p.pop('slot',None)
    if placements:
        for p,sl in zip(panels,placements):p['slot']=sl
    return s

def dependency(r):
    g=deepcopy(r['C_graph']);pos={};arch=sorted(n['id'] for n in g['nodes'] if n['id'].startswith('architectural:'));therm=sorted(n['id'] for n in g['nodes'] if n['id'].startswith('engineering:'))
    for n in g['nodes']:
        nid=n['id']
        if nid.startswith('wall:'):n.update(display_id='W',display_name='Wall assertion');pos[nid]=(0,.18)
        elif nid.startswith('face:'):n.update(display_id='F',display_name='Recovered face');pos[nid]=(0,.83)
        elif nid in arch:n.update(display_id='A'+str(arch.index(nid)+1));pos[nid]=(.36,.82 if arch.index(nid)==0 else .18)
        elif nid in therm:n.update(display_id='T'+str(therm.index(nid)+1));pos[nid]=(.72,.82 if therm.index(nid)==0 else .18)
        else:n.update(display_id='Cooling');pos[nid]=(1.1,.5)
    return pp('graph','C / actual engineering dependencies',graph=g,positions=pos,node_wrap=13,predicate_key=True,edge_label_fraction=.7)

def assertion_plan(r,observed=False,crop=None):
    c=r['geometry'];j=r['job'];p=pp('candidate' if observed else 'geom2d','Selected c'+str(c['id'])+' / '+f"{r['length']:.3f} m",path=j['path'] if observed else r['state_path'],z=c['z0'],crop=crop or [min(c['a'][0],c['b'][0])-3,max(c['a'][0],c['b'][0])+3,min(c['a'][1],c['b'][1])-4,max(c['a'][1],c['b'][1])+4],highlight_segment=[c['a'],c['b']],labels=False,case_id=r['case_id'])
    if observed:p.update(prepared=rel(raw(j,file='prepared.json')),inference=rel(raw(j)),candidate_ids=[c['id']])
    return p

def spatial_board(case):
    a=load(OUT/'extracted'/f'C3_{case}_cooling_crosswalk.json');ref=a['records'][0];panels=[]
    maxload=max(v for r in a['records'] for k in ['native_MWh','mapped_MWh'] for v in r[k]);maxerr=max(abs(v) for r in a['records'] for v in r['signed_error_MWh'])
    for row in range(3):
        for col,r in enumerate(a['records']):
            key=['native_MWh','mapped_MWh','signed_error_MWh'][row];ids=r['native_ids'] if row==0 else r['reference_ids'];values=dict(zip(ids,r[key]));p=pp('spatial',METHOD_LABELS.get(r['role'],r['role']),path=r['state_path'] if row==0 else ref['state_path'],thermal=True,z=13.5,values=values,clim=[-maxerr,maxerr] if row==2 else [0,maxload],cmap='RdBu_r' if row==2 else 'YlOrRd',unit='MWh',labels=True,value_labels=True,value_fmt='{:.1f}',show_colorbar=False,case_id=case)
            attach(p,ref['state_path']);p['value_labels']=True
            if row>0:p['display_ids']={k:v.replace('T','R').replace('S','R') for k,v in p['display_ids'].items()}
            if row>0 and col>0:p['uncovered_ids']=[rid for rid,v in zip(r['reference_ids'],r['coverage']) if v<1e-8]
            if col==0:p['row_label']=['Native zones','Reference allocation','Signed error'][row]
            panels.append(p)
    return panels,[dict(indices=list(range(8)),clim=[0,maxload],label='Annual cooling (MWh)',cmap='YlOrRd'),dict(indices=list(range(8,12)),clim=[-maxerr,maxerr],label='Mapped − reference (MWh)',cmap='RdBu_r')]
