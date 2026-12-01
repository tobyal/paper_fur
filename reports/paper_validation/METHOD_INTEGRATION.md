# Paper-RAEK 方法集成与复现

本轮是既有机制的实际集成验证，基础提交 `5db8b0874d6546d4088eae8ae9a51deb086be365`，分支 `research/paper-validation`。没有训练新分类器，没有拼接历史版本的最高指标。旧源码与配置 273 个文件逐项校验，所有新增实现隔离在 `src/fur_paper`、`scripts/paper_validation` 和同名配置/结果目录。

## 实际执行链

观测几何 → V3 规范化与 V5.1 Cell 初始空间 → 按来源许可生成候选并统一节点化 → V6 来源、条件和支持几何 → 既有证据模型 → 观测候选闭合产生 KnowledgeGoal → 支持/冲突和实际分隔验收 → V5.1 规范共享界面 → RDF 工程实体 → IDF → 实际 EnergyPlus。

初始 Cell 只使用观测墙，避免先由 CCR 水平分片推断空间再暗中将其当成已观测墙。Paper-RAEK 主重建线路查询全部许可证据；预算自适应查询在 E2 独立机制实验中执行，不能把主线路描述为已经按 E2 策略节省查询。

| 模块 | 继承与本轮改动 | 实现入口 |
| --- | --- | --- |
| 候选/观测 | V3/V4 多源候选与 V5.1 Cell；来源开关在原始候选产生前生效 | [src/fur_paper/paper_pipeline.py](../../src/fur_paper/paper_pipeline.py) |
| 特征协议 | 原 V3/V4 特征方程在共同 Cell 上下文重算；V6 协议单列 | [src/fur_paper/feature_protocols.py](../../src/fur_paper/feature_protocols.py) |
| 证据与来源 | 继承 V6 EvidenceContext/EvidenceGraph，内容来源去重，条件决定适用性 | [src/fur_v6/evidence_semantics.py](../../src/fur_v6/evidence_semantics.py) |
| 知识目标 | 观测 Cell 候选闭合，AND 结构要求与 OR 查询路径；真实几何分隔验收 | [src/fur_paper/minimal_support.py](../../src/fur_paper/minimal_support.py) |
| 可执行依赖 | 继承 V5.1 Reasoner.ready/execute/run，回调执行真实几何证据查询 | [src/fur_v5_1/dependency_reasoner.py](../../src/fur_v5_1/dependency_reasoner.py) |
| 知识更新 | RDF 失效传播、来源历史和断言更新；同/邻层保守候选范围；重新装配 | [src/fur_paper/dependency_update.py](../../src/fur_paper/dependency_update.py) |
| 拓扑补充 | 已有 Cell 闭合组在相同合格候选与预算中作排序对照 | [src/fur_paper/topological_criticality.py](../../src/fur_paper/topological_criticality.py) |
| BEM 与数值 | V5.1 assemble、V3 公共导出与相同理想负荷/天气；真实求解 | [scripts/paper_validation/simulation.py](../../scripts/paper_validation/simulation.py) |


## 已有模型的共同基础比较

57 栋 × 3 种输入 × 7 个既有评分协议 × 是否支持守卫 = 2,394 条开发/验证记录。44 栋开发，13 栋验证；guarded 集成在验证集上选择。效用为缺失恢复、分隔恢复、Space F1、Adjacency F1 的可用均值，减去 `0.1*tanh(false_m²/100) + 0.2*(1-cleanSpace) + 0.1*tanh(cleanFalse_m²/100)`。这不是单独优化 Brier 分数。

| 模型 | 支持守卫 | 验证效用 | 缺失恢复 | 分隔恢复 | Space F1 | 错误新增 m² | 完整 Space F1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GeometryEvidence-V3 | 否 | 0.4630 | 0.5035 | 0.4219 | 0.8854 | 88.0462 | 0.9786 |
| GeometryEvidence-V3 | 是 | 0.4627 | 0.5023 | 0.4219 | 0.8854 | 88.0462 | 0.9786 |
| Horizontal-Robust-V4 | 否 | 0.6853 | 0.9509 | 0.8155 | 0.9369 | 213.6330 | 0.9619 |
| Horizontal-Robust-V4 | 是 | 0.6824 | 0.8930 | 0.7796 | 0.9332 | 111.8854 | 0.9619 |
| Horizontal-Robust-V4-Common | 否 | 0.6853 | 0.9509 | 0.8155 | 0.9369 | 213.6330 | 0.9619 |
| Horizontal-Robust-V4-Common | 是 | 0.6824 | 0.8930 | 0.7796 | 0.9332 | 111.8854 | 0.9619 |
| Original-domain-V6 | 否 | 0.7528 | 0.9908 | 0.9377 | 0.9386 | 123.2921 | 0.9422 |
| Original-domain-V6 | 是 | 0.7115 | 0.9146 | 0.8601 | 0.9305 | 110.2384 | 0.9422 |
| Source-conditioned-V6 | 否 | 0.3640 | 0.7993 | 0.3917 | 0.7714 | 872.8316 | 0.6879 |
| Source-conditioned-V6 | 是 | 0.3549 | 0.7690 | 0.3833 | 0.7724 | 512.3876 | 0.6883 |
| Semantic-KG-V6 | 否 | 0.6303 | 0.9253 | 0.7399 | 0.9031 | 143.5642 | 0.9184 |
| Semantic-KG-V6 | 是 | 0.6180 | 0.8761 | 0.7399 | 0.9031 | 143.5642 | 0.9184 |
| Frozen-V5.1-Scorer | 否 | 0.0598 | 0.0848 | 0.0784 | 0.7038 | 569.9010 | 0.6728 |
| Frozen-V5.1-Scorer | 是 | 0.0598 | 0.0848 | 0.0784 | 0.7038 | 569.9010 | 0.6728 |


最终采用既有 **Original-domain-V6**，分类阈值 `0.6`，适用支持至少 0.5，冲突比例至多 0.02。原模型文件为 `configs/v6/model_families/Original-domain.json`，本轮副本见 [configs/paper_validation/evidence_model.json](../../configs/paper_validation/evidence_model.json)。模型权重和阈值没有在新测试上重调。所选模型开发阶段仍存在完整输入错误新增结构，不宣称完整保护完美。

这里的“原始 V3/V4”指原始**特征方程**；初始空间、节点化候选和工程装配已统一，属于机制适配对照，不是完整原管线数值复现。CCR-Full 调用保留的官方 CCR 实现，在公共导出基础上评价，访问关闭水平证据时对其输入作相应投影。CCR 不显式输出本轮物理墙候选，候选覆盖标为 NA；空间恢复和物理墙恢复分别解释。

本节模型选择统计对应验证建筑的全楼评价；E1 的信息干预则以固定目标楼层为主要分母，缺陷构造和几何尺度也不同。不能将两个表的数值下降全部归因于单一模块，具体新 R3 拒绝原因由存储候选及冻结模型分解另行分析。

选择阶段的入域条件是“楼内至少出现一个 A/B 层”，然后评价全楼，并非把所有评价楼层都限定为 A/B。非完整输入的选择统计同时要求参考空间有效；因此无效空间参考案例的墙体原始指标虽然保留在逐行 CSV，也未混入该选择效用。所选模型各项实际建筑分母为 `{'missing_recovery': 12, 'separation_recovery': 12, 'space_f1': 12, 'adjacency_f1': 12, 'false_added_wall_m2': 12, 'clean_false_added_wall_m2': 13, 'clean_space_f1': 12}`，不能将表中所有指标都解释为 13 栋完整有效评价。

## 冻结、修订与执行记录

冻结前修正过 E2 字典调度、自动目标受目标层限制，以及 E3 只比较几何而未检查当前知识状态的问题。最终 E2 使用真实继承执行器，自动目标遍历所有观测楼层；E3 同时比较物理几何、空间、边界、知识状态与 IDF。旧草稿及失败记录位于服务器 `experiments/paper_validation/revisions/`，未删除或计入正式测试。最终 13 项控制检查、112 个开发查询策略等价检查和 24 次开发更新检查通过后才冻结。运行后的统计/报告/绘图脚本不属于科学选择冻结，科学源码与配置的哈希必须保持不变。

**冻结后的 E6 运行调度修订单独披露。** public_10 的逐候选跨层查询存在大量重复计算。最初尝试提前执行原有空支持返回条件，259 次查询逐记录、逐顺序相等（其中大案例抽查 7 个索引），但串行耗时仍长；该未完成尝试和原始 849.82 秒准备结果均保留。最终执行改为 16 个独立进程调用**未经修改的冻结 EvidenceContext.evidence**，按完整观测、楼层上下文及有方向候选几何建立精确缓存，供相同输入的域判定与评分复用。缓存返回深拷贝，语义条件、记录顺序、模型和装配规则均不变，并以固定候选重新串行计算核验缓存身份。

E1–E5 及其他公开案例没有改动。public_10 属于公开应用上的执行调度修订，不能将其耗时当作原串行实现的基准。最终调度、源码哈希、实际查询批次、命中数及旧尝试见 [configs/paper_validation/public_parallel_revision.json](../../configs/paper_validation/public_parallel_revision.json)、[scripts/paper_validation/public_parallel.py](../../scripts/paper_validation/public_parallel.py)、[results/paper_validation/delivery_audit.json](../../results/paper_validation/delivery_audit.json)；前一短路尝试的检查仍保留在 [configs/paper_validation/public_runtime_revision.json](../../configs/paper_validation/public_runtime_revision.json)，不当作最终查询实现。

没有使用参考墙直接创建所有推断目标。参考只在 `scripts/paper_validation` 的受控缺陷、评估及明确标注的指定真目标/直接观测控制中读取。E5 Reference 和声明的 Open/Partitioned 物理情景只进入评估与仿真。

## 可重复入口

在服务器工作目录及已有 V1–V6 固定依赖/数据上运行，Python 为 `.venv_v2/bin/python`。新环境须先按仓库原有安装说明获取固定数据与依赖；Git 不包含原始 `.geo`、RDF、SQL。具体环境版本和天气/引擎哈希见 [results/paper_validation/delivery_audit.json](../../results/paper_validation/delivery_audit.json)。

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
