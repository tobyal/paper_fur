"""Complete selected cases and supplementary index; V2 remains immutable."""
from specifications import *
from publication import save_figure

SUPPLEMENTS={
 'S01':('Datasets and actual intervention geometry',['D01','D03','D04','D05','A01']),
 'S02':('Additional reconstruction and topology cases',['R01','R02','R05']),
 'S03':('Candidate availability versus realized recovery',['R04','Q05']),
 'S04':('Frozen candidate scores and evidence guards',['Q07','R04']),
 'S05':('Representation controls and guard tradeoffs',['X01']),
 'S06':('Revision consistency and recorded recomputation',['X02']),
 'S07':('Complete local knowledge–performance cases',['E06']),
 'S08':('Tolerance sensitivity across complete error ranges',['S04']),
 'S09':('Operating-regime effects under paired comparisons',['S03']),
 'S10':('Required structural-information depth',['X04']),
 'S11':('Same-budget reconstruction allocation',['X03']),
 'S12':('Public 10: actual repaired-window identity',['A03'])}

def emit_aux(fid,title,panels,sources,**kw):
    return save_figure(dict(figure_id=fid,title=title,panels=panels,section='Supplementary material',
        experiment_id='Preserved measured evidence',source_experiment='Preserved measured evidence',
        source_v2_figures=sources,source_paths=list(SOURCES),destination='auxiliary_boards',
        statistical_unit='Fixed illustrative case; no independent inferential sample',planned_N=None,effective_N=None,
        selection_rule='Fixed V3 case list; no new sample selection or experiment',case_ids=sorted({p['case_id'] for p in panels if p.get('case_id')}),conditions=[],method_roles=[],
        scientific_checks=['Same saved inputs and measured output','Display correspondences separate from inference'],caption='',limitations='',**kw))

def build(which=None):
    results=[]
    if which in [None,'cases','performance']:
        boards=load('results/paper_figures_v2/auxiliary_specs/R01.json')
        for i,ps in enumerate(boards if which!='performance' else []):
            pp=deepcopy(ps);ref=pp[1]['path'];identity(pp,ref)
            for p in pp:p['short_title']=p['title'].split(' / ')[-1].split('\n')[0]
            results.append(emit_aux(f'Case_Reconstruction_{i+1:02}','Complete reconstruction case '+pp[1]['case_id'],pp,['R01'],cols=3,height_mm=235,geometry_legend=True))
        ps=old('E06')
        compact=performance(25)['panels']
        for i in range(3):
            pp=ps[i*7:(i+1)*7];case=pp[0]['case_id'];identity(pp,job(case)['reference'])
            for target,source in [(2,0),(3,1),(4,2),(6,3)]:pp[target]=deepcopy(compact[4*i+source]);pp[target].pop('row_label',None)
            pp[6]['legend']=True
            for p in pp:p['short_title']=p['title'].split(' / ',1)[-1].split('\n')[0]
            results.append(emit_aux(f'Case_Performance_{i+1:02}','Complete local knowledge–performance correspondence '+case,pp,['E06'],cols=2,height_mm=270))
        boards=load('results/paper_figures_v2/auxiliary_specs/L01.json')
        for i,ps in enumerate(boards if which!='performance' else []):results.append(emit_aux(f'Case_Ambiguity_{i+1:02}','Same-observation stipulated structures',deepcopy(ps),['L01'],cols=3,height_mm=205))
    if which in [None,'queries']:
        ps=old('K04')
        for i in range(4):
            pp=ps[i*3:(i+1)*3]
            for p in pp:p['short_title']=p['title'].split(' / ',1)[-1]
            pp[0]['slot']=[0,0,1,2];pp[1]['slot']=[1,0,1,1];pp[2]['slot']=[1,1,1,1]
            if i==3:pp[0]['positions']={x['id']:pos for x,pos in zip(pp[0]['graph']['nodes'],[(.05,.85),(.95,.85),(.95,.05),(.05,.05)])}
            results.append(emit_aux(f'Query_Q{i+1}','Actual query path, returned geometry and location',pp,['K04'],cols=2,rows=2,height_mm=165))
        ps=old('K05')
        for i in range(3):
            intact,deleted,note=ps[i*3:(i+1)*3];relation=intact['title'].split(' / ')[0];restored=deepcopy(intact);restored['short_title']='Restored / identical IDF';intact['short_title']='Original';deleted['short_title']='Removed / conversion rejected'
            for p in [intact,deleted,restored]:p['positions']={n['id']:xy for n,xy in zip(p['graph']['nodes'],[(.05,.5),(.95,.5)])}
            checks=panel('values','Saved conversion outcome',rows=[['Necessary relation',relation],['Actual rejection','Recorded ValueError'],['Restoration','IDF exactly identical']])
            results.append(emit_aux('Relation_'+relation,'Actual '+relation+' intervention', [intact,deleted,restored,checks],['K05'],cols=2,height_mm=145))
    if which in [None,'supplements']:
        pp=old('S04');mx=max(v for p in pp for s in p['series'] for v in s['x'])*1.06
        for p in pp:p['xlim']=[0,mx];p['short_title']=p['title'].split('\n')[0]
        results.append(emit_aux('S08','Tolerance sensitivity with complete ECDF plateaus',pp,['S04'],cols=2,height_mm=160))
        pp=old('A03');a=load(OUT/'extracted/S12_same_window_identity.json')
        pp[2]=panel('graph','Same repaired window → actual host',graph=a['graph'])
        pp[1]=panel('surface','Same window and host geometry',faces=a['faces'],mode='component',roof_off=False)
        pp[4].update(before=a['before_2d'],after=a['after_2d']);pp[5].update(before=a['before_2d'],after=a['after_2d'])
        removed=[v for v in a['before_2d'] if min(np.linalg.norm(np.asarray(v)-w) for w in a['after_2d'])>1e-7];v=removed[0];pp[5].update(xlim=[v[0]-.12,v[0]+.12],ylim=[v[1]-.12,v[1]+.12])
        results.append(emit_aux('S12','Public 10: one verified window identity through repair, RDF and IDF',pp,['A03'],cols=2,height_mm=240))
    dump(OUT/('auxiliary_'+(which or 'all')+'_manifest.json'),[{k:r[k] for k in ['figure_id','title','output_paths']} for r in results])
    index=[]
    for sid,(title,v2) in SUPPLEMENTS.items():
        index.append(dict(supplement_id=sid,title=title,v2_figures=v2,
            inherited_paths=[f'figures/paper_v2/{FAMILIES[v[0]]}/{v}.pdf' for v in v2],
            v3_revised_board=f'figures/paper_v3/auxiliary_boards/{sid}.pdf' if sid in ['S08','S12'] else None,
            scope='Preserved V2 supplemental evidence; no new experiment. Explicit V3 redraw where a specific correction is required.'))
    dump(OUT/'supplementary_index.json',index)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--group',choices=['cases','performance','queries','supplements']);a=p.parse_args();build(a.group)
