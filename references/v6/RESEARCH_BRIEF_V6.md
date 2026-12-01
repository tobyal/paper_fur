# EKR-V6：工程证据驱动的知识图谱推理与性能保持型自适应重建

## 1. 本次研究目标

基于当前 `research/v5.1` 分支的正式 R1 实现及实验结果，继续开展 V6。

基础提交：

`e1daed55d5bb96aa88b50bf053d904efda72841e`

本次研究主线为：

**Evidence-Grounded Engineering Knowledge Graph Reasoning for Adaptive DM-BIM-BEM Reconstruction**

即面向自适应 DM-BIM-BEM 重建的工程证据驱动知识图谱推理。

继续保持从不完整建筑几何恢复工程结构、建筑空间、工程拓扑及工程知识，进一步完成自动化模型转换与建筑性能计算的总体研究任务。

V6 的核心变化是：

**将知识图谱从主要负责工程操作调度、知识目标管理及结果验证，进一步发展为能够直接参与工程证据判别和结构真实性推断的计算机制。**

重点解决：

1. 不同建筑数据分布下，工程证据模型的稳定性；
2. 工程证据的语义、适用条件及依赖关系；
3. 有效工程证据增加后，知识推断的语义一致性；
4. 多源相关证据的可靠融合；
5. 从独立候选墙体推断发展为结构假设级知识推理；
6. 在保持 V5.1 已有性能的基础上，选择性接受新的知识推断。

本次不再扩大知识操作库或重新设计整个工程重建系统。

---

# 2. V6 的研究基础与性能保护要求

## 2.1 保留 V5.1 的有效计算基础

以下模块原则上保持冻结。

| 模块 | V6处理方式 |
|---|---|
| Geometry Normalization | 继承V5.1 |
| 共同1 mm推断精度 | 保持 |
| Cell Geometry Kernel | 保持 |
| Canonical Shared Interface | 保持 |
| CCR及Cell自适应空间构造 | 继承 |
| Knowledge Goal | 继承 |
| Need-aware Applicability | 继承 |
| AND-OR Dependency Reasoning | 继承 |
| Topological Separator Search | 作为结构假设生成工具 |
| Transactional Revision | 继承并适配新证据推理 |
| KG-driven BEM | 保持 |
| EnergyPlus | 保持 |

不得因为 V6 新机制的实现而改变原有几何基础、数值边界或热工设置。

如发现必须修复的实现问题，应建立单独修订记录及共同基础对照，量化其影响，避免与新增知识推理收益混合。

## 2.2 保留 Frozen-V5.1

建立完全独立的 V6 分支及代码目录。

保留原 V5.1 R1 代码、模型、配置、冻结协议和实验结果。

在全部主要比较中保留：

- Frozen-V5.1；
- Repaired-Full-V4；
- Repaired-RAEK-V5。

Frozen-V5.1 必须能够使用其原有配置复现相应结果，而不是将 V6 新分类器安装到旧方法上后继续称为 Frozen-V5.1。

使用 V6 公共证据模型适配的基线，应明确采用不同的方法名称。

## 2.3 已有性能保护目标

| 指标 | V5.1已有结果 |
|---|---:|
| 新BSP测试Space F1 | 0.7563 |
| 新BSP测试Wall F1 | 0.8934 |
| 新BSP测试Adjacency F1 | 0.5795 |
| BSP Clean H0 Space F1 | 1.0000 |
| BSP Clean H0误增墙面积 | 0 m² |
| 独立推断成功 | 96/96 |
| E8预选能耗成功 | 540/540 |

上述结果作为性能回归诊断参照。

同时注意：

V5.1 在历史完整建筑上的 Space F1 仅为0.6165，因此不能将其全部行为视为需要保护的正确结构。

V6 既需要保持 BSP 分布中的已有性能，也需要恢复历史建筑中的有效重建能力。

正式测试前确定性能非劣性容忍范围。

建议默认采用：

- Space F1、Wall F1、Adjacency F1 的建筑宏平均容忍下降范围为0.01；
- 完整建筑保持实验重点检查新增错误墙体及空间拓扑变化；
- 空间级供暖、制冷 NMAE 的容忍增加范围为0.01；
- 实际工程转换成功率不得通过排除失败条件获得改善。

上述容忍范围在开发阶段可以依据工程需求进一步论证，但必须在正式测试前冻结。

使用建筑级配对区间评价非劣性，不能仅根据平均值接近就宣称性能得到保证。

---

# 3. V6 整体计算路线

```text
Incomplete Building Geometry
              ↓
V5.1 Geometry Processing
              ↓
Initial CCR / Cell Reconstruction
              ↓
Engineering Knowledge Goal Diagnosis
              ↓
Engineering Evidence Graph Construction
              ↓
Conditional Evidence Applicability Reasoning
              ↓
Semantically Constrained Evidence Fusion
              ↓
Structural Hypothesis-level Reasoning
              ↓
Performance-preserving Knowledge Revision
              ↓
Final Engineering Knowledge Graph
              ↓
Canonical Engineering Model Transformation
              ↓
Engineering Performance Computation
```

本次新增核心机制：

| Mechanism | 计算目的 |
|---|---|
| Engineering Evidence Graph | 形式化工程证据、来源、适用条件及冲突 |
| Knowledge-guided Evidence Reasoning | 利用知识关系计算工程断言的可信性 |
| Hypothesis-level Reasoning | 推断竞争建筑结构及空间划分 |
| Selective Knowledge Revision | 在保持已有能力的前提下接受新知识 |

其中，前两个机制负责工程知识真实性推断，第三个机制负责将证据推断转化为整体工程结构，第四个机制负责实际更新及性能保护。

---

# 4. Phase A：跨数据分布的证据模型诊断与修复

这是 V6 必须首先完成的阶段。

## 4.1 当前问题

V4 分类器能够适应原有规则建筑，但在新的 BSP 建筑中产生大量高置信度错误。

V5.1 分类器显著改善 BSP 数据中的候选判别，却使历史建筑发生严重过分割。

目前尚不能将历史性能下降完全归因于分类器，因为候选生成、几何预处理及外围护策略也发生了变化。

因此，首先通过严格受控实验分离这些因素。

## 4.2 数据组织

充分利用现有建筑数据。

| 数据 | 用途 |
|---|---|
| 原V3/V4的44栋开发建筑 | 原建筑分布训练 |
| 原V3/V4的13栋验证建筑 | 原建筑分布验证 |
| V5.1的8栋BSP开发建筑 | BSP分布训练 |
| V5.1的4栋BSP验证建筑 | BSP分布验证 |
| 历史测试、已知BSP、B0及R1测试 | 已接触诊断与历史比较 |
| V6冻结后新建筑 | 最终独立评价 |

全部训练和验证建筑重新使用 V5.1 共同候选处理、节点化及特征计算机制。

不能直接混合不同版本生成的旧候选特征。

按建筑划分全部缺损版本，避免同一建筑的不同信息条件跨越训练、验证和测试集合。

## 4.3 跨分布模型对照

首先继续使用轻量级逻辑回归。

| Model | 训练方式 |
|---|---|
| Frozen-V4 | 原冻结模型 |
| Frozen-V5.1 | 当前冻结模型 |
| Original-domain | 原建筑分布训练 |
| BSP-domain | BSP建筑分布训练 |
| Mixed-domain | 两类建筑联合训练 |
| Balanced Mixed-domain | 按建筑及分布均衡训练 |
| Source-conditioned | 增加候选来源和局部信息状态 |

各模型使用相同候选集合及共同几何基础。

原冻结模型使用其对应的特征计算协议，另外提供统一特征下的适配对照，不混淆两者。

评价：

- Candidate Precision、Recall、AP；
- Brier Score、ECE；
- 高置信度错误；
- 面积加权墙体恢复准确性；
- Space F1、Adjacency F1；
- 完整建筑误增结构；
- 不同信息条件及不同建筑分布的性能。

模型选择不能只考虑某一分布上的总体 Brier Score。

采用两个建筑分布的验证结果共同选择，重点检查最差分布表现、下游空间结果及完整结构保持。

具体选择规则在模型拟合前确定。

## 4.4 历史性能退化的因果诊断

在原有开发及验证建筑上，控制以下因素。

| 计算因素 | 对照 |
|---|---|
| 分类模型 | 原模型、BSP模型、混合模型 |
| 候选集合 | 原V4候选与V5.1统一候选 |
| 外围护策略 | V4 EvidenceAware与当前策略 |
| 初始空间 | 原方法与当前CCR准备 |
| 空间生成 | 相同选墙下CCR与Cell |

优先采用同候选池模型对照及逐项替换。

恢复 V4 的外围护策略可以作为诊断及可选改进，但不能未经验证直接覆盖 V5.1 基础。

本阶段形成稳定的跨分布证据强基线。

如果简单混合训练已经解决部分问题，应将其作为正式强基线，而不是把其收益归因于知识图谱。

---

# 5. Phase B：Engineering Evidence Graph

这是 V6 的第一个核心新增模块。

## 5.1 计算目的

在现有工程实体、知识目标及恢复操作图谱基础上，建立能够直接支持真实性推断的工程证据图。

不再仅保存候选特征及分类概率。

重点表达：

- 证据来自哪个实际观测对象；
- 证据支持或反对哪项工程断言；
- 证据在什么条件下成立；
- 证据之间是否共享来源；
- 证据发生变化后哪些工程知识需要重新计算。

## 5.2 知识节点

继续采用 RDFLib 与版本化几何注册表。

新增或扩展以下计算对象。

| Node | 实际含义 |
|---|---|
| Observation | 真实观测墙体、水平面、开口及几何对象 |
| EvidenceAssertion | 对实际观测工程含义的判断 |
| ApplicabilityCondition | 证据成立的必要条件 |
| EvidenceOrigin | 证据的共同物理来源 |
| EvidenceGroup | 具有共同来源或依赖的证据集合 |
| WallExistenceAssertion | 候选墙体存在性断言 |
| StructuralHypothesis | 具有工程意义的竞争结构 |
| EvidenceValidation | 证据条件及实际支持检查结果 |

仍然区分候选几何与墙体存在事实。

不能将推断中的候选墙体直接写成已经真实存在的物理构件。

## 5.3 核心知识关系

| Relation | 实际计算用途 |
|---|---|
| derivedFrom | 连接证据及真实观测 |
| supports | 有效支持工程断言 |
| contradicts | 有效冲突工程断言 |
| applicableWhen | 证据成立条件 |
| sharesOriginWith | 识别重复及相关证据 |
| dependsOn | 证据及工程断言依赖 |
| explains | 结构假设能够解释的观测 |
| requires | 假设需要满足的结构条件 |
| consistsOf | 假设包含的候选结构 |
| verifiedBy | 实际证据及工程检查 |
| invalidates | 证据失效导致的知识变化 |

上述关系必须实际参与证据计算。

不能只生成 RDF 三元组，再将原始特征送入不使用图谱关系的独立分类器。

## 5.4 工程证据的具体计算语义

将现有信息划分为以下证据类型。

### Horizontal Evidence

水平面内部接缝、上下水平面对应及局部空间分片。

重点判断接缝是否具有合理工程分隔含义，而不是认为所有水平面边界都对应墙体。

相同物理水平界面在不同方向或相邻楼层中的重复表达，应识别共同来源。

### Connection Evidence

已观测墙段、端点、方向及实际连接关系。

检查：

- 候选与观测墙段是否真正连接；
- 候选方向是否合理；
- 裁剪及节点化后是否仍具有相同支持；
- 是否存在穿过具有明确开放依据区域的冲突。

候选由墙线延伸生成，不等于最终候选具有有效连续性证据。

### Cross-storey Evidence

其他楼层墙体与当前目标结构的对应关系。

将跨层候选位置支持与局部布局可迁移性分开。

优先根据目标区域之外的实际观测结构估计局部楼层对应可靠性，避免利用目标候选自身重复证明楼层相似。

### Opening Evidence

观测开口与物理墙体之间的潜在宿主关系。

开口可以支持其实际覆盖的局部墙体，但不能自动证明整个延伸候选均真实存在。

### Contradictory Evidence

具有明确观测依据、与当前结构假设冲突的信息。

区分真实冲突与证据缺失。

不能将未观测到某项支持、缺少水平面分片或跨层对应不足直接认定为墙体不存在。

### Topological Information

候选结构对于空间连通及分隔的计算作用。

拓扑信息用于：

- 发现结构假设；
- 定位潜在连接缺口；
- 组织候选组合；
- 判断结构可行性；
- 确定知识检查优先级。

拓扑闭合本身不得直接增加墙体存在概率。

---

# 6. Phase C：Semantically Constrained Evidence Reasoning

这是 V6 最主要的工程知识真实性推理机制。

## 6.1 区分背景信息与有效工程证据

当前候选分类器使用全部几何特征自由学习正负系数。

V6 将结构可信度分为：

\[
L(H)=L_{\mathrm{context}}(H)+L_{\mathrm{evidence}}(H)
\]

其中：

- \(L_{\mathrm{context}}\)：候选及局部建筑的背景支持；
- \(L_{\mathrm{evidence}}\)：由知识图谱计算的有效支持与冲突。

背景信息可以包括候选尺度、局部空间尺度及信息状态等。

已作为有效工程证据计算的变量，不得再次以不受约束的方式重复进入背景模型。

避免背景模型抵消明确的证据语义约束。

## 6.2 条件化工程证据

每项证据定义为：

\[
e=\langle o,k,a,s,r,d\rangle
\]

其中：

- \(o\)：实际观测来源；
- \(k\)：支持或反对的工程断言；
- \(a\)：证据适用条件；
- \(s\)：几何支持程度；
- \(r\)：证据可靠性；
- \(d\)：证据依赖及共同来源。

通过 RDF 查询及实际几何计算获得证据状态。

建议区分：

- ValidSupport；
- ValidContradiction；
- Inapplicable；
- Unknown；
- Conflicting；
- Invalidated。

不适用或未知证据不自动产生负向贡献。

对于适用条件不确定的证据，可以降低其可靠性，或者保留未确定状态。

## 6.3 知识约束的证据融合

本次主要采用具有工程语义方向约束的可学习模型。

\[
L_{\mathrm{evidence}}(H)
=
\sum_{g\in E^+}w_g r_g s_g
-
\sum_{g\in E^-}v_g r_g s_g
\]

其中：

\[
w_g\geq0,\qquad v_g\geq0
\]

候选级计算：

\[
p(H)=\sigma(L(H))
\]

这里的 \(g\) 是经过共同来源处理后的有效证据组，而不是未经去重的每条 RDF 关系。

实现上优先使用具有非负参数约束的逻辑回归或可微分受约束模型。

无需引入大型神经网络。

模型应具有以下计算性质：

1. 在其他条件保持不变时，增加已经有效的正向证据，不应降低相应结构支持分数。
2. 增加有效冲突证据，不应提高相应结构支持分数。
3. 重复获取同一观测来源，不应仅因证据数量增加而提高可信度。
4. 证据条件发生变化时，应重新计算相应证据贡献。
5. 新增观测同时产生支持及冲突时，允许最终可信度降低。

需要注意，条件化单调性不等于现实中任何新增几何都会提高墙体存在概率。

## 6.4 跨楼层证据的具体计算

针对 V5.1 中 `repetition` 负系数导致真实证据增加后概率下降的问题，建立条件跨层支持。

\[
s_{\mathrm{cross}}
=
s_{\mathrm{overlap}}
\cdot r_{\mathrm{local}}
\cdot r_{\mathrm{geometry}}
\]

其中：

- \(s_{\mathrm{overlap}}\)：候选与对应楼层墙体的实际几何覆盖；
- \(r_{\mathrm{local}}\)：局部布局可迁移性；
- \(r_{\mathrm{geometry}}\)：高度、方向及位置对应可靠性。

跨楼层关系不满足适用条件时，不将其作为有效正向证据。

满足明确支持条件时，其贡献应受到非负方向约束。

同时保留跨层不一致的真实冲突机制，但不能简单使用全局负的 `repetition` 系数代替冲突证据。

水平面、局部连接及开口证据采用类似的条件化计算思路。

具体可靠性函数及阈值通过开发与验证实验确定。

## 6.5 模型对照

在相同数据、候选及可观测信息条件下比较：

| Model | 计算机制 |
|---|---|
| Mixed-domain Classifier | 普通混合分布逻辑回归 |
| Source-conditioned Classifier | 来源及状态条件模型 |
| Monotonic Classifier | 简单特征方向约束 |
| Rule-based Evidence Reasoning | 显式条件工程规则 |
| Flat Evidence Fusion | 相同证据计算，不使用多级图推理 |
| KG-conditioned Evidence Reasoning | 完整知识关系驱动融合 |

需要设置等信息量对照。

如果 Flat Evidence Fusion 或简单单调分类器已经获得相同结果，则应如实说明，不能将等价计算的 RDF 表达形式描述为额外算法增益。

候选概率只有经过独立校准检验后，才能解释为可靠的存在概率。

---

# 7. Phase D：证据来源依赖与增量知识获取

这是本次区别于传统候选分类的重要机制。

## 7.1 几何去重与证据合并分离

继续采用 V5.1 已有楼层级几何去重。

但修改当前新查询几何减去已有候选后可能丢失证据的问题。

具体处理：

```text
新查询结果
     ↓
与已有候选进行几何对应
     ↓
几何相同：
    保留原候选ID
    合并实际观测来源
    更新证据关系与适用条件

几何不同：
    注册新候选
    建立对应证据
```

在相同候选几何上获取新的证据，应视为有效知识获取，而不是无变化。

分别记录：

- NewGeometry；
- NewEvidence；
- RefinedEvidence；
- NewContradiction；
- InvalidatedEvidence。

## 7.2 来源依赖及相关证据处理

基于实际观测对象、楼层、几何位置及物理来源建立 EvidenceOrigin。

对于来自相同物理墙体、相同水平界面或重复查询的证据，建立共同来源关系。

证据融合时：

1. 相同来源的重复记录首先合并；
2. 对重叠几何采用唯一覆盖或最大有效支持；
3. 对同一连续墙体的多个候选片段采用几何长度加权聚合；
4. 对存在明确依赖的证据组限制重复贡献；
5. 不将不同名称自动视为统计独立证据。

可以采用以下基本聚合机制。

对于来源组 \(g\) 及工程假设 \(H\)：

\[
s_g(H)
=
\frac{1}{L_\Omega}
\int_{\Gamma_H}
\max_{e\in g}s_e(x)r_e(x)\,dx
\]

其中：

- \(\Gamma_H\)：假设在共同局部区域中的有效结构；
- \(L_\Omega\)：所有竞争假设共享的固定归一化尺度；
- \(s_e(x)\)：证据在相应位置的支持；
- \(r_e(x)\)：条件可靠性。

实际实现可以使用几何分段后的离散求和。

重点保证：

- 重复证据不会被重复累计；
- 同一墙体分成多个片段不会仅因节点数增加而提高支持；
- 所有竞争假设使用共同几何分解及归一化口径。

此公式作为主要设计依据，具体几何聚合形式根据实际工程证据适配。

## 7.3 知识图谱与增量推理连接

当证据获得、更新或失效时：

```text
Observation / Evidence Update
              ↓
Affected EvidenceAssertion
              ↓
EvidenceGroup Recalculation
              ↓
Affected WallExistenceAssertion
              ↓
Affected StructuralHypothesis
              ↓
Knowledge Revision Assessment
```

通过 `dependsOn` 和 `invalidates` 定位受影响的证据及知识断言。

证据获取不直接修改正式物理结构。

只有经过结构假设验证和事务提交后，才更新正式工程模型。

需要明确区分：

- 从已有输入进一步计算得到的证据；
- 真正新增的外部观测信息。

当前研究主要属于前者，不能将重新处理已有几何描述为获取了额外外部观测。

## 7.4 分离三个空间范围

扩展 V5.1 当前目标范围机制。

| Range | 作用 |
|---|---|
| Target Region | 当前待解决的知识缺口 |
| Evidence Search Region | 允许查找相关观测证据的区域 |
| Modification Region | 允许修改正式结构的区域 |

Evidence Search Region 可以大于 Target Region。

例如，恢复一段局部连接时，可以查询相邻墙段、其他楼层及相关空间边界。

但正式结构修改必须限制在 Modification Region，并满足具体知识目标及接口保持要求。

避免因目标范围过窄，导致系统无法获取尚未进入候选集合的真实结构。

同时避免恢复 V5 中无目标的整层墙线延伸。

---

# 8. Phase E：Structural Hypothesis-level Knowledge Reasoning

这是 V6 将工程证据推断转化为空间结构恢复的核心模块。

## 8.1 计算目的

在现有原子空间单元图及拓扑分隔集合基础上，将独立候选墙体判别发展为工程结构假设级推理。

不重新开发基础 Cell 或最小割算法。

利用现有机制提出具有不同工程含义的结构方案。

## 8.2 竞争结构假设

对于每个局部知识目标，至少考虑：

| Hypothesis | 工程含义 |
|---|---|
| H0 | 保持当前初始结构，不增加分隔 |
| Hbase | Frozen-V5.1的对应局部结构 |
| Hnew | 新证据推理获得的结构 |
| Halternative | 其他合理竞争结构 |

H0 和 Hbase 应实际进入同一比较过程。

如果两者几何及拓扑完全一致，可以去重，但需保留来源。

进一步根据已有候选墙体、原子单元及拓扑分隔集合建立：

- 完整隔墙假设；
- 部分结构恢复假设；
- 开放空间假设；
- 不同分隔位置假设。

不得使用参考空间位置生成实际推断假设。

## 8.3 假设与知识图谱连接

每个 StructuralHypothesis 具有：

```text
StructuralHypothesis
    consistsOf → CandidateWallSet
    supportedBy → EffectiveEvidenceGroups
    contradictedBy → ConflictEvidenceGroups
    requires → StructuralConditions
    satisfies → TopologicalRequirements
    conflictsWith → AlternativeHypotheses
    targets → KnowledgeGoal
```

假设中的墙体、空间及拓扑关系具有真实几何引用。

通过知识图谱计算：

- 哪些证据能够解释当前结构；
- 哪些证据能够区分竞争结构；
- 哪些必要连接尚缺少支持；
- 哪些候选共享观测来源；
- 哪些工程条件尚未满足。

## 8.4 假设级证据评分

本次采用：

\[
S(H)
=
B_\theta(H)
+
\sum_g w_g S_g(H)
-
\sum_g v_g C_g(H)
\]

其中：

- \(B_\theta(H)\)：结构背景及合理修改先验；
- \(S_g(H)\)：去重后的有效支持；
- \(C_g(H)\)：去重后的有效冲突。

比较两个结构：

\[
\Delta S(H_a,H_b)=S(H_a)-S(H_b)
\]

所有假设使用同一局部区域、同一观测集合、同一证据图及共同几何分解。

重点计算能够区分不同结构假设的证据。

例如，多个内部空间分隔假设共享同一个外围护，则该共同外围护证据不应重复成为某个假设的特有优势。

候选存在概率主要用于候选筛选及假设搜索。

最终假设级证据评分不得将已通过证据图计算的支持再次作为独立候选概率重复累加。

几何合法性、拓扑可行性、直接观测保持及工程边界有效性作为必要条件，不作为物理墙体存在的充分证据。

## 8.5 假设级模型训练

首先采用上述可解释的证据聚合机制。

进一步允许利用开发建筑中的实际竞争假设进行配对学习。

训练标签由参考侧生成，评价：

- 真实墙体恢复；
- 错误新增结构；
- 正确空间分隔；
- 空间合并及过分割；
- 工程关系保持。

优先采用同一区域的竞争假设对，学习能够区分有益和有害结构变化的证据权重。

不能简单将更多空间、更完整闭合或更高拓扑影响作为正确假设标签。

不同指标存在明显冲突时，保留 Pareto 关系或明确记录不确定偏好，不人为生成唯一正确排序。

模型训练及参数选择仅使用开发与验证建筑。

## 8.6 拓扑计算的作用

继续利用 V5/V5.1 整数容量割集机制。

拓扑计算负责：

1. 组织具有共同分隔作用的候选；
2. 找到潜在连接缺口；
3. 生成不同空间结构假设；
4. 验证指定分隔是否实际成立。

需要重点完善目标验证。

不能只通过空间数量增加判断某个分隔目标已经满足。

应检查目标分隔位置、对应边界以及目标两侧空间连通状态。

拓扑重要性只用于假设生成、检查及计算优先级，不直接作为存在性证据。

---

# 9. Phase F：Performance-preserving Knowledge Revision

继承 V5.1 的事务式工程知识修订，并增加对 Frozen-V5.1 基础结构的显式比较。

## 9.1 保留旧结构作为实际竞争方案

对每个待修改局部区域建立基础状态：

\[
\mathcal K_{\mathrm{base}}
\]

其内容包括 V5.1 的空间、推断墙体、工程关系及证据状态。

新证据推理产生竞争状态：

\[
\widetilde{\mathcal K}_{\mathrm{V6}}
\]

两种状态均使用 V6 的共同证据评价机制进行比较。

不能直接比较来自不同模型、不同尺度的原始概率或优化得分。

## 9.2 知识修改范围

V6 可以：

- 新增具有充分证据的推断墙体；
- 修正 V5.1 已有推断墙体；
- 撤销缺少支持或存在明确冲突的旧推断墙体；
- 保留多个合理结构假设。

不得无依据修改直接观测结构。

撤销已有推断墙体时，应重新计算受影响空间及工程关系。

不能仅允许继续增加墙体，否则无法纠正 V5.1 在历史建筑中已经存在的过度分隔。

## 9.3 多层验收

每次结构修改至少检查：

| Validation | 目的 |
|---|---|
| Target Relevance | 修改是否对应具体知识目标 |
| Evidence Validity | 新结构是否具有有效工程支持 |
| Hypothesis Comparison | 是否比基础结构获得更充分证据 |
| Observation Preservation | 直接观测是否保持 |
| Spatial Consistency | 空间几何及指定拓扑条件 |
| Engineering Consistency | 工程边界及必要关系 |
| Computational Admissibility | 公共工程转换预检查 |

将直接观测、已接受推断与当前临时提案分开保存。

观测保持检查只使用真实观测集合，不将尚未提交的候选墙体计入观测支持。

## 9.4 选择性接受

根据验证集冻结的假设差异阈值及风险条件，执行：

- Commit：新结构具有更充分证据，并通过工程检查；
- RetainBase：缺少充分修改依据，保留基础结构；
- RetainAlternative：存在多个合理结构，保留歧义；
- Rollback：新结构违反必要条件，撤销修改。

选择性更新不能读取参考真值。

同时记录保留 V5.1 的次数、实际修改次数、撤销错误推断次数及未解决知识目标。

设置 V6-Direct 与 V6-Selective 两种版本，严格比较性能保护机制本身的作用。

---

# 10. V6 核心实验设计

本次重点完成七组实验，不再扩大无意义的完整方法排列组合。

## E1：Cross-domain Evidence Learning

验证旧建筑分布及新 BSP 分布之间的证据模型差异。

对照 Phase A 的训练及候选模型。

重点评价：

- 两类验证建筑分别的实际性能；
- 最差建筑分布表现；
- 完整建筑保持；
- 高置信度错误；
- 空间重建结果；
- 历史性能下降的原因分离。

建立稳定的 Mixed-domain 强基线后，再开展新知识推理方法的完整比较。

## E2：Engineering Evidence Semantic Consistency

基于 V5.1 已有可辨识性实验，增加严格的证据干预。

| Intervention | 检查内容 |
|---|---|
| Add Valid Positive Evidence | 支持分数是否发生反常下降 |
| Add Valid Contradiction | 结构可信度是否合理降低 |
| Duplicate Observation | 同来源是否被重复累计 |
| Split Candidate Geometry | 片段数量变化是否改变支持 |
| Change Applicability | 不再适用的证据是否失效 |
| Remove Evidence | 知识支持及不确定状态是否更新 |

证据单调性实验应固定候选几何、其他特征及适用条件。

另外保留真实观测变化实验，验证完整计算过程中证据条件改变后的表现。

重点复现 `identifiability_00`、`identifiability_01` 和 `identifiability_02` 中跨层支持增加、旧模型概率下降的现象。

评价：

- 语义违反率；
- 重复证据敏感性；
- 证据失效后的知识更新；
- 候选分类及校准；
- 实际空间及工程结构结果。

不能仅证明模型满足预先设置的非负约束，就认定其工程推理能力已经提高。

## E3：Knowledge-guided Evidence Reasoning

在完全相同候选集合和可观测信息条件下比较：

| Method | 机制 |
|---|---|
| Mixed-domain Classifier | 普通学习 |
| Source-conditioned Classifier | 来源条件学习 |
| Monotonic Classifier | 基础方向约束 |
| Rule-based Reasoning | 显式规则 |
| Flat Evidence Fusion | 相同证据、不使用图依赖 |
| KG-conditioned Fusion | 完整知识推理 |

进一步开展受控消融：

- Without Applicability；
- Without Evidence Polarity；
- Without Origin Dependency；
- Without Contradiction；
- Full Evidence Reasoning。

重点分离工程证据语义、来源依赖及知识图谱推理的贡献。

## E4：Evidence Acquisition without Geometry Expansion

这是本次重要的新机制实验。

固定候选几何，不允许新增墙线。

| Method | 可执行机制 |
|---|---|
| Fixed Evidence | 不更新证据 |
| Feature Recalculation | 更新数值特征 |
| KG Evidence Update | 更新证据节点与依赖 |
| KG Evidence Revision | 根据新增证据重新推断结构 |

所有方法允许使用相同的原始观测及查询预算。

验证：

- 相同候选获得新证据后，可信性是否发生合理变化；
- 相同几何的支持关系是否完整合并；
- 正确知识是否能够在没有新增几何的情况下恢复；
- 最终空间结果是否改善。

额外开展真实新增观测的配对实验，但与已有观测的重新计算明确区分。

## E5：Hypothesis-level Reasoning

固定候选池、证据来源、局部作用范围及搜索预算。

| Method | 推理方式 |
|---|---|
| Independent Candidate Selection | 独立墙体推断 |
| Candidate + Joint Search | 当前联合选择 |
| Separator-set Reasoning | 拓扑结构组合 |
| Candidate-level KG Reasoning | 知识图谱候选推断 |
| Hypothesis-level KG Reasoning | 完整工程假设推断 |

分为两种严格对照：

第一，同一候选池和同一假设集合，只替换评分及接受机制。

第二，相同初始池和可比计算预算，允许不同机制生成结构假设。

评价：

- Wall F1；
- Space F1；
- Adjacency F1；
- Space IoU；
- Split/Merge；
- 关键分隔恢复；
- 工程边界及宿主关系；
- 错误结构修改。

重点验证在候选判别变化有限时，假设级知识推理是否能够产生独立空间拓扑增益。

## E6：Performance-preserving Knowledge Revision

比较：

| Method | 计算策略 |
|---|---|
| Frozen-V5.1 | 当前完整冻结方法 |
| Mixed-domain V5.1 | 仅适配证据模型 |
| V6-Direct | 直接采用新知识推理 |
| V6-Selective | 新旧结构共同竞争及选择性更新 |
| Oracle Selection | 仅评价侧的潜在选择收益 |

重点记录：

- V6相对V5.1的改善、退化及不变案例；
- 有益提案接受率；
- 有害提案接受率；
- 保留已有结构的比例；
- 撤销旧错误推断的效果；
- 事务前后工程知识及几何变化；
- 计算代价。

同时开展同一提案、同一修改前状态的验收策略回放，以分离提案生成与验收机制的实际作用。

Oracle 只用于评价，不能参与实际选择。

## E7：Integrated Engineering Validation

最终采用相同的公共几何及热工模型转换基础，比较：

- CCR-Full；
- Frozen-V5.1；
- Repaired-Full-V4；
- Repaired-RAEK-V5；
- Mixed-domain强基线；
- V6-Direct；
- V6-Selective；
- V6核心消融。

主要评价：

| 层次 | 指标 |
|---|---|
| 候选证据 | AP、Brier、ECE、高置信错误 |
| 结构恢复 | Wall Precision、Recall、F1、误增面积 |
| 空间恢复 | Space F1、IoU、Split/Merge |
| 工程拓扑 | Adjacency、1LSB、2LSB |
| 工程知识 | Boundary–Element、Opening–Host |
| 知识推理 | 证据更新、断言变化、有效目标完成 |
| 知识修订 | 有益接受、有害拒绝、结构保持 |
| 工程转换 | IDF有效性及实际仿真成功率 |
| 工程性能 | 建筑及空间级热需求误差、逐时误差及峰值误差 |
| 效率 | 实际操作、证据查询、假设规模及计算时间 |

沿用现有统一及差异化工况。

重点保持 V5.1 已经获得的实际工程可计算性。

不将 EnergyPlus 成功运行作为真实建筑结构正确的证据。

---

# 11. 阶段性性能检查与执行决策

V6 设置四个阶段检查。

## Gate 1：公共计算基础

确认：

- 完整正确墙体下的空间恢复不变量；
- 未选候选不改变正确空间；
- Canonical Shared Interface相关检查；
- RDF工程模型读取；
- 事务回退完整性。

冻结旧方法，避免基础能力被新机制破坏。

## Gate 2：跨分布证据模型

检查原建筑分布和 BSP 分布的验证结果。

重点确定：

- 历史建筑退化是否得到解释；
- 混合模型是否改善两类数据的综合表现；
- 完整建筑是否保持；
- 模型校准改善是否传递至实际空间恢复。

如果简单模型已经具有明显优势，保留为后续强基线。

如果跨分布稳定性仍然不足，优先继续研究实际原因，不直接进入大规模完整方法实验。

## Gate 3：知识推理机制

在严格同池及同假设条件下检查：

- 证据语义一致性；
- 知识来源去重；
- 有效证据推理；
- 结构假设级推断；
- 有害结构修改控制。

如果新增机制不能获得独立准确性、可靠性或计算效率收益，不强制将其保留在最终完整方法中。

完整保留负向及无增益结果。

## Gate 4：完整工程流程

完成开发和验证集方法选择后，冻结 V6。

在新的独立评价建筑上：

- 检查相对于 Frozen-V5.1 的非劣性；
- 检查相对于修订V4及修订V5强基线的实际收益；
- 检查完整建筑结构保护；
- 检查工程关系及真实仿真成功率；
- 分析知识图谱的独立计算贡献。

如果独立测试未达到预设性能要求，应如实报告。

不得根据测试结果重新选择模型后，继续将同一数据称为独立测试。

---

# 12. 独立评价数据

继续充分利用现有数据，不盲目扩充规模。

V5.1 R1 的12栋建筑以及其他已接触建筑作为诊断与历史对照。

V6 方法冻结后生成新的独立 BSP 建筑，并尽可能增加不同建筑生成规律或具有完整工程参考的公开建筑。

重点包括：

- 规则重复楼层；
- 非重复楼层；
- 连续水平面；
- 具有分片信息的水平面；
- 开放空间；
- L形、U形及庭院；
- 局部跨层对应与明显跨层不一致。

保持相同建筑的数据能够贯穿：

```text
Observed Geometry
    → Structure Recovery
    → Spatial Reconstruction
    → Engineering Knowledge
    → BEM
    → EnergyPlus
```

正式评价保持 H0、H3、H5、I4 等关键困难条件，并保留 H4、I1 作为相应机制诊断。

采用建筑级配对统计，不将同一建筑的多个信息条件或大量候选作为独立建筑样本。

---

# 13. 与现有代码的连接方式

充分继承 `src/fur_v5_1/`。

重点连接：

| 现有文件 | V6处理方式 |
|---|---|
| `candidates.py` | 继承候选处理，扩展证据合并及来源保持 |
| `knowledge_goals.py` | 继承具体知识目标 |
| `dependency_reasoner.py` | 继承操作推理，增加证据更新依赖 |
| `evidence.py` | 保留旧模型，新增知识驱动证据推理接口 |
| `hypotheses.py` | 继承空间及拓扑假设生成，扩展假设级评分 |
| `knowledge_transaction.py` | 增加Hbase比较及旧推断撤销 |
| `pipeline.py` | 连接证据图、假设推理及选择性更新 |
| `cell_view.py` | 冻结公共基础 |
| `canonical.py` | 冻结公共基础 |
| `engineering.py` | 继承工程知识模型 |
| `simulation.py` | 继承真实工程仿真 |

建议新增：

```text
src/fur_v6/
    evidence_graph.py
    evidence_semantics.py
    evidence_dependency.py
    constrained_reasoning.py
    hypothesis_reasoning.py
    selective_revision.py
    pipeline.py
```

其中：

- `evidence_graph.py`：实际观测、工程证据及断言之间的知识结构；
- `evidence_semantics.py`：证据适用条件及正负语义计算；
- `evidence_dependency.py`：共同来源、几何去重及增量证据更新；
- `constrained_reasoning.py`：知识约束的可信性计算；
- `hypothesis_reasoning.py`：结构假设级证据聚合及比较；
- `selective_revision.py`：相对于基础结构的可验证修订。

具体文件划分允许调整，但上述计算职责及连接关系保持明确。

---

# 14. 实际实施顺序

| Stage | 主要任务 |
|---|---|
| 1 | 冻结V5.1并执行基础回归检查 |
| 2 | 历史建筑退化原因分离 |
| 3 | 跨分布证据模型训练及验证 |
| 4 | 建立可计算工程证据图 |
| 5 | 实现证据适用条件及语义约束 |
| 6 | 实现来源依赖、证据合并及增量更新 |
| 7 | 完成候选级知识推理及同池比较 |
| 8 | 实现结构假设级证据推理 |
| 9 | 实现相对V5.1的选择性知识修订 |
| 10 | 完成核心机制实验及消融 |
| 11 | 冻结最终方法 |
| 12 | 执行新独立建筑评价 |
| 13 | 完成实际工程模型转换及性能计算 |
| 14 | 保存真实结果、审计及报告 |

优先完成以下三个小规模机制实验，再扩大完整实验：

1. 历史建筑与 BSP 建筑的同池模型对照；
2. 可辨识性案例中的证据语义变化；
3. 相同候选及相同假设下的工程证据推理。

具体模型容量、可靠性函数、特征设计、搜索优化及工程实现，可依据开发实验自主探索。

但不得以其他无关模型替换本次确定的核心研究机制。

---

# 15. 实验结果保存与最终交付

建立独立的：

`research/v6`

重点保存：

| 数据 | 主要内容 |
|---|---|
| Cross-domain Diagnostics | 跨分布退化及模型适配 |
| Evidence Graphs | 观测、证据、条件及来源图谱 |
| Evidence Assertions | 有效支持、冲突及未知状态 |
| Evidence Interventions | 证据增加、重复及失效实验 |
| Evidence Contributions | 实际各证据组计算贡献 |
| Evidence Updates | 相同几何下的新证据 |
| Structural Hypotheses | 竞争结构及实际拓扑 |
| Hypothesis Scores | 假设级证据及评分分解 |
| Revision Records | 基础结构、新结构及验收结果 |
| Performance Regression | 相对于V5.1的实际性能变化 |
| Engineering Models | 最终工程知识及BEM |
| Simulation Results | 真实工程性能 |
| Experimental Metrics | 全部逐案例及汇总统计 |

定量结果主要保存为 CSV、JSON 及汇总表格。

仅生成必要的真实定性展示，例如：

- 同一候选获得新增有效证据；
- 重复证据合并；
- 跨楼层证据增加后的可信性变化；
- 竞争空间分隔假设；
- V5.1错误结构被识别并撤销；
- V6保留原有正确结构；
- 实际工程模型及失败案例。

不提前生成论文框架图、概念图或最终定量科研图。

按照当前项目已有服务器及本地交付机制，原始大规模数据和仿真输出继续保留在服务器，提交关键代码、配置、模型、统计及必要定性材料。

最终形成：

```text
reports/v6/CROSS_DOMAIN_DIAGNOSTICS.md

reports/v6/METHODS_AND_REPRODUCIBILITY.md

reports/v6/EXPERIMENT_REPORT_V6.md
```

报告以实际计算机制、实现细节、真实实验、失败情况及资源索引为主。

明确区分：

- 跨分布模型训练收益；
- 工程证据语义约束收益；
- 知识来源依赖收益；
- 假设级推理收益；
- 选择性结构修订收益。

科学问题凝练、最终创新点确定及 AEI 论文组织，留待后续结合实际实验结果完成。

---

# 16. 本次最核心的研究要求

现在开始基于 V5.1 实际实施 EKR-V6。

本次研究不是再次增加知识图谱节点、恢复操作或联合优化项。

真正需要建立的计算机制是：

**从实际建筑观测中形式化工程证据，通过知识依赖判断证据的适用性及有效性，在考虑共同来源和冲突关系的基础上推断工程结构假设，再通过可验证的选择性知识修订恢复可靠工程模型。**

核心计算关系为：

```text
Observation
    → Engineering Evidence
    → Applicability Reasoning
    → Dependency-aware Evidence Fusion
    → Structural Hypothesis Reasoning
    → Validated Knowledge Revision
    → Engineering Reconstruction
```

V6 必须回答：

1. 当前哪些工程信息能够构成有效证据？
2. 不同证据应该如何参与结构真实性推断？
3. 相同来源的证据如何避免重复计算？
4. 新获取的证据如何改变已有工程知识？
5. 工程知识图谱能否比普通候选分类获得更可靠的空间结构？
6. 新机制是否能够在保持原有能力的同时改善工程重建？

最终目标是在相同观测信息、相同几何基础及严格受控的实验条件下，验证工程知识图谱对于工程事实推断及结构恢复的实际贡献。

不得预设 V6 必然优于 V5.1。所有改善、退化、无增益及失败均需真实记录。
