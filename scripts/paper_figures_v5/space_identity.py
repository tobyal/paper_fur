"""Evaluation/display correspondence; never imported by reconstruction.

The historical volume-IoU assignment (>= .5) and substantial-overlap rule are
copied from fur.evaluate / fur_v3.evaluation. Merges and splits remain explicit.
Public anchors are display correspondences, not ground truth.
"""
from common import *
from shapely.geometry import shape
from scipy.optimize import linear_sum_assignment

SPACE_COLORS=['#c9e4dc','#e8d7b7','#d7d9ee','#e8cbd6','#c9e0ed','#dfe4b8',
              '#e4c7b8','#cad6bd','#cdd1e2','#eadcb9','#d6e6dc','#decbe4']

@lru_cache(maxsize=180)
def correspondence(pred_path,anchor_path,thermal=False,public=False):
    from geometry_rendering import state,spaces
    pred=spaces(state(pred_path),thermal);ref=spaces(state(anchor_path),thermal)
    prefix='T' if thermal else 'G' if public else 'S'
    ordered=sorted(ref,key=lambda t:(round(t['z0'],5),round(shape(t['polygon']).centroid.y,5),round(shape(t['polygon']).centroid.x,5),t['id']))
    identity={r['id']:dict(display_id=f'{prefix}{i+1}',color=SPACE_COLORS[i%len(SPACE_COLORS)]) for i,r in enumerate(ordered)}
    overlap=np.zeros((len(pred),len(ref)));iou=overlap.copy()
    for i,a in enumerate(pred):
        aa=shape(a['polygon'])
        for j,b in enumerate(ref):
            dz=max(0,min(a['z1'],b['z1'])-max(a['z0'],b['z0']))
            if dz==0:continue
            v=aa.intersection(shape(b['polygon'])).area*dz;overlap[i,j]=v
            iou[i,j]=v/max(a['volume']+b['volume']-v,1e-10)
    assigned={}
    if len(pred) and len(ref):
        ii,jj=linear_sum_assignment(-iou)
        assigned={i:j for i,j in zip(ii,jj) if iou[i,j]>=.5}
    pv=np.array([x['volume'] for x in pred]);rv=np.array([x['volume'] for x in ref])
    substantial=overlap>np.maximum(.01,.01*np.minimum(pv[:,None],rv[None,:]))
    rows=[]
    for i,a in enumerate(pred):
        links=np.flatnonzero(substantial[i]).tolist();match=assigned.get(i)
        is_merge=len(links)>1;is_split=any(substantial[:,j].sum()>1 for j in links)
        if is_merge:
            label='M'+str(i+1);color='#dedee0';hatch='//'
        elif is_split and links:
            label=identity[ref[links[0]]['id']]['display_id']+'*';color=identity[ref[links[0]]['id']]['color'];hatch='..'
        elif match is not None:
            label=identity[ref[match]['id']]['display_id'];color=identity[ref[match]['id']]['color'];hatch=None
        else:label='U'+str(i+1);color='#efdee8';hatch='xx'
        rows.append(dict(actual_id=a['id'],display_id=label,color=color,hatch=hatch,z0=a['z0'],z1=a['z1'],
            matched_anchor=ref[match]['id'] if match is not None else None,
            matching_iou=float(iou[i,match]) if match is not None else None,
            merge=is_merge,split=is_split,unmatched=match is None,
            overlaps=[dict(anchor_id=ref[j]['id'],display_id=identity[ref[j]['id']]['display_id'],volume_m3=float(overlap[i,j]),iou=float(iou[i,j])) for j in links]))
    return dict(prediction_path=pred_path,anchor_path=anchor_path,prediction_sha256=sha(pred_path),anchor_sha256=sha(anchor_path),
        spatial_object='canonical thermal zone' if thermal else 'architectural space',
        correspondence_scope='Geometric display anchor, no structural truth' if public else 'Reference comparison for evaluation/display only',
        matching_rule='Maximum summed volume IoU; retained IoU >= 0.5',
        overlap_rule='intersection volume > max(0.01 m3, 0.01 * min volumes)',
        anchor_identities=identity,rows=rows)

def attach(panel,anchor,public=False):
    if not panel.get('path'):return panel
    record=correspondence(panel['path'],str(anchor),bool(panel.get('thermal')),public)
    panel['identity_mapping']=record
    panel['display_ids']={r['actual_id']:r['display_id'] for r in record['rows']}
    panel['space_colors']={r['actual_id']:r['color'] for r in record['rows']}
    panel['space_hatches']={r['actual_id']:r['hatch'] for r in record['rows']}
    panel['node_labels']=panel['display_ids']
    return panel
