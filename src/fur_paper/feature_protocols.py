"""Existing V3 feature equations on the same controlled Cell candidate geometry.

This is a feature-equation adaptation, not the original V3 inference pipeline.
The shared initial space context is observed-wall Cell, explicitly documented.
"""
import copy,numpy as np
from shapely.geometry import shape,Point
from shapely.ops import unary_union
from fur.io import horizontal,wall_line
from fur_v3.candidates import FEATURES,line,coverage,horizontal_polygon
from .paper_pipeline import masked

def original_equations(prepared):
    p=copy.deepcopy(prepared);faces=p['evidence_faces'];levels=p['levels'];slabs=[f for f in faces if horizontal(f) and horizontal_polygon(f).area>1]
    for c in p['candidates']:
        li=next(i for i,l in enumerate(levels) if abs(l['z0']-c['z0'])<.025);l=levels[li];g=line(c);foot=shape(l['footprint']);obs=unary_union([shape(w) for w in l['observed_lines']]);neighbors=[i for i in [li-1,li+1] if 0<=i<len(levels)] if 'cross' in p['access'] else [];adj=unary_union([shape(w) for i in neighbors for w in levels[i]['observed_lines']]);initial=l['initial_spaces']
        low=unary_union([horizontal_polygon(f).boundary for f in slabs if abs(f['vertices'][0][2]-c['z0'])<.025]);high=unary_union([horizontal_polygon(f).boundary for f in slabs if abs(f['vertices'][0][2]-c['z1'])<.025]);ends=[Point(c['a']),Point(c['b'])];d=(np.array(c['b'])-c['a'])/g.length;cont=0.
        for raw in l['observed_lines']:
            w=shape(raw);wd=np.array(w.coords[-1])-w.coords[0]
            if abs(d@wd/max(w.length,1e-12))>.999 and w.distance(g)<.03:cont=max(cont,min(1.,w.length/g.length))
        parent=[s for s in initial if shape(s['polygon']).buffer(.01).covers(g.interpolate(.5,normalized=True))];rel=max([coverage(shape(s['polygon']).boundary,obs) for s in parent],default=0.);split=float(any(all(shape(s['polygon']).boundary.distance(e)<.03 for e in ends) and coverage(g,shape(s['polygon']).boundary)<.1 for s in parent));glass=unary_union([wall_line(f) for f in faces if f['category']==1 and c['z0']<np.mean(np.array(f['vertices'])[:,2])<c['z1']]);floor,ceiling=coverage(g,low),coverage(g,high)
        values=[np.log1p(g.length),g.length/max(np.sqrt(foot.area),1),floor,ceiling,min(floor,ceiling),sum(obs.distance(e)<.03 or foot.boundary.distance(e)<.03 for e in ends)/2,cont,coverage(g,adj),.5*(coverage(obs,adj)+coverage(adj,obs)) if neighbors else 0.,coverage(g,glass),coverage(g,unary_union([shape(s['polygon']).boundary for s in initial])),rel,split,float(max(abs(d)))]
        c['features'].update(dict(zip(FEATURES,map(float,values))))
    p['candidates']=[masked(c,p['access']) for c in p['candidates']];return p
