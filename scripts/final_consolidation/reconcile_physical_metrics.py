"""Correct a height-fragment-sensitive evaluation, with frozen predictions."""
import copy,datetime
from common import *
from physical_evaluation import wall_area_metrics,checks
from fur.io import read_geo
from fur_v3.pipeline import add_selected

def main():
    audit=[];unit=checks();oldfile=RESULTS/'X1_historical.json';archive=BASE/'evaluation_revision/X1_before_height_union.json'
    if not archive.exists():dump(archive,load(oldfile))
    jobs={j['id']:j for j in load(CONFIG/'core_inputs.json')};allrows=load(oldfile)
    # Always compare against the preserved pre-correction metrics on reruns.
    prior={(c['id'],r['expression'],r['guard']):r for c in load(archive) for r in c.get('rows',[])}
    for case in allrows:
        j=jobs[case['id']];obs=read_geo(ROOT/j['path']);truth=read_geo(ROOT/j['clean']);new=[]
        for row in case.get('rows',[]):
            folder=BASE/'X1/historical'/j['id']/row['expression'];record=load(folder/(row['guard']+'.json'));p=load(folder/'prepared.json');selected=record['selected']
            # Guard JSON has a count in selected (historical writer retained
            # selections only implicitly); recover exactly from frozen scores
            # and original evidence graph vectors, never from reference labels.
            from fur_final.structural import parameters
            from fur_v4.evidence import predict
            from fur_v6.evidence_graph import aggregate
            ps=predict(p['candidates'],parameters()[0]);records=load(folder/'records.json');vectors=[aggregate([r for r in rr if r['applicable']],c['length']) for c,rr in zip(p['candidates'],records)];guard=row['guard']
            ids=[i for i,(v,prob) in enumerate(zip(vectors,ps)) if prob>=.5 and (guard not in ['Support','Both'] or max(v[k] for k in ['horizontal','connection','cross','opening'])>=.5) and (guard not in ['Conflict','Both'] or v['conflict']<=.02)]
            assert len(ids)==selected and digest(ps)==row['probabilities_digest'];faces=add_selected(p['faces'],p['candidates'],ids);metrics=wall_area_metrics(faces,obs,truth)
            invariant=wall_area_metrics(p['normalized_faces'],obs,obs)
            audit.append({'id':j['id'],'expression':row['expression'],'guard':guard,'before_false_area_m2':row['metrics']['false_added_wall_area_m2'],'after_false_area_m2':metrics['false_added_wall_area_m2'],'before_recovery':row['metrics']['missing_wall_recall'],'after_recovery':metrics['missing_wall_recall'],'unchanged_space_f1':row['metrics']['space_f1'],'physical_selection_digest':digest([p['candidates'][i] for i in ids]),'observed_representation_wall_coverage_f1':invariant['wall_surface_f1'],'observed_representation_added_m2':invariant['added_wall_area_m2']})
            original=prior[(j['id'],row['expression'],guard)]['metrics']
            audit[-1]['before_false_area_m2']=original['false_added_wall_area_m2'];audit[-1]['before_recovery']=original['missing_wall_recall']
            row['metrics'].update(metrics);record['metrics'].update(metrics);record['selected_ids']=ids;dump(folder/(guard+'.json'),record);new.append(row)
        case['rows']=new
    dump(oldfile,allrows);dump(RESULTS/'X1_physical_metric_revision.json',{'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'reason':'Inherited exact (z0,z1) groups count coplanar half-height observed faces as new walls; evaluate gross physical coverage on the union of all vertical intervals instead','not_label_or_prediction_edit':True,'unchanged_candidate_probabilities_guards_and_spaces':True,'prior_metrics_preserved_on_server':str(archive.relative_to(ROOT)),'unit_checks':unit,'records':audit});print('PHYSICAL METRIC RECONCILIATION',len(audit),flush=True)

if __name__=='__main__':main()
