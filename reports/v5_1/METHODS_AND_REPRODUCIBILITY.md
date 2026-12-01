# RAEK-V5.1：实现与复现说明

本文描述实际执行的实现。定量结果见 [实验报告](EXPERIMENT_REPORT_V5_1.md)，公共几何与边界修订见 [基础诊断](FOUNDATION_DIAGNOSTICS.md)。研究要求原文保存在 [任务书](../../references/v5_1/RESEARCH_BRIEF_V5_1.md)。

## 版本、冻结与数据边界

远程计算目录为 `/mnt/sda/ubuntu/lkx/papers/paper_fur`，交付分支为 `research/v5.1`。V1—V5 原文件保持不变，适配实现在 `src/fur_v5_1/`。基准父提交为 `48d8534472efe9575c263c3a1d1f8fa8d80513f8`。

Phase A 曾出现一次明确的科学修订：初版 A0 未检查“加入未选候选仍应保持完整建筑”，亚毫米平行候选导致伪空间。A0 及其模型、冻结和失败数据保留，最终使用 A1 的共同 1 mm 精度、观测重复候选排除和不丢失短邻接段的 Cell 计算。详见 [修订记录](../../references/v5_1/SCIENTIFIC_REVISIONS.md)。这次修订发生在任何新独立测试生成之前。

基础冻结记录为 [foundation_freeze.json](../../configs/v5_1/foundation_freeze.json)。其中的文件表是当时的来源快照；进入 Phase B 后新增机制可以开发，冻结的公共核心为 `canonical.py`、`cell_view.py`、`candidates.py`、`evidence.py` 及所选模型。首轮 B0 于 04:57:20 UTC 冻结，最终审计发现确定性的作用域和控制操作实现错误。B0 全部交付与数据索引保存在提交 `ea9c45cd026a75526ccd9ff6851110c98aee2841`，不得与修订结果混合。

R1 修正整层替换集合、组合状态验收和 canonical 控制操作，并保持模型及所有参数不变。7 个旧失败输入、12 个开发控制条件和 32 个固定参数验证输入通过检查，39 次 canonical 对照调用实际完成；另有 64 条机制检查通过。**R1 于 2026-12-01 05:46:48 UTC（北京时间 13:46:48）重新冻结**，随后才生成不同种子的新独立建筑。文件散列、包版本、测试种子和能耗评价范围见 [method_freeze.json](../../configs/v5_1/method_freeze.json)，修订原因见 [科学修订记录](../../references/v5_1/SCIENTIFIC_REVISIONS.md)。B0 测试已被查看，明确降为诊断集。

| 数据 | 建筑数 | 使用方式 |
|---|---:|---|
| 新 BSP 开发集 | 8 | 候选标签训练、开发调试 |
| 新 BSP 验证集 | 4 | 模型与方法选择 |
| 已知 BSP | 12 | 既有失败诊断与历史比较；不再称盲测 |
| 历史测试建筑 | 12 | 既有条件比较；其中一栋没有缺墙版本 |
| B0 首轮独立建筑 | 12 | R1 的已接触诊断数据；保留首轮结果，不能重称盲测 |
| 冻结后新 BSP 测试集 | 12 | 独立评价，全部缺损版本按建筑分组 |
| 可辨识性受控案例 | 3 | 相同观测、不同真值与累积证据机制分析 |

新开发/验证/R1 测试种子基数分别为 5101001、5201001、5401001，步长 101；B0 采用 5301001，原始文件继续保留。新建筑包括 clean/missing 两种墙体版本及 H0/H3/H5/I4 四种信息条件；missing 以固定种子 5151 移除约 35% 内墙。历史与已知 BSP 主表使用 clean H0 及全部缺墙 H0/H3/H4/H5/I1/I4。历史旧开发和旧验证建筑只保留为来源，未用于新方法参数拟合。

[split_audit.json](../../results/v5_1/split_audit.json) 按去掉实体编号后的类别和三维顶点检查精确几何重复。该检查不等同于检测所有近重复或拓扑同构建筑。可辨识性中故意构造的同观测双真值不参与模型训练，也不冒充独立测试。

## 公共计算基础与证据模型

初始 CCR 是已有正式适配器实际运行的输出，准备文件含真实运行记录。所有候选在楼层、高度、几何位置上进行共同节点化、裁剪、去重和特征重算。动态查询使用同一管线。完整几何仅进入训练标签和评价脚本，推断函数接收观测准备对象及冻结模型，不接收文件名、缺陷标签或参考几何。

模型比较包括冻结 V4、统一逻辑回归和增加来源/目标特征的条件模型。按四个验证建筑的平均 Brier 选择 `Unified-C0.1`，阈值 0.6。条件模型虽然部分下游空间指标更好，但未在预先采用的模型选择标准上胜出，因此没有根据下游结果替换模型。完整同池结果见 [evidence_models.json](../../results/v5_1/evidence_models.json) 和 [model_geometry_diagnostics.json](../../results/v5_1/model_geometry_diagnostics.json)。

共同热工层先产生一个 `SharedInterface`，再生成两侧方向相反的边界。数值空间与建筑空间分开保存；坐标聚类、受保护微小空间坐标、孔洞保留、面分解、法向、配对、闭合、面积和体积均有逐对象审计。算法可能扩大极小伪空间以满足求解器尺度，这保证可计算性，不证明空间的物理真实性。不得用建筑总面积变化很小来掩盖微小热区的较大相对变化。

## 具体知识目标与可执行依赖

[knowledge_goals.py](../../src/fur_v5_1/knowledge_goals.py) 从悬空连接、有证据的内部候选、域不一致、未宿主开口等建立有范围的目标。没有悬空端点不排除完全缺失内墙；即使没有可触发目标，仍保存“未观测内部结构未知”断言。

| 目标类型 | 实际完成检查 |
|---|---|
| GeometricConnection | 指定连接目标的实际物理墙覆盖率至少 0.98 |
| StructuralHypothesis | 证据通过验收且形成相对初始空间的有效分隔；否则保留歧义 |
| SpatialSeparation | 选定分隔墙在实际分区中实现，未实现长度受限 |
| EngineeringRelation | 指定开口同时得到物理宿主和空间边界支持 |
| ComputationalAdmissibility | 语义、几何预检查通过且实际 EnergyPlus 接受 |
| DomainCompatibility | 空间域与观测支持域的对称差比例小于 0.005 |

RDF 分别保存 Acquisition、Evidence、Topology、Engineering、Decision，另存 Availability、Necessity、Applicability、Reliability、Validity。推断阶段的计算可接受性仅为 `PrechecksPassedAwaitingSolver`；实际模拟后，单独保存的 `solver_graph` 才记录 `SolverAccepted` 或 `SolverRejected`。不把“通过预检查”计为真实全年仿真成功。

[dependency_reasoner.py](../../src/fur_v5_1/dependency_reasoner.py) 实际查询 RDF 的 `requires`、`produces` 和 `canBeAddressedBy`。一个操作的前提为 AND，目标的候选操作为 OR。前置操作计算观测几何并把结果附在知识节点上，后续获取操作读取该节点；删除前提不会凭空获得相同事实。每次获取后独立运行目标验证，获取候选与目标满足分开。

调度优先级为残差 × 预计进展 × 目标重要性 /（操作与重算成本）。存在操作/几何版本去重、有限预算、深度限制与未解决状态。收益估计是可解释启发式，没有训练额外的策略网络。冲突通过有实际检查结果的 `ValidationResult`、`verifiedBy` 和 Conflicting 状态表达，并非每种负证据都有独立 `contradictedBy` 边。

## 假设搜索、自适应空间与事务

[hypotheses.py](../../src/fur_v5_1/hypotheses.py) 使用真实原子 Cell 对偶图及整数容量最小割，每个保留割都验证“割容量 = 跨分区边容量之和”。割种子需要目标相关的观测支持；辅助间隙需要共线观测锚点。拓扑影响用于规划，不提升墙体存在概率。相同共线墙段的证据按长度加权与唯一长度分组，避免靠碎片数量重复积累收益。

每次假设搜索均实际比较 H0（保持当前结构，分数为 0）。其他假设包括阈值组合、闭合组、割组合和有限束搜索。评分由相关性修正后的概率对数比、修改长度和保留既有空间的惩罚构成；可行性另检查辅助切割、极小空间、悬空长度和目标关系。H0 不重新生成空间。

初始 CCR 覆盖完整时保留其空间；覆盖不足时在对应楼层建立观测 Cell。具体结构假设可限制在初始空间内，受保护的作用域边界只作约束，不冒充观测墙。如果既有更新使该局部作用域不再成立，记录原因后升为楼层范围。未受影响的空间和观测几何检查精确保持。

[knowledge_transaction.py](../../src/fur_v5_1/knowledge_transaction.py) 在临时状态验证目标相关性、证据、观测保持、空间一致性、工程语义和数值可计算性；检查相对 H0 的收益与竞争间隔。R1 将 proposed 与同层保留的 outside 一并验证；整层替换必须包含全部原空间，before/after 使用相同范围。只有 Commit 更新正式结构并传播失效。RetainAlternative/Rollback 保留原正式状态、几何引用、版本和依赖；候选与审计记录仍保留。没有预先安装再删除临时结构，因此失败回退通过保持完整快照实现。

结构更新具有局部作用域，但最终公共热工边界为整栋建筑重建，**不是完全增量的热工求解器**。最终工程实体和关系导入 RDF 后，经 `engineering_view` 查询读回，作为 IDF 输入。

## 参数选择与比较方法

B0 模型选定后，在新验证集 32 个输入上比较 8 个组合：接受间隔 {0, 0.25}、竞争间隔 {0, 0.15}、结构目标种子概率 {0.35, 0.5}。按建筑平均 Space F1、墙 F1、误增面积、操作量依次选择。所选配置为接受间隔 0、竞争间隔 0、种子概率 0.35；这意味着验证集没有支持额外的正间隔，不应描述为“已证明严格间隔更优”。R1 不重新选择这些参数，只在同一验证集检验固定配置。候选概率、几何和类型化目标约束仍生效。

每层操作预算 48、结构假设预算 192，依赖深度 12、每层活动目标最多 12、单次评估最多 32 个假设、割种子最多 12、束宽 4、搜索轮数 2。完整参数见 [protocol.json](../../configs/v5_1/protocol.json)。共同模型不使用拓扑重要性修正存在概率。

耗时列测量读取准备对象后的实际推断和工程组装，不包括共同观测准备与初始 CCR，也不包括后续全年模拟；总记录耗时另包含参考侧指标。初始 CCR 准备日志保留在服务器。所有方法共享这一步输入，GeometryEvidence 的额外 CCR 重建计入其推断时间。并发运行的墙钟时间不能作为专用硬件微基准。

`Repaired-Full-V4` 复用 V3 联合重建与冻结 V4 重评分；`Repaired-RAEK-V5` 保留 R3 调度、独立捷径、搜索和反馈机制，适配共同候选、分类和边界；`Adaptive-Routing` 仅在可靠 CCR 与楼层 Cell 之间选择。它们属于明确记录的机制适配，不能当作重新运行未经修改的旧版数字。旧 R3 的预算按其原调度及重算使用，累计假设量单独报告；不同方法的单次“操作”成本并不相等。

E2 比较 Always/Availability/Need/Goal；E3 比较固定、扁平、前向、反向和完整目标推理，并真实删除依赖、屏蔽跨层替代路径、使用获取即完成的终止消融。E4 分为严格同池选择和同初始池动态获取。E5 包括端到端方法，以及对完整方法每个实际提案复位到同一之前状态的接受策略回放；后者只分离验收效应，不能当作完整策略轨迹。E6 在同一个观测/准备文件上分别评价开放和分隔真值，再累积加入真实观测。

`Without-Goal` 保留必要性诊断和类型化验收，取消候选视图/获取范围的目标限定，并采用“新增候选即完成”；因此它是这些具体环节的消融，**没有删除所有目标对象或目标相关性验证**。`Need-aware` 使用相同的这一控制路径。Always/Availability 控制允许尝试不适用操作，但 R1 的 canonical 操作实际执行共同工程检查，不再有 B0 的字典类型错误。执行失败按方法和干预分别列出，主动删除依赖所导致的预期失败不得归为完整方法的正常分支错误。

端到端 `Without-Revision` 保留初始候选评估与事务验收，仅关闭其后的动态获取和反馈，因而仍可能提交初始提案。同提案回放中的同名策略是“本次给定更新一律不接受”，两者不是同一种完整策略轨迹。`Validation-only` 记录检查但不回退；`Unconditional-Update` 同样直接提交，且共用审计代码也会记录检查。因此二者的正式决策等价，不能声称它们构成两个独立的验收机制。

紧凑结果沿用旧数据字段 `cohort=independent` 表示已知的 12 栋 BSP，只有 `cohort=new_test` 才是本轮冻结后新生成的 R1 独立测试；`new_test_b0` 为已接触诊断集。

## 指标、失败与模拟

Space F1 为三维 IoU ≥ 0.5 的匈牙利匹配；Wall、Adjacency、Split/Merge、1LSB/2LSB、工程关系与热需求沿用既有评价器。主表按建筑宏平均；失败 Space F1 计 0，其他不可取得的指标为缺测，并同时报告失败数。建筑级配对 bootstrap 为 5000 次、种子 5151，全部缺损版本随同一建筑重采样。

旧 `boundary_1lsb_area_f1` 对竖向边界采用精确线相交，亚毫米偏移也可能损失分数；保留该冻结指标，并在 [tolerant_boundary_metrics.json](../../results/v5_1/tolerant_boundary_metrics.json) 另报 3 cm 容差补充指标，不覆写旧值或据此选择方法。空预测、缺失宿主等缺测不填为完美分数。

实际引擎为 EnergyPlus 23.1，天气、引擎与完整 IDF 散列写入每次记录。统一与差异化工况使用既有 IdealLoads 体系，报告的是供暖/制冷热需求，不能解释为实际系统用电。差异化程序按观测水平几何坐标分配，不读取参考房间类别。

E8 预先选定所有 12 栋新测试与 6 栋历史/已知代表建筑，clean H0、missing H0、missing I4，四个主要方法、两种工况；另外在六栋指定建筑的两个缺墙条件上运行三个代表消融。参考也使用同一个数值边界构造器。记录转换、语义/几何检查、实际引擎和误差比较的不同状态；误差只在双方仿真成功时计算。

缓存只位于 `experiments/v5_1/energy_cache`，以 IDF、天气、引擎内容和输出协议为键，锁保护写入，验证压缩逐时输出完整性。中断缓存留存后重新运行；精确命中明确标为复用，不能算新启动。求解器消息经 IDF 面映射至共享界面与空间；此次冻结后发现的问题保留，不根据测试真值修墙。

## 运行入口与交付范围

在本机通过 `scripts/remote.ps1` 执行远程命令，使用现有 17891 反向代理，不启动重复隧道。以下命令从远程项目根目录运行，环境变量 `PYTHONPATH=src:third_party/moosas`，`OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=1`：

```bash
.venv_v2/bin/python scripts/v5_1/foundation_diagnostics.py --help
.venv_v2/bin/python scripts/v5_1/foundation_energy.py --workers 12
# R1 采用 B0 选定配置，执行固定参数验证；不重新选择模型或阈值
.venv_v2/bin/python scripts/v5_1/regression_r1.py --workers 24
# 仅首次冻结时运行；已有 freeze 不允许被覆盖
.venv_v2/bin/python scripts/v5_1/freeze_method.py
.venv_v2/bin/python scripts/v5_1/complete_experiments.py
.venv_v2/bin/python scripts/v5_1/analyze_results.py
.venv_v2/bin/python scripts/v5_1/qualitative_figures.py
.venv_v2/bin/python scripts/v5_1/write_report.py
```

`complete_experiments.py` 首先校验冻结散列，再准备新测试、运行主表与机制表、同池对照及真实全年模拟。已有内容寻址推断记录可以复用。`analyze_results.py` 是参考侧统计，不进入推断，也不改变模型。

Git/本机仅交付源码、配置、轻量模型、紧凑逐案例指标、定性图和报告。原始几何、候选视图、RDF/几何版本、事务快照、IDF、SQL、逐时输出及失败日志保留在服务器 `experiments/v5_1/` 与 `data/v5_1/`。每条结果含对应远程相对目录，可以从紧凑记录定位原始证据。
