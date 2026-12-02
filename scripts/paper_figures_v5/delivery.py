"""Source validation, manuscript atlas, five reports and selective delivery."""
from common import *
from data import c1rows,C3CASES
from auxiliary import SUPPLEMENTS
from PIL import Image,ImageDraw,ImageFont
from xml.etree import ElementTree
import html,os,re,subprocess,platform,importlib.metadata as im

CRITICAL=[9,10,12,13,14,15,16,17,18,19,20,24,25,26,28,29,30]

def records():
    # Auxiliary board counts describe examples, never the inherited main cohort.
    mapping=[]
    for p in sorted((OUT/'plot_data').glob('*.json')):
        r=load(p)
        if not isinstance(r,dict) or 'output_paths' not in r:continue
        if not p.name.startswith('Fig_') and isinstance(r,dict) and 'output_paths' in r:
            r.update(planned_N=None,effective_N=None,statistical_unit='Illustrative saved-case board; statistical denominators remain in the corresponding main figure and source records',selection_rule='Complete saved case or explicitly targeted evidence; no quantitative cohort selection')
        r.setdefault('source_protocol',r.get('experiment_id',r.get('experiments','Saved protocol recorded in source_files')))
        r['case_selection_rule']=r['selection_rule']
        r['geometry_identity_mapping']=dict(display_spaces=r.get('display_identity_mapping',[]),engineering_objects='Exact IDs, geometry references and directed RDF edges are embedded in panel records; evaluation correspondences are separately identified.')
        for f in r['source_files']:mapping.append(dict(figure_id=r['figure_id'],source_commit=PARENT,source_path=f['path'],sha256=f['sha256']))
        dump(p,r);dump(OUT/'manifest_parts'/p.name,{k:v for k,v in r.items() if k not in ['panels','rendered_text_audit','display_identity_mapping']})
    csvfile(OUT/'source_mapping.csv',mapping)
    dump(OUT/'render_environment.json',dict(python=platform.python_version(),platform=platform.platform(),packages={name:im.version(name) for name in ['matplotlib','numpy','pandas','shapely','rdflib','Pillow','networkx']},rendering_only=True))
    return [load(OUT/'plot_data'/f'Fig_{n:02}.json') for n in range(7,31)]

def atlas(rr):
    FIG.mkdir(parents=True,exist_ok=True);thumb=FIG/'thumbnails';thumb.mkdir(exist_ok=True)
    for r in rr:
        a=Image.open(path(r['output_paths'][0])).convert('RGB');a.thumbnail((1100,1600));a.save(thumb/(r['figure_id']+'.jpg'),quality=94)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20);contacts=FIG/'contact_sheets';contacts.mkdir(exist_ok=True)
    for i in range(0,24,4):
        out=Image.new('RGB',(1800,2400),'#eaf0f2');d=ImageDraw.Draw(out)
        for j,r in enumerate(rr[i:i+4]):
            a=Image.open(thumb/(r['figure_id']+'.jpg'));a.thumbnail((880,1140));x=j%2*900;y=j//2*1200;out.paste(a,(x+(900-a.width)//2,y+40));d.text((x+10,y+10),r['figure_id'],font=font,fill='#23424b')
        out.save(contacts/f'Figures_{i+7:02}_{i+10:02}.jpg',quality=94)
    link=lambda p:os.path.relpath(path(p),FIG).replace('\\','/')
    cards=[]
    for r in rr:
        fid=r['figure_id'];formats=' · '.join(f'<a href="{link(p)}">{Path(p).suffix[1:].upper()}</a>' for p in r['output_paths'][:3])
        panels=''.join(f'<div><a href="{link(p)}"><img loading="lazy" src="{link(p)}"></a><p>'+ ' · '.join(f'<a href="{link(str(Path(p).with_suffix(ext)))}">{ext[1:].upper()}</a>' for ext in ['.png','.pdf','.svg'])+'</p></div>' for p in r['output_paths'][3:] if p.endswith('.png'))
        cards.append(f'<article id="{fid}"><h2>{fid} · {html.escape(r["title"])}</h2><p>{formats} · <a href="../../results/paper_figures_v5/plot_data/{fid}.json">Data / provenance / identities</a></p><img class="main" loading="lazy" src="thumbnails/{fid}.jpg"><p>{html.escape(r["caption"])}</p><details><summary>Independent panels</summary><div class="panels">{panels}</div></details></article>')
    methods=' · '.join(f'<a href="../paper_v3/main/Fig_{n:02}.pdf">Fig. {n}</a>' for n in range(1,7))
    aux=''.join(f'<li><a href="{link(p)}">{p.stem}</a></li>' for p in sorted((FIG/'auxiliary_boards').glob('*.pdf')))
    preserved=''.join(f'<li><a href="{link(a["path"])}">{Path(a["path"]).stem}</a> — immutable V3 asset</li>' for a in load(OUT/'preserved_auxiliary.json'))
    sup=[]
    # Some legacy summaries are tables, not invented figure groups.
    for sid,(t,groups) in SUPPLEMENTS.items():
        links=[]
        for g in groups:
            p=f'figures/paper_v2/{FAMILIES[g[0]]}/{g}.pdf'
            if path(p).exists():links.append(f'<a href="{link(p)}">{g}</a>')
        if sid in ['S03','S04']:links.append('<a href="auxiliary_boards/R04_Thresholds.pdf">Preserved corrected threshold board</a>')
        if sid in ['S08','S12']:links.append(f'<a href="../paper_v3/auxiliary_boards/{sid}.pdf">Preserved corrected {sid}</a>')
        sup.append('<li>'+sid+' '+html.escape(t)+': '+' · '.join(links)+'</li>')
    reports=['FIGURE_REFINEMENT_REPORT','FIGURE_CAPTIONS','SCIENTIFIC_VALIDATION','VISUAL_QA','FINAL_FIGURE_RECOMMENDATIONS']
    page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Paper Figures V5</title><style>body{font:16px/1.6 system-ui;background:#edf2f3;color:#213d49;margin:0}header,main{max-width:1180px;margin:auto;padding:26px}header{background:#173f49;color:white}header a{color:#bce9df;margin-right:14px}a{color:#08797b}article{padding:26px;background:white;margin:22px 0}.main{display:block;max-width:100%;max-height:1300px;margin:auto}.panels{display:grid;grid-template-columns:1fr 1fr;gap:16px}.panels img{max-width:100%}h2{font-size:22px}</style><header><h1>Paper Figures V5</h1><p>24 revised experimental candidates · saved measured evidence · no new experiment</p><nav>'+''.join(f'<a href="#{r["figure_id"]}">{r["figure_id"]}</a>' for r in rr)+'</nav></header><main><article><h2>Unchanged Fig. 1–6</h2><p>'+methods+'</p><h2>Reports</h2><ul>'+''.join(f'<li><a href="../../reports/paper_figures_v5/{r}.md">{r}</a></li>' for r in reports)+'</ul></article>'+''.join(cards)+'<article><h2>Table 12</h2><p><a href="../../results/paper_figures_v5/tables/Table_12_transformation_outcomes.md">Table and reasons</a> · <a href="../../results/paper_figures_v5/tables/Table_12_transformation_outcomes.csv">CSV</a></p><h2>Complete-case and focused boards</h2><ul>'+aux+'</ul><h2>Preserved complete originals</h2><ul>'+preserved+'</ul><h2>S01–S12 evidence index</h2><ul>'+''.join(sup)+'</ul></article></main></html>'
    (FIG/'index.html').write_text(page,encoding='utf-8')

def validate(rr,require_qa=False):
    allr=rr+[load(p) for p in sorted((OUT/'plot_data').glob('*.json')) if not p.name.startswith('Fig_') and isinstance(load(p),dict) and 'output_paths' in load(p)]
    sources={};outputs=set();graphs=0;triples=0
    def walk(x):
        if isinstance(x,dict):
            yield x
            for v in x.values():yield from walk(v)
        elif isinstance(x,list):
            for v in x:yield from walk(v)
    seen=set()
    from knowledge_rendering import rdf,K,U,quote
    for r in allr:
        assert r['source_commit']==PARENT
        for f in r['source_files']:sources[f['path']]=f['sha256']
        for p in r['output_paths']:
            assert path(p).is_file() and path(p).stat().st_size>100;outputs.add(p)
            if p.endswith('.png'):
                with Image.open(path(p)) as a:a.verify()
            elif p.endswith('.svg'):ElementTree.parse(path(p))
            else:assert path(p).read_bytes()[:4]==b'%PDF'
        for g in walk(r['panels']):
            if not all(k in g for k in ['nodes','edges','rdf_path','graph_path']):continue
            key=(g['rdf_path'],tuple((e['source'],e['relation'],e['target']) for e in g['edges']))
            if key in seen:continue
            seen.add(key);original=load(g['graph_path']);tt=rdf(str(path(g['rdf_path'])));uri=lambda x:U[quote(original['scope']+'|'+x,safe='')]
            assert all((uri(e['source']),K[e['relation']],uri(e['target'])) in tt for e in g['edges']);graphs+=1;triples+=len(g['edges'])
    for p,h in sources.items():assert sha(p)==h,'Changed figure source: '+p
    prior={}
    for version in [1,2,3,4]:
        manifest=load(f'results/paper_figures_v{version}/delivery_manifest.json')
        for f in manifest['files']:assert sha(f['path'])==f['sha256'],'Earlier delivery changed: '+f['path']
        prior[f'V{version}']=len(manifest['files'])
    frozen=[]
    for p in ['configs/v4/frozen_protocol.json','configs/paper_validation/method_freeze.json','configs/paper_validation/parent_assets.json','configs/paper_figures_v4/parent_asset_hashes.json','configs/paper_figures_v5/parent_asset_hashes.json']:
        fs=load(p)['files'];assert all(sha(k)==v for k,v in fs.items()),p;frozen.append(dict(manifest=p,unchanged_files=len(fs)))
    immutable=[dict(path=f'figures/paper_v3/main/Fig_{n:02}.{ext}',sha256=sha(f'figures/paper_v3/main/Fig_{n:02}.{ext}')) for n in range(1,7) for ext in ['png','pdf','svg']]
    assert not any((FIG/'main'/f'Fig_{n:02}.png').exists() for n in range(1,7))
    a=load(OUT/'extracted/Fig_08_horizontal_union_audit.json');assert a['equal_geometry']
    a=load(OUT/'extracted/Fig_15_16_common_pool_audit.json');assert len(a)==22 and all(r['common_adapted_probabilities'] for r in a)
    a=load(OUT/'extracted/Fig_16_mechanism.json');assert a['changed_candidates']==[50] and a['same_probabilities'] and a['shared_edges'][0]['candidate_ids']==[50]
    a=load(OUT/'extracted/Fig_19_equivalence_46.csv') if False else frame(OUT/'extracted/Fig_19_equivalence_46.csv');assert len(a)==46 and a.iloc[:,4:].all().all()
    operations=[o for c in load(FINAL/'C2_knowledge_checks.json') for o in c.get('interventions',[])];assert len(operations)==9 and all(o['actual_failure'] and o['restored_idf_equal'] for o in operations)
    c1=c1rows();assert len(c1.case_id.unique())==12 and len(c1[['case_id','variant','condition']].drop_duplicates())==46
    conservation=[]
    for case in C3CASES:
        for r in load(OUT/'extracted'/f'C3_{case}_cooling_crosswalk.json')['records']:
            residual=r['native_sum_MWh']-r['mapped_sum_MWh']-r['unmapped_sum_MWh'];assert abs(residual)<1e-6 and np.array(r['weights']).sum(1).max()<1.00001
            conservation.append(dict(case_id=case,role=r['role'],residual_MWh=residual))
    region=next(r for r in load('results/paper_figures_v2/plot_data/E06_region_correspondence.json') if r['case_id']==C3CASES[1]);cross=load(OUT/'extracted'/f'C3_{C3CASES[1]}_cooling_crosswalk.json')
    crossrows=[]
    for r in cross['records']:
        for display,rid in zip(['R14','R13'],region['reference_ids']):
            idx=r['reference_ids'].index(rid);value=r['mapped_MWh'][idx]
            if r['role']!='Reference':
                saved=next(a for a in region['correspondence'] if a['role']==r['role'] and a['reference_zone']==rid);assert abs(value-saved['crosswalk_predicted_kwh']/1000)<1e-8
            crossrows.append(dict(role=r['role'],display_region=display,reference_id=rid,cooling_MWh=value,overlap_coverage=r['coverage'][idx]))
    csvfile(OUT/'tables/Fig_25_region_values.csv',crossrows)
    for tag,cid in [('Fig_18',44),('Fig_25',79)]:
        r=load(OUT/'extracted'/(tag+'_assertion.json'));j=r['job'];a=load(f"experiments/v4/matrix/{j['id']}/Full-V4/inference.json");assert cid in a['selected'] and a['probabilities'][cid]==r['decision'][0]['probability'];assert r['B_record']['usedInOriginalInference'] is False
    t=frame(FINAL/'C3_transitions.csv');assert len(t)==96 and set(t.case_id)==set(C3CASES)
    assert t[t.baseline=='CCR-Full'].transition.value_counts().to_dict()=={'I->S':32,'S->S':16}
    assert t[t.baseline=='Observed-Partial'].transition.value_counts().to_dict()=={'S->S':44,'I->S':4}
    improved=t[(t.baseline=='Observed-Partial')&(t.transition=='I->S')];assert set(improved.channel)=={'cooling'} and set(improved.metric)=={'crosswalk_annual_zone_nmae'}
    win=load(OUT/'extracted/S12_same_window_identity.json');assert (win['canonical_windows'],win['final_canonical_repairs'],win['setter_calls'])==(1691,26,52)
    # Complete table-ready public statuses, preserving both energy-task columns.
    table=[]
    for p in rr[-1]['panels']:
        for row,labels in zip(p['ylabels'],p['cell_labels']):table.append(dict(pipeline='Paper-compatible' if 'Paper' in p['title'] else 'EGKR',model=row,**dict(zip(['Input','Model','Geometry','Semantic','IDF','EnergyPlus_uniform','EnergyPlus_differential'],labels))))
    assert len(table)==16;csvfile(OUT/'tables/Fig_30_application_status.csv',table)
    csvfile(OUT/'tables/C1_complete_metrics.csv',c1.to_dict('records'))
    qa=load(OUT/'visual_qa.json') if (OUT/'visual_qa.json').exists() else dict(status='pending',main=[],independent=[],auxiliary=[])
    if require_qa:
        assert {Path(r['path']).stem for r in qa['main']}=={f'Fig_{n:02}' for n in range(7,31)}
        assert all(any(f'Fig_{n:02}/' in r['path'] for r in qa['independent']) for n in CRITICAL)
        assert all(sha(r['path'])==r['sha256'] for group in ['main','independent','auxiliary'] for r in qa.get(group,[]));assert qa['status']=='passed'
    from validation_v5 import additional_checks
    v5checks=additional_checks(rr)
    links=re.findall(r'(?:href|src)="([^"]+)"',(FIG/'index.html').read_text(encoding='utf-8'))
    for p in links:
        if not p.startswith('#'):assert (FIG/p).is_file(),'Broken atlas link '+p
    # Only V5 paths may be introduced or modified; prior untracked V3 draft specs are left alone.
    changed=subprocess.check_output(['git','diff','--name-only',PARENT],text=True).splitlines();assert all('paper_figures_v5/' in p or p.startswith('figures/paper_v5/') for p in changed)
    result=dict(status='passed' if require_qa else 'Automated validation passed; visual review pending',parent_commit=PARENT,main_figures=24,main_panels=sum(len(r['panels']) for r in rr),new_auxiliary_boards=len(allr)-24,source_hashes_checked=len(sources),image_exports=len(outputs),rdf_views_checked=graphs,actual_rdf_triples_checked=triples,unchanged_prior_deliveries=prior,frozen_assets=frozen,unchanged_method_figures=immutable,energy_conservation=conservation,html_links_checked=len(links),no_new_experiments=True,quantitative_cohorts_unchanged=True,v5_checks=v5checks)
    dump(OUT/'validation.json',result);return result

from reporting_v5 import reporting

def manifest():
    rows=[]
    for root in ['scripts/paper_figures_v5','configs/paper_figures_v5','references/paper_figures_v5','results/paper_figures_v5','reports/paper_figures_v5','figures/paper_v5']:
        for p in sorted(path(root).rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts and p.name!='delivery_manifest.json':rows.append(dict(path=rel(p),bytes=p.stat().st_size,sha256=sha(p)))
    dump(OUT/'delivery_manifest.json',dict(parent_commit=PARENT,files=rows,total_bytes=sum(r['bytes'] for r in rows),raw_data_included=False));print('DELIVERY',len(rows),'files',sum(r['bytes'] for r in rows),'bytes',flush=True)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--require-qa',action='store_true');p.add_argument('--manifest-only',action='store_true');p.add_argument('--atlas-only',action='store_true');a=p.parse_args()
    if a.manifest_only:manifest()
    else:
        from table12 import make
        make();rr=records();atlas(rr)
        if not a.atlas_only:
            # Ensure report links exist before their contents are finalized.
            REPORT.mkdir(parents=True,exist_ok=True)
            for name in ['FIGURE_REFINEMENT_REPORT','FIGURE_CAPTIONS','SCIENTIFIC_VALIDATION','VISUAL_QA','FINAL_FIGURE_RECOMMENDATIONS']:
                target=REPORT/(name+'.md')
                if not target.exists():target.write_text('Validation in progress.\n',encoding='utf-8')
            result=validate(rr,a.require_qa);reporting(rr,result);manifest();print(json.dumps(result,ensure_ascii=False),flush=True)
