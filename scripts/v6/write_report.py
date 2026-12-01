"""Reports are generated from recorded measurements, including null results."""
from pathlib import Path
from common import ROOT,load,dump

def fmt(v):
    if v is None:return 'NA'
    if isinstance(v,bool):return '通过' if v else '未通过'
    if isinstance(v,float):return f'{v:.5f}'
    if isinstance(v,list):return '['+', '.join(fmt(x) for x in v)+']'
    return str(v).replace('|','/')

def table(rows,columns):
    return '| '+' | '.join(label for key,label in columns)+' |\n| '+' | '.join('---' for _ in columns)+' |\n'+'\n'.join('| '+' | '.join(fmt(r.get(key)) for key,label in columns)+' |' for r in rows)+'\n'

def write(name,text):
    out=ROOT/'reports/v6'/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(text,encoding='utf-8')

def main():
    summary=load(ROOT/'results/v6/summary.json');learning=load(ROOT/'results/v6/model_learning.json');selection=load(ROOT/'results/v6/model_selection.json');semantic=load(ROOT/'results/v6/semantic_models.json');frozen=load(ROOT/'configs/v6/method_freeze.json');protocol=load(ROOT/'configs/v6/protocol.json');refaudit=load(ROOT/'results/v6/reference_audit.json');inter=load(ROOT/'results/v6/evidence_interventions.json');cal=[]
    for r in learning['selected_families']:
        for domain,m in r['domains'].items():cal.append({'model':r['family'],'domain':domain,**m})
    original=load(ROOT/'results/v6/frozen_v4_calibration.json')
    for name,domains in original.items():
        for domain,m in domains.items():cal.append({'model':name,'domain':domain,**m})
    sk=semantic['selected']['KG-conditioned']
    for r in semantic['search']:
        if r['model']==sk:
            for domain,m in r['domains'].items():cal.append({'model':'V6 semantic conditional','domain':domain,**m})
    cal=list({(r['model'],r['domain']):r for r in cal}.values())
    causal=summary['causal_diagnostics'];causal=[r for r in causal if r['domain']=='original'];rawsel=selection['mixed_strong_baseline'];stage=[]
    for r in inter['stages']:stage.append({'case':r['case_id'],'stage':r['stage'],'observation':r['condition'],'V5.1':r['frozen_v51_confidence'],'V6':r['confidence']})
    cross=f'''# EKR-V6：跨分布退化诊断与证据模型分析

本报告区分候选校准、空间选择和工程转换。旧模型的跨分布失配是原建筑退化的主要可测因素；简单混合训练改善了原建筑，却没有同时保持 BSP 的空间恢复能力。新增图谱并未自动消除这个冲突，最后采用的是经过验证的保守选择性修订。

## 1. 数据与评价有效性

训练：原建筑 44 栋、BSP 8 栋；验证：原建筑 13 栋、BSP 4 栋。共 381 个输入，97 个验证输入，初始/获取后两种公共候选池。全部使用冻结 V5.1 的观测归一化、节点化与几何基础；训练标签只在评价脚本读取 clean 墙面。建筑及其全部缺损版本保持同一 split。

参考审计发现两栋原建筑存在重叠参考空间：开发 `3024_17_33_78_228`，验证 `2455_35_63_443_420`。后者重叠面积 1140.48 m²、高度 4.5 m，不是数值舍入误差。原文件没有修改。候选 clean 墙面标签与空间参考分开；空间/邻接有效比较使用其余 12 栋原建筑及 4 栋 BSP，仍保留全部 97 个输入的推断记录。墙体几何指标可单独计算。最初 60 条验证失败记录实际是同一无效参考在 4 方法 × 3 参数 × 5 条件中的重复评价错误，并非 60 次推断崩溃。

原 A0/A1 数据、失败和后续修订保留于服务器 `experiments/v6/revisions/`；本次审计及有限风险搜索见 [A2 记录](../../references/v6/DEVELOPMENT_REVISION_A2.md) 和 [参考审计](../../results/v6/reference_audit.json)。空间参考无效的建筑不参与有效空间性能结论，不把其删去后宣称全部条件成功。

## 2. 候选校准

Brier、ECE、AP 按建筑及分布加权；Precision/Recall 和高置信错误数是候选行统计（阈值 0.6），不能将候选行数解释为独立样本量。初始与获取后候选均包含在候选评价中。Frozen-V4 使用原特征方程；AdaptedFeatures 单列共同特征适配，不冒充原协议。

{table(cal,[('model','模型'),('domain','分布'),('brier','Brier'),('ECE','ECE'),('AP','AP'),('precision','Precision'),('recall','Recall'),('high_confidence_false','p≥0.9 错误数')])}

原建筑与 BSP 的系数/特征关系存在明显冲突。原模型在本分布良好的校准不等于跨分布可靠。V6 条件模型使用观测楼层面积的连续尺度基函数与证据交互；没有读取数据集名称、split、缺损标签或真值。它减少了证据方向反常，但 BSP 的召回与 AP 仍可能低于冻结 V5.1，因此其输出称为经评价的可信度，不宣称普适校准概率。

## 3. 严格因素替换

以下是原验证建筑 clean H0、missing H0/H3 上的建筑宏平均；排除上述不可评分空间参考，保留对应原始行。每个 CCR/Cell 对使用相同的 selected-geometry SHA256。其他因素分别替换，不能把多个因素同时变化的版本差当成单一因果效应。

{table(causal,[('factor','替换因素'),('model','模型'),('feature_protocol','特征协议'),('engine','空间内核'),('space_f1','Space F1'),('wall_surface_f1','Wall F1'),('adjacency_f1','Adjacency F1')])}

Common 下换分类器产生的差异明显大于单独替换 Original-pool、Original-initial 或 EvidenceAware-envelope。相同选墙下 CCR 与 Cell 的差异也小于分类器替换效应。因此本验证范围支持“分类器失配主导退化”，但不证明候选和外围护在其他分布上无影响。EvidenceAware 只在诊断中使用，没有改变正式公共几何。

## 4. 强基线与选择约束

普通模型最终保留 `{rawsel['model']}`、阈值 `{rawsel['threshold']}`，命名 `Mixed-domain-V5.1`；原 Frozen-V5.1 继续使用其旧模型和旧配置。总体选择规则在拟合前记录于 [开发协议](../../configs/v6/development_protocol.json)。候选 Brier 的最优模型没有直接成为最终方法；另检查实际空间、完整建筑误增墙以及最差分布表现。

简单混合模型仍不是已证明稳定的跨分布替代品。保留它作为独立强对照，继续研究语义约束、同源去重和保守撤销。A1 的撤销阈值 0.35 过于激进，A2 在验证集同提案回放后选择 `{protocol}`，并执行完整再验证。独立测试生成之前冻结这些决定。

## 5. 原可辨识性案例的真实证据变化

固定诊断候选由 stage 1 的观测锚点确定；下面是各阶段真实观测变化后的完整重新计算，另有固定其他特征的严格干预。这个预选诊断目标不用于生产推断的候选注入。

{table(stage,[('case','案例'),('stage','阶段'),('observation','新增信息'),('V5.1','冻结 V5.1'),('V6','V6')])}

新增跨层支持不再导致 V6 可信度下降；但最终分数低于结构接受阈值的案例仍保留为未解决，不能仅凭方向正确宣称结构恢复成功。严格干预、实际空间结果和独立测试是不同证据层次。

## 6. 可复核资源

- [冻结 V4 校准](../../results/v6/frozen_v4_calibration.json)、[候选模型](../../configs/v6/model_families/)、[语义模型](../../configs/v6/semantic_families/)。
- [因素对照逐案例 CSV](../../results/v6/compact/causal_diagnostics_cases.csv)、[同池逐案例 CSV](../../results/v6/compact/same_pool_cases.csv)。
- [学习脚本](../../scripts/v6/learn.py)、[原协议特征复算](../../scripts/v6/causal.py)、[语义学习](../../scripts/v6/semantic_learning.py)。
- 原始候选、标签、图谱及查询：服务器 `experiments/v6/learning/`、`semantic_learning/`、`causal/`、`same_pool/`。只交付紧凑表和关键代码。
'''
    write('CROSS_DOMAIN_DIAGNOSTICS.md',cross)
    methods=f'''# EKR-V6：实现、冻结与复现

本实现基于 `e1daed55d5bb96aa88b50bf053d904efda72841e` 的 V5.1 R1，新增代码位于 `src/fur_v6/`，分支 `research/v6`。父版本代码、模型、实验与 1 mm 公共几何基础保持原样。冻结时间：`{frozen['timestamp_utc']}`；冻结文件数：{len(frozen['files'])}。

## 1. 执行位置与数据边界

主工作区：`ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur`。本地 `E:\\0-paper_projects\\paper_fur` 只保留代码和轻量交付。通过 `scripts/remote.ps1` 执行，使用现有 17891 反向代理；不创建重复转发。固定 seed 6151，线程环境 OMP/OPENBLAS=1。BSP 新测试 seed 从 6401001 起、步长 101。

推断只接受 normalized observed faces、由其生成的候选及初始 CCR/Cell。clean、reference、缺损标签只在 `scripts/v6/` 的学习/评价侧读取。静态导入审计与实际 reference 读取位置见 [冻结审计](../../results/v6/pre_freeze_audit.json)。按建筑聚合条件，精确几何重复检查去除表面标识差异；这不是对旋转、同构或所有形态相似性的穷尽证明。

## 2. 可执行工程证据图

`EvidenceGraph` 继承原 RDF 图，新增 Observation、EvidenceAssertion、ApplicabilityCondition、EvidenceOrigin、EvidenceGroup、WallExistenceAssertion、StructuralHypothesis、EvidenceValidation。几何注册表保存真实坐标，内容哈希定位物理来源与候选。

`supports/contradicts` 决定正负通道；`applicableWhen` 的条件必须成立；`dependsOn/derivedFrom` 追溯实际观测；同源关系和几何并集参与支持聚合；`invalidates` 沿依赖传播。评分实际读取这些 RDF 关系，图不是推理后的示意附件。条件或观测失效后，对应证据不再进入评分；重新推断更新断言状态。

有效正证据贡献非负、有效冲突贡献非正；Unknown/Inapplicable 的支持为零，不把“没有观察到”写成反证。背景项仅包含 log length、relative length、axis alignment 和观测楼层尺度，不无约束地再次使用正证据。

观测楼层面积 A 的连续门控 `small = sigmoid(2*(7-log(max(A,1))))`，large=1-small；每个证据族分别与两种门控相乘。7 和斜率 2 为开发阶段固定设计值，未用测试选择。模型为受约束逻辑回归，按分布/建筑均衡训练，C∈{{0.1,1,10}}，近常量特征系数固定为零。所有正证据通道系数非负、冲突通道非正；Without-Polarity 使用相同特征的无约束拟合，单独保存模型。

## 3. 适用性、来源与信息获取

- 水平证据来自同高程、不同且不重叠的面片共享边，排除外围护边；不将任意面片边界当作墙。
- 延续证据检查裁剪后候选的真实共线端点连接，可靠性为 min(1, observed anchor length/candidate length)。
- 跨层只比较相邻楼层；局部搜索半径 max(3 m, 0.3√A)，排除目标两侧 0.10 m 范围，要求目标外上下层上下文各长于 0.5 m、双向覆盖相似度≥0.5。不会用候选本身证明该候选适用。
- 开口只支持实际平行开口的局部投影，不能把短开口变成整条长墙的充分证据。横穿开口的几何提供局部负证据。
- 同一证据族按唯一几何的最大可靠性积分，除以候选长度或共同目标区域 √A；不是累加证据条数。同源重复 ID、重复获取和候选分片均有实测不变性检查。Without-Origin 仅将唯一覆盖积分改为累计支持长度，仍保留公共观测身份去重，不能解释为移除全部来源机制。

几何内容哈希保持身份，查询可为已有几何合并新支持。日志区分新几何布尔标记以及 NewEvidence、RefinedEvidence、NewContradiction，依赖失效另记录 affected 节点；不是每次证据变化都生成新墙。已有观测的再次查询明确标记 `external_information_added=False`。真实新增观测只在可辨识性阶段实验中单列。

目标区域、证据搜索区域和修改区域分别保存。初始主要计算水平/连接证据，按目标获取跨层/开口等支持。Flat 与 KG 的严格同信息比较在 E3；完整 Flat/消融配置采用全部证据，会有获取轨迹差异，所以完整消融不能单独证明“图存储”的因果效果。

## 4. 假设与选择性修订

继承整数容量割集及共同 Cell，拓扑用于生成/可行性判断，不增加存在分数。分隔验证检查目标位置、边界覆盖及墙两侧不同空间归属，不以空间数量增加代替。

结构评分 S(H)=背景项+去重正证据贡献+非正冲突贡献；所有竞争方案在同一观测和区域尺度比较。先合并共线几何以保持分片不变性，候选概率仅用于筛选/搜索，不在最终假设分数中再次独立相加。E5 的严格组复用同一假设集合哈希；预算组允许生成不同假设，明确区分。

Selective 每层比较 H0、实际冻结 V5.1 的 Hbase、V6-Direct 的 Hnew、Mixed-domain-V5.1 的 Halternative；完全相同的空间和墙片集合去重但保留 aliases。分片不变性由评分前共线合并保证，假设身份哈希本身仍可能区分不同墙片分解。Hbase 不是用新模型重跑旧方法伪造。所有结构在 V6 同一评分上竞争。

旧推断墙允许撤销，直接观测不允许修改。验收包含目标相关、证据强度、比较增益、观测保持、空间域保持、整栋 canonical 工程预检查。未提交提案不算观测。选择参数 `{protocol}`，由验证集回放后完整再验证冻结。失败提案保留 Rollback；不修改时验证快照和未受影响楼层保持，正式状态最终重新组装。

形式依赖图保存旧 formal revision→space/boundary/host/BEM 的失效链，提交后重新执行真实工程装配；最终工程图经 RDF 读回导出 IDF。部分 formal revision 节点是待重算的依赖标记，不能将其本身当作已运行 BEM。EnergyPlus 的完成状态只能由实际求解结果写入。

## 5. 版本与方法区别

Frozen-V5.1 使用原旧模型/协议；Repaired-Full-V4、Repaired-RAEK-V5 是继承 R1 的公共基础适配，并非声称原 V4/V5 字节不变的全栈运行。原 Frozen-V4 特征/模型校准单列于 E1。Mixed-domain-V5.1 只适配混合证据模型。Direct 在明确函数绑定中替换证据、假设与验证接口，不修改父模块 globals。Selective 调用真实三种提案生成器，因此总成本包括这些前置阶段。

A0/A1/A2 的开发失败都保留。A2 参考侧错误修订只允许通过原完整签名验证后复用相同推断，记录 `inference_reused_from`；没有把缓存读取说成新一次实验运行。最终推断配置与新测试生成先后关系由不可变冻结 JSON 记录。

## 6. 数据、统计与工程仿真

新独立评价 16 栋：12 栋新 seed BSP（L/U/庭院/开放矩形、非重复楼层），4 栋不同规律的中央走廊建筑（重复楼层、局部合并）。clean/missing × H0/H3/H5/I4，共 128 输入。全部是受控合成建筑，没有宣称公共真实建筑外部有效性。V5.1 R1 以及已知 BSP/历史建筑都是诊断数据。

所有均值先在建筑内聚合条件，再在建筑间平均。5000 次建筑配对 bootstrap，seed 6151；报告双侧 95% CI 与单侧 95% 界。Space/Wall/Adjacency 非劣界为 -0.01；zone heating/cooling NMAE 增量界为 +0.01。失败保留计划分母，结构失败 F1=0；参考侧无效空间另列缺失；能耗误差仅限成功配对，求解成功分母含全部计划失败。

EnergyPlus 沿用旧工程模型、天气、材料、时程及理想负荷，uniform/differential 两工况。新写入只用 `experiments/v6/energy_cache`，IDF/weather/engine 哈希精确匹配。计划 16 栋×3 输入×7 方法×2 工况=672，加 32 reference 和 36 预选消融，总 740 条；开发 smoke 单列，不并入正式成功分母。所有楼层空间通过同一 reference→zone overlap-volume crosswalk 比较能耗；它是守恒分配记账，不是把预测分区重新做物理模拟。峰值是逐时平均负荷。

## 7. 可复现入口

依次执行（均在服务器工作区 `.venv_v2/bin/python`）：

```text
scripts/v6/gate1.py
scripts/v6/prepare.py --workers 32
scripts/v6/learn.py --phase all --workers 36
scripts/v6/causal.py --workers 36
scripts/v6/semantic_learning.py --phase all --workers 32
scripts/v6/same_pool.py --workers 32
scripts/v6/mechanisms.py --interventions
scripts/v6/mechanisms.py --workers 32
scripts/v6/reference_audit.py
scripts/v6/frozen_protocol.py --workers 24
scripts/v6/validate.py --workers 48
scripts/v6/risk_replay.py --workers 48
scripts/v6/validate.py --selected --workers 48
scripts/v6/select_method.py
scripts/v6/audit_freeze.py
scripts/v6/data.py --workers 32
scripts/v6/run_matrix.py --suite independent --workers 48
scripts/v6/run_matrix.py --suite diagnostic --workers 32
scripts/v6/run_matrix.py --suite ablations --workers 32
scripts/v6/run_matrix.py --suite identifiability --workers 18
scripts/v6/energy_matrix.py --workers 24
scripts/v6/analyze.py
scripts/v6/qualitative.py
scripts/v6/write_report.py
```

冻结脚本故意拒绝覆盖既有冻结，也拒绝在生成测试后重新冻结。重现实验需使用保留的数据/配置或独立干净工作目录，不能删除现有产物伪装为新独立测试。

Python `{frozen['python']}`；包版本：`{frozen['packages']}`。详见 [冻结清单](../../configs/v6/method_freeze.json)、[逐案例结果与索引](../../results/v6/compact/)、[关键源代码](../../src/fur_v6/)。原始 RDF、几何、IDF、SQL、逐时输出与失败日志只保留服务器 `experiments/v6/`、`data/v6/`。
'''
    write('METHODS_AND_REPRODUCIBILITY.md',methods)
    mainstats=summary['independent'];ep=summary['energy'];pair=[r for r in mainstats['paired'] if r['method']=='V6-Selective'];energy_pairs=[r for r in ep['paired'] if r['method']=='V6-Selective'];e3=[r for r in summary['same_pool'] if r['pool']=='acquired' and r['threshold']==protocol['kg_threshold']];e5=summary['e5'];e4=summary['e4'];rev=load(ROOT/'results/v6/compact/independent_revision.json');changes=rev['changes'];types={k:sum(r['classification']==k for r in changes) for k in ['improved','degraded','unchanged']};interp=all(r['noninferior'] for r in pair);energypass=all(r['noninferior'] for r in energy_pairs);validation=load(ROOT/'results/v6/method_selection.json')
    report=f'''# EKR-V6：正式实验报告

本轮完成 E1–E7 的实际实现与测量。独立建筑上 V6-Selective 相对 Frozen-V5.1 的三项结构非劣性检查：**{fmt(interp)}**；两种工况下供暖/制冷空间年度 NMAE 非劣性检查：**{fmt(energypass)}**。这两项结论分别报告，不用求解成功替代结构正确性。

## 1. 实验边界与开发决定

在 `{frozen['timestamp_utc']}` 冻结后生成 16 栋新独立建筑、128 个输入。正式主矩阵含 7 方法；另有历史/已知 BSP/R1 诊断、预选消融、可辨识性案例。原始数据留服务器，仓库提供逐案例紧凑结果和复现代码。

训练、验证和已接触诊断严格区分；原建筑一个验证来源的空间参考不合法，5 个条件的空间/邻接评价单列不可评分，仍保留推断及墙体指标。新独立数据没有读取这些旧结果作为真值。开发 A0 的条件模型不足、A1 的激进撤销、A2 的参考侧错误修订和有限撤销阈值回放均留档。

最终参数 `{protocol}`。完整再验证门槛 `{fmt(validation['gate_passed'])}` 后才生成独立数据。风险回放不是最终精度，也没有根据下面独立测试结果调整模型。

## 2. 主结果：所有计划条件

主矩阵推断完成 {mainstats['successful_inference']}/{mainstats['planned']}。表内使用建筑宏平均；失败 F1=0；Oracle 只在评价侧按完整建筑的 Space F1、Wall F1 字典序选取，另保留 Pareto 候选，不能作为可部署方法。

{table(mainstats['methods'],[('method','方法'),('successful','成功'),('planned','计划'),('metrics.space_f1','Space F1'),('metrics.wall_surface_f1','Wall F1'),('metrics.adjacency_f1','Adjacency F1'),('metrics.false_added_wall_area_m2','误增墙 m²'),('pipeline_inference_seconds','总阶段推断秒')])}

Selective 总阶段时间为 Frozen、Mixed、Direct 和选择阶段各自实际推断时间之和，避免缓存读取掩盖前置成本；不是一次并行运行的延迟。原始行同时保留端到端 elapsed、各阶段时间和进程 peak RSS，后者是进程高水位，不是单方法增量内存。没有据此宣称图谱带来效率优势。

**完整建筑保护不是绝对不修改保证。** 新 clean H0 中 Frozen-V5.1 的 16 栋均为 Space F1=1，Selective 仍错误修改了其中一栋；平均 Space F1=0.99898，平均误增墙面积约 0.94650 m²。它通过的是统计容忍界，不是零错误修改标准。

{table([r for r in mainstats['clean'] if r['method'] in ['Frozen-V5.1','V6-Direct','V6-Selective']],[('method','clean H0 方法'),('planned','输入数'),('metrics.space_f1','Space F1'),('metrics.adjacency_f1','Adjacency F1'),('metrics.false_added_wall_area_m2','平均误增墙 m²'),('metrics.split_reference_spaces','平均过分割空间数')])}

{table(pair,[('metric','指标'),('mean_difference','V6−V5.1'),('ci95','双侧 95% CI'),('one_sided_95_bound','单侧 95% 下界'),('margin','容忍值'),('buildings','建筑数'),('noninferior','非劣性')])}

16 栋仍是小样本合成评价。即使某项非劣通过，也不构成真实项目中的性能保证。逐分布、逐条件、完整建筑及全部失败列在 [紧凑汇总](../../results/v6/compact/summary.json)。

总体 Space 增益主要来自走廊生成器。新 BSP 子集的 Space、Wall、Adjacency 平均值均小幅下降，仍处于冻结的 0.01 非劣界内；不能将总体正增益写成 BSP 上的全面改善。

{table(mainstats['domain_paired'],[('domain','新数据分布'),('metric','指标'),('mean_difference','V6−V5.1'),('ci95','双侧 95% CI'),('one_sided_95_bound','单侧下界'),('noninferior','0.01 非劣')])}

相对 Repaired-Full-V4 与 Repaired-RAEK-V5，V6 的 Space 和 Adjacency 在本组配对区间中改善；但 Repaired-RAEK-V5 的 Wall F1 明显更高，V6 并非所有指标最优。

{table(mainstats['strong_baseline_paired'],[('baseline','强基线'),('metric','指标'),('mean_difference','V6−强基线'),('ci95','双侧 95% CI')])}

## 3. E1：跨分布学习与原因分离

详见 [跨分布报告](CROSS_DOMAIN_DIAGNOSTICS.md)。相同候选/空间内核下，分类器替换解释了原建筑退化的大部分差异；候选、初始空间、外围护和 CCR/Cell 的单独替换也逐项保留。普通混合学习改善原建筑，但不能被称为已经统一解决两个分布。V6 的最终收益需要进一步拆分为语义、假设和选择性保护，不能全部归于图谱。

已接触诊断集的结果如下。`historical` 为预选 3 栋原建筑，`independent` 为预选 3 栋旧 BSP，`new_test` 是旧 V5.1 R1 的 12 栋建筑，三者均不是本轮新独立测试。旧 R1 这里仅取 clean H0 与 missing H0/H3/H5/I4，不能直接与原 96 条全条件均值比较。102 条与旧正式记录重叠的 Frozen-V5.1 输入，其 Space、Wall、Adjacency 均精确复现（最大绝对差 0）。

{table([r for r in summary['diagnostic']['by_cohort'] if r['method'] in ['Frozen-V5.1','Mixed-domain-V5.1','V6-Direct','V6-Selective']],[('cohort','已接触诊断来源'),('method','方法'),('buildings','建筑数'),('metrics.space_f1','Space F1'),('metrics.wall_surface_f1','Wall F1'),('metrics.adjacency_f1','Adjacency F1')])}

旧 R1 诊断子集仍出现 Selective 退化，原建筑的简单 Mixed 改善也大于保守 Selective。因而“保持并修复所有既有分布”尚未达成，不能只报告新测试的总体均值。

## 4. E2：语义干预与真实观测变化

严格干预 {len(inter['interventions'])} 项，全部通过率 {sum(r['passed'] for r in inter['interventions'])}/{len(inter['interventions'])}。包含真实观测 ID 复制、支持增加、有效冲突、条件失效、观测移除和候选切分。同一候选/其他上下文不变时，有效支持没有反向降低分数；冲突使分数下降；重复证据不提高支持；失效沿实际依赖传播。

这是机制语义验证，不等于准确率提升。三个可辨识性案例中，新增跨层证据改善评分方向，但仍存在低于接受阈值的未知状态。[实际阶段及干预 JSON](../../results/v6/evidence_interventions.json) 保存全部数值、受影响节点与实际几何。

## 5. E3：严格同池同信息比较

下面列获取后候选池、冻结阈值的比较，按域分别给出。Flat 和 KG 的逐候选概率严格相同（程序断言 1e-10），因此不能将图表达本身宣称为该静态批量任务的独立精度收益。其差异在依赖追踪、证据失效与增量管理，须用 E2/E4 评价。

{table(e3,[('domain','分布'),('method','方法'),('metrics.space_f1','Space F1'),('metrics.wall_surface_f1','Wall F1'),('metrics.adjacency_f1','Adjacency F1'),('candidate_calibration.brier','建筑平均 Brier'),('candidate_calibration.AP','建筑平均 AP')])}

全部 5,820 个池/模型/阈值行保留在服务器；仓库 CSV 保留逐案例指标。E1 的 pooled weighted AP 与这里逐建筑 AP 平均不是同一估计量，不能直接当成矛盾或提升幅度。Without-Polarity 是无约束同特征拟合；Without-Origin 与 Without-Contradiction 的零收益也保留，不预设每种消融必须下降。

## 6. E4 与 E5：固定几何更新及结构假设

E4 共 388 条记录：Fixed-Evidence、Feature-Recalculation、KG-Evidence-Update、KG-Update-Then-Revision。前三组正式结构未变；更新了置信度不等于自动提交结构。候选/观测哈希不变，外部新观测计数为零；真实新增观测另用 E2 实验。完整逐条件数据见 [E4 CSV](../../results/v6/compact/e4_cases.csv)。

E4/E5 是开发阶段预先完成的机制对照，使用当时固定候选阈值 0.6；没有在选择最终阈值 0.5 后回填或重选这些机制结果。

E5 195 条记录。严格组使用同一候选、相同概率和同一假设集合，只更换候选联合评分与去重的结构级评分；预算组使用相同初始池和上限，允许假设集合不同。独立/联合/分隔对照均使用相同 KG 候选概率，普通 Mixed 的判别变化已经在 E3 隔离。

{table(e5,[('domain','分布'),('method','选择/评分方式'),('buildings','有效建筑数'),('metrics.space_f1','Space F1'),('metrics.wall_surface_f1','Wall F1'),('metrics.adjacency_f1','Adjacency F1'),('metrics.mean_matched_iou','匹配 IoU')])}

严格假设集合哈希检查通过；拓扑割集只提供候选结构与可行性，不直接提供墙存在分数。若表中结构评分没有独立收益，该零/负结果同样属于研究结论。

E3/E4/E5 的建筑配对区间保存在 [机制配对统计](../../results/v6/compact/mechanism_paired.json)。E5 预选原建筑中有一栋参考无效，有效原建筑仅 2 栋、BSP 3 栋，属于小规模机制诊断，不能把其许多候选或信息条件当作大样本显著性。E3 的候选统计也随空间有效子集共同筛选，与 E1 包含全部墙面有效案例的样本范围略有不同。

## 7. E6：保护、撤销及同提案验收

新独立输入的 Space F1：改善 {types['improved']}、退化 {types['degraded']}、不变 {types['unchanged']}（逐条件描述，不能当成独立建筑样本）。正式判断使用前述建筑配对区间。Selective 对比实际 Hbase，并可撤销旧推断墙；观测墙不可撤销，事务回退和未受影响楼层均保留哈希检查。

{table(rev['proposal_summary'],[('policy','同提案回放策略'),('quality','评价侧类别'),('proposals','提案数'),('accepted','接受数'),('acceptance_rate','接受率')])}

这些回放使用相同提案和相同修改前状态，只改变验收策略；Always-Replace/Score-Only 等是局部反事实，不能当作重新运行后的完整算法轨迹。评价侧 beneficial/harmful 按 Space 变化优先、Wall 同分时补充判断，保留原始双指标差；Oracle 同时保留三指标 Pareto 关系。所有真值分析都位于评价脚本，不参与实际接受。

逐提案保留 `space_wall_tradeoff` 标记，避免把两指标冲突隐藏在单一类别中。对提交前后推断墙的物理并集作差，排除单纯分片变化：新独立集实际撤销了 {fmt(sum(t['removed_true_wall_area_m2'] for t in rev['physical_removals']))} m² 真实墙面对应的推断支持，撤销错误推断墙面 {fmt(sum(t['removed_false_inferred_wall_area_m2'] for t in rev['physical_removals']))} m²。这里的撤销暴露了错误风险，不能称为成功纠错。相反，验证集确有错误旧墙被撤销；该纠错效果没有在新独立/已接触诊断集普遍复现。新独立平均增益主要来自部分有效新增分隔与多数情况下保留基线。

## 8. E7：真实工程与 EnergyPlus

正式预选计划 {ep['planned']} 条，实际求解成功 {ep['solver_success']}/{ep['planned']}；状态分布 `{ep['statuses']}`。包含 reference 与所有转换失败条件，不将成功配对误差的较小分母当作成功率分母。开发 smoke 单列。

{table(ep['table'],[('regime','工况'),('method','方法'),('solver_success','求解成功'),('planned','计划'),('comparisons','配对数'),('heating.crosswalk_annual_zone_nmae','供暖 zone NMAE'),('cooling.crosswalk_annual_zone_nmae','制冷 zone NMAE'),('cache_hits','精确缓存复用')])}

{table(energy_pairs,[('regime','工况'),('metric','指标'),('mean_difference','NMAE 增量'),('ci95','双侧 95% CI'),('one_sided_95_bound','单侧 95% 上界'),('margin','容忍值'),('noninferior','非劣性')])}

建筑年度误差、空间逐时 MAE/RMSE、逐时峰值误差都在 [能耗汇总](../../results/v6/compact/energy_summary.json) 与 [能耗逐条件 CSV](../../results/v6/compact/energy_cases.csv)。IDF 由最终 RDF 工程图读回产生；边界/共享界面/空间到求解日志的映射保留服务器。求解成功只说明模型可计算，不证明分隔结构正确。由于控制采用 Ideal Loads，本结果是供暖/制冷热需求，不等同于实际设备用电或实测账单。

## 9. 失败、局限与可交付结论

主要局限：原空间参考存在数据质量问题；V6 的语义可信度依然有跨尺度校准偏差；同源并集是保守聚合，可能丢失相互独立但几何重合证据的额外信息；简单混合模型并未完全稳定；静态 Flat 与 KG 无独立精度差；Selective 的计算成本包括多个提案生成器；新测试全部为合成建筑。预算和未知状态没有被包装成成功重建。

结构非劣性 `{fmt(interp)}` 与能耗非劣性 `{fmt(energypass)}` 均只对应本轮冻结设置、列出的建筑和预定容忍界限。独立测试中的退化、无增益或求解失败保持原样，不用测试结果再选模型。

## 10. 文件与原始证据索引

- [方法与复现](METHODS_AND_REPRODUCIBILITY.md)、[跨分布分析](CROSS_DOMAIN_DIAGNOSTICS.md)。
- [独立逐案例 JSON](../../results/v6/compact/independent_cases.json)、[历史诊断](../../results/v6/compact/diagnostic_cases.json)、[消融](../../results/v6/compact/ablations_cases.json)。
- [修订/同提案回放](../../results/v6/compact/independent_revision.json)、[评价侧 Oracle](../../results/v6/compact/independent_oracle.json)。
- [实际定性图索引](../../results/v6/compact/qualitative_index.json)、[图片](../../figures/v6/)。图片明确说明按最大改善、最差残余或预选控制选取，不能代替总体统计。
- [冻结清单](../../configs/v6/method_freeze.json)、[独立数据清单](../../results/v6/test_inventory.json)、[关键推断代码](../../src/fur_v6/)、[运行脚本](../../scripts/v6/)。
- 服务器原始：`data/v6/`；`experiments/v6/matrix/<input>/<method>/<signature>/`；`interventions/`、`mechanisms/`、`risk_replay/`；`energy/`、`energy_cache/`。保留 geometry registry、RDF、IDF、SQL、逐时结果及失败日志，不全部同步本地。
'''
    write('EXPERIMENT_REPORT_V6.md',report);print('REPORTS 3',flush=True)

if __name__=='__main__':main()
