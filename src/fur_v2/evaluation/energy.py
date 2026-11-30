import numpy as np
import pandas as pd
from pathlib import Path
from shapely.geometry import shape
from fur.evaluate import evaluate
from fur.topology import relations

VARIABLES={'heating':'Zone Ideal Loads Supply Air Total Heating Energy','cooling':'Zone Ideal Loads Supply Air Total Cooling Energy'}

def zone_arrays(directory,spaces):
    df=pd.read_csv(Path(directory)/'zone_hourly.csv.gz');output={}
    for channel,name in VARIABLES.items():
        series=df[df.Name==name].pivot(index='TimeIndex',columns='KeyValue',values='energy_kwh')
        values=[]
        for s in spaces:
            key=s['id'].upper()+' IDEAL LOADS AIR SYSTEM'
            if key not in series:raise ValueError(f'Missing zone output key {key}')
            values.append(series[key].to_numpy())
        output[channel]=np.array(values)
    return output

def compare(predicted,reference,pred_dir,ref_dir):
    pp=[shape(s['polygon']) for s in predicted];tt=[shape(s['polygon']) for s in reference]
    overlap=np.zeros((len(predicted),len(reference)))
    for i,p in enumerate(predicted):
        for j,t in enumerate(reference):overlap[i,j]=pp[i].intersection(tt[j]).area*max(0,min(p['z1'],t['z1'])-max(p['z0'],t['z0']))
    weights=overlap/np.array([s['volume'] for s in predicted])[:,None]
    if np.max(weights.sum(axis=1),initial=0)>1.00001:raise ValueError('Reference space volumes overlap; cannot conserve crosswalk energy')
    matches=evaluate({'spaces':predicted,'adjacency':relations(predicted)},{'spaces':reference,'adjacency':relations(reference)})['matching']
    pidx={s['id']:i for i,s in enumerate(predicted)};tidx={s['id']:i for i,s in enumerate(reference)}
    penergy=zone_arrays(pred_dir,predicted);tenergy=zone_arrays(ref_dir,reference);result={};zone_records=[]
    for channel in VARIABLES:
        a,b=penergy[channel],tenergy[channel];cross=weights.T@a;error=cross-b
        annual_ref=b.sum(axis=1);annual_pred=cross.sum(axis=1)
        total_ref=float(b.sum());total_pred=float(a.sum())
        pairs=[(pidx[m['prediction']],tidx[m['reference']]) for m in matches]
        result[channel]={'reference_kwh':total_ref,'predicted_kwh':total_pred,'building_relative_error':abs(total_pred-total_ref)/total_ref if total_ref>1e-8 else None,
           'building_hourly_mae_kwh':float(np.abs(a.sum(axis=0)-b.sum(axis=0)).mean()),
           'building_hourly_rmse_kwh':float(np.sqrt(np.mean((a.sum(axis=0)-b.sum(axis=0))**2))),
           'building_peak_hourly_kw_relative_error':float(abs(a.sum(axis=0).max()-b.sum(axis=0).max())/max(b.sum(axis=0).max(),1e-8)),
           'crosswalk_annual_zone_mae_kwh':float(np.abs(annual_pred-annual_ref).mean()),
           'crosswalk_annual_zone_nmae':float(np.abs(annual_pred-annual_ref).sum()/max(total_ref,1e-8)),
           'crosswalk_hourly_zone_mae_kwh':float(np.abs(error).mean()),'crosswalk_hourly_zone_rmse_kwh':float(np.sqrt(np.mean(error**2))),
           'crosswalk_peak_zone_mae_kw':float(np.abs(cross.max(axis=1)-b.max(axis=1)).mean()),
           'unmapped_predicted_kwh':float(((1-weights.sum(axis=1))[:,None]*a).sum()),
           'one_to_one_matched_zone_annual_mae_kwh':float(np.mean([abs(a[i].sum()-b[j].sum()) for i,j in pairs])) if pairs else None}
        for j,s in enumerate(reference):zone_records.append({'reference_zone':s['id'],'channel':channel,'reference_kwh':float(annual_ref[j]),'crosswalk_predicted_kwh':float(annual_pred[j]),
            'hourly_mae_kwh':float(np.abs(error[j]).mean()),'hourly_rmse_kwh':float(np.sqrt(np.mean(error[j]**2))),
            'reference_peak_hourly_kw':float(b[j].max()),'predicted_peak_hourly_kw':float(cross[j].max()),
            'overlap_coverage':float(overlap[:,j].sum()/s['volume'])})
    return {'building_and_zone':result,'zone_metrics':zone_records,'crosswalk':{'weights':weights.tolist(),'overlap_volumes_m3':overlap.tolist(),
         'prediction_ids':[s['id'] for s in predicted],'reference_ids':[s['id'] for s in reference],
         'split_reference_zones':int(np.sum(np.sum(overlap>.01,axis=0)>1)),'merged_prediction_zones':int(np.sum(np.sum(overlap>.01,axis=1)>1)),
         'uncovered_reference_zones':int(np.sum(overlap.sum(axis=0)<.01)),'unmatched_prediction_zones':int(np.sum(overlap.sum(axis=1)<.01))},
         'hungarian_iou05_matches':matches,'unmatched_reference_count':len(reference)-len(matches),'unmatched_prediction_count':len(predicted)-len(matches),
         'interpretation':'Overlap-volume allocation is an accounting crosswalk, not a physical re-simulation of split zones; peaks are hourly average loads.'}
