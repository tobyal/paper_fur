"""Targeted complementary boards; unchanged earlier supplements remain linked."""
from specifications import *
from publication import save_figure

SUPPLEMENTS={
'S01':('Cohorts and actual interventions',['D01','D03','D04','D05','A01']),
'S02':('Complete reconstruction and topology',['R01','R02','R05']),
'S03':('Candidate availability versus acceptance',['R04','Q05']),
'S04':('Frozen scores and evidence guards',['Q07','R04']),
'S05':('X1 representation controls',['X01']),
'S06':('X3 revision consistency',['X02']),
'S07':('Complete local performance cases',['E06']),
'S08':('Complete-range tolerance ECDFs',['S04']),
'S09':('Operating regimes and Paper E5A',['S03','S05']),
'S10':('X5 structural information depth',['X04']),
'S11':('X4 same-budget allocation',['X03']),
'S12':('Public 10 window repair and failures',['A03','A04'])}

def emit(fid,title0,panels,source_n=18,cols=2,height=200,**kw):
    s=base(source_n);s.update(figure_id=fid,title=title0,destination='auxiliary_boards',caption=title0+'. Existing saved evidence; no new experiment.',source_paths=s['source_paths'],section='Supplementary material',panels=panels,cols=cols,rows=math.ceil(len(panels)/cols),height_mm=height,width_mm=180)
    s.update(planned_N=None,effective_N=None,statistical_unit='Illustrative saved-case board; statistical denominators remain in the corresponding main figure and source records',selection_rule='Complete saved case or explicitly targeted evidence; no quantitative cohort selection')
    for k in ['pipeline_connectors','spatial_colorbars','building_legend','geometry_legend','status_legend','height_ratios','width_ratios','custom_legend','merged_legend','transition_legend']:s.pop(k,None)
    for p in panels:
        p.pop('slot',None);p.pop('row_label',None)
        if cols>1 and p.get('predicate_key'):p['predicate_key_cols']=1
    placements=kw.pop('placements',None)
    s.update(kw)
    if placements:
        for p,slot in zip(panels,placements):p['slot']=slot
    return save_figure(s)
