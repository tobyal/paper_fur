"""Source validation, manuscript atlas, six reports and selective delivery."""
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
        cards.append(f'<article id="{fid}"><h2>{fid} · {html.escape(r["title"])}</h2><p>{formats} · <a href="../../results/paper_figures_v4/plot_data/{fid}.json">Data / provenance / identities</a></p><img class="main" loading="lazy" src="thumbnails/{fid}.jpg"><p>{html.escape(r["caption"])}</p><details><summary>Independent panels</summary><div class="panels">{panels}</div></details></article>')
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
        if sid in ['S03','S04']:links.append('<a href="auxiliary_boards/R04_Thresholds.pdf">V4 corrected threshold board</a>')
        if sid in ['S08','S12']:links.append(f'<a href="../paper_v3/auxiliary_boards/{sid}.pdf">Preserved corrected {sid}</a>')
        sup.append('<li>'+sid+' '+html.escape(t)+': '+' · '.join(links)+'</li>')
    reports=['EXPERIMENT_FIGURE_REFINEMENT_REPORT','CASE_SELECTION_REPORT','FIGURE_CAPTIONS','SCIENTIFIC_VALIDATION','VISUAL_QA','FINAL_FIGURE_RECOMMENDATIONS']
    page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Paper Figures V4</title><style>body{font:16px/1.6 system-ui;background:#edf2f3;color:#213d49;margin:0}header,main{max-width:1180px;margin:auto;padding:26px}header{background:#173f49;color:white}header a{color:#bce9df;margin-right:14px}a{color:#08797b}article{padding:26px;background:white;margin:22px 0}.main{display:block;max-width:100%;max-height:1300px;margin:auto}.panels{display:grid;grid-template-columns:1fr 1fr;gap:16px}.panels img{max-width:100%}h2{font-size:22px}</style><header><h1>Paper Figures V4</h1><p>24 revised experimental candidates · saved measured evidence · no new experiment</p><nav>'+''.join(f'<a href="#{r["figure_id"]}">{r["figure_id"]}</a>' for r in rr)+'</nav></header><main><article><h2>Unchanged Fig. 1–6</h2><p>'+methods+'</p><h2>Reports</h2><ul>'+''.join(f'<li><a href="../../reports/paper_figures_v4/{r}.md">{r}</a></li>' for r in reports)+'</ul></article>'+''.join(cards)+'<article><h2>New complete-case and focused boards</h2><ul>'+aux+'</ul><h2>Preserved complete originals</h2><ul>'+preserved+'</ul><h2>S01–S12 evidence index</h2><ul>'+''.join(sup)+'</ul></article></main></html>'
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
    for version in [1,2,3]:
        manifest=load(f'results/paper_figures_v{version}/delivery_manifest.json')
        for f in manifest['files']:assert sha(f['path'])==f['sha256'],'Earlier delivery changed: '+f['path']
        prior[f'V{version}']=len(manifest['files'])
    frozen=[]
    for p in ['configs/v4/frozen_protocol.json','configs/paper_validation/method_freeze.json','configs/paper_validation/parent_assets.json','configs/paper_figures_v4/parent_asset_hashes.json']:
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
    links=re.findall(r'(?:href|src)="([^"]+)"',(FIG/'index.html').read_text(encoding='utf-8'))
    for p in links:
        if not p.startswith('#'):assert (FIG/p).is_file(),'Broken atlas link '+p
    # Only V4 paths may be introduced or modified; prior untracked V3 draft specs are left alone.
    changed=subprocess.check_output(['git','diff','--name-only',PARENT],text=True).splitlines();assert all('paper_figures_v4/' in p or p.startswith('figures/paper_v4/') for p in changed)
    result=dict(status='passed' if require_qa else 'Automated validation passed; visual review pending',parent_commit=PARENT,main_figures=24,main_panels=sum(len(r['panels']) for r in rr),new_auxiliary_boards=len(allr)-24,source_hashes_checked=len(sources),image_exports=len(outputs),rdf_views_checked=graphs,actual_rdf_triples_checked=triples,unchanged_prior_deliveries=prior,frozen_assets=frozen,unchanged_method_figures=immutable,energy_conservation=conservation,html_links_checked=len(links),no_new_experiments=True,quantitative_cohorts_unchanged=True)
    dump(OUT/'validation.json',result);return result

def reporting(rr,validation):
    REPORT.mkdir(parents=True,exist_ok=True);write=lambda name,text:(REPORT/name).write_text(text.rstrip()+'\n',encoding='utf-8')
    review={r['figure_id']:r for r in load(OUT/'case_selection/review.json')}
    text='# Paper Figures V4：实验图件定向重构报告\n\n日期：2026-12-02（Asia/Shanghai）。本轮在服务器读取已保存实验，重构 Fig. 7–30；Fig. 1–6 直接引用 V3。没有训练、调参、结构推断或 EnergyPlus 重跑。定量样本不变，展示选例及对象变化单独记录。\n\n[完整图册](../../figures/paper_v4/index.html)。\n\n'
    for r in rr:
        a=review[r['figure_id']];fid=r['figure_id'];text+=f'## {fid} — {r["title"]}\n\n'
        entries=[('论文科学任务',a['scientific_question']),('V3 原图问题',a['current_figure_problem']),('实际研究结果',r['caption']),('原案例适用性',a['selection_reason']),('是否重新选例','仅展示对象更换；完整定量队列不变。' if fid in ['Fig_17','Fig_18','Fig_25'] else '保留原实验队列；仅作展示范围、子图或相邻楼层选择。'),('新版实际设计','；'.join(a['panel_structure'])),('科学表达改进',a['expected_message']),('数据与对象一致性',f"[图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/{fid}.json)；统计分母：planned={r['planned_N']}，effective={r['effective_N']}。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。"),('尚存限制',r['limitations']),('后续建议','按论文栏宽选择正文及独立子图；完整案例保留。Fig. 25 的局部链支持可追溯性，不能归因单墙的能耗贡献。' if fid=='Fig_25' else '保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。')]
        text+='\n'.join(f'{i}. **{name}：** {value}' for i,(name,value) in enumerate(entries,1))+'\n\n'
    write('EXPERIMENT_FIGURE_REFINEMENT_REPORT.md',text)
    text='# V4 定性案例审查与选择\n\n审查分为已保存的资格/指标/对象清单核对和实际图版查看。没有声称逐个目视查看全部原始建筑。完整审查字段见 [review.json](../../results/paper_figures_v4/case_selection/review.json)。C1 46 个输入与 219 个已选恢复断言均保留在候选清单中。\n\n'
    for n in [7,8,10,12,13,16,17,18,19,20,24,25,28,29]:
        a=review[f'Fig_{n:02}'];text+=f"## Fig. {n}\n\n科学问题：{a['scientific_question']}\n\n可用证据：{a['available_evidence']}\n\n选择决定：{a['selection_reason']}\n\n样本口径：`{json.dumps(a['metric_context'],ensure_ascii=False)}`。原图完整保留：[V3 Fig. {n}](../../{a['original_preserved']})。\n\n"
    text+='## 替换对象与未采用候选\n\n| 图 | 原对象 | 本轮对象 | 真实原因与保留方式 |\n|---|---|---|---|\n| 17 | 1196 c42，0.1 m | 同一界面 c44，2.924 m | 能与实际窗口、界面和成对边界在共同坐标下显示；原 V3 对象图不变。 |\n| 18 | 1196 c37，0.1 m | c44，p=0.9992654632 | 同时有保存的 A 决策、两条 B 跨层验证和同层 C 空间链；完整 14 特征单独附板。 |\n| 25 | 2193 c77，0.1 m | c79，5.3 m，p=0.9720816521 | 两者依赖同一对实际建筑空间，区域性能值不变；保留原三案例。 |\n\n1196 的 c48（2.924 m）和 c39（5.3 m）同样具备保存证据，但 c44 更适合同时解释选定窗口与共享界面。2193 c83（2.6 m）对应同一空间对；c87/c91 对应另一空间对，未将原区域能耗值移接过去。5914 的旧 c82 与 1196 原混合结果继续保留。清单中未采用对象均可按实际 ID 回到服务器原图及 registry，未删除或改写原实验。\n\n选例改变的是可读性，不是定量总体。历史输入曾被研究者检查，不是新的盲测。A 原始来源对象关联缺失之处仍标为 unknown；B 解析不能补写成原始 A 证据。\n'
    write('CASE_SELECTION_REPORT.md',text)
    write('FIGURE_CAPTIONS.md','# Paper Figures V4: manuscript caption drafts\n\n'+''.join(f"## {r['figure_id']}. {r['title']}\n\n{r['caption']}\n\n" for r in rr))
    text='# 科学一致性核验\n\n自动核验与人工视觉检查分开记录。机器结果：[validation.json](../../results/paper_figures_v4/validation.json)。\n\n'
    text+=f"- 已核验 {validation['source_hashes_checked']} 个源文件哈希、{validation['rdf_views_checked']} 个实际 RDF 视图和 {validation['actual_rdf_triples_checked']} 条显示边。\n- 原图件交付文件不变：{validation['unchanged_prior_deliveries']}；Fig. 1–6 的 18 个主图格式文件逐项记哈希，V4 没有重新生成。\n- 冻结方法及原 V4/Paper 资产逐一核验；本轮修改限定于 V4 图件路径。\n- H0/H3 水平覆盖 union 等价；22 个共同池比较的 adapted probabilities 一致；c50 对应真实共享边，直接/联合选择有实际记录。\n- 46 个输入的全部等价检查、12 对 IDF 等价和 9 次已记录关系操作保留各自分母。\n- C1：12 栋 clean、11 栋 missing × H0/H3，共 46 输入；clean 缺失墙 recall 保留 NA。C3：独立建筑数为 3，H/工况/通道/尺度重复不扩大样本量。\n- 每个 native→reference 映射满足体积权重行和 ≤1.00001，native=mapped+unmapped，残差 <1e-6 MWh。三建筑四角色均核验。\n- Fig. 25 的 R14/R13 值与原逐区域性能记录逐项相等；CCR 两区域 coverage=0；没有将 zero allocation 写成 native zero。\n- 96 条 C3 成对任务记录保留，两个基线各 48 条；Observed 的 4 次 I→S 全属 zone cooling。\n- 公开应用完整保留 16 模型、32 任务；6 模型、12 任务完成，20 个上游未执行任务不是 20 次求解器失败。\n- Public 10 窗口修复统计为 1691 个 canonical windows、26 个最终修复对象、52 次 setter calls；S12 的实际同窗几何/宿主及零面积差保留。\n\n"
    text+='## 几何、图谱与性能身份\n\nFig. 17 的 B1/B2 多边形逆序相等，F1=c44，W1 是真实 B1 宿主窗口；共同平面与标注的边界箭头偏移分开。Fig. 18 保存 A 的十四原始特征、B 的真实观测表面和 typed EvidenceOrigin；B 的 similarity/conditions/reliability 来自记录而非重新推断。Fig. 19 对已记录的精确窗口/边界执行链作可视化，没有重跑删除操作。Fig. 20 的 IDF 局部直接读取保存文件中的 Boundary_0cf73175836dd58dc79a 和 Window_5299d7bf62a2a62345c4。\n\n建筑空间、canonical thermal zone 和 reference evaluation region 分别保留身份；后者的几何对应不是 RDF 推理依赖。图表均为模拟理想负荷热需求，不是实测 HVAC 电耗。无新模型、bootstrap、推断或仿真。\n\n## 已修复显示问题\n\n修复 Observed x 标记白边不可见、Q4 节点遮挡、知识边长标签交叠、局部放大继承标题、月份非整数、共同池方法名称混用、native/reference 行含混、以及被采用 R04 历史阈值误标为 0.6。R04 历史诊断阈值为 0.5，Paper 为 0.6，最终联合选择不能等同于阈值化。最终图版查看记录以 SHA256 标识。\n'
    write('SCIENTIFIC_VALIDATION.md',text)
    qa=load(OUT/'visual_qa.json') if (OUT/'visual_qa.json').exists() else dict(status='pending')
    text='# 实际视觉检查\n\n仅记录实际打开并查看的图像。文件哈希对应最终受检版本，脚本成功不是视觉通过的依据。\n\n状态：'+qa['status']+'。\n\n'
    for group in ['main','independent','auxiliary']:
        text+='## '+group+'\n\n| 文件 | SHA256 | 实际观察 |\n|---|---|---|\n'
        for a in qa.get(group,[]):text+=f"| [{Path(a['path']).name}](../../{a['path']}) | `{a['sha256']}` | {a['notes']} |\n"
    write('VISUAL_QA.md',text)
    text='# 正文图件与后续排版建议\n\n本轮完整交付全部 24 组实验图候选。下面是编辑性建议，不是删除科学结果的决定。\n\n| 类别 | 图件 | 建议 |\n|---|---|---|\n| 已基本达到正文候选要求 | 8–11、13–16、19、21–24、26–27 | 保留实验口径、分母和负例；按最终栏宽选择独立子图。 |\n| 需要局部精修 | 7、12、17–18、20、28–29 | 细小建筑轮廓及对象图可在最终版心增大；正文优先使用机制最明确的局部。 |\n| 需要进一步人工设计 | 17–20 的最终期刊图形风格 | 如期刊要求专门插图，可统一线条与箭头样式；真实关系方向和对象 ID 不能改。 |\n| 建议与其他图合并 | 21/22，26/27 | 页数受限时把年度/时序、状态/转移合并为两组；分别保留两个科学问题。 |\n| 建议转入补充材料 | 完整重复案例、完整 B 图、全 16 strata、Fig. 25 扩展链 | 正文只取信息增量明确的链；补充材料保留所有旧选例和反例。 |\n\n## Fig. 25 的独立科学价值\n\n图 25 的独立价值是展示“真实恢复断言→建筑/热区依赖→共同评价区域→局部性能”的可追溯链，并暴露 CCR 零重叠分配这一工程解释边界。它并没有提供单个墙段降低能耗误差的因果实验，也不是一个新的统计样本。建议在正文保留紧凑的 2193 主链，用于回答知识表示如何对应工程评价；若图 18 与图 24 已占较多篇幅，则合并其中的对象桥接和局部性能子图，并将完整图 25 放 S07。1196 的混合局部结果和另外两例始终保留。\n\n## Fig. 30 是否转表\n\n建议正式论文优先采用表格：16 行模型 × 输入/建模/几何/语义/IDF/两种 EnergyPlus 任务状态，比大色块图更适合核对失败阶段。已提供 [完整 CSV](../../results/paper_figures_v4/tables/Fig_30_application_status.csv)，图 30 仍完整交付。必须保留 20 个上游未执行任务与求解器失败的区别。\n'
    write('FINAL_FIGURE_RECOMMENDATIONS.md',text)
    dump(OUT/'figure_manifest.json',[{k:v for k,v in r.items() if k not in ['panels','rendered_text_audit','display_identity_mapping']} for r in rr]);csvfile(OUT/'figure_manifest.csv',[dict(figure_id=r['figure_id'],title=r['title'],panels=len(r['panels']),width_mm=r['width_mm'],height_mm=r['height_mm'],planned_N=r['planned_N'],effective_N=r['effective_N']) for r in rr])

def manifest():
    rows=[]
    for root in ['scripts/paper_figures_v4','configs/paper_figures_v4','references/paper_figures_v4','results/paper_figures_v4','reports/paper_figures_v4','figures/paper_v4']:
        for p in sorted(path(root).rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts and p.name!='delivery_manifest.json':rows.append(dict(path=rel(p),bytes=p.stat().st_size,sha256=sha(p)))
    dump(OUT/'delivery_manifest.json',dict(parent_commit=PARENT,files=rows,total_bytes=sum(r['bytes'] for r in rows),raw_data_included=False));print('DELIVERY',len(rows),'files',sum(r['bytes'] for r in rows),'bytes',flush=True)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--require-qa',action='store_true');p.add_argument('--manifest-only',action='store_true');p.add_argument('--atlas-only',action='store_true');a=p.parse_args()
    if a.manifest_only:manifest()
    else:
        rr=records();atlas(rr)
        if not a.atlas_only:
            # Ensure report links exist before their contents are finalized.
            REPORT.mkdir(parents=True,exist_ok=True)
            for name in ['EXPERIMENT_FIGURE_REFINEMENT_REPORT','CASE_SELECTION_REPORT','FIGURE_CAPTIONS','SCIENTIFIC_VALIDATION','VISUAL_QA','FINAL_FIGURE_RECOMMENDATIONS']:
                target=REPORT/(name+'.md')
                if not target.exists():target.write_text('Validation in progress.\n',encoding='utf-8')
            result=validate(rr,a.require_qa);reporting(rr,result);manifest();print(json.dumps(result,ensure_ascii=False),flush=True)
