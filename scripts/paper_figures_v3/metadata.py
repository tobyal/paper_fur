"""Explicit figure scope and reproducibility metadata; no experimental execution."""
from data import *
import importlib.metadata as im,platform,sys

def enrich(r,n):
    r['figure_title']=r['title'];r['planned_sample_size']=r['planned_N'];r['effective_sample_size']=r['effective_N']
    core_cases=sorted(c1rows().case_id.unique())
    fixed={1,8,10,13,17,18,19,20,22,24}
    if n in fixed:r['case_ids']=[C3CASES[0]]
    if n==7:r['case_ids']=[x['case_id'] for x in load('results/paper_figures_v2/plot_data/dataset_inventory.json')]
    if n in [9,15]:r['case_ids']=sorted(frame(OUT/'extracted/Fig_09_source_buildings.csv').case_id.unique())
    if n==11:r['case_ids']=sorted(x2rows().case_id.unique())
    if n in [14,16,19]:r['case_ids']=core_cases
    if n==12:r['case_ids']=list(C3CASES)
    if n in [21,23,25,26,27]:r['case_ids']=list(C3CASES)
    if n==28:r['case_ids']=['identifiability_00','identifiability_01']
    if n==29:r['case_ids']=['public_02']
    if n==30:r['case_ids']=['public_02','public_04','public_07','public_10']
    if n in [1,8,9,12,14,15,19,21,23,25,26,27]:r['conditions']=['H0','H3']
    elif n in [10,11]:r['conditions']=['R1: H0 retained','R2: H0 removed','R3: H3 retained','R4: H3 removed']
    elif n in [13,17,18,20,22,24]:r['conditions']=['H3 / severe missing']
    elif n==16:r['conditions']=['all historical paired inputs','H0','H3','I4','geometric example: clean / H5']
    elif n==28:r['conditions']=['identical observed input','uniform','differential']
    elif n>=29:r['conditions']=['original','controlled missing','uniform','differential']
    if n in [12,13,14]:r['method_roles']=['Reference','Observed-Partial','CCR-Full','GeometryEvidence','Integrated-EGKR']
    elif n in range(21,28):r['method_roles']=['Reference','Observed-Partial','CCR-Full','Integrated-EGKR']
    elif n==15:r['method_roles']=['Classifier-Cell','Classifier-Cell-Adapted','GEKR-Adapted']
    elif n==16:r['method_roles']=['Classifier-Cell-Adapted','GEKR-Adapted']
    elif n==28:r['method_roles']=['Reference-Open','Reference-Partitioned','Reconstructed']
    elif n>=29:r['method_roles']=['Paper-compatible','Integrated-EGKR']
    elif 17<=n<=20:r['method_roles']=['Integrated-EGKR']
    elif n==1:r['method_roles']=['Observed','Integrated-EGKR']
    if n in [9,15]:r['selection_rule']='All 11 historical test buildings with severe internal-wall removal, paired under H0/H3; no metric-based exclusion.'
    elif n==14:r['selection_rule']='All 46 frozen C1 inputs; clean recall remains NA. Twelve clean and eleven missing buildings under both conditions.'
    elif n==19:r['selection_rule']='All 46 equivalence cases; all nine recorded relation interventions and twelve IDF comparisons; fixed 1196 query illustrations.'
    elif n==28:r['selection_rule']='Both predeclared ambiguity buildings; Partitioned is the fixed reference direction; identical observed-file hashes checked in V2.'
    elif n==30:r['selection_rule']='All four predeclared public buildings, both inputs and both pipelines, including every recorded failure and upstream non-execution.'
    r['conditions_detail']='See panel paths and complete extracted rows for corruption, floor, regime and repeated-condition identifiers.'
    r['scientific_checks'] += ['Frozen-source and previous-delivery hashes checked in validation.json','Actual visual review is versioned by output SHA256 in visual_qa.json']
    r['scientific_checks']=list(dict.fromkeys(r['scientific_checks']))
    r['display_identity_mapping']=[p['identity_mapping'] for p in r['panels'] if 'identity_mapping' in p]
    for p in r['panels']:
        if p['kind']=='spacepair':r['display_identity_mapping'].extend(p[k]['identity_mapping'] for k in ['architectural_panel','thermal_panel'] if 'identity_mapping' in p[k])
    return r

def protocol():
    files=['references/paper_figures_v3/USER_BRIEF.md','references/paper_figures_v3/SCI_NARRATIVE_FRAMEWORK_V4.md']
    config=dict(release='Paper Figures V3',parent_commit=PARENT,branch='research/paper-figures-v3',
        primary_workspace='ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur',
        delivery_mirror='E:/0-paper_projects/paper_fur',
        requirements=[dict(path=p,sha256=sha(p)) for p in files],
        original_sources=['C:/Users/tobyal/.codex/attachments/5de9f05d-e33e-431e-8221-037ebfde6da2/已粘贴的文本.txt','E:/temp/paper_fur_SCI_narrative_framework_v4.md'],
        authority='The V3 user task authorizes figure production. Old planning-only wording in the narrative is context, not an instruction to stop drawing.',
        scope='Read-only extraction, auditing, display-only correspondence and rendering of existing measurements; no training, tuning, inference or simulation.',
        dimensions_mm=dict(main_width=180,panel_width=90,graph_panel_width=180),
        raster_dpi=dict(main=300,individual=400),formats=['PNG','PDF','SVG'],
        runtime=dict(python=sys.version,platform=platform.platform(),packages={p:im.version(p) for p in ['numpy','pandas','matplotlib','scipy','shapely','rdflib','networkx','Pillow']}),
        reproduction=['.venv_v2/bin/python scripts/paper_figures_v3/extract_evidence.py','.venv_v2/bin/python scripts/paper_figures_v3/additional_audits.py','.venv_v2/bin/python scripts/paper_figures_v3/build_all.py','.venv_v2/bin/python scripts/paper_figures_v3/auxiliary.py','Review actual exported figures and write results/paper_figures_v3/visual_qa.json with current SHA256 hashes','.venv_v2/bin/python scripts/paper_figures_v3/delivery.py --require-qa'],
        delivery='Only key source, configuration, exact brief snapshots, compact extracted data, figure assets and reports. Full raw geometry/RDF/IDF/SQL/hourly output stays on server.')
    dump('configs/paper_figures_v3/render_protocol.json',config)
