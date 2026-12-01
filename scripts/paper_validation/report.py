"""Chinese, evidence-linked reports generated from measured compact results."""
import collections,datetime
from common import ROOT,load,dump,sha256
from analyze import mean,paired

C=ROOT/'results/paper_validation/compact'
OUT=ROOT/'reports/paper_validation'

def f(x,d=4):
    if x is None:return 'NA'
    if isinstance(x,bool):return '是' if x else '否'
    if isinstance(x,float):return f'{x:.{d}f}'
    return str(x).replace('|',' / ').replace('\n',' ')

def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(f(x) for x in row)+' |' for row in rows])+'\n'

def link(path,label=None):return f'[{label or path}](../../{path})'
def ci(r):return f"{f(r['mean'])} [{f(r['ci95'][0])}, {f(r['ci95'][1])}]" if r.get('ci95') else 'NA'
def write(name,text):
    OUT.mkdir(parents=True,exist_ok=True);(OUT/(name+'.md')).write_text(text.strip()+'\n',encoding='utf-8')

def domains(s):
    jobs=load(ROOT/'configs/paper_validation/independent_inputs.json');rs=load(C/'e1_independent_cases.json');p=[r for r in rs if r['method']=='Paper-RAEK'];rows=[]
    for mechanism,condition in sorted({(r['mechanism'],r['condition']) for r in p}):
        rr=[r for r in p if (r['mechanism'],r['condition'])==(mechanism,condition)];n=collections.Counter(r['target_domain'] for r in rr);rows.append([mechanism,condition,len(rr),*[n[k] for k in ['A','B','C','Excluded']]])
    selection=load(ROOT/'configs/paper_validation/public_case_selection.json');freeze=load(ROOT/'configs/paper_validation/method_freeze.json');inventory=load(ROOT/'results/paper_validation/new_building_inventory.json')
    write('APPLICABILITY_DOMAIN',f"""
# 适用域与数据边界

本轮验证部分工程信息仍具有冗余的单表面、楼层化 B-rep 设计模型，主要处理局部内部隔墙缺失。A/B/C 是推断前观测信息分组，不是重建成功等级。Domain B 是主要研究问题；属于 B 不保证当前候选生成器或分类器能够恢复结构。

## 冻结的可观测定义

楼层空间域来自观测水平面和标高。面积小于 1 m²、无效空间域或不可识别楼层为 Excluded。其余楼层按以下顺序判定：

1. A：内部水平接缝长度 / 楼面面积 ≥ 0.015 m⁻¹，且接缝被已有观测墙线覆盖的比例 ≥ 0.25。
2. B：未满足 A，且至少 20% 的当前候选获得跨层、连接或开口任一适用支持 ≥ 0.5。
3. C：其余可识别空间域。C 表示当前支持不足，不证明不存在缺失墙。

规则只读观测几何、候选及适用证据；不读取参考覆盖、缺陷标签或最终 F1。代码：{link('src/fur_paper/applicability_domain.py')}。这些阈值是事前固定的研究规则，没有外部行业效度证明。水平证据访问被关闭时，观测接缝仍可能存在；因此 access 条件的物理信息域与允许使用的信息集合分别记录，不能混为一谈。

## 新受控建筑

冻结时间（UTC）：`{freeze['created_utc']}`；冻结文件数 {len(freeze['files'])}。冻结后生成 12 栋三层建筑，种子 9201001 + 103 × 建筑序号，内部缺失比例 30%，目标层为第二层。00–03 为重复网格，04–07 为重复走廊，08–09 为局部变化走廊，10–11 为弱重复网格。每栋 9 种信息干预和 1 个完整保护输入，共 {len(jobs)} 个输入。生成前后哈希链见 {link('configs/paper_validation/method_freeze.json')}、{link('results/paper_validation/new_building_inventory.json')}。

新几何与 {inventory['previous_unique_checked']} 个历史唯一源几何进行精确内容去重，12 栋均未重复。此检查排除精确重复，不证明与历史生成机制统计独立。原作者开发模型典型尺度较大（开发样本平面宽度中位数 95.4 m、楼层数中位数 7）；本轮控制模型宽 25–42 m、深 19–28 m、三层。它们是新随机实例及机制迁移测试，不能直接当作大型真实建筑泛化证据。

下表按 Paper-RAEK 的目标楼层统计，所有预定输入保留：

{table(['干预','条件','计划','A','B','C','排除'],rows)}

逐输入域、几何分母、失败和建筑类型见 {link('results/paper_validation/compact/e1_independent_cases.csv')}。分组结果见 {link('results/paper_validation/compact/e1_independent_subgroups.csv')}。未按失败结果将任何输入改划为 C。

## 已接触数据与参考审计

44 栋原开发建筑及 13 栋验证建筑用于模型比较；历史测试、BSP、V6 走廊和可辨识性案例均为已接触材料。开发 E1/E2/E3 使用两个原作者建筑和两个既有走廊；E4 限于这四个案例。两项重叠空间参考 `2455_35_63_443_420`、`3024_17_33_78_228` 不能用于空间/拓扑准确率，墙体评价与参考空间有效性分别记录，见 {link('results/paper_validation/compact/reference_audit.json')}。验证效用只对可用指标取均值，不能将缺失参考当成成功。

公开 15 个编号案例全部先审计，事前按合格案例面数的复杂度分位选择 `{', '.join(selection['selected'])}`。未选择的合格案例和不入域原因均保留；作者提供的转换输出不是独立真值，公开应用不计算重建准确率。详见 [真实建筑应用报告](REAL_BUILDING_VALIDATION.md)。

适用域目前不是可靠性证书，仍依赖候选生成及观测支持覆盖；完全没有间接证据、自由曲面、厚墙双表面、无法确定外围护与空间域的模型不属于本轮核心范围。
""")

def integration(s):
    choice=load(C/'model_selection.json');models=choice['models'];selected=load(ROOT/'configs/paper_validation/evidence_model.json');freeze=load(ROOT/'configs/paper_validation/method_freeze.json')
    denominators={k:sum(r[k] is not None for r in choice['selected']['building_rows']) for k in choice['selected']['metrics']}
    rows=[[r['model'],r['guard'],r['utility'],r['metrics']['missing_recovery'],r['metrics']['separation_recovery'],r['metrics']['space_f1'],r['metrics']['false_added_wall_m2'],r['metrics']['clean_space_f1']] for r in models]
    write('METHOD_INTEGRATION',f"""
# Paper-RAEK 方法集成与复现

本轮是既有机制的实际集成验证，基础提交 `{freeze['parent_commit']}`，分支 `research/paper-validation`。没有训练新分类器，没有拼接历史版本的最高指标。旧源码与配置 273 个文件逐项校验，所有新增实现隔离在 `src/fur_paper`、`scripts/paper_validation` 和同名配置/结果目录。

## 实际执行链

观测几何 → V3 规范化与 V5.1 Cell 初始空间 → 按来源许可生成候选并统一节点化 → V6 来源、条件和支持几何 → 既有证据模型 → 观测候选闭合产生 KnowledgeGoal → 支持/冲突和实际分隔验收 → V5.1 规范共享界面 → RDF 工程实体 → IDF → 实际 EnergyPlus。

初始 Cell 只使用观测墙，避免先由 CCR 水平分片推断空间再暗中将其当成已观测墙。Paper-RAEK 主重建线路查询全部许可证据；预算自适应查询在 E2 独立机制实验中执行，不能把主线路描述为已经按 E2 策略节省查询。

{table(['模块','继承与本轮改动','实现入口'],[
['候选/观测','V3/V4 多源候选与 V5.1 Cell；来源开关在原始候选产生前生效',link('src/fur_paper/paper_pipeline.py')],
['特征协议','原 V3/V4 特征方程在共同 Cell 上下文重算；V6 协议单列',link('src/fur_paper/feature_protocols.py')],
['证据与来源','继承 V6 EvidenceContext/EvidenceGraph，内容来源去重，条件决定适用性',link('src/fur_v6/evidence_semantics.py')],
['知识目标','观测 Cell 候选闭合，AND 结构要求与 OR 查询路径；真实几何分隔验收',link('src/fur_paper/minimal_support.py')],
['可执行依赖','继承 V5.1 Reasoner.ready/execute/run，回调执行真实几何证据查询',link('src/fur_v5_1/dependency_reasoner.py')],
['知识更新','RDF 失效传播、来源历史和断言更新；同/邻层保守候选范围；重新装配',link('src/fur_paper/dependency_update.py')],
['拓扑补充','已有 Cell 闭合组在相同合格候选与预算中作排序对照',link('src/fur_paper/topological_criticality.py')],
['BEM 与数值','V5.1 assemble、V3 公共导出与相同理想负荷/天气；真实求解',link('scripts/paper_validation/simulation.py')]
])}

## 已有模型的共同基础比较

57 栋 × 3 种输入 × 7 个既有评分协议 × 是否支持守卫 = 2,394 条开发/验证记录。44 栋开发，13 栋验证；guarded 集成在验证集上选择。效用为缺失恢复、分隔恢复、Space F1、Adjacency F1 的可用均值，减去 `0.1*tanh(false_m²/100) + 0.2*(1-cleanSpace) + 0.1*tanh(cleanFalse_m²/100)`。这不是单独优化 Brier 分数。

{table(['模型','支持守卫','验证效用','缺失恢复','分隔恢复','Space F1','错误新增 m²','完整 Space F1'],rows)}

最终采用既有 **Original-domain-V6**，分类阈值 `{selected['threshold']}`，适用支持至少 0.5，冲突比例至多 0.02。原模型文件为 `configs/v6/model_families/Original-domain.json`，本轮副本见 {link('configs/paper_validation/evidence_model.json')}。模型权重和阈值没有在新测试上重调。所选模型开发阶段仍存在完整输入错误新增结构，不宣称完整保护完美。

这里的“原始 V3/V4”指原始**特征方程**；初始空间、节点化候选和工程装配已统一，属于机制适配对照，不是完整原管线数值复现。CCR-Full 调用保留的官方 CCR 实现，在公共导出基础上评价，访问关闭水平证据时对其输入作相应投影。CCR 不显式输出本轮物理墙候选，候选覆盖标为 NA；空间恢复和物理墙恢复分别解释。

本节模型选择统计对应验证建筑的全楼评价；E1 的信息干预则以固定目标楼层为主要分母，缺陷构造和几何尺度也不同。不能将两个表的数值下降全部归因于单一模块，具体新 R3 拒绝原因由存储候选及冻结模型分解另行分析。

选择阶段的入域条件是“楼内至少出现一个 A/B 层”，然后评价全楼，并非把所有评价楼层都限定为 A/B。非完整输入的选择统计同时要求参考空间有效；因此无效空间参考案例的墙体原始指标虽然保留在逐行 CSV，也未混入该选择效用。所选模型各项实际建筑分母为 `{denominators}`，不能将表中所有指标都解释为 13 栋完整有效评价。

## 冻结、修订与执行记录

冻结前修正过 E2 字典调度、自动目标受目标层限制，以及 E3 只比较几何而未检查当前知识状态的问题。最终 E2 使用真实继承执行器，自动目标遍历所有观测楼层；E3 同时比较物理几何、空间、边界、知识状态与 IDF。旧草稿及失败记录位于服务器 `experiments/paper_validation/revisions/`，未删除或计入正式测试。最终 13 项控制检查、112 个开发查询策略等价检查和 24 次开发更新检查通过后才冻结。运行后的统计/报告/绘图脚本不属于科学选择冻结，科学源码与配置的哈希必须保持不变。

**冻结后的 E6 运行调度修订单独披露。** public_10 的逐候选跨层查询存在大量重复计算。最初尝试提前执行原有空支持返回条件，259 次查询逐记录、逐顺序相等（其中大案例抽查 7 个索引），但串行耗时仍长；该未完成尝试和原始 849.82 秒准备结果均保留。最终执行改为 16 个独立进程调用**未经修改的冻结 EvidenceContext.evidence**，按完整观测、楼层上下文及有方向候选几何建立精确缓存，供相同输入的域判定与评分复用。缓存返回深拷贝，语义条件、记录顺序、模型和装配规则均不变，并以固定候选重新串行计算核验缓存身份。

E1–E5 及其他公开案例没有改动。public_10 属于公开应用上的执行调度修订，不能将其耗时当作原串行实现的基准。最终调度、源码哈希、实际查询批次、命中数及旧尝试见 {link('configs/paper_validation/public_parallel_revision.json')}、{link('scripts/paper_validation/public_parallel.py')}、{link('results/paper_validation/delivery_audit.json')}；前一短路尝试的检查仍保留在 {link('configs/paper_validation/public_runtime_revision.json')}，不当作最终查询实现。

没有使用参考墙直接创建所有推断目标。参考只在 `scripts/paper_validation` 的受控缺陷、评估及明确标注的指定真目标/直接观测控制中读取。E5 Reference 和声明的 Open/Partitioned 物理情景只进入评估与仿真。

## 可重复入口

在服务器工作目录及已有 V1–V6 固定依赖/数据上运行，Python 为 `.venv_v2/bin/python`。新环境须先按仓库原有安装说明获取固定数据与依赖；Git 不包含原始 `.geo`、RDF、SQL。具体环境版本和天气/引擎哈希见 {link('results/paper_validation/delivery_audit.json')}。

```bash
# 以下命令均在 /mnt/sda/ubuntu/lkx/papers/paper_fur
.venv_v2/bin/python scripts/paper_validation/e1.py --cohort independent --workers 16
.venv_v2/bin/python scripts/paper_validation/e2.py --cohort independent --workers 8
.venv_v2/bin/python scripts/paper_validation/e3.py --cohort independent --workers 12
.venv_v2/bin/python scripts/paper_validation/engineering_models.py --workers 6
.venv_v2/bin/python scripts/paper_validation/engineering_models.py --public --workers 4
.venv_v2/bin/python scripts/paper_validation/energy.py --workers 16
.venv_v2/bin/python scripts/paper_validation/analyze.py
.venv_v2/bin/python scripts/paper_validation/qualitative.py
.venv_v2/bin/python scripts/paper_validation/verify_delivery.py
.venv_v2/bin/python scripts/paper_validation/report.py
```

开发入口为 `assets.py`、`development.py`、`information_data.py --cohort development`、E1–E4 及 `control_checks.py`；`freeze.py` 只允许首次冻结且检查独立输入尚不存在。正式新数据由冻结后的 `information_data.py --cohort independent` 生成。上述模型生成命令描述首次执行顺序，应在隔离的新实验工作副本中使用，不能覆盖本次正式模型。E1/E2/E3 与 energy 会跳过已有相应记录，`engineering_models.py` 则会重新写入模型。public_10 的服务器续跑使用已核验的原始 prepared 缓存和 `public_parallel.py`，记录了单独的运行修订；该脚本需要服务器保留的准备产物，冷启动可以使用上述原冻结串行路径。缓存执行不能解释为新的测量；`assets.py` 只允许基础提交的首次资产审计，克隆已交付分支时使用现有冻结清单，不重复覆盖它。

本机使用 `scripts/remote.ps1`，延用端口 17891 的现有反向代理；不新建重复 SSH 转发。仅同步关键代码、配置、紧凑结果、实际几何图和八份报告。
""")

def information(s):
    x=s['e1_independent'];dev=s['e1_development'];gs=x['groups'];effects=x['effects']
    rows=[[r['mechanism'],r['condition'],r['method'],r['successful'],r['candidate_coverage_global'],r['missing_recovery'],r['separation_recovery'],r['false_added_wall_m2'],r['space_f1'],r['adjacency_f1']] for r in gs if r['mechanism']!='protection']
    erows=[[r['mechanism'],r['contrast'],r['metric'],r['buildings'],ci(r)] for r in effects if r['method']=='Paper-RAEK' and r['metric'] in ['missing_recovery','separation_recovery','space_f1']]
    sub=[[r['group'],r['planned'],r['missing_recovery'],r['false_added_wall_m2'],r['space_f1']] for r in x['subgroups'] if r['grouping']=='building_family' and r['mechanism']=='actual' and r['condition']=='R3' and r['method']=='Paper-RAEK']
    clean=[[r['method'],r['planned'],r['successful'],r['false_added_wall_m2'],r['space_f1'],r['adjacency_f1']] for r in gs if r['mechanism']=='protection']
    contrast=next(r for r in effects if r['method']=='Paper-RAEK' and r['mechanism']=='actual' and r['contrast']=='cross_given_no_horizontal' and r['metric']=='missing_recovery')
    diagnostics=[r for r in load(C/'frozen_score_diagnostics.json') if r['cohort']=='independent' and r['condition']=='R3'];scoretable=[[r['case_id'],r['true_candidate_pieces'],r['probability_max'],r['above_model_threshold'],r['applicable_support_pass'],r['selected_true_pieces']] for r in diagnostics]
    write('INFORMATION_RECOVERABILITY',f"""
# E1：工程信息冗余、替代与可恢复性

新建筑正式计划 {x['records']} 条方法记录，成功产出 {x['successful']} 条；开发诊断 {dev['records']} 条，产出 {dev['successful']} 条。独立建筑中，Paper-RAEK 的真实几何 R3−R4 缺失墙恢复差为 **{ci(contrast)}**（建筑配对 95% bootstrap 区间）。判断依据是实测条件差，不能从“存在跨层证据”直接推导“端到端可恢复”。

## 干预与评价

实际观测干预 actual 改变水平面分片表达或撤去其他层内部不透明墙；目标层、外围护与水平覆盖保持。access 保留同一观测字节，候选生成、特征、假设评分和恢复操作同时受来源许可控制。FixedPool-Paper 另用全来源共同候选，仅测试条件判别，不能与来源关闭后的端到端候选覆盖混淆。

R1=H+X，R2=H，R3=X，R4=无 H/X；连接与开口许可保留。Arbitrary 是事前随机分片，不根据预测生成。合并/随机分片按标高与法向分别处理，实际审计覆盖差、重叠和无退化约束。图：{link('figures/paper_validation/horizontal_expression.png','三种实际水平面表达')}。

缺失墙分母由固定被删除面和剩余原始物理墙确定，剔除原本重复面仍留下的墙，不随规范化、候选或当前空间域缩小。分别保留全目标缺失墙面积及当前域内面积。零分母是 NA。分隔恢复须实际重建物理墙且墙两侧点属于不同空间；因此 CCR 的轮廓恢复可改善 Space F1，而物理墙恢复仍为零。Space/Adjacency 评价目标层，历史辅助 Wall F1 是全楼指标，不用于隔离跨层干预。

## 全部条件结果

以下为建筑宏平均；每条件预定 12 栋，失败未排除。候选覆盖 CCR 为 NA；所有比例取 0–1。

{table(['干预','条件','方法','产出数','候选覆盖','缺失恢复','分隔恢复','错误新增 m²','Space F1','Adj F1'],rows)}

## 条件贡献与统计

每栋建筑内配对；同栋的全部干预不会当作独立样本。bootstrap 5,000 次，种子 9251。少量、人工控制的建筑给出的区间只描述本样本，不是外部真实建筑泛化保证。未进行多重比较校正，效应与区间按探索性机制证据解释。

{table(['干预','条件差','指标','建筑数','均值 [95% CI]'],erows)}

R1−R2 为已有 H 时 X 的贡献，R3−R4 为无 H 时 X 的贡献；交互项为 R1−R2−R3+R4。正负交互本身不是普适的冗余/冲突定理，须结合实际候选及正确恢复。Paper 与各基线的建筑配对差值、标准差、区间和逐栋值完整保存在 {link('results/paper_validation/compact/e1_independent_summary.json')}。

## 建筑类型与完整保护

事前固定的 actual R3 分组：

{table(['生成类型','建筑数','Paper 缺失恢复','错误新增 m²','Space F1'],sub)}

完整输入保护：

{table(['方法','计划','产出','错误新增 m²','Space F1','Adj F1'],clean)}

开发阶段两个原作者样本在无水平分片时有跨层恢复增益；两个既有走廊端到端没有改善。新建筑结果独立列出，不用已接触正例替代新测试。定性图固定选择第一原作者开发案例与第一新案例，无论结果正负：{link('figures/paper_validation/substitution_development.png','开发案例')}、{link('figures/paper_validation/substitution_independent.png','新案例')}。

已支持的局部固定候选不一定由当前来源受限生成器产生；产生候选也不保证通过现有分类器及闭合分隔要求。人工接缝若导致错误新增墙，按错误面积原样保留。Domain B 只是观测替代支持条件，不能事后改为“成功域”。本轮更适合呈现来源条件、候选召回、判别和空间构造之间的分离，而不是声称统一方法全面优于 V4。

## 新建筑 R3 零恢复的具体原因

本轮 actual R3 的缺失候选覆盖宏平均为 1.0，Paper 恢复率为 0。逐存储候选诊断如下（真候选定义为参考墙覆盖 ≥0.9，仅在评价侧使用）：

{table(['建筑','真候选片段','最大概率','概率≥0.6','适用支持≥0.5','最终选中真片段'],scoretable)}

00–09 的真候选没有一个达到冻结分类阈值；10–11 少量高分真候选未同时满足支持守卫。因而本组主要瓶颈是既有模型判别，弱重复边界另有支持覆盖不足，不能归咎于候选完全缺失，也不能将 RDF 表达本身视为失败原因。

对存储特征直接分解已有线性 logit，R3 真候选平均负贡献包括 opening_support −4.229、dual_seam −3.935、endpoint_support −2.772、potential_split −2.081、log_length −1.789；正贡献如 repetition +0.533 不足以抵消。这些是**标准化后特征相对于训练均值的数值贡献**，不是因果效应；水平两单通道在零值时也给正贡献，必须连同 dual_seam 一起解释。现有模型从原作者候选分布迁移到共同 Cell 与新网格/走廊时的特征分布偏移，与该拒绝模式一致，尚未通过独立因果实验确定各因素贡献。完整分解见 {link('results/paper_validation/compact/frozen_score_diagnostics.json')}。本轮没有据此重调模型或重选测试案例。

复核：{link('scripts/paper_validation/e1.py')}、{link('scripts/paper_validation/evaluate.py')}、{link('results/paper_validation/compact/e1_independent_cases.csv')}。完整中间几何在服务器 `experiments/paper_validation/e1/`。
""")

def executable(s):
    x=s['e2_independent'];goals=load(C/'e2_independent_goals.json');policies=load(C/'e2_independent_acquisition.json');auto=[r for r in goals if r['scope']=='automatic'];sup=[r for r in goals if r['scope']!='automatic']
    rows=[[r['scope'],r['label'],r['budget'],r['goals'],r['correct_recovery'],r['false_acceptance'],r['actual_operations'],r['candidate_geometry_queries'],r['seconds']] for r in x['summaries']]
    deduprows=[[r['scope'],r['label'],r['budget'],r['unique_goals'],r['correct_recovery'],r['false_acceptance'],r['actual_operations']] for r in x['deduplicated_policy_summaries']]
    support=[[g['case_id'],g['scope'],g['goal_id'],g['goal_geometrically_true'],str(g['minimal_support_sets']),len(g['nonmonotonic_transitions'])] for g in goals if g['minimal_support_sets']]
    update=[]
    for cohort in ['development','independent']:
        for r in s['e3_'+cohort]['groups']:update.append([cohort,r['event'],r['planned'],r['geometry_equal'],r['knowledge_states_equal'],r['idf_equal'],r['full_recomputed'],r['incremental_recomputed'],r['full_evidence_seconds'],r['incremental_evidence_seconds'],r['kg_management_seconds'],r['shared_preprocessing_seconds'],r['incremental_assembly_seconds']])
    e4=load(C/'e4_diagnostics.json');pairrows=[[r['pairing']['case_id'],r['pairing']['status'],r['pairing'].get('relative_area_difference'),r['pairing'].get('count_effect_difference'),r['pairing'].get('area_effect_difference_m2')] for r in e4];all4=[v for r in e4 for v in r.get('results',[])];priority=[]
    for name in sorted({r['strategy'] for r in all4}):
        rr=[r for r in all4 if r['strategy']==name];priority.append([name,len(rr),sum(r['status']=='ok' for r in rr),*[mean(r.get('metrics',{}).get(k) for r in rr) for k in ['separation_recovery','merged_prediction_spaces','adjacency_f1','false_added_wall_m2']]])
    write('EXECUTABLE_KNOWLEDGE_REASONING',f"""
# E2–E4：可执行知识依赖、更新与拓扑诊断

本轮真实执行 RDF 依赖操作并重算工程结构；没有观察到 RDF 相对等价 Flat 目标策略的独立准确率优势。更新一致性是主要可验证结果，查询策略及时间优势按实测限定。

## E2-A：规则相对的最小支持集合

12 栋新建筑产生 {len(auto)} 条自动目标记录（其中参考评价为真 {sum(g['goal_geometrically_true'] for g in auto)} 条），另外 {len(sup)} 条评价侧指定真目标记录。自动目标由**所有观测楼层**的 Cell 候选闭合产生，每栋最多三个，按片段数和稳定 ID 选择；没有读取缺陷楼层。指定真目标独立单列，不能算自动定位成功。闭合组可能重复同一几何目标，自动记录按建筑+目标 ID 去重后为 {x['unique_goals_by_scope']['automatic']} 个；冻结实现没有事后替换重复目标。

每个目标枚举 H/X/Connection/Opening 全部 16 个子集，共 {len(goals)*16} 个目标-证据组合，固定候选与 H0/H_split 竞争。验收同时检查模型阈值、适用支持、冲突、实际 Cell 分隔与无辅助切割。{x['goals_with_support_sets']} 个目标记录有支持集合，{x['multiple_minimal_sets']} 个有多个最小集合，{x['nonmonotonic_goals']} 个出现增加证据后失去验收的非单调转换。自动与指定控制可能涉及同一几何目标；按建筑+目标 ID 去重为 {x['unique_goals']} 个目标，其中 {x['unique_supported_goals']} 个有支持集合，不能将重复控制累计为更多独立目标。

{table(['建筑','目标来源','目标 ID','参考为真','全部最小集合','非单调转换数'],support)}

最小集合相对于当前候选、模型和验收规则，不是墙体物理存在的逻辑证明；没有支持集合也不证明结构不可恢复。当前全证据评分会将部分支持后的目标拒绝，来源越多不必越好。参考正确性只作评价，不能进入执行器。开发与独立结果、完整 16 子集和非单调转换分别保留在 {link('results/paper_validation/compact/e2_independent_subsets.csv')} 与 {link('results/paper_validation/compact/e2_independent_goals.json')}。

这里的非单调结果来自冻结分类器的来源特征置零/恢复、既有权重及支持验收的共同作用，不能自动解释为新观测构成物理冲突。所选模型的部分结构支持特征有负系数；依赖策略较早停在通过子集，可能避开后续负分。它验证了当前计算规则的行为，没有证明“少看证据”普遍更正确。

## E2-B：实际查询执行

KnowledgeGoal 对候选 WallAssertion 和 realized geometry 是 AND；候选的可用证据获取路径是 OR。继承 V5.1 `Reasoner.ready/execute/run` 检查前提、记录执行节点并调用几何操作；Dependency-guided 根据尚未满足的 RDF 前提及候选来源目录选择下一操作。Flat 直接用相同来源目录排序。四策略共享初始状态、操作库、验收和预算。

{table(['目标来源','策略','预算','目标数','正确恢复率','错误接受率','操作数','候选几何查询数','总秒/目标'],rows)}

上表保留预定执行记录并先按建筑内平均，再跨建筑平均。重复闭合目标会影响建筑内权重；以下补充按各来源内部的建筑+目标 ID 去重后的结果敏感性，未重跑推断。重复记录的验收、正确性和操作计数已核对一致。它与原计划统计分开，不将重复执行当作更多独立知识目标。

{table(['目标来源','策略','预算','去重目标','正确恢复率','错误接受率','操作数'],deduprows)}

统计先在建筑内平均目标，再跨建筑平均。Full-Evidence 在预算 2 时是明确标注的截断对照，只有预算 4 查询全部来源。提前完成时目标策略停止，但在非单调模型下停止可能避免后续分数下降；这是当前操作/验收规则的结果，不是充分证据的理论上界。所有目标中重复执行总数为 {sum(p['repeated_operations'] for p in policies)}，执行器失败数为 {sum(len(p['executor_failures']) for p in policies)}。

实际总耗时包括 EvidenceContext 初始化；几何查询数按候选×证据族计，不用 RDF 查询条数代替成本。共同候选和来源目录已计算，不将这部分当作免费端到端加速。配对差及区间见 {link('results/paper_validation/compact/e2_independent_summary.json')}，自动目标与指定真目标分别分析。固定池机制的局部成功不能替代 E1 的端到端恢复结论。

具体实现会重新查询来源的支持几何并写入 RDF，但旧分类器的来源特征值从共同 prepared 缓存按访问许可解封；不是每次从零生成全部分类特征。因此本实验属于固定候选/共同缓存上的证据访问与验收机制控制，查询次数减少不表示已经节省整个预处理阶段。

## E3：真实知识更新及严格 Flat 对照

四个已接触案例和事前指定前四个新建筑，各六个独立事件。Add H/X 是访问变化，Invalidate 是适用条件失效；Remove Observation 和 Add Direct Wall 是真实物理观测编辑；Duplicate 是同一来源重复提交。直接墙控制由评价侧选择真实候选，明确是指定获取事件。每事件从共同初态开始，未宣称覆盖任意长事件历史。

Flat 重新计算证据后执行与 KG 相同的结构重新选择和工程装配，补齐 V6 旧控制。所有正式事件比较几何、空间、边界、当前知识状态、实际 IDF、未受影响层和概率。旧来源失效及历史依赖保留在 RDF；新来源实际进入判别。

{table(['数据','事件','计划','几何一致','知识一致','IDF一致','全量候选','更新候选','全量证据秒','更新证据秒','图管理秒¹','共享预处理秒','更新装配秒'],update)}

¹ 图管理耗时是更新证据总耗时的一部分，不能重复相加。完整成本还包括两类物理编辑的全楼特征/初始 Cell 刷新，以及**每种方法都执行的全楼规范工程装配**。增量候选范围由同/邻层保守范围限定，图关系传播失效并更新依赖对象，尚不是纯图查询得到的最小空间影响集合。新小建筑除重复事件外通常全部候选均受影响，重复事件虽省去候选重查仍需图上下文与装配。实测更慢不能包装成加速；一致性也不代表重建结构一定正确。

新三层建筑的两类物理编辑采用目标层及相邻层范围后覆盖全楼，没有剩余未受影响层可检验；这些记录的 `unaffected_floors_preserved=True` 是空集合上的约定，不能当作额外保持证据。变化候选数为零时 recall=1 同样是记录约定，尤其不能用重复事件证明非空变化定位率。紧凑记录同时保留 `unaffected_floors_checked` 与 `changed_candidates_count`，应结合实际非零分母解释。

来源链覆盖 Observation/Evidence → WallAssertion → FloorHypothesis/Goal → ArchitecturalSpace → EngineeringSpace/SharedInterface/Boundary → EngineeringModel。准确率归参考评价，来源完整性归关系审计，二者不同。逐事件状态、计数、哈希、成本见 {link('results/paper_validation/compact/e3_independent_cases.json')}；真实编辑图见 {link('figures/paper_validation/actual_dependency_update.png')}。

## E4：降低为补充诊断

四栋既有建筑，每栋最多检查 18 个单墙删除，并在面积相差 ≤15% 中由评价侧选取影响差最大的配对。完整拓扑只用于缺陷构造，不进入实际优先级。

{table(['建筑','配对状态','相对缺失面积差','合并数量差','最大受影响空间面积差 m²'],pairrows)}

本样本所有配对的**空间合并数量差均为零**，只能支持相似缺失量可能影响不同空间范围，不能写成合并数量显著不同。四种优先级共享相同合格候选、模型、支持/冲突约束及每层 25% 候选预算：

{table(['优先级','计划','产出','完整分隔恢复','错误合并数','Adj F1','错误新增 m²'],priority)}

无新优化器。四种优先级本次的分隔恢复、合并数量、邻接和误增面积宏平均完全相同，没有观察到拓扑优先级的独立收益；本轮将其保留为补充诊断。完整配对、方法痕迹和失败见 {link('results/paper_validation/compact/e4_diagnostics.json')}。
""")

def tasks(s):
    x=s['tasks'];ex=load(C/'energy_execution.json');comp=load(C/'task_sufficiency_cases.json');thermal=load(ROOT/'configs/paper_validation/protocol.json')['thermal'];rows=[]
    for r in comp:
        if r['option']!='Base' or r['role']==r['reference_role']:continue
        h=r.get('metrics',{}).get('heating',{});c=r.get('metrics',{}).get('cooling',{});sh=r.get('sufficiency',{}).get('heating',{});sc=r.get('sufficiency',{}).get('cooling',{})
        rows.append([r['case_id'],r['role'],r['reference_role'],r['regime'],r['status'],h.get('building_relative_error'),h.get('crosswalk_annual_zone_nmae'),c.get('building_relative_error'),c.get('crosswalk_annual_zone_nmae'),str(sh.get('building_sufficient'))+'/'+str(sh.get('zone_sufficient')),str(sc.get('building_sufficient'))+'/'+str(sc.get('zone_sufficient'))])
    measured=[r for r in comp if r['option']=='Base' and r['role']!=r['reference_role'] and r['status']=='ok'];thresholds=[]
    for channel in ['heating','cooling']:
        for level,values in [('building',[.01,.02,.05,.10]),('zone',[.05,.10,.20,.30])]:
            for t in values:
                vv=[r['sufficiency'][channel][level+'_sensitivity'][str(t)] for r in measured];thresholds.append([channel,level,t,sum(v is True for v in vv),sum(v is not None for v in vv)])
    false_sufficient={ch:sum(r['sufficiency'][ch]['building_sufficient'] is True and r['sufficiency'][ch]['zone_sufficient'] is False for r in measured) for ch in ['heating','cooling']}
    peak=[]
    for r in x['groups']:
        if r['role']==r['reference_role']:continue
        for ch in ['heating','cooling']:peak.append([r['study'],r['role'],r['reference_role'],r['regime'],ch,r[ch]['pairs'],r[ch]['crosswalk_hourly_zone_rmse_kwh'],r[ch]['crosswalk_peak_zone_mae_kw']])
    dr=[]
    for case,regime in sorted({(r['case_id'],r['regime']) for r in x['design']}):
        rr=[r for r in x['design'] if r['case_id']==case and r['regime']==regime];dr.append([case,regime,'; '.join(r['role']+': '+r.get('preferred',r['status']) for r in rr)])
    ranges=[[r['case_id'],r['regime'],r['hypothesis_memberships'],r['unique_thermal_geometries'],r['range_kwh'],r['common_zone_spans']['heating']['normalized_by_reference_annual'],r['common_zone_spans']['cooling']['normalized_by_reference_annual'],r['reference_inside_finite_range']] for r in x['finite_ranges']]
    counts=[]
    for study in ['E5A','E5B','E6']:
        rr=[r for r in ex if r['study']==study];counts.append([study,len(rr),sum(r['status']=='ok' for r in rr),sum(r['status']=='conversion_failed' for r in rr),sum(r['status']=='solver_failed' for r in rr),sum(r['solver_status']!='not_run' and not r['cache_hit'] for r in rr),sum(r['cache_hit'] for r in rr)])
    pairedrows=[[r['study'],r['regime'],r['contrast'],r['channel'],r['metric'],r['buildings'],ci(r)] for r in x['paired_task_effects'] if r['metric'] in ['building_relative_error','crosswalk_annual_zone_nmae'] and (r['regime'].startswith('paired') or r['contrast']=='Reconstructed minus Observed-Partial')]
    write('TASK_SUFFICIENCY',f"""
# E5：工程任务充分性与结构歧义

全部 E5/E6 计划 {x['planned']} 个任务，实际成功 {x['success']}；新求解 {x['new_solver_executions']} 次，精确缓存复用 {x['exact_cache_reuses']} 次。E5 使用四栋事前指定新建筑（00、04、08、10）及两栋已接触的同观测歧义建筑。Base 非自身参照比较中，建筑 5% 达标但空间 10% 不达标的供暖/制冷记录分别为 **{false_sufficient['heating']} / {false_sufficient['cooling']}**；重复工况和双参考记录不视为独立建筑样本。

{table(['实验','计划任务','成功','转换失败','求解失败','新求解','精确复用'],counts)}

## 模型与共同运行假设

新建筑固定使用 actual R3。Reference 为受控完整结构，仅供评价；Observed-Partial 为直接观测墙的 Cell 结构，同时承担 Observed 与尚未确定的 Partial Knowledge 角色，不人为制造两个不同预测。Reconstructed 为实际 Paper-RAEK；Alternative 为事前固定 V4 Horizontal-Robust 评分加共同支持守卫。若实际几何重复，原样保留并计数，不事后选择更有差异的竞争结果。未解决的候选/知识目标保留在图和 prepared 文件中。

歧义案例的开放/分隔参考是明确声明的两种受控物理结构，使用**同一观测路径和哈希**推断一次。两种参考统一使用观测可获得的开口，排除隐藏额外窗的混杂。不能将两个真实情景称为算法从同一观测作出的两个正确预测。

这两个同观测阶段没有可用开口，因此本次两种歧义情景均采用无窗外围护，是受控知识歧义试验。全部六栋任务案例的各角色外墙、屋面、地面及开口面积经实际工程状态审计，相差小于 1e-6 m²，见 {link('results/paper_validation/compact/envelope_and_geometry_audit.json')}；没有用隐藏开口差异制造结构性能差。

全部模型经 V5.1 共享界面装配并从 RDF 导出 IDF，使用同一天气、热工材料和 EnergyPlus。uniform 统一运行；differential 根据观测坐标象限的共同物理区域分配时程、密度与温控。合并空间按面积/密度作加权，不按参考房间拆开再模拟，且共享控制会失去真实分区独立调节能力。

统一气象为北京南苑 TMYx（`{thermal['weather']}`），EnergyPlus {thermal['version']}，每小时 {thermal['timestep_per_hour']} 个时间步。uniform 的供暖/制冷设定为 {thermal['heating_setpoint_C']} / {thermal['cooling_setpoint_C']} °C，渗透 {thermal['infiltration_ach']} ACH；人员、照明和设备采用预设工作日运行。详细差异化区域时程及合并规则见 {link('src/fur_v3/simulation.py')}。这些是共同受控运行假设，不代表公开案例已按实际项目所在地气象、人员和设备校准。

结果是 Ideal Loads **供暖/制冷热需求**，不是 HVAC 用电。小时峰值是逐时平均负荷峰值，不是瞬时设计负荷。参数与内容哈希见 {link('configs/paper_validation/protocol.json')}、{link('configs/paper_validation/energy_plan.json')}；每项 IDF、SQL、小时数据和错误日志保存在服务器。

## 建筑与空间任务达标

建筑误差为年度相对误差，空间误差为守恒体积映射后的年度 NMAE。映射仅用于共同区域核算，不会把预测空间重新模拟成真值空间。5% / 10% 是研究容忍假设，不是行业验收标准。NA 和失败不当作达标。

下表保留每个 Base 非自身比较；“建/空”依次表示两个阈值达标。

{table(['建筑','模型','参照','工况','状态','供暖建误差','供暖空NMAE','制冷建误差','制冷空NMAE','供暖建/空','制冷建/空'],rows)}

按事前阈值的敏感性计数如下（记录分母，不是独立样本数）：

{table(['通道','任务','阈值','达标记录','可评价记录'],thresholds)}

新建筑 Reconstructed 在差异工况下建筑供暖/制冷均为 4/4 达标，空间供暖为 2/4、空间制冷为 4/4。相对于分隔真值，两个歧义案例差异工况的重建制冷平均建筑误差约 16.11%，空间 NMAE 约 62.20%；统一工况相应均值约 0.10% 和 1.02%。这支持“运行条件和任务尺度改变信息要求”，不支持从低建筑总量误差推出空间知识已恢复。

核心比较的建筑配对误差差值如下。E5-A 只有 4 栋、E5-B 只有 2 栋；区间是固定样本的描述性 bootstrap，不能作广泛泛化或显著性承诺。正误差差表示更差，完整逐栋差值及其他指标见 `task_summary.json`。

{table(['实验','工况比较','模型比较','通道','误差指标','建筑数','差值 [95% CI]'],pairedrows)}

## 空间逐时与峰值

以下先按每建筑比较计算，再组内均值；完整逐空间结果保留，不能只凭年度总量判定动态任务充分。

{table(['实验','模型','参照','工况','通道','建筑对数','小时RMSE kWh','峰值MAE kW'],peak)}

完整表：{link('results/paper_validation/compact/task_sufficiency_cases.csv')}、{link('results/paper_validation/compact/zone_annual_and_peak_cases.csv')}。逐时序列留在服务器 `energy_cache/*/zone_hourly.csv.gz`，年度及小时守恒审计见 {link('results/paper_validation/delivery_audit.json')}。

## 两个早期设计方案

A 将外墙总热阻从 2.0 提至 4.0 m²K/W，B 将屋面总热阻从 3.3 提至 6.6 m²K/W；内部墙不改。比较年度供暖+制冷热需求，差值在 Base 的 1e-6 内视为并列。两方案并非等成本，不能称为经济最优。

{table(['建筑','工况','各模型实际排序（较低热需求）'],dr)}

建筑级不同结构出现排序不一致的建筑-工况数为 {len(x['building_rank_changes'])}；排除 {x['zone_design_counts']['excluded_reference_self_controls']} 条参考自身对照后，共同区域方案排序变化 {x['zone_design_counts']['ranking_changes']} / {x['zone_design_counts']['pairs']} 条（区域比较记录，不是独立样本）。本次建筑排序保持，表示这两种保温方案在当前结构集下相对稳定，不能外推所有设计。空间改善方向与排序均保存在 {link('results/paper_validation/compact/design_zone_cases.csv')}；各方案实测 kWh 见 {link('results/paper_validation/compact/design_building_cases.csv')}。

## 有限结构假设的性能跨度

新建筑的跨度只包括 Observed-Partial、Reconstructed、Alternative；Reference 不混入预测假设集合，另列参考是否落在有限范围内。歧义实验包括声明的 Open/Partitioned 物理情景。共同空间跨度采用固定完整参考分区作守恒核算；它是受控评估区域，在实际无真值应用中需另行声明可获得的区域。

{table(['建筑','工况','假设成员','唯一热分区','年度热需求跨度 kWh','供暖空间归一跨度','制冷空间归一跨度','参考落入范围'],ranges)}

**这是有限竞争集合的实测跨度，不是置信区间，也不是保证包含真实结构的误差界。** 重复几何导致零跨度不证明现实无歧义。无参考真值时只能分析敏感性，无法保证实际误差达到 5% 或 10%。歧义示例图：{link('figures/paper_validation/ambiguity_and_actual_thermal_demand.png')}。

本轮四个新案例的三个非参考角色均折叠为一个唯一热分区结构，不能据此声称已生成丰富的竞争分区。不同角色仍可能产生不同 IDF 细节和小幅热需求差，故表中“唯一热分区”按空间几何去重，精确 BEM/求解按完整 IDF 哈希另行计数。所有新案例的完整参考热需求均在当前有限预测跨度之外，直接说明过窄的假设集合无法覆盖真实结构不确定性。实际两种不同分区结构的明确对照来自两个事前声明的歧义案例。

00、04、08 的非参考角色连规范几何签名也一致，其小幅非零求解跨度不能归因于不同空间结构；本轮未追加同 IDF 重复求解或数值不变性试验，不进一步断言数值差异来源。10 的非参考角色具有工程表示/物理面差异，但热分区仍相同。相关签名一并保留，避免将重复模型的求解差异包装为充分的结构不确定性估计。

## 失败与历史去重

本次全部失败：`{x['failures']}`。无失败不代表参考准确、空间充分或所有工况可用。V4 原有 445 条任务成员对应 207 组可核查的 IDF/天气/引擎组合；重复成员不当成独立求解，也没有为修正摘要重跑 V4。审计见 {link('results/paper_validation/compact/v4_unique_simulation_audit.json')}。本轮开发的单次真实求解冒烟检查单独记录，不计入正式 148 项分母。
""")

def public(s):
    audit=load(C/'public_case_audit.json');models=load(C/'public_models.json');energy=[r for r in load(C/'energy_execution.json') if r['study']=='E6'];arows=[[r['case_id'],r.get('faces'),r.get('storeys'),r.get('area_m2'),r['eligible'],r['selected'],r.get('selection_reason',r.get('exclusion_reason'))] for r in audit];mrows=[]
    for r in models:
        rr=[x for x in energy if x['case_id']==r['case_id'] and x['role']==r['condition']];domains=r.get('domain',{}).get('building_domains',[]);mrows.append([r['case_id'],r['condition'],r['status'],str(domains),r.get('spaces'),r.get('goals'),r.get('verified_goals'),r.get('selected_candidates'),r.get('semantic_valid'),r.get('geometry_valid'),sum(x['status']=='ok' for x in rr),r.get('error','')])
    traces=load(C/'public_knowledge_traces.json');trows=[]
    failures=[[r['case_id'],r['role'],r['regime'],r['status'],r['solver_status'],r.get('error')] for r in energy if r['status']!='ok']
    for r in traces:
        for goal in r['goals']:
            cs=goal['displayed_candidates'];families=sorted({v['family'] for c in cs for v in c['records'] if v['applicable'] and v['polarity']>0});origins={v['origin'] for c in cs for v in c['records']}
            trows.append([r['case_id'],r['condition'],goal['goal_id'],goal['floor'],goal['accepted'],goal['candidate_count'],len(cs),str(families),len(origins)])
    write('REAL_BUILDING_VALIDATION',f"""
# E6：公开建筑设计模型应用

先审计全部 15 个公开编号案例，再依据观测几何入域条件和面数复杂度分位预选 4 个案例。正式应用得到 {sum(r['status']=='ok' for r in models)} / {len(models)} 个重建结果，以及 {sum(r['status']=='ok' for r in energy)} / {len(energy)} 个真实 EnergyPlus 任务成功结果。这里评价工程链路、知识状态与可计算性，**不报告无独立真值的恢复准确率**。

## 来源与可核验程度

原作者论文将第三组编号数据归为真实建筑设计应用；本仓库数据来自 [TransformationTestingDataset v1](https://doi.org/10.6084/m9.figshare.30693461.v1)，原论文 [Table 6 与应用部分](https://arxiv.org/html/2601.16813v2)。本地来源核查使用归档论文正文 `references/paper_2601.16813v2.html` 和原始压缩包。15 个案例包含输入 `.geo`、SketchUp 设计文件及作者转换后的 `.geo`/拓扑 XML；原始文件哈希完整保留在审计中。

论文没有提供可独立核验的逐编号实物身份及真实空间测量。因此应称为**原作者公开的真实建筑设计应用数据**，不能宣称本轮完成实地测量校准。文中其他示范建筑名称不擅自对应到编号。作者转换 XML 和 out.geo 属于转换输出，不能作为独立准确率真值。

## 全部候选与事前选取

入选条件为可识别楼层、最多 8 个识别层、非水平/非竖直面比例 <5%、存在水平内部接缝。按合格案例面数排序选取四个分位，不查看 Paper-RAEK 结果。识别层数是当前水平标高检测输出，不必等于真实建筑楼层数；复杂平台可能使检测过分拆层。

{table(['编号','输入面数','识别层','观测楼面 m²','合格','选中','原因'],arows)}

源文件 `data/raw/extracted/<编号>/__temp/` 留在服务器。选择清单及原始审计哈希见 {link('configs/paper_validation/public_case_selection.json')}、{link('results/paper_validation/compact/public_case_audit.json')}。

## 实际运行

每个预选案例同时运行原观测和事前规则生成的局部内部墙删除条件（固定种子 9251）。保持现有水平分片；这是一种应用压力测试，没有将原设计的作者输出提升为真值。每结果检查规范共享界面、语义、几何及实际求解。

{table(['案例','输入','状态','观测域','工程空间','目标','验收目标','新增候选','语义','几何','求解成功/2','错误'],mrows)}

目标验收表示当前证据/结构规则完成，不代表目标必然对应真实墙。实际工程实体、知识来源、空间边界及求解日志分别存于服务器 `experiments/paper_validation/public/`、`engineering_models/`、`energy/`。语义、几何可计算和 EnergyPlus 成功也不证明工程参数已经校准。

以下逐案例抽取存储顺序中的首个已验收目标和首个未解决目标，展示实际知识痕迹；没有参考真值参与选择。每个目标最多展开四个候选，证据来源数量仅对应展示部分，不能解释为全楼证据总量。楼层为从 0 开始的内部索引。

{table(['案例','条件','目标 ID','楼层','验收','全部候选','展示候选','适用正支持族','展示来源数'],trows)}

候选坐标、冻结概率、支持向量、WallAssertion 当前状态、EvidenceAssertion、原始观测关联及失败条件保存在 {link('results/paper_validation/compact/public_knowledge_traces.json')}。痕迹对应实际观测到工程模型的执行结果；来源完整性另由全部工程边界审计，不以几个展示目标代替全量检查。

public_04 与 public_07 的原观测和局部删除条件均在继承的 `fur_v5_1/candidates.py:collect` 中遇到空 LineString 坐标索引错误，没有生成工程模型。因此对应 8 项热工任务为转换失败，未调用 EnergyPlus；后续缺失 audit.json 的 FileNotFoundError 是上游失败的结果。没有在看见结果后替换预选案例或修改旧候选内核。public_10 的重建执行使用原始查询并行与精确缓存，详见 [方法与修订](METHOD_INTEGRATION.md)。

热工阶段的实际失败逐项如下，转换失败与求解器失败分别列出：

{table(['案例','条件','工况','任务状态','求解状态','原始错误'],failures)}

public_10 原始模型虽通过内部语义/几何检查，两种工况均在 IDF 导出时出现 `BadEPFieldError: unknown field Vertex_5_Xcoordinate`。实际调用链为 `fur_v3.simulation.export` → `fur_v2.m6_transformation.export_kg` → 旧热工模板 `fur.simulation.export_idf` → `_set_vertices`；在向 `FenestrationSurface:Detailed` 写第五个顶点时被当前 Eppy/IDD 对象拒绝，尚未调用 EnergyPlus。保存的原始工程状态包含 26 个六顶点窗（其余 1,665 个为四顶点），各成功工程模型的完整窗顶点计数见上述知识痕迹文件。该错误表明当前内部几何检查未覆盖热工模板的多顶点开口兼容性；本轮保留冻结导出器和失败，没有事后修复后替换正式结果。

对保存状态的事后共线性检查显示，这 26 个六顶点窗均只有 4 个非共线拐点，存在冗余共线顶点。这提示表示层兼容性问题，不能仅凭顶点个数将其称为六个有效转角的复杂窗；检查定义和计数保存在知识痕迹文件中。该诊断没有改写几何或导出结果，也没有验证某种修复之后的 EnergyPlus 成功率。

对应仓库入口：{link('src/fur_v5_1/candidates.py','候选收集与空线坐标访问')}、{link('src/fur_v2/m6_transformation/__init__.py','KG 导出调用旧模板的路径')}、{link('src/fur/simulation.py','窗对象和顶点写入')}。完整异常栈保存在 {link('results/paper_validation/compact/energy_execution.json')}。

预选最小/最大复杂度案例的实际图：{link('figures/paper_validation/public_public_02.png','public_02')}、{link('figures/paper_validation/public_public_10.png','public_10')}。图选择规则在推断前由复杂度分位确定，没有只展示成功案例。详细求解热需求、来源目录和错误见 {link('results/paper_validation/compact/energy_execution.csv')}。

这些应用支持链路兼容性与可追溯性，尚不能支持真实建筑准确率或外部泛化。其他 11 个公开案例的未选原因完整保留，没有将未运行案例计为成功或失败。
""")

def main():
    s=load(C/'summary.json');assert all(k in s for k in ['e1_independent','e2_independent','e3_independent','tasks'])
    domains(s);integration(s);information(s);executable(s);tasks(s);public(s)
    t=s['tasks'];e=s['e1_independent'];effect=next(r for r in e['effects'] if r['method']=='Paper-RAEK' and r['mechanism']=='actual' and r['contrast']=='cross_given_no_horizontal' and r['metric']=='missing_recovery');kg=s['e2_independent'];er=s['e3_independent'];freeze=load(ROOT/'configs/paper_validation/method_freeze.json')
    energy_rows=load(C/'energy_execution.json');e5=[r for r in energy_rows if r['study'].startswith('E5')];e6=[r for r in energy_rows if r['study']=='E6']
    write('CONTRIBUTION_EVIDENCE_INDEX',f"""
# 贡献—证据索引

以下区分科学问题、已实现计算、实测结论与不能支持的主张，供后续论文定型使用；没有预先画论文框架或包装总体优势。

{table(['问题/机制','实测证据','研究定位与边界','可复核入口'],[
['RQ1 来源冗余与替代',f'12 栋新建筑；actual R3−R4 恢复差 {ci(effect)}','结合已接触原作者正例和新分布结果解释；观测 B 域不保证端到端成功',link('reports/paper_validation/INFORMATION_RECOVERABILITY.md')],
['来源生成与判别分离','actual/access 与 FixedPool 独立结果；等覆盖水平表达','来源开关前置，不把隐藏候选来源当作推理收益',link('src/fur_paper/information_intervention.py')],
['RQ2 最小支持与查询',f'{kg["automatic_goals"]} 条自动目标记录；{kg["goals_with_support_sets"]} 条有最小支持（去重 {kg["unique_supported_goals"]} 个目标）；{kg["nonmonotonic_goals"]} 条非单调记录','有限目标局部机制；Flat 等价，未证明 RDF 独立准确率优势',link('reports/paper_validation/EXECUTABLE_KNOWLEDGE_REASONING.md')],
['动态知识更新',f'开发与新建筑各 24 事件；新实验 {sum(r["knowledge_states_equal"] for r in er["groups"])} 个知识状态一致','实际几何/BEM 与 Flat/全量等价；全楼装配、保守空间范围且耗时不占优',link('results/paper_validation/compact/e3_independent_cases.json')],
['拓扑关键性','4 栋相近面积配对；合并数量差全部 0','仅补充空间影响范围诊断；不作为新优化贡献',link('results/paper_validation/compact/e4_diagnostics.json')],
['RQ3 工程任务充分性',f'E5 {sum(r["status"]=="ok" for r in e5)}/{len(e5)} 任务成功，含年度/空间/逐时/峰值/方案实算；E6 单列','误差阈值是研究设定；建筑达标不等于空间任务达标',link('reports/paper_validation/TASK_SUFFICIENCY.md')],
['结构歧义的任务影响','同一观测的 Open/Partitioned 实际模拟；有限假设性能跨度','非置信区间；无真值不能保证真实误差',link('results/paper_validation/compact/finite_hypothesis_ranges.json')],
['公开应用','全部15案例审计，事前选4，原观测+局部删除','工程链路应用证据；无独立真值，不给准确率',link('reports/paper_validation/REAL_BUILDING_VALIDATION.md')]
])}

同来源去重、实际计算日志、输入与引擎内容哈希、父版本不变和冻结后新数据验证见 {link('results/paper_validation/delivery_audit.json')}。参考数据不进入推断的接口边界见 {link('reports/paper_validation/METHOD_INTEGRATION.md')}。本轮保留负向、零增益和失败结果，后续论文应优先陈述有实测支撑的连续问题，不声称所有建筑/指标全面最优。
""")
    write('EXPERIMENT_REPORT',f"""
# Recoverability-Aware Engineering Knowledge Reconstruction：实验总报告

本轮在 `research/paper-validation` 完成 Paper-RAEK 集成及 E1–E6 真实实验，基础提交 `{freeze['parent_commit']}`。方法于 `{freeze['created_utc']}`（UTC）冻结后生成 12 栋新受控建筑。新建筑 E1 为 {e['successful']} / {e['records']} 条重建产出；E2/E3 实际知识操作与结构更新均保存；E5/E6 为 **{t['success']} / {t['planned']} 项真实 EnergyPlus 条件成功**，其中新求解 {t['new_solver_executions']} 次、精确缓存复用 {t['exact_cache_reuses']} 次。条件数、唯一求解数和建筑数分别解释。

必须分开看两个热工范围：受控任务实验 E5 为 **{sum(r['status']=='ok' for r in e5)} / {len(e5)}**，公开应用 E6 为 **{sum(r['status']=='ok' for r in e6)} / {len(e6)}**。受控案例的成功率不能代替公开复杂几何的可用性；转换失败的计划任务保留在分母中，且没有调用求解器。

## 主要发现

1. **可观测信息域不等于可恢复保证。** 新样本 Paper-RAEK 的 actual R3−R4 缺失恢复效应为 {ci(effect)}。已接触原作者样本有替代恢复正例，但走廊、尺度迁移、候选与分类器的局限必须与新结果并列，不能用开发成功替代独立验证。
2. **知识依赖能够执行和追溯，但优势有限。** 新建筑 {kg['automatic_goals']} 条自动目标记录，另有指定真目标控制；全部控制合计 {kg['goals_with_support_sets']} 条记录有最小支持集合（按建筑和目标去重为 {kg['unique_supported_goals']} 个目标），{kg['nonmonotonic_goals']} 条记录呈非单调。依赖引导与等价 Flat 查询没有独立准确率增益，Full-Evidence 不是理论上界。
3. **更新一致性成立，局部加速未成立。** 24 个新事件中，几何、知识状态及实际 IDF 与完整重算一致的计数分别为 {sum(r['geometry_equal'] for r in er['groups'])}、{sum(r['knowledge_states_equal'] for r in er['groups'])}、{sum(r['idf_equal'] for r in er['groups'])}。全楼装配仍必需，当前更新耗时更长。
4. **任务充分性需要分层评价。** 年度建筑、空间、逐时、峰值和方案排序均来自实际求解。5%/10% 是事前研究容忍范围；有限结构跨度不是真实误差界。具体达标、误差、排序变化及无变化见任务报告。
5. **拓扑优先级降为补充，公开应用不冒充准确率。** 四对缺陷的合并数量差均为零；四个公开预选案例只验证实际工程链路与知识状态，没有独立参考准确率。

## 报告与证据导航

{table(['报告','内容'],[
['[APPLICABILITY_DOMAIN](APPLICABILITY_DOMAIN.md)','观测定义、事前域划分、12新建筑、旧数据与参考边界'],
['[METHOD_INTEGRATION](METHOD_INTEGRATION.md)','版本继承、2394开发记录、模型选择、实际执行与复现'],
['[INFORMATION_RECOVERABILITY](INFORMATION_RECOVERABILITY.md)','E1 全条件、候选/判别、配对效应、完整保护'],
['[EXECUTABLE_KNOWLEDGE_REASONING](EXECUTABLE_KNOWLEDGE_REASONING.md)','E2最小支持/AND-OR、E3实际更新、E4配对诊断'],
['[TASK_SUFFICIENCY](TASK_SUFFICIENCY.md)','E5年度、空间、动态、设计排序、有限假设跨度'],
['[REAL_BUILDING_VALIDATION](REAL_BUILDING_VALIDATION.md)','E6全部15个案例审计及事前选择4个的应用'],
['[CONTRIBUTION_EVIDENCE_INDEX](CONTRIBUTION_EVIDENCE_INDEX.md)','能支持和不能支持的贡献逐项对应']
])}

## 统计与诚实边界

建筑为统计单元，全部腐蚀条件建筑内配对，固定种子 9251 的 5,000 次 bootstrap 报告差值及 95% 区间；多条件不是更多独立建筑。E2 在建筑内先平均目标；E3 为少量事件诊断，实耗时包含并发环境影响，不据此宣称机器无关加速。旧测试、BSP、走廊和可辨识性数据均明确为已接触。新受控几何规模小，公开应用缺乏独立真值，因此本轮不能证明普适真实建筑泛化。

冻结后没有重新选择模型、阈值、建筑或设计工况以获得正结果。科学源码/配置与父版本校验见 {link('results/paper_validation/delivery_audit.json')}。全部失败、零分母、无增益、重复假设和不适用情况保留；成功生成 IDF 或通过 EnergyPlus 不是结构准确或任务充分的替代指标。

## 交付与原始材料

Git/本机仅包含关键源码、轻量配置、紧凑逐条件结果、必要真实几何图和本组八份报告。服务器 `ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur` 保存完整观测、候选、图谱、假设、IDF、SQL、逐时结果和失败日志。原始目录与规模见 {link('results/paper_validation/server_inventory.json')}；交付文件校验见 {link('results/paper_validation/delivery_manifest.json')}。没有将大体积实验数据同步到本机。
""")
    readme=ROOT/'README.md';text=readme.read_bytes().decode('utf-8');newline='\r\n' if '\r\n' in text else '\n';start='<!-- PAPER_VALIDATION_START -->';end='<!-- PAPER_VALIDATION_END -->'
    section=f'''{start}
## Paper-RAEK 核心机制与工程任务充分性验证

分支 `research/paper-validation`，基于冻结 V6 提交 `5db8b08`。完成已有模型共同基础比较、E1–E6 真实实验和 12 栋冻结后新建筑；新 E1 为 {e['successful']}/{e['records']} 条产出，EnergyPlus 为 {t['success']}/{t['planned']} 项条件成功（{t['new_solver_executions']} 次新求解，{t['exact_cache_reuses']} 次精确复用）。

热工范围分别为：受控 E5 {sum(r['status']=='ok' for r in e5)}/{len(e5)}，公开应用 E6 {sum(r['status']=='ok' for r in e6)}/{len(e6)}。公开案例的转换失败保留在计划分母中，未调用 EnergyPlus。

新建筑 actual R3 的候选覆盖为 100%，Paper-RAEK 缺失墙恢复为 0：既有模型判别与支持守卫仍构成边界。E2 的依赖引导与等价 Flat 查询没有独立准确率优势；E3 新 24 次更新与全量几何、知识状态及 IDF 一致，但耗时更长。E5 则显示建筑级任务达标不保证空间级达标；预选公开案例的实际失败完整保留。

- [总报告](reports/paper_validation/EXPERIMENT_REPORT.md) · [贡献—证据索引](reports/paper_validation/CONTRIBUTION_EVIDENCE_INDEX.md)
- [信息可恢复性](reports/paper_validation/INFORMATION_RECOVERABILITY.md) · [可执行知识机制](reports/paper_validation/EXECUTABLE_KNOWLEDGE_REASONING.md) · [任务充分性](reports/paper_validation/TASK_SUFFICIENCY.md)
- [方法与复现](reports/paper_validation/METHOD_INTEGRATION.md) · [公开应用](reports/paper_validation/REAL_BUILDING_VALIDATION.md) · [完整审计](results/paper_validation/delivery_audit.json)
- [紧凑结果](results/paper_validation/compact/) · [实际几何图](figures/paper_validation/) · [冻结清单](configs/paper_validation/method_freeze.json)

全部原始观测、图谱、IDF、SQL 和逐时数据留在服务器；Git/本机仅同步关键代码、配置、紧凑结果、图和报告。
{end}'''.replace('\n',newline)
    if start in text:
        a=text.index(start);b=text.index(end,a)+len(end);text=text[:a]+section+text[b:]
    else:
        title,rest=text.split(newline,1);text=title+newline+newline+section+newline+rest
    readme.write_bytes(text.encode('utf-8'))
    print('REPORTS',len(list(OUT.glob('*.md'))),flush=True)

if __name__=='__main__':main()
