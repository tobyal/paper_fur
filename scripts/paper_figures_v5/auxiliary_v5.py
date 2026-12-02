"""Only corrected boards are rerendered; mature/negative cases are exact copies."""
from specifications import *
from auxiliary import emit,SUPPLEMENTS
from reuse import reuse_record

def run():
    results=[]
    for fid in ['Original_Performance_01','Original_Performance_02','Original_Performance_03','Transition_All_Strata','R04_Thresholds']:
        results.append(reuse_record(f'results/paper_figures_v4/plot_data/{fid}.json'))
    s=specification(25);old=load('results/paper_figures_v4/plot_data/Selected_2193_Complete.json');ps=[deepcopy(old['panels'][0])]+deepcopy(s['panels'])
    results.append(emit('Selected_2193_Complete',old['title'],ps,25,2,320,rows=5,placements=[(0,0,1,1),(0,1,1,1),(1,0,1,1),(2,0,1,2),(3,0,1,2),(1,1,1,1),(4,0,1,2)],height_ratios=[1,1,1.2,.7,1],method_legend=['Reference','Observed-Partial','CCR-Full','Integrated-EGKR']))
    r=load(OUT/'extracted/Fig_18_assertion.json');g=deepcopy(r['B_graph']);positions={};oi=0
    for n in g['nodes']:
        if n.get('evidenceType')=='Observation':positions[n['id']]=(-.35 if oi<4 else 1.35,.95-(oi%4)*.27);oi+=1
        else:positions[n['id']]={'EvidenceGroup':(.15,.84),'ApplicabilityCondition':(.48,.04),'EvidenceAssertion':(.5,.56),'EvidenceValidation':(.84,.04),'EvidenceOrigin':(.1,.04),'KnowledgeAssertion':(.85,.84)}[n['kind']]
    graph=pp('graph','B / VG1 typed evidence relationships',graph=g,positions=positions,predicate_key=True,predicate_key_cols=3,edge_label_fraction=.72,node_wrap=13,independent_height_mm=135)
    rows=[[k,f'{v:.8g}'] for k,v in r['decision'][0]['frozenFeatures'].items()]
    validation=[[b['id'],f"{b['record']['reliability']:.8f}"] for b in r['bnodes']]
    results.append(emit('Candidate_c44_Full_Evidence','c44 / fourteen frozen features and both saved cross-storey checks',[pp('values','A / complete frozen features',rows=rows),pp('values','B / complete cross-storey verification records',rows=validation,key_wrap=55),graph],18,1,290,height_ratios=[1,.35,1.6],method_legend=[]))
    for i in range(4):
        old=load(f'results/paper_figures_v4/plot_data/Query_Q{i+1}.json');ps=deepcopy(old['panels']);align_query(ps[0],ps[1])
        results.append(emit(f'Query_Q{i+1}',old['title'],ps,19,1,235))
    for rec in load(OUT/'extracted/Fig_19_actual_operations.json')['interventions']:
        relation=rec['deleted'][1];g=deepcopy(rec['graph']);pos={n['id']:(i,.5) for i,n in enumerate(g['nodes'])}
        ps=[pp('graph','Original relation / exact object IDs',graph=g,positions=pos),pp('graph','Removed edge hint / not active',graph=deepcopy(g),positions=pos,deleted_edge=rec['deleted']),pp('surface','Same IDs / actual intervention geometry',faces=rec['faces'],mode='component',roof_off=False),pp('operation','Recorded rejection and restoration',record=rec)]
        results.append(emit('Relation_'+relation,'Actual '+relation+' intervention',ps,19,2,175))
    ps,cb=spatial_board(C3CASES[1])
    for i,p in enumerate(ps):
        p['label_offsets']={'T12':(-15,0),'R12':(-15,0),'T13':(-12,-22),'R13':(-12,-22)}
        if p['kind']=='spatial':title(p,['Native','Allocated','Signed error'][i//4]+'\n'+p['title'])
    results.append(emit('Spatial_2193_Complete','2193 / displayed-floor scales; hatch = zero coverage',ps,24,4,225,spatial_colorbars=cb))
    dump(OUT/'preserved_auxiliary.json',load('results/paper_figures_v4/preserved_auxiliary.json'))
    dump(OUT/'auxiliary_manifest.json',[{k:r[k] for k in ['figure_id','title','output_paths']} for r in results])
    dump(OUT/'supplementary_index.json',load('results/paper_figures_v4/supplementary_index.json'))

if __name__=='__main__':run()
