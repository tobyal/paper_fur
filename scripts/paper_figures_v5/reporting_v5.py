"""Concise V5 delivery reports; visual findings supplied only after actual review."""
from common import *

CHANGES={7:'四类生成建筑统一同坐标叠加与真实差异放大；歧义图标为预设参考。',8:'保留二维干预，补水平 union 核验、目标层不变和几何图例。',9:'保留五统计面板，补四个关键覆盖率及建筑均值含义。',10:'标远端/目标层高程，区分候选、支持重叠与恢复墙。',11:'压缩条件分布，保留四组配对和原95%区间，标R3−R4均值。',12:'缩小建筑定位图、统一列标题、补实际合并/分隔局部放大及网纹图例。',13:'补建筑楼层、全楼指标口径与缺失参考邻接语义。',14:'标三方法恢复—错误新增均值；保留大误差点及Clean NA。',15:'统一三机制名称及代码对应，标H3均值和重复点含义。',16:'保留c50同分数机制，补长度/共享边/真实指标和成对条件数、12栋建筑。',17:'删除过时display_faces，F1统一c44；扩大几何、压缩身份表、说明箭头不是法向。',18:'以实际K1为中心连接D1、VG1与F1/A/T/Task；扩大真实B观测、压缩两表。',19:'统一真实对象别名，Q1–Q4完整路径；明确hostedBy删除拒绝原因与恢复IDF一致性。',20:'目标楼层定位、共享界面I1、与17/18一致的对象别名；保存IDF的完整楼层及局部B1/W1。',21:'微调残差嵌图间距，完整残差和重复记录保留。',22:'图形逐字节沿用V4；图注补实际参考峰周小时索引及残差方向。',23:'补Differential cooling两尺度均值，完整三建筑/H0/H3口径不变。',24:'按展示楼层重算共享色标；移除重复零误差图，明确零覆盖网纹与完整全楼数据保留。',25:'显式A1/T1/R13、A2/T2/R14链；区分工程对应与评价映射，空间同色、四模型数据不变。',26:'扩大真实坐标嵌图，显示Observed与EGKR；完整阈值失败点保留。',27:'保留完整两基线迁移；主图仅分尺度/通道，完整16分层与工况转辅助板。',28:'压缩真实工况表、两空间误差图共用色条并明确参考方向。',29:'保留删除墙、四空间输出、真实关系与八任务，补成功EGKR完整IDF BEM及窗口定位。',30:'图形及独立面板逐字节保留V4；补16行Table 12与实际失败原因。'}

def reporting(rr,v):
    REPORT.mkdir(parents=True,exist_ok=True)
    write=lambda n,t:(REPORT/n).write_text(t.rstrip()+'\n',encoding='utf-8')
    qa=load(OUT/'visual_qa.json') if (OUT/'visual_qa.json').exists() else {'status':'pending','main':[]}
    notes={Path(r['path']).stem:r['notes'] for r in qa.get('main',[])}
    text='# Paper Figures V5 定向精修\n\n2026-12-03（Asia/Shanghai）。基于 `research/paper-figures-v4` / `'+PARENT+'`，保持现有实验、案例及统计总体。无训练、推断、参数搜索、bootstrap或EnergyPlus重跑。\n\n[图册](../../figures/paper_v5/index.html) · [Table 12](../../results/paper_figures_v5/tables/Table_12_transformation_outcomes.md)。\n\n| 图 | 实际修改 | 科学核验 | 正文候选与剩余组版建议 |\n|---|---|---|---|\n'
    for r in rr:
        n=int(r['figure_id'][-2:]);fid=r['figure_id'];msg=notes.get(fid,'视觉验收待完成')
        text+=f'| [{n}](../../figures/paper_v5/main/{fid}.pdf) | {CHANGES[n]} | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/{fid}.json)；完整队列保留 | '+('已达正文候选；' if qa['status']=='passed' else '待最终视觉验收；')+msg+' |\n'
    text+='\nFig.1–6原样引用V3；Fig.22与30逐项哈希一致复用V4。旧正向、负向案例和原始全图保持可追溯。V5继承的历史摘录仅作来源存档；当前17/18绘图入口统一c44，旧c42完整案例仍在V3/V4。\n'
    write('FIGURE_REFINEMENT_REPORT.md',text)
    write('FIGURE_CAPTIONS.md','# Paper Figures V5 — English manuscript captions\n\n'+''.join(f"## {r['figure_id']}. {r['title']}\n\n{r['caption']}\n\n" for r in rr))
    lim=v['v5_checks']['display_floor_limits']
    text=f"# 科学核验\n\n状态：{v['status']}。机器细项见 [validation.json](../../results/paper_figures_v5/validation.json)。\n\n- {v['source_hashes_checked']} 个源哈希，{v['rdf_views_checked']} 个RDF视图、{v['actual_rdf_triples_checked']} 条显示边逐条核验。\n- V1–V4交付保持不变：{v['unchanged_prior_deliveries']}。父提交全部受跟踪文件及冻结科学资产保持原哈希。\n- c44遗留字段已清除；1196真实B1/B2逆序一致；18的usedByDecision、validatedBy及C依赖均来自原RDF。A原始精确观测关联未持久化的限制不被B事后验证替代。\n- hostedBy、bounds、pairedWith以及四查询的图谱/几何别名按真实ID逐项一致。\n- 局部色标：{json.dumps(lim,ensure_ascii=False)}。展示色标按楼层计算，完整全楼数组与V4逐值一致；网纹仅零覆盖。\n- c79明确A1/T1/R13、A2/T2/R14的实际空间交叠与相同颜色。四模型原始区域值逐项相等；CCR=0来自无空间重叠，不是原生负荷为零。\n- 20/29局部边界和窗口顶点与保存IDF逐项相等；完整BEM直接读取旧IDF。\n- 全部12组空间分配守恒；C1为12栋Clean/11栋Missing，46输入；C3为3栋独立建筑。X2有效n=9/11；c50森林图328/52/46/23是成对条件，独立建筑均12。\n- 两基线各48任务：CCR 32 I→S /16 S→S，Observed 4 I→S /44 S→S；Observed四条均为zone cooling。\n- Table12：6/16模型、12/32任务成功；20任务停止于上游。1800秒运行限制与几何/拓扑转换错误分开，不记为求解器失败。\n- R04历史0.5/Paper0.6阈值板逐字节保留；S08完整ECDF、S12同一真实窗口6→4顶点且面积不变，继续引用原修正版。\n\n所有负向结果、失败原因、旧案例与全楼大误差均保留。模拟热需求不是实测运行能耗；局部墙段与整模型性能对应不构成单墙因果结论。\n"
    write('SCIENTIFIC_VALIDATION.md',text)
    text='# 实际视觉检查\n\n状态：'+qa['status']+'。仅列出实际打开查看的文件；哈希锁定最终版本。程序成功和文件存在不作为视觉通过依据。\n\n'
    for group in ['main','independent','auxiliary']:
        text+='## '+group+'\n\n| 文件 | 实际观察 | SHA256 |\n|---|---|---|\n'
        for r in qa.get(group,[]):text+=f"| [{Path(r['path']).name}](../../{r['path']}) | {r['notes']} | `{r['sha256']}` |\n"
    write('VISUAL_QA.md',text)
    write('FINAL_FIGURE_RECOMMENDATIONS.md','# 正式论文组版建议\n\nFig.7–30完整交付为Results候选，编号不变。已成熟统计图保持原设计；17–20用一致实际对象说明知识和转换，24保留局部失败，25用于可追溯对应而非因果归因。\n\n- 正文保留24组各自研究问题；版面受限时，完整B证据、查询几何、旧三局部案例及16层任务统计使用已交付辅助板。\n- Fig.12六列完整对照在180 mm宽度下阅读；局部细节可使用独立子图。Fig.20较高，期刊组版可把完整IDF装配细节独立跨栏，不能更改实际步骤顺序。\n- Fig.25明确工程身份与几何评价两类关系，必须保留Observed与CCR零交叠解释，以及旧1196混合结果。\n- 正式论文优先采用 [Table12](../../results/paper_figures_v5/tables/Table_12_transformation_outcomes.md)；Fig.30仍完整提供并保持V4哈希。不要将上游未执行任务改写为EnergyPlus失败。\n- 图注最终可按期刊字数压缩，但楼层、分母、时序、单位、事后核验和非因果限制应保留。\n')
    dump(OUT/'figure_manifest.json',[{k:v for k,v in r.items() if k not in ['panels','rendered_text_audit','display_identity_mapping']} for r in rr]);csvfile(OUT/'figure_manifest.csv',[dict(figure_id=r['figure_id'],panels=len(r['panels']),width_mm=r['width_mm'],height_mm=r['height_mm'],reuse_exact_v4=r.get('reuse_exact_v4',False)) for r in rr])
