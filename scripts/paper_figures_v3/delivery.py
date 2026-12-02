"""Publication atlas, factual reports, integrity checks and selective delivery."""
from common import *
from narrative import CAPTIONS,PROBLEMS
from auxiliary import SUPPLEMENTS
from metadata import enrich,protocol
from PIL import Image,ImageDraw,ImageFont
from xml.etree import ElementTree
import html,os,subprocess

CRITICAL=[9,10,12,13,14,15,16,17,18,19,20,24,25,27,28,29]
INHERITED_LIMITS={
 'core':'Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test.',
 'knowledge':'A is saved decision evidence, B is post-hoc verification, and C is engineering dependency. Graph size is not a quality metric.',
 'energy':'Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity.',
 'public':'No independent hidden-structure ground truth; successful model conversion is not validation of actual internal rooms or calibrated energy.'}

def records():
    rows=[]
    for n in range(1,31):
        p=OUT/'plot_data'/f'Fig_{n:02}.json';r=enrich(load(p),n);r['caption']=CAPTIONS[n]
        r['limitations']=INHERITED_LIMITS['public' if n>=29 else 'energy' if 21<=n<=28 else 'knowledge' if 17<=n<=20 else 'core' if n>=9 else 'core']
        r['plot_data_path']=rel(p);r['source_mapping_scope']='V2 panel reconstruction plus fresh read-only extraction of saved results; see extracted/ provenance.'
        dump(p,r);m={k:v for k,v in r.items() if k not in ['panels','rendered_text_audit','display_identity_mapping']};dump(OUT/'manifest_parts'/f'Fig_{n:02}.json',m);rows.append(r)
    return rows

def atlas(rr):
    thumbs=FIG/'thumbnails';thumbs.mkdir(parents=True,exist_ok=True)
    for r in rr:
        im=Image.open(path(r['output_paths'][0])).convert('RGB');im.thumbnail((950,1250));im.save(thumbs/(r['figure_id']+'.jpg'),quality=93)
    dest=FIG/'contact_sheets';dest.mkdir(parents=True,exist_ok=True);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
    for start in range(0,30,6):
        canvas=Image.new('RGB',(1500,1860),'#eef2f3');draw=ImageDraw.Draw(canvas)
        for i,r in enumerate(rr[start:start+6]):
            x=i%3*500;y=i//3*930;im=Image.open(thumbs/(r['figure_id']+'.jpg'));im.thumbnail((475,875));canvas.paste(im,(x+(500-im.width)//2,y+42));draw.text((x+12,y+10),r['figure_id']+'  ·  '+r['section'],fill='#28434c',font=font)
        canvas.save(dest/(f'Figures_{start+1:02}_{start+6:02}.jpg'),quality=92)
    def link(p):return os.path.relpath(path(p),FIG).replace('\\','/')
    cards=[]
    for r in rr:
        fid=r['figure_id'];formats=' · '.join('<a href="'+link(p)+'">'+Path(p).suffix[1:].upper()+'</a>' for p in r['output_paths'][:3])
        ps=''.join('<a href="'+link(p)+'"><img loading="lazy" src="'+link(p)+'"></a>' for p in r['output_paths'][3:] if p.endswith('.png'))
        cards.append('<article id="'+fid+'"><h2>'+fid+' · '+html.escape(r['title'])+'</h2><p>'+formats+' · <a href="'+link(r['plot_data_path'])+'">Data, identities and provenance</a></p><img class="main" loading="lazy" src="thumbnails/'+fid+'.jpg"><p>'+html.escape(r['caption'])+'</p><details><summary>Independent panels (PNG, PDF, SVG)</summary><div class="panels">'+ps+'</div></details></article>')
    extra=[]
    for p in sorted((FIG/'auxiliary_boards').glob('*.pdf')):extra.append('<li><a href="'+link(p)+'">'+p.stem+'</a></li>')
    sup=[]
    for sid,(title,old) in SUPPLEMENTS.items():
        links=' · '.join('<a href="../paper_v2/'+FAMILIES[v[0]]+'/'+v+'.pdf">'+v+'</a>' for v in old)
        sup.append('<li>'+sid+' — '+html.escape(title)+': '+links+'</li>')
    page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Paper Figures V3</title><style>body{font:16px/1.55 system-ui;background:#eef2f3;color:#243e48;margin:0}header,main{max-width:1160px;margin:auto;padding:26px}header{background:#173d49;color:white}a{color:#087980}header a{color:#bce7e1;margin-right:12px}article{background:white;margin:24px 0;padding:26px}.main{display:block;max-width:100%;max-height:1150px;margin:auto}.panels{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}.panels img{max-width:100%}h2{font-size:23px}</style><header><h1>Paper Figures V3</h1><p>30 manuscript candidates · immutable experimental evidence · publication-size layouts</p><nav>'+''.join('<a href="#'+r['figure_id']+'">'+r['figure_id']+'</a>' for r in rr)+'</nav></header><main>'+''.join(cards)+'<article><h2>Complete cases and targeted supplementary redraws</h2><ul>'+''.join(extra)+'</ul><h2>S1–S12 evidence index</h2><ul>'+''.join(sup)+'</ul></article></main></html>'
    (FIG/'index.html').write_text(page,encoding='utf-8')
    supplement=FIG/'supplementary';supplement.mkdir(parents=True,exist_ok=True)
    text='# Supplementary evidence index: S01–S12\n\nExisting V2 evidence is retained by reference. S08 and S12 have corrected V3 boards; complete selected cases and actual query/intervention boards are available in `../auxiliary_boards/`. No new experiment is implied.\n\n'
    for sid,(title,old) in SUPPLEMENTS.items():
        text+='- **'+sid+' — '+title+':** '+', '.join(f'[{v}](../../paper_v2/{FAMILIES[v[0]]}/{v}.pdf)' for v in old)
        if sid in ['S08','S12']:text+=f'; [V3 correction](../auxiliary_boards/{sid}.pdf)'
        text+='\n'
    (supplement/'README.md').write_text(text,encoding='utf-8')

def reporting(rr):
    REPORT.mkdir(parents=True,exist_ok=True)
    def write(name,text):(REPORT/name).write_text(text.rstrip()+'\n',encoding='utf-8')
    def image_link(r):return f"../../{r['output_paths'][0]}"
    catalog='# V3 publication figure catalog\n\nAll 30 manuscript candidates are retained. Method figures are logically constrained first drafts; manuscript selection is deferred. The primary computation and raw evidence remain on ubuntuA6000.\n\n'
    catalog+='| Figure | Section | Scientific question | Experiment / evidence | V2 sources | Panels | Final size (mm) | Data and source hashes |\n|---|---|---|---|---|---:|---|---|\n'
    for r in rr:catalog+=f"| [{r['figure_id']}]({image_link(r)}) | {r['section']} | {r['title']} | {r['source_experiment']} | {', '.join(r['source_v2_figures']) or 'Direct saved-result extraction'} | {len(r['panels'])} | {r['width_mm']:g} × {r['height_mm']:g} | [JSON](../../{r['plot_data_path']}) |\n"
    catalog+='\nThe figure atlas is [index.html](../../figures/paper_v3/index.html). Every main figure and independent panel has PNG, PDF and SVG exports. Architecture, canonical thermal zones and common evaluation regions are separate display layers. Each identity mapping resolves to actual stored IDs; public correspondences are geometric anchors, not ground truth.\n'
    write('PUBLICATION_FIGURE_CATALOG.md',catalog)
    captions='# V3 English figure captions\n\n'
    for r in rr:
        captions+=f"## {r['figure_id']}. {r['title']}\n\n{r['caption']}\n\n"+'; '.join(f"({p['letter']}) {p['title'].replace(chr(10),' ')}" for p in r['panel_definitions'])+'.\n\n'
    write('FIGURE_CAPTIONS.md',captions)
    mapping=[];v2=load('results/paper_figures_v2/figure_manifest.json')
    for old in v2:
        fid=old['figure_id'];dest=[r['figure_id'] for r in rr if fid in r['source_v2_figures']];supp=[s for s,(_,ids) in SUPPLEMENTS.items() if fid in ids]
        mapping.append(dict(v2_figure=fid,v3_main=dest,supplementary=supp,
            handling='Selected evidence absorbed into main; complete V2 retained' if dest else 'Complete supplementary evidence; V2 archived unchanged',
            actual_experiment=old['experiment'],paper_section=sorted({r['section'] for r in rr if r['figure_id'] in dest}) or ['Supplementary evidence'],
            v3_experiments=sorted({r['source_experiment'] for r in rr if r['figure_id'] in dest}),
            source_files=old['source_files'],original_caption=old['caption'],source_path='results/paper_figures_v2/plot_data/'+fid+'.json'))
    assert len(mapping)==40
    csvfile(OUT/'source_mapping.csv',mapping)
    text='# V2 → V3 source mapping\n\nAll 40 V2 groups remain traceable. No V1/V2 file is replaced or deleted. A source assignment may supply a geometric panel, a measurement, a methodological context or a supplementary view; it is not a claim of a new experiment. The linked data records contain actual source paths and SHA256 hashes; the CSV also retains those source records.\n\n| V2 | V3 main | Actual experiment | Data provenance | Paper section | Supplement | Handling |\n|---|---|---|---|---|---|---|\n'
    for m in mapping:text+='| '+m['v2_figure']+' | '+', '.join(m['v3_main'])+' | '+m['actual_experiment']+' | [Data](../../'+m['source_path']+') | '+', '.join(m['paper_section'])+' | '+', '.join(m['supplementary'])+' | '+m['handling']+' |\n'
    text+='\nLegacy Q06/L03 evidence remains in the V2 table outputs and original frozen V1 data, with S03 as its supplementary index. All 25 existing V2 evidence tables remain available under `results/paper_figures_v2/tables/`.\n\nFresh read-only extracts for Fig. 9, 15, 16 and 19 are in `results/paper_figures_v3/extracted/`; provenance files list original paths and SHA256 checksums. Raw geometry, full RDF graphs, IDF, SQL and hourly arrays remain on the server.\n'
    for sid,(title,ids) in SUPPLEMENTS.items():text+=f'\n- **{sid} — {title}:** '+', '.join(ids)+'.\n'
    write('SOURCE_MAPPING.md',text)
    reconstruction='# V3 figure reconstruction report\n\nThis release restructures saved evidence around the current manuscript questions. It does not train, tune, infer, simulate, reselect experimental cohorts or rewrite earlier reports. Source branch: `research/paper-figures-v3`; immutable parent: `'+PARENT+'`.\n\n'
    reconstruction+='New checks include actual common-score identity in 22 severe H0/H3 inputs, normalized source overlap in 11 buildings per condition, the full 46-input equivalence audit, zero H0/H3 horizontal-union symmetric difference, conservative demand crosswalk accounting and exact repaired-window identity. The common-pool audit is a scientific provenance check rather than another experimental comparison.\n\n'
    for r in rr[:8]:
        reconstruction+=f"## {r['figure_id']} — {r['title']}\n\n{r['caption']}\n\nEvidence: {r['source_experiment']}; V2 sources: {', '.join(r['source_v2_figures']) or 'Direct saved-result extraction'}. Layout: {len(r['panels'])} panels, {r['width_mm']:g} × {r['height_mm']:g} mm. [Source records and panel definitions](../../{r['plot_data_path']}). Methods are logically checked first drafts; journal-specific illustration refinement remains an editorial step. Actual visual inspection is recorded by output hash in VISUAL_QA.md.\n\n"
    for r in rr[8:]:
        n=int(r['figure_id'][-2:]);fresh='Fresh readonly V4 source/overlap extraction' if n==9 else 'Fresh readonly common-pool, model and score audit' if n in [15,16] else 'Fresh 46-case checks and existing query/intervention/IDF records' if n==19 else 'Saved V2 panel values and immutable source records; correspondence recomputed for display where needed'
        reconstruction+=f"## {r['figure_id']} — {r['title']}\n\n**V2 issue.** {PROBLEMS[n]}\n\n**Scientific task.** {r['caption']}\n\n**Layout.** {len(r['panels'])} panels, {r['width_mm']:g} × {r['height_mm']:g} mm; independent panel exports supplied.\n\n**Evidence and changes.** {fresh}. All panel definitions, files, SHA256 hashes and display mappings are in [{r['figure_id']}.json](../../{r['plot_data_path']}). Source V2 groups: {', '.join(r['source_v2_figures']) or 'New extraction of existing V4 records'}.\n\n**Denominators and selection.** Planned N: `{json.dumps(r['planned_N'])}`; effective N: `{json.dumps(r['effective_N'])}`. {r['selection_rule']}\n\n**Scientific checks.** {r['limitations']} Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.\n\n**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.\n\n"
    write('FIGURE_RECONSTRUCTION_REPORT.md',reconstruction)
    qa_path=OUT/'visual_qa.json';qa=load(qa_path) if qa_path.exists() else {'main':[],'independent':[],'status':'pending'}
    text='# Visual QA\n\nRendering completion is separate from actual visual review. Only images actually opened and inspected are listed below; the hash identifies the inspected version.\n\nStatus: **'+qa.get('status','pending')+'**.\n\n'
    for group in ['main','independent','auxiliary']:
        text+='## '+group.title()+'\n\n| File | SHA256 | Outcome / notes |\n|---|---|---|\n'
        for item in qa.get(group,[]):text+='| '+item['path']+' | `'+item['sha256']+'` | '+item.get('notes','Reviewed')+' |\n'
    text+='\nInitial render defects found and corrected include narrow statistical columns, overlapping graph labels, excessive repeated colorbars, a reference-space file incorrectly used as a wall-surface overlay, ambiguous merged-space labels, and a numeric colorbar for categorical public stages. No scientific result was changed by these display corrections.\n'
    write('VISUAL_QA.md',text)
    recommendations='# Next refinement recommendations\n\nAll 30 manuscript candidates remain delivered. No scientific result is promoted or removed on the basis of visual convenience.\n\n- Refine the five method schematics into the target journal’s visual house style after final manuscript placement; retain the actual A/B/C timing and dependency directions.\n- Choose the minimum necessary main-case and graph panels during manuscript assembly, retaining complete source-linked cases as supplements.\n- Preserve Fig. 9, 15, 16 and 19 as separate mechanism/equivalence questions. Classifier adaptation, joint inference, exterior handling and engineering consistency are different effects.\n- Keep whole-building and target-storey statistics separate, and report planned/effective denominators beside any selected contrast.\n- Retain negative cases: candidate coverage without recovery, false additions, mixed local energy effects, zero-overlap allocation and unsuccessful public conversions.\n- Any future external structural validation or broader independent building cohort is a new study, not a graphical revision of these results.\n'
    recommendations+='\n| Editorial category | Candidates | Recommendation |\n|---|---|---|\n| Basically retain | 9, 11, 14–16, 21–24, 26–27, 30 | Statistical question, denominators and negative outcomes are explicit. |\n| Local refinement | 1, 7–8, 10, 12–13, 17–20, 25, 28–29 | Final geometry scale, callouts and journal-specific panel lettering can be refined without changing evidence. |\n| Method illustration refinement | 2–6 | Replace the functional first-draft boxes with the journal house style while preserving implemented sequence and relation direction. |\n| Possible recombination at manuscript assembly | 21/22, 24/25, 26/27 | Consider only if a page limit requires it; retain their distinct annual/temporal, spatial/local and state/transition questions. |\n| Possible supplemental placement | Complete case sequences, query returns and relation interventions | Already supplied as auxiliary boards; main candidates are all retained in this release. |\n'
    write('NEXT_REFINEMENT_RECOMMENDATIONS.md',recommendations)
    csvfile(OUT/'figure_manifest.csv',[{k:v for k,v in r.items() if k not in ['panels','rendered_text_audit','display_identity_mapping']} for r in rr])
    dump(OUT/'figure_manifest.json',[{k:v for k,v in r.items() if k not in ['panels','rendered_text_audit','display_identity_mapping']} for r in rr])

def validate(require_qa=False):
    rr=[load(OUT/'plot_data'/f'Fig_{n:02}.json') for n in range(1,31)];source_files={};image_files=set();rdf_graphs=0
    for r in rr:
        assert len(r['panels'])==len(r['panel_definitions'])
        assert r['width_mm']<=180 and r['width_mm']>=85
        for s in r['source_files']:source_files[s['path']]=s['sha256']
        for p in r['output_paths']:
            assert path(p).is_file() and path(p).stat().st_size>100
            image_files.add(p)
            if p.endswith('.png'):
                with Image.open(path(p)) as im:im.verify()
            elif p.endswith('.svg'):ElementTree.parse(path(p))
            else:assert path(p).read_bytes()[:4]==b'%PDF'
        for p in r['panels']:
            if p['kind']=='graph':
                from knowledge_rendering import rdf,K,U,quote
                g=p['graph'];original=load(g['graph_path']);tt=rdf(str(path(g['rdf_path'])));uri=lambda nid:U[quote(original['scope']+'|'+nid,safe='')]
                assert all((uri(e['source']),K[e['relation']],uri(e['target'])) in tt for e in g['edges']);rdf_graphs+=1
    auxiliary_records=[load(p) for p in sorted((OUT/'plot_data').glob('*.json')) if p.stem.startswith(('Case_','Query_','Relation_')) or p.stem in ['S08','S12']]
    auxiliary_images=set()
    for r in auxiliary_records:
        for s in r['source_files']:source_files[s['path']]=s['sha256']
        for p in r['output_paths']:
            assert path(p).is_file() and path(p).stat().st_size>100;auxiliary_images.add(p)
            if p.endswith('.png'):
                with Image.open(path(p)) as im:im.verify()
            elif p.endswith('.svg'):ElementTree.parse(path(p))
            else:assert path(p).read_bytes()[:4]==b'%PDF'
    for p,h in source_files.items():assert sha(p)==h,'Source mutated: '+p
    prior=load('results/paper_figures_v2/delivery_manifest.json')
    for f in prior['files']:assert sha(f['path'])==f['sha256'],'V2 delivery changed: '+f['path']
    frozen=[]
    for p in ['configs/v4/frozen_protocol.json','configs/paper_validation/method_freeze.json','configs/paper_validation/parent_assets.json']:
        fs=load(p)['files'];assert all(sha(k)==h for k,h in fs.items());frozen.append(dict(manifest=p,unchanged=len(fs)))
    checks=frame(OUT/'extracted/Fig_19_equivalence_46.csv');assert len(checks)==46 and checks.iloc[:,4:].all().all()
    pools=load(OUT/'extracted/Fig_15_16_common_pool_audit.json');assert len(pools)==22 and all(r['common_adapted_probabilities'] for r in pools)
    assert load(OUT/'extracted/Fig_08_horizontal_union_audit.json')['equal_geometry']
    audit=load(OUT/'extracted/Fig_24_crosswalk_weights.json');assert all(abs(r['native_sum_MWh']-r['mapped_sum_MWh']-r['unmapped_sum_MWh'])<1e-6 for r in audit['records'])
    win=load(OUT/'extracted/S12_same_window_identity.json');assert win['canonical_windows']==1691 and win['final_canonical_repairs']==26 and win['setter_calls']==52
    qa=load(OUT/'visual_qa.json') if (OUT/'visual_qa.json').exists() else {'main':[],'independent':[]}
    if require_qa:
        assert {Path(r['path']).stem for r in qa['main']}=={f'Fig_{n:02}' for n in range(1,31)}
        assert all(any(f'Fig_{n:02}/' in r['path'] for r in qa['independent']) for n in CRITICAL)
        assert all(sha(r['path'])==r['sha256'] for key in ['main','independent','auxiliary'] for r in qa.get(key,[]))
        assert qa['status']=='passed'
    # All HTML links are local saved artifacts; fragment-only links are internal IDs.
    import re
    links=re.findall(r'(?:href|src)="([^"]+)"',(FIG/'index.html').read_text(encoding='utf-8'))
    for p in links:
        if not p.startswith('#'):assert (FIG/p).is_file(),p
    result=dict(status='passed' if require_qa else 'automated checks passed; final visual review required',parent_commit=PARENT,
        main_figures=30,independent_main_panels=sum(len(r['panels']) for r in rr),main_and_panel_files=len(image_files),
        auxiliary_boards=len(auxiliary_records),auxiliary_panels=sum(len(r['panels']) for r in auxiliary_records),auxiliary_image_files=len(auxiliary_images),
        raw_source_hashes_checked=len(source_files),rdf_views_checked=rdf_graphs,unchanged_v2_delivery_files=len(prior['files']),
        frozen_assets=frozen,html_links_checked=len(links),qa_required=require_qa,no_new_experiments=True,
        known_scientific_limits=INHERITED_LIMITS)
    dump(OUT/'validation.json',result);print(json.dumps(result,ensure_ascii=False),flush=True)

def manifest():
    roots=['scripts/paper_figures_v3','configs/paper_figures_v3','references/paper_figures_v3','results/paper_figures_v3','reports/paper_figures_v3','figures/paper_v3']
    rows=[]
    for root in roots:
        for p in sorted(path(root).rglob('*')):
            if not p.is_file() or '__pycache__' in p.parts or 'specifications' in p.parts or p.name=='delivery_manifest.json':continue
            rows.append(dict(path=rel(p),bytes=p.stat().st_size,sha256=sha(p)))
    dump(OUT/'delivery_manifest.json',dict(parent_commit=PARENT,files=rows,total_bytes=sum(r['bytes'] for r in rows),raw_data_included=False))
    print('DELIVERY',len(rows),'files;',sum(r['bytes'] for r in rows),'bytes',flush=True)

if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--require-qa',action='store_true');a.add_argument('--manifest-only',action='store_true');args=a.parse_args()
    if args.manifest_only:manifest()
    else:
        protocol();rr=records();atlas(rr);reporting(rr);validate(args.require_qa);manifest()
