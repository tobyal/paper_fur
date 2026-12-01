"""Factual evidence reports, separate core and conditional extensions."""
import collections,statistics
from common import *

OUT=ROOT/'reports/final_consolidation'
def fmt(x):
    if x is None:return 'NA'
    if isinstance(x,float):return f'{x:.5f}'
    return str(x).replace('|',' / ').replace('\n',' ')
def table(rows,columns):
    return '| '+' | '.join(columns)+' |\n| '+' | '.join(['---']*len(columns))+' |\n'+''.join('| '+' | '.join(fmt(r.get(c)) for c in columns)+' |\n' for r in rows)
def link(name,extension=False):return f'[{name}]({"../../../" if extension else "../../"}results/final_consolidation/{name})'
def write(name,text):
    p=OUT/(name+'.md');p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf-8')

def main():
    s=load(RESULTS/'summary.json');audit=load(RESULTS/'delivery_audit.json');c2=load(RESULTS/'C2_knowledge_checks.json');hist=load(RESULTS/'C3_historical_audit.json');pub=load(RESULTS/'C5_models.json');rev=load(RESULTS/'X3_revisions.json');c4=load(RESULTS/'C4_reused_evidence.json')
    write('CORE_METHOD_AND_SCOPE',f'''# Integrated-EGKR：核心方法与范围

本轮在 `research/paper-validation` 的 `0b33a84de20c426c7e630e416c7f2a0abc384092` 上建立独立实现。结构层是冻结 Full-V4 完整协议；知识层表达实际推断、事后验证与工程依赖；转换层统一使用 V5.1 共享界面、RDF 回读和 EnergyPlus。没有训练新模型，也没有用本轮能耗结果调整恢复规则。

原 V4 提交为 `2be1247790f4dcfed7a59b4d46d44f31edc6f498`。模型 Horizontal-Robust、阈值 0.5、EvidenceAware 外部恢复、原 V3/V4 候选、特征、空间内核与联合假设规则均保持。原冻结清单的 71 个文件以及 Paper 的既有冻结资产通过散列检查。历史重用读取 **Full-V4 的最终 prepared.json**，并重算概率及物理面；不把基础候选池误当成外部恢复后的最终候选池。

开发集 H0/H3 端到端重放通过候选、概率、选墙及建筑空间一致性检查。46 个核心历史输入的原始建筑空间也独立重建并与原 V4 状态逐一核对。建筑空间与规范化热区分别保存；热区细分不是新增物理房间。

适用输入限定为楼层、空间域和基本外围护可识别的单表面、楼层化 B-rep，以平面墙和水平楼板为主，研究内部隔墙及间接空间信息缺失。不能据此推广到原始点云、任意厚墙双表面、自由曲面、空间域完全缺失或施工级 BIM/HVAC 重建。性能量为既定材料、气象与运行制度下的理想供暖/制冷热需求，不是实测能耗校准。

所有原作者案例和旧开发/测试划分均已在此前研究中接触，不能称作新的盲测。12 栋历史建筑有 24 个 clean 输入和 22 个实际存在的严重内部缺失输入，即 46 条；一个案例没有对应严重缺失输入，不补造条件。H3 使用原 V4 的同标高水平面并集干预，不能与 Paper R3 混用。

推断模块仅接收观测几何及冻结参数；参考空间、完整几何和缺陷评价留在实验驱动脚本。原始数据、图谱、IDF、SQL、逐时结果全部保留服务器。Git/本地只交付代码、协议、紧凑结果、几何示意和本报告。

实现：[结构适配器](../../src/fur_final/structural.py)、[知识层](../../src/fur_final/knowledge.py)、[范围与停止规则](../../configs/final_consolidation/protocol.json)、[原始要求](../../references/final_consolidation/RESEARCH_BRIEF.md)。核验见 {link('delivery_audit.json')}。
''')
    write('C1_RECONSTRUCTION',f'''# C1：冻结恢复结果与集成等价性

46/46 输入完成。四个角色为 CCR-Full、GeometryEvidence、Full-V4、Integrated-EGKR。前三者的测量结果按原路径和 SHA256 复用；Integrated 的结构指标只在物理墙和原始建筑空间一致性通过后继承。共同热模型的新增性能另在 C3 评价，不计作新的结构精度收益。

{table(s['C1']['groups'],['variant','condition','method','members','space_f1','adjacency_f1','missing_wall_recall'])}

输入 SHA、最终候选池、重算概率、选中物理面、建筑空间、原始邻接、外部面/窗口以及 RDF 边界回读分别检查。原建筑空间与冻结原结果等价为 {audit['C1_original_architectural_equivalence']}/46。不能只凭 Space F1 相同声称实现相同。

结论：知识集成保留了已有 Full-V4 的历史结构恢复能力；没有证据表明静态 RDF 本身进一步提高结构精度。首次构造 Observed-Partial 时的空候选索引错误属于新驱动脚本缺陷，已修正并保留失败日志；原 V4 文件未修改。

逐例指标与来源：{link('C1_cases.json')}、{link('C1_summary.csv')}；独立建筑空间核对：{link('C1_independent_architectural_check.json')}；驱动：[core.py](../../scripts/final_consolidation/core.py)。

建筑配对统计见 {link('building_paired_statistics.json')}：每栋先对 H0/H3 的有效配对取平均，再以整栋为单位 bootstrap 10,000 次，报告有效分母、配对均值、标准差及描述性 95% 区间。clean 的缺失墙分母为零时保留 NA，不补零。
''')
    qrows=[{'case':r['id'].split('__')[0],**{k:v['rows'] for k,v in r.get('queries',{}).items()},'intervention_failures':sum(v.get('actual_failure',False) for v in r.get('interventions',[])),'restored_IDF_equal':all(v.get('restored_idf_equal',False) for v in r.get('interventions',[]))} for r in c2]
    write('C2_KNOWLEDGE_AND_TRANSFORMATION',f'''# C2：可执行知识表达与一致性转换

A 类证据保存原 V4 实际使用的特征、候选来源族、概率与决策。原流程没有保存的精确观测对象关联明确记为 unknown。B 类证据由当前观测几何重新查询，标明事后验证，不冒充原始推断原因。C 类是空间、共享界面、边界、窗口宿主和工程任务的实际依赖。

选中候选是 AcceptedForReconstruction，不是独立实测的物理真值；未选中候选是 Unresolved，不等于墙不存在。所有候选断言保留；B 查询范围是每例所有选中候选及固定前三个未选中候选，其覆盖数在逐例审计中明确记录。

{table(qrows,['case','Q1','Q2','Q3','Q4','intervention_failures','restored_IDF_equal'])}

Q1 查询实际选墙的决策依据；Q2 查询建筑空间的物理墙依赖；Q3 查询边界、空间与共享界面；Q4 查询任务、当前热区、建筑空间与断言。Q4 是依赖追踪，不能据此声称某面墙的热敏感性。

三栋建筑各删除 hostedBy、bounds、pairedWith 的一条实际关系，共 9 次。真实 RDF 回读/转换器全部拒绝这些破坏；恢复关系后实际导出的 IDF 全部与原 IDF 哈希相同。不是手工置失败标记。Full-V4 与 Integrated 在共同规范化界面的建筑空间、热区、边界、窗口和邻接对照见逐例结果。

实现核查发现，继承的 B 验证图曾把事后验证连成结构决策的输入依赖。本轮将其改为 validatedBy，保留 A 的 dependsOn；撤回 B 条件只使相关验证链失效，不能自动否定独立由 A 决定的结构。修正前后逐图工程回读完全相同，已完成的仿真未被重新标记为新增实验。见 {link('knowledge_role_reconciliation.json')}。

C2-D 的小规模修订与 X3 共用真实执行记录：添加方法预测位置的受控直接墙观测、撤回 B 支持适用性、改变邻层墙对应。全重算和保守依赖重算实际 IDF 对照，不声称局部增量算法。见 {link('X3_revisions.json')}。

证据：{link('C2_knowledge_checks.json')}；[知识实现](../../src/fur_final/knowledge.py)、[真实干预脚本](../../scripts/final_consolidation/knowledge_checks.py)。
''')
    write('C3_ENGINEERING_TASK_SUFFICIENCY',f'''# C3：工程恢复与任务充分性

固定三栋建筑：1196_26_63_131_358、2193_19_54_128_409、5914_33_53_142_380。严重内部墙缺失 H0/H3，uniform/differential 两种运行制度。参考、仅观测、CCR、Full-V4 与 Integrated 均通过共同 V5.1 转换接口评价。

历史审计复现了 12 条空间年度热需求通道记录中的 **10 条不充分→充分、2 条充分→充分**，阈值为 zone NMAE 10%。这些是三栋建筑的条件/通道记录，不是 12 个独立建筑。原文给出的 16.04%、3.85% 等是空间 NMAE，不能误写成建筑年度相对误差。原 445 条成员/207 组唯一真实仿真只复核来源，不全量重跑。

{table(hist['pairs'],['case_id','regime','channel','CCR_error','V4_error','transition'])}

本轮 C3 共 {s['C3']['memberships']} 条任务，状态 {s['C3']['statuses']}；固定外围护控制 {s['C3_controls']['memberships']} 条，状态 {s['C3_controls']['statuses']}。两栋建筑的 Full-V4 各补入一面外墙，故其 H0/H3 均补充固定观测外围护、仅采用实际恢复内部墙的控制；没有把参考内部墙注入预测模型。第三栋无外墙新增。

进一步核对发现，8/8 固定外围护控制与对应 Integrated 的实际 IDF 完全相同，32/32 尺度—通道记录也均达标。新增物理外墙面在这些共同 BEM 中没有形成独立热工差异；共同空间域/共享界面转换已经给出相同的闭合工程边界。不能把这 8 条复用成员说成 8 次额外独立求解，也不能将“移除新增外墙面”等同于让 BEM 保留开洞。逐对数值和 IDF 哈希见 {link('C3_fixed_envelope_comparison.json')}。

建筑年度误差 5%、空间年度 NMAE 10%，并保留既定敏感性阈值、逐时 RMSE、峰值误差及所有退化记录。新增共同表示下的状态迁移计数（同时包含两种尺度及两个通道）：

{table([{'baseline':k,**v} for k,v in s['C3']['transitions'].items()],['baseline','I->S','S->S','I->I','S->I'])}

这 48 条状态记录/基线中，Observed-Partial 已有 44 条充分，新增恢复只使另外 4 条跨过阈值；相对 CCR-Full 则有 32 条跨过阈值。因此不能把 CCR 对照上的大幅收益推广为“大多数仅观测模型都不支持任务”。两类对照回答的问题不同。

Full-V4/Integrated 的 12 组实际 IDF、气象和引擎一致，使用同一求解源；知识层没有被宣称具有独立能耗精度增益。各研究共享缓存，跨研究新增次数应读取全局去重审计，不能相加各研究唯一计数。

{link('C3_comparisons.json')} 保存连续年度、空间、逐时与峰值结果；{link('C3_transitions.csv')} 保存全部迁移；{link('C3_envelope_audit.json')} 比较外围护、窗口、体积与空间域；{link('C3_IDF_equivalence.json')} 检查角色等价；{link('C3_local_knowledge_performance_traces.json')} 追踪预定中间楼层首个实际恢复候选、A/B 依据、相邻参考评价区域及实际 SQL 空间热需求。该局部对应不是单墙因果效应。

实际几何示例：

![1196 几何对照](../../results/final_consolidation/figures/1196_26_63_131_358_C3.png)
''')
    write('C4_IDENTIFIABILITY_AND_LIMITS',f'''# C4：可辨识性与迁移边界

复用 Paper 的真实实验，未生成新数据或重跑大矩阵。Paper 新数据 R3 中“候选覆盖达到 100%、真实缺失恢复为 0”属于候选可得但冻结判别/推断未正确利用，不能直接称作结构不可辨识。

identifiability_00/01 则是不同问题：同一观测 SHA 对应 Open 与 Partitioned 两种预先构造物理解释。二者共享外围护、开口假设、材料、气象和运行设置，并有真实 EnergyPlus SQL。该对照中没有窗口。相对于有隔墙参考，重建的平均冷负荷误差为：

{table([{'regime':k,**v} for k,v in c4['cooling_means'].items()],['regime','building_relative_error','crosswalk_annual_zone_nmae'])}

即 uniform 约 0.10%/1.02%，differential 约 16.11%/62.20%（建筑/空间）。不能把 Open 和 Partitioned 两种参考的误差混合平均，再把得到的一半数值说成原结论。

结论是工程任务对缺失信息的敏感程度随运行制度和评价尺度变化。有限候选模型的性能范围不是统计置信区间，也不保证包含真实结构；此实验没有自动穷举所有物理解。原作者应用案例也没有独立结构真值。

来源、同观测核对与实际求解路径：{link('C4_reused_evidence.json')}。原 Paper 结果仍完整保留于 [迁移实验](../../results/paper_validation/compact/e1_independent_cases.json) 和 [任务比较](../../results/paper_validation/compact/task_sufficiency_cases.json)。
''')
    energy=load(RESULTS/'C5_energy_execution.json');public_rows=[]
    for r in pub:
        ee=[e for e in energy if e['case_id']==r['case_id'] and e['condition']==r['condition'] and e['role']==r['pipeline']]
        public_rows.append({'case':r['case_id'],'condition':r['condition'],'pipeline':r['pipeline'],'model':r['status'],'architectural_spaces':r.get('architectural_spaces'),'thermal_spaces':r.get('thermal_spaces'),'geometry_valid':r.get('geometry_valid'),'semantic_valid':r.get('semantic_valid'),'IDF_exported':str(sum(e['idf_exported'] for e in ee))+'/2','EP_success':str(sum(e['status']=='ok' for e in ee))+'/2','reason':r.get('error') or next((e.get('error') or e.get('performance',{}).get('error') for e in ee if e['status']!='ok'),'')})
    write('C5_PUBLIC_APPLICATION',f'''# C5：公开应用与隔离兼容性修复

固定 public_02/04/07/10，每例 original/controlled_missing 两个原 Paper 输入，分别运行 Paper-compatible 与 Integrated-EGKR。两条管线的分母和成功率分开。编号沿用源数据，不赋予未核验的真实建筑名称。

修复仅位于新适配器：空几何交点在取端点前返回；超过四顶点的窗口只删除冗余共线点，并逐窗验证投影覆盖相同。保留窗口、宿主、顶点顺序和面积；真正复杂多边形不被静默删除。原 V5.1/Paper/V4 文件均未修改。Paper 已成功生成的模型按原 SHA 复用，实际转换和求解使用修复后的导出；这不算重新运行恢复算法。

{table(public_rows,['case','condition','pipeline','model','EP_success','reason'])}

{table(public_rows,['case','condition','pipeline','architectural_spaces','thermal_spaces','geometry_valid','semantic_valid','IDF_exported'])}

修复之后出现的新拓扑/孔洞/原生空间 ID 问题原样保留，未放宽拓扑保护来获取成功率。失败记录仍在计划分母中；转换失败没有伪造 EnergyPlus 输出。

04 的 Paper 准备阶段还暴露出反复缓冲相同墙线的运行开销。60 秒剖析中约 48 秒用于 buffer；两个原始尝试在超过一小时后中断，保留日志，再用单次 Cell 构建范围内的不可变几何缓冲缓存重试。原 build 代码、覆盖公式与阈值不变，两个机制案例及一个既有真实楼层的完整 Cell 输出逐项完全相同后才启用。该调整仅减少重复计算，不作为新算法或效率实验。核验见 {link('C5_runtime_equivalence.json')}。

第二次有界剖析确认候选特征仍在反复构造相同观测几何、并集和缓冲，故追加同一 node_pool 调用内的纯运算缓存后重试。保留原函数字节码、输入顺序与精度参数，在固定开发楼层 8 个真实候选上对全部特征、几何、来源和 proof 逐项核对完全相同；不缓存分类结果或改变证据。第二次尝试和第三次日志均保留。见 {link('C5_candidate_runtime_equivalence.json')}。

最终 04 尝试设置每输入 1,800 秒的端到端预算；该限制在运行诊断之后确定，记录于 [运行预算](../../configs/final_consolidation/C5_runtime_budget.json)，不能称作初始预注册。达到上限记为可计算性限制，不能解释为结构预测错误。部分候选、图谱和日志保留，不为满足时限删减候选或跳过验证。

没有独立测量参考，故本节只讨论实际模型、语义/几何检查、IDF、求解成功与失败原因，不报告“真实恢复精度”。有限兼容性修复不证明通用几何可靠性。

逐模型：{link('C5_models.json')}；全部 32 条求解计划结果：{link('C5_energy_execution.json')}；[修复适配器](../../src/fur_final/compatibility.py)、[独立应用驱动](../../scripts/final_consolidation/public.py)。

逐 IDF 的实际窗口数与规范化模型逐一相等；修复窗口的几何覆盖核验见 {link('C5_application_audit.json')}。该审计同时保留失败栈的项目内定位和运行中断原因，观测开口面数与热模型拆分后的窗口数分别列出，不能混作同一对象分母。

具体而言，public_10 的四个 IDF 均保留 1,691 个规范化窗口，其中各有 52 个窗口仅移除了冗余共线顶点；四个年度工况均实际求解成功。成功证明本次导出兼容性修复可用，不能据此证明其隐藏结构正确。
''')
    write('extensions/X1_EVIDENCE_VALIDITY',f'''# X1：同模型证据守卫与表达鲁棒性

固定 11 栋具有实际严重内部缺失输入的历史建筑，每栋 Room/Merged/Arbitrary/Fragmented 四种表达。每个表达内共用候选、V4 冻结概率及 V3 Cell 内核，比较统计判别、支持、冲突、两者联合。此处是分类器+Cell 的机制控制，不冒充 Full-V4 联合推断的新版本。每次选择后实际重算空间。

研究基础是既有 V4 分类器、V6 几何证据聚合和 Paper 的支持/冲突条件。本轮问题是这些条件能否在相同统计模型下抑制表达诱发误增，同时保持真实恢复；未重新训练证据模型。

{table(s['X1']['groups'],['expression','guard','n','false_wall_m2','true_wall_m2','recovery','space_f1'])}

物理分片保持覆盖、标高、法向、孔洞与窗口，保存片段→来源映射；不把片段数当成物理对象数，也不依据预测位置生成分片。错误墙按独立参考几何评价，不能因一条线来自人工分片就自动判错。继承守卫并未获得可靠的物理分片不变性；部分误增减少伴随真实恢复或空间指标损失。按事前“降低误增且不损失真实恢复”的严格条件，本扩展不升级为普遍独立优势，停止调参。

Flat/RDF 的同规则选择一致。曾有单个数值相差 2.22e-16，原精确浮点断言失败已保留；仅将核验改为 1e-12 数值容差，并仍要求各守卫的选墙列表完全相同，未改阈值或任何科学规则。来源重复通过家族内几何并集处理，不累加为独立票数。

评价修正：原墙面积函数按完整 (z0,z1) 分组，会把沿高度切分的已有墙误计为新增。本轮按三组几何的共同高度区间计算并集覆盖，保持原 gross-wall 定义和 0.03 m 容差。没有修改预测、参考标签、候选或空间。旧/新面积、同一选墙指纹及分片不变性单元核验逐条保留于 {link('X1_physical_metric_revision.json',True)}；本表使用修正后的物理面积。

证据：{link('X1_cases.csv',True)}、{link('X1_guard_pairs.csv',True)}、{link('X1_origin_and_coverage_audit.json',True)}、{link('X1_rdf_flat_diagnostic.json',True)}；[预定规则](../../../configs/final_consolidation/X1.json)。

各表达内的建筑配对差、离散性及 95% bootstrap 区间见 {link('building_paired_statistics.json',True)}；11 栋为统计单位，176 条不是独立建筑样本。区间为未作多重比较调整的历史描述，不用于挑选有利守卫。
''')
    write('extensions/X2_INFORMATION_SUBSTITUTION',f'''# X2：实际观测干预下的信息替代

所有 11 栋历史严重内部缺失建筑纳入。目标为事前规则选取的中间观测楼层，R1/R2 使用原 V4 H0，R3/R4 使用原 V4 H3；R2/R4 实际移除其他楼层内部墙观测。目标楼层观测及所有楼层平面域保持不变。未强行改造 V4 的复杂依赖以声称严格 feature-access 隔离。

本轮在原 V4 水平表达与跨层证据基础上，检验水平信息不足时邻层观测是否仍能增加候选可得性及实际恢复。纳入条件是预定历史集合上可重复的真实恢复/空间改善，而非仅有候选覆盖；结果支持这一限定机制，尚不支持新分布泛化。

{table(s['X2']['pairs'],['id','target_floor','missing_area_m2','coverage_R3_minus_R4','recovery_R3_minus_R4','space_f1_R3_minus_R4','adjacency_R3_minus_R4'])}

可定义分母上的建筑平均增量：覆盖 {fmt(s['X2']['mean_coverage_gain'])}，真实缺失恢复 {fmt(s['X2']['mean_recovery_gain'])}，空间 F1 {fmt(s['X2']['mean_space_gain'])}。没有目标缺失面积时恢复率为 NA，原案例不从计划中删除。

结论范围是这些历史建筑上的条件性跨层信息替代。实际移除邻层墙同时改变该楼层空间上下文，不能解释成纯独立特征因果效应；候选覆盖收益和最终恢复收益分开。Paper 新分布的零恢复迁移边界保持，不据此改写为已解决。

证据：{link('X2_cases.csv',True)}、{link('X2_substitution_pairs.csv',True)}；[预定规则与实际干预说明](../../../configs/final_consolidation/X2.json)。

R1−R2、R3−R4、R1−R3、R2−R4 的逐建筑配对、有效分母、均值、标准差和描述性 95% bootstrap 区间统一保存在 {link('building_paired_statistics.json',True)}。重采样单位为整栋建筑，缺失面积为零的 NA 不进入该指标分母。
''')
    revrows=[{'case':r['id'].split('__')[0],'edit':r['edit'],'status':r['status'],'IDF_equal':r.get('full_dependency_idf_equal'),'unaffected_storeys':r.get('physically_unaffected_denominator'),'NoUpdate_IDF_equal':r.get('no_update_idf_equal')} for r in rev]
    write('extensions/X3_KNOWLEDGE_REVISION',f'''# X3：受控修订与一致性

三栋旧多楼层建筑、三种固定修订，共 9 条。直接墙是方法已预测位置的受控假设性观测，不宣称真实现场采集；邻层对应修改实际平移一面观测内部墙；支持撤回仅改变 B 验证适用性，不改变冻结 A 特征。

基于既有 KnowledgeGraph 依赖失效传播及 Paper 修订对照，本轮检验工程回读和实际导出是否一致。独立增量贡献要求在一致性之外展示非空未受影响对象上的计算节约；本实现没有满足该计算优势条件。

{table(revrows,['case','edit','status','IDF_equal','unaffected_storeys','NoUpdate_IDF_equal'])}

全重算与依赖驱动重算使用同一冻结结构流程，候选池在物理编辑后实际重新生成，导出实际 IDF 比较。保存旧图失效状态、新图、事件、逐层几何比较、耗时、处理对象数及陈旧边检查。物理上未编辑楼层分母非空；但实现保守地重算全楼，不能把物理未修改楼层当成跳过计算的楼层。

本轮支持 C2 的基本可验证修订；不纳入独立的局部增量速度贡献。撤回 B 后重新确认 A 的结构决策是明确的证据角色隔离，不是把未知当作不存在。

证据：{link('X3_revisions.json',True)}、{link('knowledge_role_reconciliation.json',True)}；[实际修订脚本](../../../scripts/final_consolidation/revision.py)。
''')
    write('extensions/X4_TASK_AWARE_ACQUISITION',f'''# X4：固定恢复预算下的任务区域优先级

固定 1196、2193 两栋 H3 输入，任务为观测平面域西半区/东半区。按实际已选内部墙关联组长度设置 25%/50% 上限，比较置信度、几何拓扑和任务区域优先级，并保留全恢复控制。候选、模型、概率及分组固定，不使用隐藏参考或热误差决定优先级。

继承 Full-V4 实际候选/概率和既有工程任务空间关系，本轮只检验固定预算下的提交优先级。事前独立贡献条件是公平开销下的实际工程收益及可接受误增风险，不能由更多提交长度或已缓存的全量计算替代证明。

52 条真实能耗任务全部保留。区域误差使用事前观测坐标区域，对真实 SQL 的参考空间 crosswalk 误差作面积分配评价。参考几何只用于评价，未参与区域定义或排序。

该实现是预计算候选上的选择性恢复提交：新增证据查询数为 0，实际已缓存候选检查数、提交候选数和物理长度开销分别记录。原字段 candidate_queries 曾混指提交数，已更正。不能声称节省完整候选生成、全量推断或外部信息采集成本。

相同长度预算上限下的区域年度 NMAE 配对结果：{s['X4'].get('priority_pair_outcomes')}；任务策略没有花费更多长度且误差改善的记录数为 {s['X4'].get('improved_without_more_cost')}。同一预算上限不保证实际消耗恰好相同，实际长度逐例列出，不能将较多提交量误写成同成本优势。

任务→观测区域→当前断言的 RDF 查询真实执行，并将查询结果交给冻结排序规则重放；所有选墙与原几何谓词计算完全一致。此核验说明查询可执行，不是 RDF 排序精度优势。由于完整恢复决策已预计算，本扩展只保留为有严格范围的预算分配诊断，不作为在线自适应获取的独立核心贡献。

区域归属采用候选中点位于观测坐标哪一半，图谓词明确为 containsCandidateMidpoint；它不是完整线段与区域的相交测试。早期谓词名 intersectsCandidate 已纠正，真实查询重新执行并核对全部选墙一致，原图与查询保留，见 {link('X4_relation_semantics_revision.json',True)}。

实际区域误差与开销：{link('X4_regional_errors.csv',True)}；配对比较：{link('X4_task_priority_pairs.csv',True)}；区域真实恢复/误增/空间结构：{link('X4_regional_geometry.json',True)}；完整结果：{link('X4_comparisons.json',True)}；真实查询与选择一致性：{link('X4_task_query_audit.json',True)}。
''')
    write('extensions/X5_RECOVERY_PATH_SUFFICIENCY',f'''# X5：沿固定实际恢复路径的任务充分性

三栋 C3 建筑 H3，两种运行制度，K0—K3 共 24 条真实性能任务。将共同出现在冻结闭合假设中的已选内部墙关联成组，按平均原概率及稳定几何键排序，取空、前 1/3、前 2/3 和全部组；只提交方法实际选择的内部结构。外围护固定为观测模型，不用参考墙替代算法输出。

这些是已选墙的关联分组，不保证每一组单独构成闭合空间。初始配置“完整闭合组”的措辞过强，实际实现从未补选未被方法接受的墙。本轮仅纠正文档定义，并核对全部四个已执行状态的选墙列表一致；初始配置及旧结果不被改写。见 {link('recovery_group_semantics.json',True)}。每个提交状态仍实际重建空间、导出 IDF 并评价性能。

继承 C3 的真实恢复、共同 BEM 与任务阈值，本轮检验是否存在早于全恢复的有用充分状态。事前纳入条件包括真实中间状态首次充分或有解释价值的非单调性，不能通过事后改顺序制造跨阈值结果。

{table(s['X5']['paths'],['case_id','regime','channel','metric','first_sufficient_index','later_sufficiency_loss','nonmonotonic_error'])}

误差序列、每个阈值状态、首次充分索引均在逐路径表保留。K1/K2 如几何相同则原样记录，不能为了曲线漂亮另造状态。首次充分位置仅对这一固定路径成立，不能称作全局最小知识集；后续误差上升或充分性丢失同样记录。不同任务、尺度和工况可能在不同位置达到充分。

本轮 24 条建筑—工况—通道—尺度路径中，22 条在 K0 已充分，另外 2 条首次充分为 K3；没有 K1/K2 首次跨阈值的正向例子。4 条误差序列存在局部上升。故保留任务敏感性与非单调性的实际边界证据，不将本轮描述为发现了有用的最小中间知识集。

连续结果：{link('X5_paths.csv',True)}、{link('X5_comparisons.json',True)}；结构/误增指标：{link('X5_models.json',True)}；[路径规则](../../../src/fur_final/recovery_path.py)。

![实际路径](../../../results/final_consolidation/figures/X5_actual_path.png)
''')
    extension_index=[{'extension':'X1','decision':'不提升为普遍核心优势','reason':'误增抑制不稳定，存在真实恢复损失及物理分片敏感性','report':'X1_EVIDENCE_VALIDITY.md'}, {'extension':'X2','decision':'条件性历史机制证据','reason':'实际来源干预，候选可得与最终恢复分开，迁移边界不变','report':'X2_INFORMATION_SUBSTITUTION.md'}, {'extension':'X3','decision':'并入 C2 基本修订','reason':'全楼保守重算，无局部计算优势','report':'X3_KNOWLEDGE_REVISION.md'}, {'extension':'X4','decision':'有限预算诊断','reason':'预计算候选提交，非在线信息获取效率','report':'X4_TASK_AWARE_ACQUISITION.md'}, {'extension':'X5','decision':'固定路径充分性证据','reason':'实际恢复组与真实热计算，不推断全局最小知识','report':'X5_RECOVERY_PATH_SUFFICIENCY.md'}]
    write('extensions/EXTENSION_EVIDENCE_INDEX','# 条件性扩展证据索引\n\n'+table(extension_index,['extension','decision','reason'])+'\n'+'\n'.join(f'- [{r["extension"]}]({r["report"]})' for r in extension_index)+'\n\n所有扩展独立于核心默认配置，负向结果不改变冻结 Full-V4。未追加分类器训练、参数搜索或按结果挑选案例。\n')
    write('CORE_RESEARCH_EVIDENCE',f'''# 核心研究证据总表

C1 保留了冻结 Full-V4 的实际结构恢复能力；C2 实现可查询、可干预和可回读的工程知识转换；C3 用真实热计算评价恢复是否使任务达到预设容忍值；C4 给出可辨识性与任务尺度边界；C5 记录固定公开应用的兼容性结果及剩余失败。

{table([{'study':k,**v} for k,v in audit['studies'].items()],['study','memberships','statuses'])}

全局共有 {audit['task_memberships']} 条任务成员，{audit['unique_actual_sources']} 个唯一实际求解源；其中 {audit['unique_new_actual_sources']} 个位于本轮新缓存，{audit['annual_sql_verified']} 个成功年度 SQL 完成逐空间 8760 小时、年度/逐时和建筑/空间守恒核验。成员复用不增加独立建筑数或求解数。

核心结果没有证明通用隐藏结构唯一可恢复，也没有证明知识图谱存储本身产生精度增益。支持的是：在限定历史分布中可恢复的信息经冻结方法形成工程结构；知识及转换关系可验证；恢复价值取决于实际工程任务。公开失败和条件性扩展不能从分母中剔除。

- [方法与范围](CORE_METHOD_AND_SCOPE.md)
- [C1 恢复](C1_RECONSTRUCTION.md)
- [C2 知识与转换](C2_KNOWLEDGE_AND_TRANSFORMATION.md)
- [C3 任务充分性](C3_ENGINEERING_TASK_SUFFICIENCY.md)
- [C4 适用边界](C4_IDENTIFIABILITY_AND_LIMITS.md)
- [C5 公开应用](C5_PUBLIC_APPLICATION.md)
- [扩展准入结论](extensions/EXTENSION_EVIDENCE_INDEX.md)

复核入口：{link('delivery_audit.json')}、{link('unique_solver_audit.json')}。全部原始实验位于 `ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur/experiments/final_consolidation`，未同步本地。
''')
    write('CONTRIBUTION_EVIDENCE_INDEX',f'''# 贡献—机制—证据索引

| 研究问题 | 实现机制与代码 | 实验/数据与对照 | 支持的主张 | 不支持的主张 | 论文相关性 |
| --- | --- | --- | --- | --- | --- |
| 信息是否可获得并实际恢复 | [冻结结构适配器](../../src/fur_final/structural.py) | [C1](C1_RECONSTRUCTION.md)，12 栋/46 输入；[X2](extensions/X2_INFORMATION_SUBSTITUTION.md) 实际来源干预 | 历史条件下信息来源与恢复能力有关 | 候选覆盖等于成功恢复、普适迁移 | Contribution 1 |
| 几何是否构成适用证据 | [继承语义及表达控制](../../scripts/final_consolidation/information_extensions.py) | [X1](extensions/X1_EVIDENCE_VALIDITY.md) 同候选/模型/概率/空间内核四守卫 | 可量化适用性、误增及恢复损失 | 当前守卫具有普遍分片不变性 | Contribution 2 的限制与条件证据 |
| 恢复如何形成可验证工程知识 | [A/B/C 知识层](../../src/fur_final/knowledge.py) | [C2](C2_KNOWLEDGE_AND_TRANSFORMATION.md) 真实查询、9 次破坏恢复及修订 | 原因与事后验证区分、转换关系可执行 | RDF 存储自然提升准确率 | Contribution 2/3 |
| 恢复是否满足实际任务 | [共同导出与求解](../../scripts/final_consolidation/energy.py) | [C3](C3_ENGINEERING_TASK_SUFFICIENCY.md) 共同 BEM/外壳控制；[X5](extensions/X5_RECOVERY_PATH_SUFFICIENCY.md) 固定路径 | 部分条件下恢复扩大任务充分性 | 单墙因果、全局最小知识 | Contribution 3 |
| 何时任务无法由现有观测保证 | [既有真实结果复核](../../scripts/final_consolidation/audit_prior.py) | [C4](C4_IDENTIFIABILITY_AND_LIMITS.md) 同观测多解释、实际 SQL | 可辨识性与任务尺度边界 | 有限范围是统计置信区间 | Contribution 1/3 的范围 |
| 工程应用能否完成 | [隔离兼容修复](../../src/fur_final/compatibility.py) | [C5](C5_PUBLIC_APPLICATION.md) 四个固定公开案例、两条管线 | 实际转换/求解能力及剩余失败 | 无独立真值的结构准确率 | 工程应用证据 |

[完整核心证据](CORE_RESEARCH_EVIDENCE.md)；[条件性扩展准入表](extensions/EXTENSION_EVIDENCE_INDEX.md)。本轮交付实验记录与研究结论，不代写最终论文正文或概念框架图。

| 证据 | 实际结果 | 解读边界 |
| --- | --- | --- |
| C1 | 46/46 原建筑空间一致；46/46 共同模型完成 | 12 栋已接触历史建筑，无新的结构准确率增益主张 |
| C2 | 9/9 关系破坏触发真实失败；恢复后 IDF 一致 | 查询/依赖可执行，不等同于 RDF 准确率优势 |
| C3 | 54/54 任务成功；相对 CCR 32/48 不充分→充分，相对 Observed-Partial 4/48 | 48 是尺度/通道/条件成员，只有 3 栋建筑 |
| C4 | 同观测不同结构的 differential 冷负荷差异约 16.11%/62.20% | 建筑/空间尺度；有限解释集不是置信区间 |
| C5 | {sum(r['status']=='ok' for r in pub)}/16 模型完成，{sum(r['status']=='ok' for r in energy)}/32 求解任务成功 | 4 个固定公开案例、两条管线，无独立结构真值 |
| X1 | 176 条受控记录；部分误增下降伴随恢复损失 | 不满足普遍独立优势纳入条件 |
| X2 | 历史建筑平均真实恢复增量 {fmt(s['X2']['mean_recovery_gain'])} | 实际观测干预，限定历史条件性替代 |
| X3 | 9/9 重算 IDF 一致、9/9 有物理未编辑楼层 | 保守全楼重算，无增量速度贡献 |
| X4 | 64 条配对中 24 改善、32 相同、8 退化；11 条改善且实际长度不增 | 2 栋建筑；预计算候选提交，新增证据查询为 0 |
| X5 | 24 条路径中 22 条 K0 已充分、2 条首次 K3；4 条误差非单调 | 没有首次充分在 K1/K2 的结果，不支持最小中间知识发现 |

[复现与原始数据定位](REPRODUCIBILITY.md)。
''')
    print('REPORTS',len(list(OUT.rglob('*.md'))),flush=True)

if __name__=='__main__':main()
