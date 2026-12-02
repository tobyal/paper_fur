"""Compact evidence transfers, reproducible atlas and immutable-source audits."""
from revision import *
from data import *
from PIL import Image,ImageDraw,ImageFont
import argparse,html,os,subprocess
OMITTED={'D02':('T01_dataset','Corrected dataset inventory; geometric elevations are not verified physical storeys.'),'R06':('K02','Actual architectural/thermal overlap and original identities.'),'Q06':('T10','All four predefined families and stored methods; key transfer failure remains in Q05/Q07.'),'K06':('X02','Three controlled events, actual invalidations and recomputation consistency.'),'E05':('T06_hourly; E02','All hourly/peak errors plus reference-peak-week residuals.'),'E07':('T13_envelope; T13_controls','Common BEM, physical envelope deviations and exact-IDF controls.'),'S05':('S01; S03','Matched task observations retained; heterogeneous correlation cloud retired, original joined source archived.'),'L03':('Q05','Historical/new R3/R4 comparison remains explicitly separated.'),'L04':('Q05; Q07; S01; A04; X01','Candidate, inference, spatial-task, conversion and false-addition failures stay in their respective protocols.'),'A05':('T14_public_failures','All failed public model conditions and actual errors; no invented failure polygon.'),'X05':('X02; T15_runtime','Same-event recomputation times, count descriptors and missing memory measurement.'),'X06':('V1 archive only','Internal provenance/evolution archive; no independent V2 figure or invented cross-version performance curve.')}
def tables():
 # Compact existing measurements are transferred verbatim; V1 files stay untouched.
 for part in sorted((OLD/'table_parts').glob('*.json')):
  t=load(part);csvp=next(p for p in t['outputs'] if p.endswith('.csv'));rows=frame(csvp).replace({np.nan:None}).to_dict('records');table(t['table_id'],t['title'],rows,t['caption'],[csvp])
 inv=deepcopy(load(OLD/'plot_data/dataset_inventory.json'))
 for r in inv:
  r['geometric_base_elevation_levels']=r['storeys'] if r['dataset']=='Public application' else None;r['physical_storeys']=None if r['dataset']=='Public application' else r['storeys'];r.pop('storeys');r['inventory_scope']='unique buildings included in these experiments; overlapping experiment subsets are not additive'
 dump(OUT/'plot_data/dataset_inventory.json',inv);table('T01_dataset','Dataset attributes with corrected public elevation terminology',inv,'30 unique study buildings: historical 12, post-freeze 12, stipulated ambiguity 2, public 4. Public elevation counts are not verified physical floors. Full upstream collection size is not inferred from this subset.',[OLD/'plot_data/dataset_inventory.json'])
 env=load(FINAL/'C3_envelope_audit.json');table('T13_envelope','Actual common-BEM physical envelope records',[dict(job_id=r['id'],role=role,**v) for r in env for role,v in r['models'].items()],'Shared exporter/operation does not imply all baseline envelopes are equal.',[FINAL/'C3_envelope_audit.json'])
 ctrl=load(FINAL/'C3_fixed_envelope_comparison.json');table('T13_controls','Fixed-envelope control error identities',ctrl,'All 32 existing metric records retained; 8 fixed-envelope IDFs and 12 V4/Integrated IDF pairs are exact identities, not independent solver confirmations.',[FINAL/'C3_fixed_envelope_comparison.json',FINAL/'C3_IDF_equivalence.json'])
 models=load(FINAL/'C5_models.json');rows=[{k:r.get(k) for k in ['id','case_id','condition','pipeline','status','seconds','error','directory','observation_path']} for r in models if r['status']!='ok'];table('T14_public_failures','All public conversion failures and runtime limits',rows,'Five observed failure classes across ten failed model conditions. Downstream tasks not reached are not EnergyPlus solver failures.',[FINAL/'C5_models.json',FINAL/'C5_application_audit.json'])
 rev=load(FINAL/'X3_revisions.json');table('T15_consistency','Boolean revision consistency', [dict(job_id=r['id'],event=r['edit'],geometry_equal=r['full_dependency_structure_equal'],idf_equal=r['full_dependency_idf_equal'],no_update_idf_equal=r['no_update_idf_equal'],zero_stale_dependencies=r['outputs']['Dependency-aware']['stale_dependency_edges']==0) for r in rev],'Geometry, knowledge freshness and export identity are separate checks.',[FINAL/'X3_revisions.json'])
 table('T15_runtime','Matched runtime and recomputation scope',[dict(job_id=r['id'],event=r['edit'],full_seconds=r['outputs']['FullRecomputation']['seconds'],dependency_seconds=r['outputs']['Dependency-aware']['seconds'],candidate_count=r['outputs']['Dependency-aware']['candidate_count'],recomputed_storeys=r['outputs']['Dependency-aware']['recomputed_storeys'],unaffected_storeys=r['physically_unaffected_denominator'],invalidated_objects=r['invalidated_previous_objects'],memory_MB=None) for r in rev],'Recorded shared-server timing; conservative whole-building recomputation. Memory unmeasured (NA); no incremental speedup or controlled scaling claim.',[FINAL/'X3_revisions.json'])
 table('T16_retired_figures','Retired independent figure evidence transfer',[dict(v1_id=k,v2_destination=v[0],handling=v[1],original_source='results/paper_figures_v1/plot_data/'+k+'.json') for k,v in OMITTED.items()],'Twelve groups lose independent V2 figure status. Frozen V1 geometry, results, negative evidence and files remain unchanged.',[OLD/'figure_manifest.json'])
def previews():
 dest=OUT/'qa_previews';dest.mkdir(parents=True,exist_ok=True)
 for fid in IDS:
  f=FIG/FAMILIES[fid[0]]/(fid+'.png')
  if f.exists():
   im=Image.open(f).convert('RGB');im.thumbnail((1700,1550));im.save(dest/(fid+'.jpg'),quality=92)
def auxiliary(boards_only=False):
 style();rows=[]
 for fid in ['R01','L01']:
  cases=load(OUT/'auxiliary_specs'/(fid+'.json'))
  for ci,panels in enumerate(cases):
   if fid=='L01' and ci==0:continue
   panels=[restyle(p) for p in panels];outputs=[]
   if fid=='R01':
    f=plt.figure(figsize=(16.8,11.6),layout='constrained');grid=f.add_gridspec(3,12)
    slots=[grid[i//3,(i%3)*4:(i%3+1)*4] for i in range(6)]+[grid[2,i*3:(i+1)*3] for i in range(4)]
   else:
    f=plt.figure(figsize=(16.8,8.0),layout='constrained');grid=f.add_gridspec(2,4)
    slots=[grid[:,0]]+[grid[0,i] for i in range(1,4)]+[grid[1,i] for i in range(1,4)]
   for slot,p in zip(slots,panels):ax=f.add_subplot(slot,projection='3d' if p['kind'] in ['geom3d','idf','surface'] else None);draw(ax,p)
   name=fid+'_case_'+str(ci+1);f.suptitle(name+' / complete preserved case',fontsize=12,x=.01,ha='left');fit_panel_text(f);out=FIG/'auxiliary_boards';out.mkdir(parents=True,exist_ok=True)
   for ext in ['png','pdf','svg']:dest=out/(name+'.'+ext);f.savefig(dest,dpi=300);outputs.append(rel(dest))
   plt.close(f)
   for i,p in enumerate(panels):
    if boards_only:
     outputs.extend(rel(FIG/'individual_panels'/name/(name+'_'+str(i+1).zfill(2)+'.'+ext)) for ext in ['png','pdf','svg'])
     continue
    f=plt.figure(figsize=(4.6,4.1),layout='constrained');ax=f.add_subplot(111,projection='3d' if p['kind'] in ['geom3d','idf','surface'] else None);draw(ax,p);fit_panel_text(f);out=FIG/'individual_panels'/name;out.mkdir(parents=True,exist_ok=True)
    for ext in ['png','pdf','svg']:dest=out/(name+'_'+str(i+1).zfill(2)+'.'+ext);f.savefig(dest,dpi=300);outputs.append(rel(dest))
    plt.close(f)
   rows.append(dict(parent_figure=fid,case_index=ci+1,panel_count=len(panels),panels=panels,outputs=outputs))
 dump(OUT/'auxiliary_manifest.json',rows)

def auxiliary_boards():
 auxiliary(boards_only=True)
def atlas():
 parts=[load(OUT/'manifest_parts'/(fid+'.json')) for fid in IDS]
 from captions import CAPTIONS
 from quality_notes import PROBLEMS,LIMITS
 for r in parts:
  fid=r['figure_id'];r['caption']=CAPTIONS[fid];r['interpretation_limit']=LIMITS[fid];dump(OUT/'manifest_parts'/(fid+'.json'),r);rp=OUT/'revision_parts'/(fid+'.json');rv=load(rp);rv['v1_problems']=PROBLEMS[fid];rv['remaining_limits']=LIMITS[fid];dump(rp,rv)
 tt=[load(p) for p in sorted((OUT/'table_parts').glob('*.json'))];dump(OUT/'figure_manifest.json',parts);csvfile(OUT/'figure_manifest.csv',parts);dump(OUT/'table_manifest.json',tt);previews();dest=FIG/'thumbnails';dest.mkdir(parents=True,exist_ok=True)
 for r in parts:
  im=Image.open(path(r['output_paths'][0])).convert('RGB');im.thumbnail((900,800));im.save(dest/(r['figure_id']+'.jpg'),quality=90)
 contact=FIG/'contact_sheets';contact.mkdir(parents=True,exist_ok=True);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
 for category,rr in [('ALL',parts)]+[(k,[r for r in parts if r['figure_id'][0]==k]) for k in FAMILIES]:
  cols=4 if category=='ALL' else 2;cw=450 if category=='ALL' else 900;ch=550 if category=='ALL' else 920;canvas=Image.new('RGB',(cols*cw,math.ceil(len(rr)/cols)*ch),'#f3f5f6');pen=ImageDraw.Draw(canvas)
  for i,r in enumerate(rr):
   x=(i%cols)*cw;y=(i//cols)*ch;im=Image.open(dest/(r['figure_id']+'.jpg'));im.thumbnail((cw-24,ch-55));canvas.paste(im,(x+(cw-im.width)//2,y+48));pen.text((x+12,y+12),r['figure_id']+' / V2',font=font,fill='#233e4d')
  canvas.save(contact/(category+'.jpg'),quality=92)
 def link(p):return os.path.relpath(path(p),FIG).replace('\\','/')
 cards=[]
 for r in parts:
  fid=r['figure_id'];panels=''.join('<a href="'+link(p)+'"><img loading="lazy" src="'+link(p)+'"></a>' for p in r['output_paths'][3:] if p.endswith('.png'));links=' / '.join('<a href="'+link(p)+'">'+Path(p).suffix[1:].upper()+'</a>' for p in r['output_paths'][:3]);cards.append('<article id="'+fid+'"><h2>'+fid+' · '+html.escape(r['title'])+'</h2><img class="board" loading="lazy" src="thumbnails/'+fid+'.jpg"><p>'+links+' · <a href="'+link(r['plot_data_path'])+'">Plot data and source SHA256</a></p><p>'+html.escape(r['caption'])+'</p><details><summary>Independent panels (each also has PDF / SVG)</summary><div class="panels">'+panels+'</div></details></article>')
 aux=load(OUT/'auxiliary_manifest.json');auxhtml='<article><h2>Complete additional case boards</h2>'+''.join('<p>'+r['parent_figure']+' / case '+str(r['case_index'])+': '+' / '.join('<a href="'+link(p)+'">'+Path(p).suffix[1:].upper()+'</a>' for p in r['outputs'][:3])+'</p>' for r in aux)+'</article>'
 page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Paper figures V2</title><style>body{font:16px/1.55 system-ui;background:#edf2f4;color:#243e4c;margin:0}header,main{max-width:1350px;margin:auto;padding:25px}header{background:#173f50;color:white}article{background:white;padding:24px;margin:24px 0;border-radius:8px}h2{font-size:22px}.board{max-width:100%;max-height:1000px;display:block;margin:auto}a{color:#167198}.panels{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.panels img{width:100%}header a{color:#bfecff;margin:5px}</style><header><h1>Paper Figures V2 · 40 retained groups</h1><p>Read-only reconstruction of existing experimental evidence. Simulated thermal demand; no new inference or EnergyPlus runs.</p><nav>'+''.join('<a href="#'+fid+'">'+fid+'</a>' for fid in IDS)+'</nav></header><main><p>Compound review boards contain rasterized 3D/graph previews. Independent statistical PDF/SVG and Graphviz graph PDF/SVG retain editable vector elements. Use independent panels at publication size.</p>'+''.join(cards)+auxhtml+'<article><h2>Evidence tables</h2>'+''.join('<p>'+t['table_id']+' · '+html.escape(t['title'])+' · '+' / '.join('<a href="'+link(p)+'">'+Path(p).suffix[1:]+'</a>' for p in t['outputs'])+'</p>' for t in tt)+'</article></main></html>'
 (FIG/'index.html').write_text(page,encoding='utf-8');REPORT.mkdir(parents=True,exist_ok=True);(REPORT/'FIGURE_CAPTIONS.md').write_text('# V2 English figure captions\n\n'+'\n\n'.join('## '+r['figure_id']+' — '+r['title']+'\n\n'+r['caption']+'\n\n'+'\n'.join('- Panel '+str(i+1)+': '+s.replace('\n',' ') for i,s in enumerate(r['panel_captions'])) for r in parts),encoding='utf-8');csvfile(OUT/'V1_V2_mapping.csv',[dict(v1_id=fid,v2_id=fid if fid in IDS else None,status='redrawn' if fid in IDS else 'retired independent group',destination='figures/paper_v2/'+FAMILIES[fid[0]]+'/'+fid+'.png' if fid in IDS else OMITTED[fid][0]) for fid in sorted(IDS+list(OMITTED))])
def validate():
 from PIL import Image
 from xml.etree import ElementTree
 manifest=load(OLD/'delivery_manifest.json');assert all(sha(r['path'])==r['sha256'] for r in manifest['files']);frozen=[]
 for fp in ['configs/v4/frozen_protocol.json','configs/paper_validation/method_freeze.json','configs/paper_validation/parent_assets.json']:
  files=load(fp)['files'];assert all(sha(p)==h for p,h in files.items());frozen.append(dict(manifest=fp,files=len(files),unchanged=True))
 parts=load(OUT/'figure_manifest.json');assert {r['figure_id'] for r in parts}==set(IDS);sources={};graphs=0
 for r in parts:
  assert all(path(f).exists() and path(f).stat().st_size>100 for f in r['output_paths']);spec=load(r['plot_data_path'])
  for s in spec['sources']:assert sha(s['path'])==s['sha256'];sources[s['path']]=s['sha256']
  for p in spec['panels']:
   if p['kind']=='graph':
    from knowledge_rendering import rdf,K,U
    import networkx as nx
    from urllib.parse import quote
    gg=p['graph'];assert len({n['id'] for n in gg['nodes']})==len(gg['nodes']);assert gg['rdf_verified'] and gg['connected'];net=nx.Graph();net.add_nodes_from(n['id'] for n in gg['nodes']);net.add_edges_from((e['source'],e['target']) for e in gg['edges']);assert nx.is_connected(net);graphs+=1
    from rdflib import URIRef
    uris={n['id']:URIRef(n['full_uri']) for n in gg['nodes']};authority=rdf(str(path(gg['rdf_path'])));assert all((uris[e['source']],K[e['relation']],uris[e['target']]) in authority for e in gg['edges'])
   if p['kind']=='line':assert not ('Building (sorted ID)'==p.get('xlabel'))
 outputs=[f for r in parts for f in r['output_paths']]+[f for r in load(OUT/'auxiliary_manifest.json') for f in r['outputs']]
 for output in outputs:
  f=path(output);assert f.exists() and f.stat().st_size>100
  if f.suffix=='.png':
   with Image.open(f) as im:im.verify()
  elif f.suffix=='.svg':ElementTree.parse(f)
  elif f.suffix=='.pdf':assert f.read_bytes().startswith(b'%PDF')
 qa=load(OUT/'visual_qa.json');assert {r['figure_id'] for r in qa['groups']}==set(IDS);assert all(r['inspected'] for r in qa['groups']);assert all(r['high_resolution_inspected'] for r in qa['groups'] if r['figure_id'] in ['R01','R03','K02','K03','K07','E04','E06'])
 for r in qa['groups']:
  assert sha(r['board_path'])==r['board_sha256']
  for q in r.get('high_resolution_files',[]):assert sha(q['path'])==q['sha256']
 auxiliary=load(OUT/'auxiliary_manifest.json')
 assert {r['path'] for r in qa['auxiliary_boards']}=={r['outputs'][0] for r in auxiliary}
 for r in qa['auxiliary_boards']:assert r['inspected'] and sha(r['path'])==r['sha256']
 tables=load(OUT/'table_manifest.json')
 for r in tables:
  for s in r['source_files']:assert sha(s['path'])==s['sha256'];sources[s['path']]=s['sha256']
  assert all(path(p).exists() and path(p).stat().st_size>0 for p in r['outputs'])
 actual={rel(p) for p in FIG.rglob('*') if p.suffix in ['.png','.pdf','.svg']}
 assert actual==set(outputs),('Stale/missing formal figure files',actual^set(outputs))
 from html.parser import HTMLParser
 class Links(HTMLParser):
  def __init__(self):super().__init__();self.targets=[]
  def handle_starttag(self,tag,attrs):self.targets.extend(v for k,v in attrs if k in ['src','href'])
 links=Links();links.feed((FIG/'index.html').read_text())
 assert all((FIG/p).resolve().exists() for p in links.targets if not p.startswith(('#','http:','https:')))
 v=dict(status='passed',figure_groups=len(parts),main_independent_panels=sum(r['panel_count'] for r in parts),auxiliary_boards=len(auxiliary),auxiliary_independent_panels=sum(r['panel_count'] for r in auxiliary),figure_outputs=sum(len(r['output_paths']) for r in parts),total_formal_figure_outputs=len(outputs),tables=len(tables),source_hash_checks=len(sources),connected_RDF_panels=graphs,atlas_link_checks=len(links.targets),unchanged_V1_files=len(manifest['files']),frozen_assets=frozen,experiments_rerun=0,raw_assets_exported=False,visual_inspection_complete=True);dump(OUT/'validation.json',v);print(v)
def report():
 parts=load(OUT/'figure_manifest.json');qa=load(OUT/'visual_qa.json');v=load(OUT/'validation.json');structural=set(IDS)-set(['Q01','E03','S01','L02']);stat=[fid for fid in IDS if fid[0] in 'QESX' and fid not in ['E04','E06']];geom=[fid for fid in IDS if fid[0] in 'DRKLA' or fid in ['E04','E06','X01','X02','X04']];records=[load(OUT/'revision_parts'/(fid+'.json')) for fid in IDS];corrected=[r['figure_id'] for r in records if r['scientific_correction']]
 text='# Paper Figures V2 逐图修改报告\n\n完成日期：2026-12-02（Asia/Shanghai）。分支 `research/paper-figures-v2`；V1 来源提交 `'+PARENT+'`。\n\n完成 **40 组 V2 图、'+str(v['main_independent_panels'])+' 张主板独立子图**，另保留 '+str(v['auxiliary_independent_panels'])+' 张完整案例附板子图。所有主组及独立子图均提供 PNG/PDF/SVG。未重训练、调参、执行新推断或运行 EnergyPlus。数据、RDF、IDF、SQL、逐时流留在服务器，交付绘图代码、紧凑绘图数据、图件和报告。\n\n[HTML 图册](../../figures/paper_v2/index.html) · [总览](../../figures/paper_v2/contact_sheets/ALL.jpg) · [英文 captions](FIGURE_CAPTIONS.md) · [验证记录](../../results/paper_figures_v2/validation.json)。\n\n'
 text+='结构性重绘（'+str(len(structural))+' 组）：'+', '.join(sorted(structural))+'。\n\n统计形式改进：'+', '.join(stat)+'。\n\n工程/知识渲染改进：'+', '.join(geom)+'。\n\n科学口径修正：'+', '.join(corrected)+'。这些类别可重叠，不相加作为组数。\n\n'
 text+='关键核验：5273 c85 确实选中并在最终结构形成 5.4 m 墙，不误写成已拒绝；R3/R4 分别读取真实候选/推断状态并复核目标 Space/Adjacency 指标；公开 77/124 几何标高不能称物理楼层；2193 CCR 无重叠产生零映射，不能称原生房间零负荷；Knowledge B 为事后验证，不回写为 A 的冻结决策来源；所有热需求均为 EnergyPlus 模拟值。\n\n渲染说明：三维层、组合板中的图谱预览嵌入位图；统计及平面为矢量，独立知识图 PDF/SVG 为 Graphviz 直接生成的真矢量。剖切/楼层爆炸/共面构件独立视图仅为显示，原始几何不修改；IDF 宿主面按其实际窗多边形做显示遮罩，避免共面遮挡。大图为审阅板，论文排版应使用独立子图；未将40组预先压缩为论文主图。\n\n'
 for r in records:
  fid=r['figure_id'];q=next(q for q in qa['groups'] if q['figure_id']==fid);text+='## '+fid+'\n\n| 项目 | 实际记录 |\n| --- | --- |\n'
  vals=[('V1 problems',r['v1_problems']),('V2 modifications',r['v2_changes']),('Data checks',r['data_checks']),('Visual improvements',q['observations']),('Remaining issues',r['remaining_limits']),('Output paths','[PNG](../../'+r['outputs'][0]+') · [PDF](../../'+r['outputs'][1]+') · [SVG](../../'+r['outputs'][2]+') · [绘图数据](../../results/paper_figures_v2/plot_data/'+fid+'.json)')]
  text+='\n'.join('| '+k+' | '+str(a).replace('|',' / ').replace('\n',' ')+' |' for k,a in vals)+'\n\n'
 text+='## 取消独立图件后的证据去向\n\n| V1 图号 | V2 去向 | 实际处理 |\n| --- | --- | --- |\n'+'\n'.join('| '+k+' | '+a+' | '+b+' |' for k,(a,b) in OMITTED.items())+'\n\n原 52 组 V1 完整保留；'+str(v['unchanged_V1_files'])+' 个 V1 交付文件哈希一致。所有历史冻结清单核验通过。\n\n## 视觉检查及余留限制\n\n40组实际打开检查；R01、R03、K02、K03、K07、E04、E06另打开高分辨率独立图。逐次问题、修复和余留限制见 [视觉 QA](../../results/paper_figures_v2/visual_qa.json)。知识网络和多案例审阅板较大；三维网格近看仍可见细微抗锯齿接缝；最终论文尺寸的面板组合仍需人工编辑选择，不影响本轮40组交付。未验证的公开物理楼层、未测内存、单墙因果效应和新分布零恢复等限制保留。\n'
 (REPORT/'FIGURE_REVISION_REPORT.md').write_text(text,encoding='utf-8')
def manifest():
 roots=['scripts/paper_figures_v2','configs/paper_figures_v2','references/paper_figures_v2','results/paper_figures_v2','figures/paper_v2','reports/paper_figures_v2'];files=[]
 for root in roots:
  for p in sorted((ROOT/root).rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and 'drafts' not in p.parts and 'qa_previews' not in p.parts and p!=OUT/'delivery_manifest.json':
    if p.suffix in ['.py','.json','.md','.csv','.tex','.html','.svg','.txt']:
     data=p.read_bytes().replace(b'\r\n',b'\n')
     if p.suffix in ['.py','.md']:data=b'\n'.join(line.rstrip(b' \t') for line in data.split(b'\n'))
     p.write_bytes(data)
    files.append(dict(path=rel(p),sha256=sha(p),bytes=p.stat().st_size))
 dump(OUT/'delivery_manifest.json',dict(delivery='paper_figures_v2',source_commit=PARENT,branch='research/paper-figures-v2',date='2026-12-02',timezone='Asia/Shanghai',roots=roots,files=files,file_count=len(files),total_bytes=sum(f['bytes'] for f in files),raw_assets_remain_on_server=True,experiments_rerun=0,manifest_itself_excluded=True))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('action',choices=['tables','previews','auxiliary','auxiliary_boards','atlas','validate','report','manifest']);globals()[a.parse_args().action]()
