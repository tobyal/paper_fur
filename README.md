# Engineering Knowledge-Constrained DM–BIM–BEM · V1 / V2 / V3 / V4 / V5 / V5.1 / V6

<!-- FINAL_CONSOLIDATION_START -->
## Integrated-EGKR 核心确认与条件性扩展

分支 `research/final-consolidation`，基于 Paper 冻结提交 `0b33a84`。完成 C1–C5 与独立 X1–X5；46/46 历史输入保留原 Full-V4 建筑空间，原 V4/Paper 冻结资产通过逐文件散列核验。

全部 170 条工程任务均有最终记录；72 个唯一实际求解源，其中 72 个成功年度 SQL 通过逐空间 8760 小时及能量守恒核验。C3 为 54/54，外围护控制 8/8；公开 C5 分别为 Paper-compatible 8/16、Integrated-EGKR 4/16。转换、资源限制及求解失败保留在分母中。

共同 BEM 下，相对 CCR 有 32/48 条记录由不充分变充分，相对仅观测模型为 4/48；这些条件/尺度/通道记录来自三栋建筑。X1 未证明普遍独立优势，X2 支持历史条件性来源替代，X3 没有增量速度收益，X4 仅为预计算候选的预算分配，X5 未发现首次充分位于中间状态的例子。

- [核心证据总报告](reports/final_consolidation/CORE_RESEARCH_EVIDENCE.md) · [贡献—证据索引](reports/final_consolidation/CONTRIBUTION_EVIDENCE_INDEX.md)
- [方法与范围](reports/final_consolidation/CORE_METHOD_AND_SCOPE.md) · [公开应用与失败](reports/final_consolidation/C5_PUBLIC_APPLICATION.md) · [扩展准入结论](reports/final_consolidation/extensions/EXTENSION_EVIDENCE_INDEX.md)
- [复现说明](reports/final_consolidation/REPRODUCIBILITY.md) · [建筑配对统计](results/final_consolidation/building_paired_statistics.json) · [真实求解审计](results/final_consolidation/delivery_audit.json)
- [紧凑结果](results/final_consolidation/) · [实际几何示例](results/final_consolidation/figures/) · [交付清单](results/final_consolidation/delivery_manifest.json)

原始观测、图谱、IDF、SQL 和逐时结果留在服务器；Git/本机只同步代码、配置、紧凑结果、定性图与报告。本轮不生成最终论文正文或概念框架图。
<!-- FINAL_CONSOLIDATION_END -->

<!-- PAPER_VALIDATION_START -->
## Paper-RAEK 核心机制与工程任务充分性验证

分支 `research/paper-validation`，基于冻结 V6 提交 `5db8b08`。完成已有模型共同基础比较、E1–E6 真实实验和 12 栋冻结后新建筑；新 E1 为 528/528 条产出，EnergyPlus 为 136/148 项条件成功（112 次新求解，24 次精确复用）。

热工范围分别为：受控 E5 132/132，公开应用 E6 4/16。公开案例的转换失败保留在计划分母中，未调用 EnergyPlus。

新建筑 actual R3 的候选覆盖为 100%，Paper-RAEK 缺失墙恢复为 0：既有模型判别与支持守卫仍构成边界。E2 的依赖引导与等价 Flat 查询没有独立准确率优势；E3 新 24 次更新与全量几何、知识状态及 IDF 一致，但耗时更长。E5 则显示建筑级任务达标不保证空间级达标；预选公开案例的实际失败完整保留。

- [总报告](reports/paper_validation/EXPERIMENT_REPORT.md) · [贡献—证据索引](reports/paper_validation/CONTRIBUTION_EVIDENCE_INDEX.md)
- [信息可恢复性](reports/paper_validation/INFORMATION_RECOVERABILITY.md) · [可执行知识机制](reports/paper_validation/EXECUTABLE_KNOWLEDGE_REASONING.md) · [任务充分性](reports/paper_validation/TASK_SUFFICIENCY.md)
- [方法与复现](reports/paper_validation/METHOD_INTEGRATION.md) · [公开应用](reports/paper_validation/REAL_BUILDING_VALIDATION.md) · [完整审计](results/paper_validation/delivery_audit.json)
- [紧凑结果](results/paper_validation/compact/) · [实际几何图](figures/paper_validation/) · [冻结清单](configs/paper_validation/method_freeze.json)

全部原始观测、图谱、IDF、SQL 和逐时数据留在服务器；Git/本机仅同步关键代码、配置、紧凑结果、图和报告。
<!-- PAPER_VALIDATION_END -->

## V6 工程证据推理与选择性结构修订

EKR-V6 基于冻结 V5.1 R1 实现观测证据图、适用性与正负语义约束、同源去重、假设级评分及 Hbase/新结构共同竞争。旧代码、模型与结果保留；102 条重叠诊断输入精确复现 Frozen-V5.1 的三项结构指标。

2026-12-01 完成 E1–E7。冻结后生成 16 栋新建筑（12 BSP、4 走廊），128 输入。V6-Selective Space F1=0.74111，Frozen-V5.1=0.73297；配对差 0.00814，95% CI [-0.00179, 0.02058]。结构与空间能耗非劣性通过 0.01 容忍界，但不代表显著优越或零误修改：新 BSP 小幅退化、一个 clean H0 被误改，Direct 仍低于基线，旧 R1 诊断子集也有退化。全部负结果见报告。

V6-Direct/Selective 均完成 128/128。EnergyPlus 全计划 738/740（两条 CCR 空空间转换失败）；V6-Selective 为 96/96。472 次新求解、266 次精确缓存复用分别记录，不混淆记录数与引擎运行次数。

- [V6 正式实验报告](reports/v6/EXPERIMENT_REPORT_V6.md)
- [跨分布退化诊断](reports/v6/CROSS_DOMAIN_DIAGNOSTICS.md) · [方法与复现](reports/v6/METHODS_AND_REPRODUCIBILITY.md)
- [冻结清单](configs/v6/method_freeze.json) · [逐案例与配对统计](results/v6/compact/) · [完整交付审计](results/v6/delivery_audit.json)
- [实际案例图](figures/v6/) · [源代码](src/fur_v6/) · [研究任务](references/v6/RESEARCH_BRIEF_V6.md)

分支 `research/v6`。原始观测、图谱、仿真和失败日志继续留在服务器，本地/Git 只保存关键代码、模型、配置、紧凑结果、必要图片和报告。


## V5 R3 可执行知识依赖图与拓扑引导恢复

RAEK-V5 按补充研究设计实现 RDFLib 权威知识图、类型化 AND-OR 反向搜索、约束分隔割集、观测支持的候选动态获取及失效传播。最终 BEM 的空间、边界、归属、配对和宿主关系从 RDF 提取。Graph-of-Skills 与 CoG 用作机制适配参考，未声称官方任务复现。

本轮完成 9,062 条重建方法结果（状态 `{'ok': 9038, 'empty_or_boundary_failed': 24}`）、560 条严格共同候选池/同墙控制，以及 582 个真实能耗条件（状态 `{'failed': 406, 'ok': 176}`）。122 组唯一成功 SQL 通过全年小时数和守恒审计。12 栋 BSP 受控建筑在初始 R0 冻结后生成；R2 修正节点类型与执行 ID，R3 再修正浮点最小割的不一致分隔，均发生在检查部分独立结果之后，因此不能称为完全未触碰的盲测。模型、目标权重和预算未重调；R3 采用固定 1e-6 数值精度的整数容量及严格割集证书。

独立建筑的 RAEK Space F1 建筑宏平均为 0.60276；相对 Full-V4 的配对差值 -0.02417，95% 建筑 bootstrap 区间 [-0.03207, -0.01636]。完整增益、退化、零增益和失败见报告，受控合成结果不能外推为真实建筑泛化。

新受控建筑的 RAEK 能耗条件中，成功 0/72。成功条件不足时不能估计新建筑上的能耗改善；全部失败和实际 EnergyPlus 错误均保留，不能用历史成功样本替代这项工程兼容性结果。

- [V5 实验报告](reports/v5/EXPERIMENT_REPORT_V5.md) · [浏览器版](reports/v5/EXPERIMENT_REPORT_V5.html)
- [知识机制补充设计](references/v5/KNOWLEDGE_MECHANISM_ADDENDUM.md) · [实施与边界](references/v5/IMPLEMENTATION_PROTOCOL.md) · [来源核查](references/v5/SOURCE_AUDIT.md)
- [逐条件与紧凑统计](results/v5/tables/) · [最终审计](results/v5/final_audit.json) · [原始材料索引](results/v5/server_inventory.json)
- [实测图表](figures/v5/) · [R3 冻结协议](configs/v5/frozen_protocol_r3.json) · [初始冻结](configs/v5/frozen_protocol.json) · [七组实验映射](configs/v5/experiment_groups.json)
- [R3 修订检查](results/v5/revision_checks_r3.json) · [R2 修订检查](results/v5/revision_checks_r2.json) · [数值修订说明](references/v5/R3_NUMERICAL_REVISION.md) · [V4 标签重复修正](results/v5/v4_revision/)

研究分支为 `research/v5`。正式实现位于 `src/fur_v5_r3`，操作、输出知识和执行记录从注册起具有独立 ID，直接导出 `final_graph`。初始代码、图谱与失败记录保留在服务器，全部受影响方法重新执行。有限重现入口为 `PYTHONPATH=src:third_party/moosas .venv_v2/bin/python scripts/v5_r3/execute.py`；存在的成功或失败结果均保留并跳过，不能将缓存重跑解释为新测量。

原始观测、全部候选/图谱、IDF、SQL 和逐时输出只留在服务器。本机与 Git 同步关键源码、轻量配置、紧凑表、必要图和报告。能耗条件包含按完整 IDF/天气/引擎哈希复用的成功或明确 Fatal 拒绝记录，超时不复用；条件数不等于新引擎运行次数。

## V4 建筑工程信息可用性与知识联合推断

V4 在相同建筑与缺陷上构造 H0—H5、I1—I4 信息条件，检验水平面分片、多源候选覆盖、证据分类器适配及工程知识的独立增益。通过 Classifier-Cell 和相同假设池的约束/反馈对照，区分空间构造与知识推断；同时保存概率校准、竞争空间假设、结构保持、实际工程转换和全年 EnergyPlus 结果。所有失败条件与零增益结果保留，历史测试范围仍按探索性版本比较解释。

本轮完成 664 个正式输入、7,922 条方法结果（7,903 条完成转换、19 条空间/边界失败），以及 445 个能耗条件（441 成功、4 个真实仿真失败）。203 组独立成功仿真输出通过全年 SQL 与守恒审计。H3 严重内墙缺失历史子集的主要收益来自分类器适配；新增两项推理惩罚最终选为零权重，未宣称其带来额外提升。

- [V4 实验报告](reports/v4/EXPERIMENT_REPORT_V4.md) · [浏览器版](reports/v4/EXPERIMENT_REPORT_V4.html)
- [方法与复现](reports/v4/METHODS_AND_REPRODUCIBILITY.md) · [完整研究任务](references/v4/RESEARCH_BRIEF_V4.md)
- [逐条件与汇总表](results/v4/tables/) · [最终审计](results/v4/final_audit.json) · [原始材料索引](results/v4/server_inventory.json)
- [真实几何定性图](figures/v4/) · [冻结协议](configs/v4/frozen_protocol.json) · [分类器与规则](configs/v4/models/)

研究分支为 `research/v4`。V1—V3 原实现和历史结果保持不变；V4 原始观测、全部候选/假设、工程图、IDF、SQL 和逐时输出留在服务器。本机与 Git 仅同步关键源码、配置、轻量模型、紧凑统计、必要定性图和报告。

## V3 几何证据与工程约束联合推断

GEKR-V3 在 V1/V2 基础上训练轻量候选可信度模型，通过竞争墙体假设与原子单元组合重建空间，并保存工程约束、保持项和反馈的实际作用。包含共同候选池对照、完整缺陷矩阵、消融、工程关系及统一／差异化运行工况实验。历史测试数据已在前两版分析，结果按探索性历史比较解释。

- [V3 实验报告](reports/v3/EXPERIMENT_REPORT_V3.md) · [浏览器版](reports/v3/EXPERIMENT_REPORT_V3.html)
- [方法与复现](reports/v3/METHODS_AND_REPRODUCIBILITY.md) · [来源与实现边界](references/v3/SOURCE_AUDIT.md)
- [逐条件与汇总表](results/v3/tables/) · [最终审计](results/v3/final_audit.json) · [服务器原始材料索引](results/v3/server_inventory.json)
- [科研图表](figures/v3/) · [冻结协议](configs/v3/frozen_protocol.json) · [轻量证据模型](configs/v3/evidence_model.json)

V3 的原始几何、候选、全部假设、图谱、IDF、SQL 和逐时输出留在服务器。按用户要求，Git 和本机只同步关键代码、模型参数、必要统计、图表和报告，不再制作完整原始数据的本机镜像。全新环境需先准备或恢复 V1 数据及历史几何产物，再按 V3 方法说明运行。

## V2 多模块探索实验

V2 实现 M1–M7 独立调用、逐模块替换、跨模块组合与完整仿真链。正式几何矩阵为 3,610 条（3,537 成功、73 失败）；包含 CAGE/PolyRoom 的 142 条官方预训练推理、相同原始输入的 213 条几何对照，以及 24 栋建筑的 ULTRA/工程知识实验。统一热工流程包含 6 栋建筑、7 条路线、161 个条件：121 条完成全年模拟，37 条在转换前失败，3 条被 EnergyPlus 拒绝。失败原因与全部实际结果见报告。

- [V2 实验报告](reports/v2/EXPERIMENT_REPORT_V2.md) · [浏览器版](reports/v2/EXPERIMENT_REPORT_V2.html)
- [方法与复现接口](reports/v2/METHODS_AND_REPRODUCIBILITY.md) · [方法/文献登记](references/v2/method_registry.json)
- [案例与汇总表](results/v2/tables/) · [执行登记](results/v2/experiment_registry.json) · [最终审计](results/v2/final_audit.json)
- [真实输出诊断图](figures/v2/) · [冻结协议](configs/v2/frozen_protocol.json) · [完整交付校验](results/v2/delivery_manifest.json)

已有 V1 输入与依赖时，在 Linux 运行：

```bash
bash scripts/v2/bootstrap.sh
bash scripts/v2/reproduce.sh
```

新环境先按下方 V1 安装步骤获取原始数据，再运行 `scripts/inspect_data.py` 和 `scripts/prepare.py`；不需要先重做 V1 全部实验。V2 使用独立环境和结果目录。当前原生 MOOSAS 的 26.1 导出、历史论文包的 23.1 原生路线与统一热工的 23.1 模拟分开记录。bim2sim 仅完成 IFC/依赖检查；部分文献采用机制适配或暂缓，实际边界见方法登记。V1 test 已用于诊断，本轮不宣称新留出数据的泛化。

## V1 已完成实验

本项目已完成 72 个唯一建筑、24 个核心建筑、423 个缺陷模型、2,922 次转换运行和 99 个能耗模型条件的 V1 实验。

- [完整实验报告](reports/v1/EXPERIMENT_REPORT_V1.md) · [浏览器版报告](reports/v1/EXPERIMENT_REPORT_V1.html)
- [结果摘要](results/v1/summary.json) · [逐案例结果](results/v1/case_metrics.csv)
- [科研图表](figures/v1/) · [实验表格](results/v1/tables/)
- [来源与版本](references/SOURCES.md) · [研究任务](references/RESEARCH_BRIEF_V1.md)

执行目录：`ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur`。本机镜像：`E:\0-paper_projects\paper_fur`。

```bash
export http_proxy=http://127.0.0.1:17891 https_proxy=http://127.0.0.1:17891
bash scripts/bootstrap.sh
bash scripts/reproduce.sh
```

正式结果对应固定 MOOSAS 提交 `a933c6f84d421d2efcfe32ec4be6995c33034ffe`、EnergyPlus 23.1。BTG 和部分原始 IDF 的实际失败保留在报告；供暖/制冷为理想热需求。完整研究边界、失败数量及指标定义请以报告为准。

## Git 归档范围

本仓库保存研究代码、配置、测试、文献与数据来源元信息、中文实验报告、科研图表的 PNG/SVG（部分版本含 PDF）、绘图数据、结果表和案例级评价记录。数据文件、第三方软件、虚拟环境和大体量逐案例仿真目录由 `.gitignore` 排除，可按上面的脚本恢复环境与数据。

完整 V1 交付归档为 `artifacts/paper_fur_v1_full.tar.gz`，同时保存在上述服务器工作目录和本机目录中，大小 645,797,018 字节，SHA-256：`88cf6680d187d4f7638c85e86927169d2fae76a8e52d34035033452cc12951f9`。该归档包含 27,761 个已校验文件；Git 中后续增加的仓库说明和版本管理配置单独维护。

在 Linux 克隆本仓库后，运行 `bash scripts/bootstrap.sh` 获取固定版本依赖和公开数据，再运行 `bash scripts/reproduce.sh` 重建实验结果。逐案例仿真原始文件保存在完整归档中，报告里的 `experiments/` 路径对应解包后的目录。
