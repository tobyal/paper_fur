# Paper Figures V4：面向论文研究叙事的实验图件定向重构与精修

## 1. 本轮任务背景

当前项目已经完成最终EGKR方法、核心实验、条件性扩展实验，以及三轮科研图件制作。

目前具有以下主要研究资产：

- SCI Narrative Framework V4；
- 已经确定的Introduction及Methodology；
- 已经确定的Experimental Design和Results；
- Paper Figures V3中的全部30组正式论文候选图；
- 已有真实实验数据、几何、候选、结构恢复记录、RDF、IDF及EnergyPlus结果。

本轮任务不是重新开展方法研究，也不是继续制作覆盖所有研究资产的通用实验图集。

本轮的核心目标是：

**按照已经确定的论文研究叙事，重新审查每张实验图需要表达的科学问题，并利用真实已有实验结果，制作具有更强工程解释力、更加清楚且适合正式SCI论文的实验图。**

目标期刊为Advanced Engineering Informatics（AEI）。

论文核心研究思想为：

Missing explicit geometry does not necessarily imply missing structural information.

论文整体研究过程为：

```text
Incomplete building design observations
    → Multi-source engineering information discovery
    → Representation-aware evidence interpretation
    → Structural and spatial reconstruction
    → Operational engineering knowledge
    → Knowledge-consistent model transformation
    → Multi-scale engineering performance assessment
```

所有实验图必须服务于这一研究过程。

---

# 2. 本轮工作范围

## 2.1 暂时不修改方法图

以下图件本轮完全不修改：

- Fig. 1：Research motivation；
- Fig. 2：Overall framework；
- Fig. 3：Information discovery and evidence interpretation；
- Fig. 4：Structural and spatial reconstruction；
- Fig. 5：Engineering knowledge representation；
- Fig. 6：Canonical engineering interfaces and BEM assembly。

Fig. 1–6继续保留V3原始文件。

不要因为本轮建立新绘图风格而重新生成、覆盖或修改这六张图片。

用户后续将单独讨论方法图的技术表达和出版级设计。

## 2.2 本轮正式工作对象

| 论文部分 | 图号 | 数量 |
|---|---|---:|
| Experimental Design | Fig. 7–8 | 2 |
| 5.1 Information availability and substitutability | Fig. 9–11 | 3 |
| 5.2 Structural and spatial reconstruction | Fig. 12–16 | 5 |
| 5.3 Executable engineering knowledge | Fig. 17–20 | 4 |
| 5.4 Multi-scale performance fidelity | Fig. 21–25 | 5 |
| 5.5 Task-dependent engineering value | Fig. 26–28 | 3 |
| 5.6 Public building applications | Fig. 29–30 | 2 |
| 合计 | Fig. 7–30 | 24 |

本轮仍然交付全部24组实验候选图。

允许针对个别图制作多个候选版式或不同真实案例版本，但不得增加新的正式论文图号。

最终是否将Fig. 25转入补充材料、Fig. 30转为表格，以及部分结果图是否合并，由用户后续决定。

---

# 3. 主要研究依据与仓库组织

## 3.1 必须首先阅读的文件

完整阅读：

`paper_fur_SCI_narrative_framework_v4.md`

重点是：

- Section 4. Experimental design；
- Section 5. Results；
- 八组主要实验的研究目的；
- 实验预期与纳入判断；
- 各实验的逐段写作思路；
- Fig. 7–30的科学任务；
- 核心研究发现；
- 原实验图来源映射；
- Introduction–Methodology–Results闭环矩阵。

不要仅根据旧图标题判断图片内容。

最新图件分支：

`research/paper-figures-v3`

现有图件：

```text
figures/paper_v3/main/
figures/paper_v3/individual_panels/
figures/paper_v3/auxiliary_boards/
figures/paper_v3/supplementary/
figures/paper_v3/thumbnails/
```

现有数据及代码：

```text
scripts/paper_figures_v3/
results/paper_figures_v3/plot_data/
results/paper_figures_v3/extracted/
reports/paper_figures_v3/
```

重点读取：

```text
reports/paper_figures_v3/FIGURE_RECONSTRUCTION_REPORT.md
reports/paper_figures_v3/PUBLICATION_FIGURE_CATALOG.md
reports/paper_figures_v3/FIGURE_CAPTIONS.md
reports/paper_figures_v3/VISUAL_QA.md
reports/paper_figures_v3/NEXT_REFINEMENT_RECOMMENDATIONS.md
```

最终研究依据：

```text
reports/final_consolidation/
results/final_consolidation/
configs/final_consolidation/

reports/v4/
results/v4/
configs/v4/

reports/paper_validation/
results/paper_validation/
```

尤其需要结合以下真实科学结果：

```text
C1_RECONSTRUCTION.md
C2_KNOWLEDGE_AND_TRANSFORMATION.md
C3_ENGINEERING_TASK_SUFFICIENCY.md
C4_IDENTIFIABILITY_AND_LIMITS.md
C5_PUBLIC_APPLICATION.md

extensions/X2_INFORMATION_SUBSTITUTION.md

reports/v4/EXPERIMENT_REPORT_V4.md
```

## 3.2 工作分支与输出目录

建议基于最新V3图件分支建立：

`research/paper-figures-v4`

此处Paper Figures V4为图件版本，与SCI Narrative Framework V4不是同一个版本体系。

开始前检查真实Git状态、父提交及已有分支。

建议输出：

```text
figures/paper_v4/
    main/
    individual_panels/
    alternative_boards/
    auxiliary_boards/
    supplementary/
    thumbnails/
    contact_sheets/
    index.html

scripts/paper_figures_v4/

results/paper_figures_v4/
    plot_data/
    extracted/
    case_selection/
    figure_manifest.csv
    source_mapping.csv
    validation.json

reports/paper_figures_v4/
```

不得覆盖V1、V2、V3的任何图件及原始实验结果。

Fig. 1–6如需在新图册中展示，可以原样引用或复制，并核对文件哈希一致。

---

# 4. 本轮最重要的原则：科学任务固定，展示方案开放

## 4.1 不要机械继承原有图片

V3已经完成图件编号、基本数据提取及部分视觉优化。

但V3中仍然存在以下问题：

- 部分定性案例难以直观展示工程机制；
- 一些知识图只有抽象关系，没有充分展示实际几何含义；
- 部分图虽然保存了真实数据，但重要信息在最终组合图中不可见；
- 部分图仍然是由大量独立子图拼接形成的大型案例板；
- 部分科学结论需要读者自行通过坐标或图注推断；
- 有些图的研究价值没有得到充分表达。

因此，本轮对于每张图首先重新回答：

1. 该图对应MD中的哪一个研究问题？
2. 该研究问题的实际预期是什么？
3. 已有实验获得了什么结果？
4. 当前V3图是否真正表达了这个结果？
5. 原有案例是否适合解释该机制？
6. 是否存在更有解释力的已有真实案例？
7. 哪些内容应当进入主图，哪些应该进入附板或表格？

完成这些分析之后，再开始实际绘图。

## 4.2 允许重新选择定性案例

本轮明确解除上一轮对定性展示案例的过度固定。

可以在已有真实实验中重新选择更适合科学表达的：

- 建筑；
- 目标楼层；
- 局部空间；
- 候选墙体；
- 实际结构恢复片段或关联组；
- 工程知识断言；
- 工程边界；
- 共享界面；
- 窗口及宿主；
- 实际性能区域；
- 实际时间序列展示区间。

但是，定性展示案例的重新选择不改变原实验总体评价集合。

例如：

- C1仍然使用原12栋建筑及46个输入；
- X2仍然使用原11栋历史建筑；
- Fig. 15仍然使用实际共同候选池上的证据适配对照；
- C3仍然使用原三个固定建筑；
- C4仍然保留原两个歧义案例；
- C5仍然保留全部公开建筑及计划执行分母。

允许重新选择展示案例，不允许重新筛选定量实验数据以提高指标。

## 4.3 定性案例选择标准

优先选择具有以下特点的真实案例：

| 选择维度 | 要求 |
|---|---|
| 机制对应 | 能够直接体现该图需要解释的方法机制 |
| 几何清晰 | 实际变化对象在正常论文阅读尺寸下容易辨认 |
| 对照公平 | 具有真实可比的输入、条件、候选或模型 |
| 数据完整 | 保存了所需几何、决策记录、知识关系及实际结果 |
| 对象可追踪 | 实际身份能够在几何、知识图及性能结果之间核验 |
| 研究解释力 | 能够说明实际研究现象，而不仅是总体指标很高 |
| 版面效率 | 不需要依赖十几个重复子图才能解释一个问题 |

可以同时保留代表性成功案例和具有解释意义的复杂案例。

不应只按照Space F1提升最大、性能误差最小等单一结果选择全部主文案例。

对于Fig. 10、12、13、16–20、24–25和29，建议建立候选案例清单，记录选择理由。

至少记录：

```text
figure_id
scientific_question
eligible_cases
original_case
selected_case
selection_reason
source_protocol
available_evidence
metric_context
limitations
```

若原有案例已经合适，可以直接沿用。

若新案例需要原研究中没有保存的实验结果，则优先使用已有完整案例，不得虚构缺失的阶段或重新运行实验后将其当作原结果。

## 4.4 加强跨图工程对象的一致性

在科学任务允许的情况下，可以建立一条贯穿多个章节的代表性案例链。

例如：

同一个真实建筑中的结构恢复、空间组织、恢复断言、工程界面及实际性能结果。

但不要为了让所有图片使用同一个建筑，而牺牲某项独立实验的科学解释力。

尤其需要区分：

- X2实际观测干预；
- V4共同候选池机制对照；
- C1最终结构恢复；
- C2工程知识；
- C3性能评价；
- C4受控结构歧义。

即使建筑ID相同，不同协议的实际模型也不能直接视为同一模型。

---

# 5. 本轮工作边界

本轮允许：

- 提取已经完成的实验结果；
- 解析实际保存的几何、候选及空间；
- 读取真实RDF、IDF和SQL；
- 重新计算已有结果的必要统计汇总；
- 核对实际几何差异及空间重叠；
- 建立显示用空间身份映射；
- 对已有实际候选及恢复状态进行只读诊断；
- 重新组织实际工程对象及知识关系；
- 重新选择已有定性案例。

本轮不进行：

- 新的模型训练；
- 新的参数搜索；
- 新恢复算法开发；
- 新的结构推断实验；
- 新的EnergyPlus仿真；
- 修改冻结方法；
- 为获得理想图件而修改实验结果。

如果某张图缺少完成其科学任务所必需的证据，必须说明具体缺失内容，并提出可行的替代展示方案。

不要通过虚构几何、构造知识边、拼接不同案例或改变真实数值补齐。

---

# 6. 第一优先级：修复已经确认的绘图与科学表达问题

本轮开始后，先修复以下问题，再进行逐图精修。

## 6.1 Observed-Partial数据标记不可见

涉及：

- Fig. 23；
- Fig. 25；
- 其他使用共享统计渲染器的主图及辅助图。

V3中的`common.py`将Observed-Partial定义为`x`标记。

`statistical_rendering.py`对均值标记统一设置：

```python
markeredgecolor='white'
```

导致无填充内部的叉号在白色背景上不可见。

该问题已经通过实际Fig. 25(h)高分辨率图片确认。

要求：

- 针对有填充和无填充标记分别设置颜色；
- Observed-Partial的数据标记必须真实可见；
- 数据点、均值及图例符号保持一致；
- 检查所有使用共享统计绘图函数的图片；
- 不能仅通过数据JSON中存在数值判断绘图正确；
- 单条真实记录不同时绘制重复的个体点和均值点。

对于2193局部性能案例，必须恢复：

```text
Observed-Partial:
32.3048 MWh
11.0759 MWh
```

相关真实数据必须从原始记录读取。

## 6.2 Fig. 19(d)的Q4节点被遮挡

实际Q4具有完整真实路径：

```text
Task
→ Thermal zone
→ Architectural space
→ Wall assertion
```

但V3主图及独立Fig_19_d.png中的Task节点被固定位置的几何嵌图覆盖。

问题来自`publication.py`中的几何嵌图布局。

要求：

- 删除固定覆盖图谱区域的嵌图策略；
- 将几何与知识路径组织为并列的独立区域；
- 确保所有实际知识节点及边均可见；
- 检查主图及独立子图。

同时将不准确的Returned geometry或Returned physical objects改为适当表达：

`Geometry resolved from query results`

对于实际查询直接返回的字段和通过对象ID进一步解析的几何，分别说明。

## 6.3 Fig. 18的EvidenceOrigin类型标注

V3中显示为`Observation 8`的对象：

```text
origin:cross:75157a9150ed98c1a481c543
```

真实类型为EvidenceOrigin。

应正确显示为Evidence origin。

进一步检查通用知识节点命名函数，避免将：

- EvidenceOrigin；
- Observation；
- EvidenceAssertion；
- EvidenceGroup；
- ApplicabilityCondition；
- EvidenceValidation；

统一混称为Observation或普通Evidence。

## 6.4 Fig. 20的实际工程计算顺序

V3中先展示含热区的C层RDF依赖，再展示规范化热区。

本轮应按照真实对象实例化关系组织：

```text
Observed geometry
→ Candidates
→ Reconstructed walls and architectural spaces
→ Decision evidence and geometric verification
→ Canonical thermal zones and shared interfaces
→ Engineering entities and dependencies
→ RDF-based BEM assembly
→ Simulated performance
```

A/B证据组织与C层工程对象的生成位置准确表达。

子图字母与实际阅读顺序应一致。

## 6.5 零映射值的表达

涉及Fig. 24、25及相关补充图。

2193中CCR-Full的部分参考区域没有真实空间重叠，因此映射热需求为0。

必须明确：

`No spatial overlap / zero allocated demand`

不得使读者将零映射解释为原生热区的真实零热需求。

## 6.6 补充R04的分类阈值

正式采用的补充图需要区分：

- 历史Horizontal-Robust直接分类阈值：0.5；
- 新Paper-RAEK判别协议阈值：0.6；
- 联合推断最终结构选择：实际搜索及评价结果。

不能将0.6作为全部历史评分的共同参考线。

不能将历史最终联合选墙简化为单一阈值分类结果。

---

# 7. 统一实验图表达要求

## 7.1 保留实际工程对象，不增加装饰性复杂度

本轮不追求所有图片都具有复杂三维效果。

应根据科学任务选择：

- 实际建筑轴测；
- 剖切及去顶；
- 真实平面；
- 楼层叠置；
- 实际结构变化叠加；
- 局部放大；
- 语义明确的知识图；
- 配对统计；
- 空间热需求图；
- 实际时间序列。

避免为了显示建筑完整外观而反复绘制几乎相同的透明三维建筑。

## 7.2 统一方法及状态表达

保留V3已经建立的全局方法颜色。

Reference、Observed-Partial、CCR-Full、GeometryEvidence、EGKR及各机制对照配置在不同图片中保持一致。

几何状态使用独立语义：

- 已观测物理墙；
- 实际恢复墙；
- 缺失参考墙；
- 错误新增墙；
- 未选中候选；
- 水平面接缝；
- 开口；
- 辅助构造边。

在Reference面板中，不将参考真实墙直接标为算法Recovered状态。

评价叠加与实际几何对象应明确区分。

## 7.3 空间身份一致性

继承V3已完成的`space_identity.py`。

进一步要求：

- 相同参考空间保持相同显示颜色；
- 合并、分裂和未匹配空间具有明确图例；
- M、S、T、R、U等编号含义统一；
- 在局部知识图、建筑空间和热需求图之间保存真实身份对应；
- 对同一空间的不同层次对象分别使用实际建筑空间、热区及参考评价区域身份；
- 对公开建筑使用明确的几何对应锚点。

## 7.4 统计表达

必须区分：

- 独立建筑数量；
- 实验条件记录数；
- 实际评价有效分母；
- 任务成员数；
- 实际求解源数量。

优先使用已有建筑级配对数据及描述性bootstrap区间。

不通过视觉省略隐藏负值、较大误差、真实失败或不完整覆盖。

不将NA填为0。

核心数值应直接标注，不能让读者完全依靠坐标估计。

## 7.5 论文实际阅读尺寸

V3存在多张高度达到245–265 mm的大型组合图。

本轮应主动改善这些图片的版面效率。

建议优先按照175–180 mm双栏宽度，设计具有紧凑科学信息的组合图。

不强制统一子图网格。

允许不同子图具有不同面积。

对于大型辅助案例，应保留独立高分辨率附板，而不是将全部细节塞入正文。

实际工程图应在最终出版尺寸下清楚可读。

---

# 8. Experimental Design

## Fig. 7. Representative building models and experimental datasets

### 科学任务

明确各建筑集合的几何特点与研究用途，建立后续实验的数据背景。

### 当前问题

V3已经正确修复了新建筑类别数量，但Repeated grid、Weak grid、Repeated corridor及Varying corridor大多只展示一个楼层，因此难以体现这些建筑类别真正的跨层结构差异。

历史建筑与公开建筑也主要通过整体三维模型展示，缺少数据类型的共同组织。

### 改进思路

将数据图按照四类研究用途组织：

1. Historical parametric buildings；
2. Post-freeze controlled buildings；
3. Controlled ambiguity cases；
4. Public building models。

历史建筑应突出具有代表性的实际多层结构、内部空间布局及楼层组织。

新建筑应展示真正能够区分四种类别的相邻楼层或平面，而不是仅展示外观相近的单层轴测。

四种新建筑数量为：

- Repeated grid：4；
- Weak grid：2；
- Repeated corridor：4；
- Locally varying corridor：2。

可重新选择已有代表性建筑，但需要确保几何确实体现其数据类别定义。

公开建筑保留四个实际模型。

44栋开发、13栋验证、12栋核心历史评价建筑的完整统计由Table 3承担。

本图不需要展示全部建筑。

### 验收标准

读者能够直观理解不同数据类型对应的建筑结构特点，而不仅是看到若干形状不同的建筑。

---

## Fig. 8. Controlled structural incompleteness and geometric information interventions

### 科学任务

明确研究中实际改变了哪些工程信息，以及哪些观测和几何域保持不变。

### 当前问题

V3上半部分的H0/H3平面对照已经有效，但下半部分四个R1–R4三维模型仍然很难辨认实际干预差异。

### 改进思路

保留三个实验设置层次。

### (a) Structural incompleteness

展示真实完整参考与缺失内部墙观测。

实际删除墙体需要明确标识，并保留整体建筑定位。

### (b) Horizontal representation

展示相同水平域中的H0分片与H3合并结果。

现有1196案例实际核验：

```text
H0：14个水平多边形
H3：1个水平多边形
Union area：4137.407424 m²
Symmetric difference：0 m²
```

可以沿用此例。

采用真实接缝、实际墙体与几何覆盖的共同表达，明确变化的是水平表达信息。

### (c) Cross-storey intervention

将历史X2的R1–R4重新组织为真正的2×2矩阵：

| | Remote walls retained | Remote internal walls removed |
|---|---|---|
| H0 | R1 | R2 |
| H3 | R3 | R4 |

优先采用目标楼层与实际邻层的真实平面对照、楼层叠置或局部爆炸图。

实际被移除的墙体需要以独立评价线型标出。

必须高亮目标楼层。

如果1196的整体建筑差异仍然不够明显，允许从原11栋X2建筑中选择更适合表达干预条件的真实案例。

### 验收标准

不阅读实验正文，也能够理解：

H0与H3改变了什么；R3与R4改变了什么；为什么目标楼层恢复所依赖的信息会发生变化。

---

# 9. Results 5.1：工程信息可获得性与替代性

本节对应Exp. 1和Exp. 2。

三个实验图需要分别回答：

- 不同来源能够提供多少潜在信息；
- 跨楼层信息如何形成实际恢复；
- 这种作用在全部历史建筑中是否成立。

---

## Fig. 9. Availability and complementarity of multi-source engineering information

### 科学任务

建立Introduction核心研究洞察的总体定量证据。

### 当前判断

V3是成功的科学补强，不需要重新设计全部统计内容。

应保留：

- Source-specific coverage；
- Exclusive source coverage；
- H0/H3 source overlap；
- False candidate area。

### 数据依据

```text
results/paper_figures_v3/extracted/Fig_09_source_buildings.csv
results/paper_figures_v3/extracted/Fig_09_source_means.csv
results/paper_figures_v3/extracted/Fig_09_overlap_buildings.csv
results/paper_figures_v3/extracted/Fig_09_overlap_means.csv
```

同时与V4原始逐案例数据核对。

### 必须强化的结果

- Horizontal coverage：100% → 0%；
- Cross-storey coverage：88.95%；
- H3 cross-storey exclusive coverage：61.10%；
- H3 all-source coverage：91.54%。

建议直接标注这些核心结果。

### 推荐改进

1. 统一H0/H3重叠矩阵的共同色标；
2. 明确矩阵表示相对于有效缺失墙面积的共同覆盖；
3. 明确小点为个体建筑、大点为均值；
4. 标注n=11；
5. 错误候选面积动态范围较大时，采用清楚的局部放大或更合适的分组表达；
6. 保留六类来源及全部来源汇总。

不同来源覆盖存在重叠，不直接求和。

错误候选面积与最终错误新增墙面积是不同指标。

### 最终目标

读者能够直接发现：水平面信息被消除后，跨层信息不仅仍然存在，而且具有重要独占信息价值。

---

## Fig. 10. Cross-storey evidence and its realized structural recovery

### 科学任务

从真实工程几何层面解释Fig. 9中的信息互补现象如何转化为实际恢复。

### 当前问题

V3已经展示R3/R4真实对照，但远端观测差异、目标层候选与最终恢复之间没有充分建立对应。

实际目标层指标也在简化标题时被省略。

### 重新审查案例

当前1196案例：

```text
Target storey：z = 13.5 m
Adjacent storey：z = 9 m

R3:
Space F1 = 1.000
Adjacency F1 = 1.000

R4:
Space F1 = 0.857
Adjacency F1 = 0.667
```

该案例具有明确实际结果。

先判断其关键结构差异是否能够通过局部放大和真实支持墙高亮表达。

如果效果仍然不足，允许在X2固定11栋建筑中重新选择实际案例。

优先选择具有以下真实特点的对象：

- R3/R4目标楼层观测一致；
- 其他楼层实际墙体变化清楚；
- 相应潜在结构候选变化可以核查；
- 最终恢复结构及空间组织差异明确；
- 能够追踪实际候选及恢复状态。

### 推荐结构

不再机械沿用四列相同大小的组合。

建议形成三个主要区域：

**第一部分：Actual information intervention**

展示目标楼层及真实邻层墙体保留、移除情况。

**第二部分：Candidate correspondence**

展示目标层候选变化，并用共同局部位置标识与邻层结构建立几何对应。

**第三部分：Realized structural recovery**

展示真实墙体及空间恢复结果、局部空间变化和实际目标层评价指标。

### 必须保留

同一坐标下的R3/R4真实对照。

真实移除对象、候选变化和最终结构差异。

候选选中、未选中与最终物理墙分别表达。

如果精确原始证据对象未保存，可以进行实际几何对应的事后说明，但不得构造不存在的原始决策来源关系。

### 验收标准

这张图应当能够独立说明为什么R3相比R4获得更好的实际恢复。

---

## Fig. 11. Quantitative assessment of cross-source information substitution

### 科学任务

通过固定历史建筑集合验证实际信息替代作用。

### 当前判断

V3定量设计已经正确，主要需要压缩版面和增强关键结论。

### 必须保留

R1–R4四项指标：

- Candidate coverage；
- Missing-wall recall；
- Space F1；
- Adjacency F1。

四组计划配对：

- R1−R2；
- R3−R4；
- R1−R3；
- R2−R4。

R3−R4真实结果：

| Metric | Mean difference | 95% interval |
|---|---:|---|
| Candidate coverage | 0.5370 | [0.3537, 0.6955] |
| Missing-wall recall | 0.5310 | [0.3475, 0.6955] |
| Space F1 | 0.1416 | [0.0701, 0.2273] |
| Adjacency F1 | 0.3879 | [0.1879, 0.6000] |

前两项有效n=9，后两项n=11。

### 改进思路

当前上半部分与下半部分存在一定重复。

可以采用：

- 紧凑的四条件指标分布；
- 更大的计划配对森林图；
- 直接标注R3−R4的重要增量。

不需要在四个指标中机械重复完全相同的解释。

完整四组对照不能删除。

### 验收标准

读者能够明确区分潜在候选覆盖与实际恢复，并理解两者同时取得实际收益。

---

# 10. Results 5.2：结构与空间重建

本节是本文实际恢复方法的核心验证。

Fig. 12–16必须分别体现：

- 定性结构恢复；
- 空间拓扑组织；
- 总体恢复质量；
- 证据适配的独立作用；
- 联合结构计算的独立作用。

---

## Fig. 12. Qualitative comparison of structural and spatial reconstruction

### 科学任务

展示EGKR如何在不完整设计观测下形成实际物理墙体及建筑空间。

### 当前问题

V3的三建筑五列平面对照已经比较合理，但失去了整体建筑定位及部分有价值的局部恢复细节。

目前部分楼层差异过于简单，难以展示实际方法能力。

### 案例重新选择

当前使用：

- 1196 / H3；
- 2193 / H3；
- 5914 / H0。

允许重新审查C1全部46个输入中已保存的实际结果。

选择2–4个具有不同结构特征的建筑作为主图案例。

优先体现：

1. H3下实际信息退化及恢复；
2. 不同空间分区复杂程度；
3. 真实物理墙恢复；
4. 合并空间得到正确分隔；
5. 实际错误新增或仍未恢复的局部结构；
6. H0已有较高恢复水平的代表性情况。

### 推荐结构

采用建筑作为行、模型角色作为列的统一比较。

```text
Building locator
Reference
Observed
CCR-Full
GeometryEvidence
EGKR
```

完整建筑定位可以采用较小的轴测图，并明确标注所选楼层。

主体为统一尺度的真实楼层平面。

对于重要恢复位置，增加一个或两个具有工程意义的局部放大。

### 关键优化

不要仅使用填充颜色表示空间。

必须让读者看到真实恢复墙体与实际空间分隔之间的关系。

统一Reference、Observed、Recovered、Missing和False added视觉语义。

保留M编号与网纹的含义。

如果候选R02中的0.1 m片段不能有效表达整体恢复效果，不需要强行加入主图，可从已有真实结构恢复记录中选择更清楚的实际局部。

原有R02完整证据继续保存。

### 验收标准

能够通过真实几何直接解释主要结构恢复优势，而不是只展示彩色房间布局。

---

## Fig. 13. Spatial partition and topological correspondence

### 科学任务

证明实际结构恢复能够形成合理建筑空间及邻接拓扑。

### 当前判断

V3已经解决了空间身份一致性问题，当前1196案例具有较好的表达效果。

原则上保留。

如果Fig. 12重新选择了更加合适的机制案例，可以同步评估Fig. 13是否需要与其形成连续展示。

### 推荐优化

保留：

- Reference；
- CCR-Full；
- GeometryEvidence；
- EGKR。

在真实空间上绘制实际邻接关系。

必须说明：

- 正确边；
- 缺失参考边；
- 错误预测边；
- 合并空间；
- 孤立节点。

对于缺失邻接边，明确其是参考拓扑的评价叠加。

不要画成预测空间内部实际存在的边。

补充实际建筑、楼层及评价范围说明。

如果显示全楼Adjacency F1，不得称为当前楼层F1。

### 验收标准

读者能够清楚看到哪一个空间被错误合并，以及EGKR如何形成对应真实空间和邻接关系。

---

## Fig. 14. Quantitative evaluation of structural and spatial reconstruction

### 科学任务

完整验证实际恢复方法，同时突出其最具研究意义的恢复优势。

### 当前判断

五项结构指标已经补齐。

本轮不能简单重复绘制五个相同的分组散点图，应进一步强化实际研究发现。

### 必须保留的评价

- Missing-wall recall；
- Wall surface F1；
- False-added wall area；
- Space F1；
- Adjacency F1。

数据范围保持：

```text
Clean H0 / H3：12栋建筑
Severe missing H0 / H3：11栋建筑
总计46个实际输入
```

### 主要结果

严重内部缺失H3：

| Method | Recall | Wall F1 | False added (m²) | Space F1 | Adjacency F1 |
|---|---:|---:|---:|---:|---:|
| CCR-Full | 0 | 0.96926 | 0 | 0.78365 | 0.55065 |
| GeometryEvidence | 0.28323 | 0.97538 | 48.91 | 0.79160 | 0.54917 |
| EGKR | 0.91794 | 0.99458 | 51.12 | 0.97218 | 0.93842 |

### 重点改进

新增或重新组织一个明确的：

`Recovery–false addition trade-off`

建议在严重内部缺失条件下展示缺失墙恢复率与实际错误新增面积的对应。

既可以使用建筑级散点及均值，也可以采用清晰的配对对照。

目标是突出：

EGKR在与GeometryEvidence较为接近的平均错误新增面积下，获得明显更充分的缺失结构恢复。

不能将平均面积接近解释为每栋建筑均具有相同误增，或统计等效性。

### 推荐组织

(a) Missing structure recovery；

(b) Recovery–false addition trade-off；

(c) Spatial and topological recovery；

(d) Complete-input preservation。

Wall surface F1及完整输入的接近1结果，可采用明确的局部尺度或差值表达。

完整五指标由主图及Table 7共同承担。

保留实际误增较大的建筑点。

### 验收标准

不只是说明EGKR总体指标更高，而是能够解释它实际提供了怎样的结构恢复收益。

---

## Fig. 15. Effects of representation-aware engineering evidence interpretation

### 科学任务

独立验证表示条件适配对工程证据利用的实际作用。

### 当前判断

这是V3中最成功的机制验证图之一。

不需要大幅改变核心设计。

### 保留严格对照

```text
Classifier-Cell
V4-Classifier-Cell
GEKR-Adapted
```

实际证据适配对照为：

```text
Classifier-Cell
vs.
V4-Classifier-Cell
```

保持共同候选池与原子空间内核。

使用各自实际冻结模型及分类配置。

### 核心结果

历史严重内部缺失H3：

```text
Frozen Classifier-Cell: Space F1 = 0.79160
Adapted Classifier-Cell: Space F1 = 0.96972
Adapted-GEKR: Space F1 = 0.97218
```

### 具体优化

- 在总体图中标出关键均值；
- 明确11栋实际配对建筑；
- 改善点与均值的视觉层次；
- 说明重合点旁的数字；
- 下方保持冻结与适配模型的实际配对关系；
- 可适当压缩重复图例。

如果能够从保存的实际候选记录中找到一个有价值的评分变化案例，可以制作辅助机制板。

例如同一个候选在两种模型下的证据评分变化及对应恢复状态。

不需要因此重新训练或制造新的评分模型。

### 验收标准

能够清楚区分证据模型适配与联合结构计算的作用。

---

## Fig. 16. Effects of structural–spatial coupling and joint hypothesis evaluation

### 科学任务

独立说明相同工程证据基础上的联合结构计算如何形成更加合理的空间组织。

### 当前问题

V3已经获得非常有价值的真实机制案例，但没有讲清楚具体候选、选墙变化及实际工程结果。

### 现有案例

```text
1072_18_27_468_184__clean__H5
z = 13.5 m
Changed candidate = 50
```

注意：该案例基础variant为clean，但H5是实际组合退化条件，不应称为完整无缺失输入。

真实变化为：

联合推断相对于直接选择额外选中候选50。

实际整栋建筑结果：

| Metric | Direct | Joint |
|---|---:|---:|
| Space F1 | 0.97297 | 1.00000 |
| Adjacency F1 | 0.87273 | 1.00000 |
| Missing-wall recall | 0.96203 | 0.97161 |

错误新增面积在这两个配置下相同。

### 本轮改进

首先重新审查该案例的原始几何、共同原子单元、候选50及实际选择结果。

如果该案例能够清楚展示空间分隔变化，则保留。

否则可以从V4已经保存的共同候选池机制实验中重新选择具有真实非空结构差异的案例。

选择标准是：

实际联合计算如何改变单元连通及建筑空间。

不是简单选择Space F1提升最大的一例。

### 推荐上半部分

(a) Observed walls and common atomic arrangement；

(b) Actual direct selection；

(c) Actual joint selection；

(d) Realized change of spatial partition。

清楚标出：

- 实际共同候选；
- 新选或取消的候选；
- 候选编号；
- 实际证据评分；
- 原子单元共享边；
- 实际空间分隔变化。

如果可以读取真实假设评价记录，可展示少量与实际选择相关的评价项。

### 推荐下半部分

保留已有建筑级配对统计。

```text
Historical all: 12 buildings / 328 paired conditions
H0: 12 buildings / 52 conditions
H3: 12 buildings / 46 conditions
I4: 12 buildings / 23 conditions
```

实际联合机制的平均Space F1增量：

```text
All: +0.00364
H0: +0.00045
H3: +0.00056
I4: +0.02093
```

使用已有描述性bootstrap区间。

不能将328条记录标为328栋独立建筑。

### 验收标准

上方定性案例解释联合计算如何改变空间结构；下方统计说明这种机制在不同信息条件下的实际作用。

这是Methodology 3.4的独立验证图，必须充分表达真实计算机制。

---

# 11. Results 5.3：可执行工程知识与一致性模型转换

这是本轮最高优先级的实验图部分。

当前V3的主要不足是：

**真实工程知识计算已经完成，但图件仍然以抽象节点及文字说明为主，没有充分体现实际工程对象、证据语义及知识操作。**

Fig. 17–20需要作为一组具有连续研究关系的图进行设计。

| 图件 | 独立科学任务 |
|---|---|
| Fig. 17 | 工程知识对象及其真实几何关系 |
| Fig. 18 | 恢复知识的实际依据、验证及依赖 |
| Fig. 19 | 工程知识如何参与实际计算操作 |
| Fig. 20 | 工程知识如何进入完整模型转换 |

四张图不能重复展示同一个普通RDF网络。

---

## Fig. 17. Geometry-linked engineering knowledge entities and spatial relationships

### 科学任务

证明恢复结构、建筑空间、热区、共享界面和工程构件之间具有明确的几何及语义联系。

### 当前问题

V3已经建立九个实际工程对象的同楼层身份映射。

但B1、B2、W1、F1和I1被分别放在独立尺度的构件视图中。

这只能说明这些对象存在，无法清楚表达它们之间的真实几何关系。

### 重新审查现有案例

优先读取：

```text
results/paper_figures_v3/extracted/Fig_17_geometry_identity.json
```

以及对应实际RDF和geometry registry。

当前对象集合包括：

```text
A1, A2
T1, T2
B1, B2
I1
W1
F1
```

这些对象具有实际同楼层身份对应，首先尝试充分利用该集合。

如果各对象虽然具有真实知识连通关系，但不能在一个清楚的局部几何中表达所需工程关系，可以重新选择已有C2建筑中的真实对象集合。

### 选择标准

优先寻找：

- 两个具有实际共同界面的建筑或热工空间；
- 实际互反配对边界；
- 可以在几何上明确辨认的共同界面；
- 真实窗口及宿主边界；
- 具有实际空间分隔意义的恢复物理构件；
- 完整真实URI、边及geometryRef。

如果无法找到同时满足全部条件的一个局部集合，可以分成两个真实几何实例：

1. Shared-interface and paired-boundary example；
2. Opening-host and spatial-dependency example。

不要为了构造一个漂亮的完整案例，强行声称实际窗口、恢复墙和共享界面之间存在未保存的关系。

### 推荐结构

**第一部分：Geometric context**

展示真实楼层及对象定位。

**第二部分：Actual engineering object relationships**

在共同物理坐标下显示：

相邻空间、共享界面、成对边界及实际窗口。

对重合的有向边界，可以使用明确的显示偏移和实际法向。

**第三部分：Corresponding engineering knowledge**

使用与几何图相同的对象编号，展示真实RDF关系。

**第四部分：Architectural-to-thermal correspondence**

用实际平面或紧凑映射表达建筑空间与热区的对应。

若当前关系为一一对应，无须使用占据大面积的单位矩阵。

### 验收标准

读者能够在图中直接寻找一个实际工程对象，并在真实几何、工程语义及知识网络之间建立对应。

本图必须具有明显工程几何内容，而不是只有抽象节点。

---

## Fig. 18. Evidence roles and engineering dependencies of reconstructed structural assertions

### 科学任务

通过一个实际恢复断言，完整表达：

- A：实际决策记录；
- B：几何观测验证；
- C：工程依赖。

这是整篇论文最重要的工程知识表达结果之一。

### 当前问题

V3虽然保存了完整14维特征及A/B/C节点，但B层仅展示了抽象验证关系，没有说明实际工程验证内容。

0.1 m候选虽然通过放大已经可见，但是否最适合体现工程知识，需要重新判断。

### 重新选择候选

当前c37的真实数据：

```text
Building 1196 / H3
Candidate 37
Length = 0.1 m
Saved probability = 0.9777899153
Actual decision = Selected
```

真实跨层验证记录包括：

```text
Local similarity outside target = 0.6821419587
Required similarity = 0.5
Minimum context length = 0.5 m
Target exclusion = 0.1 m
Applicable = True
```

先检查该实际候选能否通过更好的工程几何表达体现证据价值。

如果已有其他恢复断言能够更清楚地展示：

- 实际多来源支持；
- 具有明确几何意义的恢复片段；
- 完整B层验证；
- 实际建筑空间依赖；

则允许重新选择。

不要求继续固定0.1 m候选。

### 推荐结构

采用中心断言及三个具有明确视觉区域的证据角色。

**中心：Actual reconstructed structural assertion**

真实候选几何、ID及选中状态。

**A：Actual decision evidence**

展示候选来源族、主要真实证据特征及保存概率。

14维完整特征表放入辅助板或对应表格。

**B：Observation-grounded verification**

这是必须加强的部分。

真实显示：

- 支持该候选的观测几何；
- 相邻楼层或局部上下文；
- Evidence origin；
- 适用条件；
- 实际可靠程度；
- 验证状态及真实关系。

对于跨层证据，应尽可能使用真实相邻楼层平面或几何局部，说明相似性从何处获得。

**C：Engineering dependency**

展示恢复断言、真实物理构件、建筑空间、热区及任务之间的实际依赖。

### 关键要求

所有RDF关系以真实保存图为准。

B层EvidenceOrigin与Observation必须正确区分。

不把B层事后验证关系作为原始A层决策输入。

知识图中每个重要节点都应该具有实际工程解释。

### 验收标准

读者能够通过这一张图理解：

这个恢复结构怎样形成、哪些真实观测能够进一步验证它，以及它与哪些工程计算对象相关。

不能再以一张14维特征表和一张抽象知识网络作为最终主要表达。

---

## Fig. 19. Executable engineering knowledge queries and relation-based consistency verification

### 科学任务

证明显式工程知识具有实际查询、关系操作及一致性模型装配能力。

### 当前判断

真实结果已经充分达到预期，但V3主图没有展示最有价值的工程操作过程。

本轮需要实质性重构。

### 第一部分：真实知识查询

保留Q1–Q4：

- Actual decision evidence；
- Spatial physical-boundary relationships；
- Engineering boundary and shared-interface relations；
- Task-related dependency paths。

使用更加紧凑的语义路径。

如果需要展示解析得到的实际几何，将其放在不遮挡节点的独立区域。

不必为每个查询保留一张占据大面积的抽象网络。

完整查询记录继续保存。

### 第二部分：真实工程关系操作

这是本图必须新增或加强的主体。

需要真实展示：

```text
Original engineering relation
→ Relation removed
→ Actual conversion rejected
→ Relation restored
→ Identical regenerated IDF
```

从三类真实干预关系中选择适合工程表达的对象：

- hostedBy；
- bounds；
- pairedWith。

### 推荐优先示例

实际窗口与宿主关系：

1. 真实窗口位于真实工程边界；
2. 显示实际hostedBy关系；
3. 删除该关系；
4. 展示实际程序拒绝结果；
5. 恢复关系；
6. 真实IDF重新生成一致。

这里需要使用被实际干预的同一个窗口及宿主。

不能使用Fig. 17中的另一窗口作为实际被删除对象，除非确认身份一致。

另外两类关系可以采用紧凑并列示例，完整几何及操作过程保留辅助板。

### 第三部分：一致性验证汇总

真实结果：

- Architecture：46/46；
- Physical faces：46/46；
- Adjacency：46/46；
- Geometry validity：46/46；
- Semantic validity：46/46；
- RDF readback：46/46；
- Relation deletion rejected：9/9；
- Relation restoration IDF identical：9/9；
- Common historical IDFs：12/12。

这些全部来自已有真实实验。

完整核验结果由Table 9承担。

正文图只需保留简洁关键汇总。

### 推荐最终布局

上方：少量实际知识查询路径。

中部：真实工程构件、关系干预及计算响应。

下方：关键一致性结果。

### 验收标准

不只是证明知识图可以被查询，而是能够让读者看到工程知识关系确实参与了实际工程模型装配。

Fig. 19(d)任务节点必须完整显示。

这是本轮必须重点完成的核心图。

---

## Fig. 20. End-to-end engineering model transformation from incomplete design observations

### 科学任务

展示完整EGKR方法在一个真实建筑中的实际运行过程。

### 当前问题

V3虽然包含八个阶段，但存在：

- 工程流程阅读顺序不自然；
- C层依赖与规范热区的关系顺序不清；
- 恢复结构和最终BEM几何过于相似；
- 全建筑与局部楼层之间的显示范围不明确。

### 案例选择

优先使用能够提供完整实际链路的C3历史建筑。

可以沿用1196，也可重新审查2193、5914。

选择条件：

真实保存了完整观测、候选、恢复、工程知识、热区、边界、IDF及实际性能。

### 推荐过程

```text
(a) Incomplete observed building
(b) Reconstructed structural hypotheses
(c) Architectural spaces
(d) Evidence-grounded knowledge
(e) Canonical thermal zones and shared interfaces
(f) RDF engineering entities and dependencies
(g) Actual exported BEM
(h) Simulated performance
```

可以在真实数据允许的情况下，将候选与恢复结构拆开，或者将相邻阶段适当合并。

### 核心改进

每个阶段应当能够展示新增的工程信息。

例如：

建筑空间阶段重点展示空间及拓扑。

热区阶段重点展示实际规范热区及共享界面。

RDF阶段重点展示真实对象及工程依赖。

BEM阶段重点展示实际导出模型中的工程分析边界、窗口、热区和对应对象。

不要使用几乎完全相同的建筑轴测分别代表恢复结构和BEM。

保持关键对象编号跨阶段对应。

### 验收标准

能够直观说明EGKR怎样从不完整设计几何生成实际分析模型。

该图是完整工程实现验证，不是另一张抽象总体方法图。

---

# 12. Results 5.4：多尺度建筑性能

本节五张图分别承担年度性能、动态性能、评价尺度差异、真实空间性能和局部知识对应的研究作用。

---

## Fig. 21. Annual thermal-demand correspondence with reference building models

### 科学任务

建立共同BEM的建筑年度性能保真验证。

### 当前判断

V3的四组参考—预测散点已经正确，局部残差嵌图有价值。

### 优化要求

保留：

- Uniform heating；
- Uniform cooling；
- Differential heating；
- Differential cooling。

继续使用真实建筑身份及H0/H3重复条件。

对高度重合的数据，采用清晰符号或重合数量标识。

残差嵌图如果无法体现Observed-Partial与EGKR的小误差差别，可以调整为更合适的残差范围或百分比误差。

如果采用局部放大，完整大误差仍需保留在主要视图或对应完整残差中。

不要增加不具解释力的小样本R²。

适当优化嵌图与主体坐标标签的距离。

### 验收标准

能够建立总体年度性能一致性，同时保留真实模型之间的差异。

---

## Fig. 22. Monthly and hourly thermal-demand fidelity

### 科学任务

验证实际BEM在时间尺度上的性能计算能力。

### 当前判断

V3已经比较成熟。

不需要大幅改变六子图结构。

### 优化要求

- 月份使用整数或真实月份名称；
- 不使用2.5月、7.5月等不自然刻度；
- 标明实际案例、信息条件及运行制度；
- 保持所有方法使用同一Reference peak week；
- 真实区分预测曲线和残差；
- 供暖及制冷时间窗口使用明确的实际时间索引；
- 使用真实逐时平均负荷单位；
- 可以补充实际峰值周MAE或RMSE。

现有1196/H3/Differential案例原则上保留。

若其他固定C3建筑具有更适合显示实际动态性能差异的已有结果，可以制作另一候选版式，但不得只截取对EGKR有利的任意时间片段。

### 验收标准

真实时序差异清楚，不通过重叠曲线掩盖实际误差。

---

## Fig. 23. Building-level and zone-level thermal-demand errors

### 科学任务

突出恢复内部结构信息对于空间级工程性能分析的实际价值。

### 当前问题

建筑级和空间级研究容差已经正确修复。

但统一较大纵轴导致建筑级小误差难以阅读，且Observed-Partial均值标记需要修正。

### 推荐改进

采用明确的建筑级与空间级两个评价区域。

同一尺度内部保持可比较坐标。

不同评价尺度不必机械使用完全相同的纵轴范围。

必要时增加小误差局部放大。

准确命名：

- Building annual relative error；
- Zone annual NMAE。

5%容差仅用于建筑级。

10%容差仅用于空间级。

### 必须突出实际结果

Differential cooling：

| Method | Building error | Zone NMAE |
|---|---:|---:|
| Observed-Partial | 1.12565% | 10.85360% |
| CCR-Full | 11.25136% | 19.59262% |
| EGKR | 0.32626% | 1.54540% |

建议在对应子图直接标注主要均值。

保留三个建筑的实际点，H0/H3按已有建筑内汇总定义处理。

### 验收标准

读者能够明确认识到，EGKR的实际工程价值不仅体现在整体建筑需求计算，更体现在空间级性能分析。

---

## Fig. 24. Spatial thermal-demand distributions and common reference-region errors

### 科学任务

通过真实工程空间验证共同参考区域评价机制，并展示实际空间级热需求分布。

### 当前问题

V3已经建立正确的统一色条及T/R区域身份，但去掉了所有区域内数值，而且三层评价名称没有放在各自对应位置。

### 重新审查案例

当前1196/H3/Differential/z=13.5 m年度制冷结果具有完整真实数据。

优先保留。

同时审查2193和5914中其他已有楼层。

若另一案例能够更加清楚地展示空间合并、参考区域覆盖和实际误差，可以制作替代候选图。

不以EGKR所有局部区域误差最小作为选择条件。

### 推荐结构

三行评价层次必须直接写在对应行标题中：

1. Native thermal zones；
2. Reference-region demand allocation；
3. Signed reference-region error。

方法列：

```text
Reference
Observed-Partial
CCR-Full
EGKR
```

Reference零误差位置可以用于紧凑的映射说明，不必重复绘制完整零误差图。

### 重点改进

- 恢复重要区域实际MWh数值；
- 对小区域使用适当外部标注；
- 保持共同负荷色标；
- 保持对称有符号误差色标；
- 清楚表达未覆盖区域；
- 保留实际负向或较大局部误差；
- 建筑空间、原生热区及共同参考区域身份分别核验。

对于2193实际无覆盖案例，建议制作明确的：

`Spatial coverage and demand allocation`

辅助板。

### 验收标准

能够解释为什么不同空间划分下的原生热需求不能直接逐房间比较，以及统一参考区域后实际形成了怎样的性能结果。

---

## Fig. 25. Local correspondence between reconstructed engineering knowledge and thermal performance

### 科学任务

建立真实结构恢复、知识断言、工程空间与实际性能输出之间的局部对应。

### 当前判断

这是本轮最需要重新研究的一张图。

当前三个0.1 m候选案例虽然真实，但图件包含高度重复的知识关系，而且未充分连接实际热区与参考性能区域。

因此，不要求继续沿用三行四列组合。

### 第一阶段：重新审查已有证据

读取：

```text
results/final_consolidation/C3_local_knowledge_performance_traces.json
results/final_consolidation/C3_comparisons.json
results/paper_figures_v3/extracted/Fig_24_crosswalk_weights.json
results/paper_figures_v3/plot_data/Fig_25.json
```

结合对应实际RDF、几何及EnergyPlus结果。

现有案例：

- 1196 / c37；
- 2193 / c77；
- 5914 / c82。

三个原有案例完整保存。

### 第二阶段：寻找更加合适的局部工程案例

允许在已有C3真实结果中选择新的：

- 恢复墙体；
- 实际关联墙体片段组；
- 空间分隔；
- 局部建筑空间；
- 工程知识断言；
- 对应热区；
- 共同参考区域。

如果可以从已有记录中找到比0.1 m片段更加清楚的实际空间恢复对象，应优先考虑。

选择时必须核对真实结构恢复与工程知识关系。

不能仅仅因为某区域性能改善较大，就将附近任意恢复墙体作为其原因。

### 第三阶段：重新定义主图结构

建议采用一个主要真实案例，完整展示：

```text
Incomplete observed geometry
→ Actual reconstructed structure
→ Actual knowledge assertion / engineering dependencies
→ Architectural spaces and thermal zones
→ Common reference-region correspondence
→ Actual thermal-demand results
```

另外一个具有不同研究现象的案例作为辅助对照。

例如：

- 实际恢复改善空间热需求对应；
- 未恢复空间造成无覆盖及零映射；
- 局部区域仍存在误差。

不需要在三个案例中重复完全相同的四节点知识图。

### 现有数据必须正确表达

以2193两个参考区域为例：

| Method | S14 (MWh) | S13 (MWh) |
|---|---:|---:|
| Observed-Partial | 32.3048 | 11.0759 |
| CCR-Full | 0 | 0 |
| EGKR | 30.1355 | 4.0523 |
| Reference | 30.2702 | 4.0574 |

Observed-Partial点必须真实显示。

CCR为无空间重叠导致零映射。

1196局部误差并非所有区域均单调改善。

5914具有实际较明显的区域需求对应变化。

### 科学要求

建立的是工程知识、空间组织与整模型性能结果之间的对应。

共同参考区域属于评价对象。

不得将评价映射关系伪装成实际原始RDF计算依赖。

不得把单一墙体片段解释为整个局部性能变化的独立因果来源。

### 最终判断要求

至少制作一张完整的Fig. 25改进候选图。

同时给出评估：

该图相比Fig. 18和Fig. 24是否真正增加了独立科学信息？

如果能够建立完整且清楚的工程知识—空间—性能对应，则建议保留主文。

如果最终仍主要重复其他图件，则建议转入Fig. S7。

不要为了维持30张图而强行保留研究作用不足的表达。

---

# 13. Results 5.5：工程任务相关的信息价值

这一节不是进一步证明EGKR所有性能指标更好，而是解释：

恢复后的内部空间知识，在不同工程任务中具有怎样的实际价值。

---

## Fig. 26. Engineering task sufficiency across building and zone scales

### 科学任务

说明不同模型对于建筑级及空间级任务具有怎样的实际支持能力。

### 当前判断

V3已经统一四个子图坐标范围及四象限，科学内容基本正确。

### 优化要求

解决左下角Both sufficient区域数据高度重叠的问题。

可使用：

- 统一局部放大；
- 更清楚的方法标记；
- 同建筑、同条件的实际配对变化。

如采用配对连线，必须根据完整案例身份连接。

不能将不同建筑或不同工况连接在一起。

不允许通过改变散点真实坐标造成跨阈值状态变化。

保持：

```text
Building tolerance = 5%
Zone tolerance = 10%
```

四象限文字不能遮挡数据。

新Paper E5A保留为单独协议辅助证据，不混入C3统计。

### 验收标准

能够清楚揭示建筑级性能满足容差时，空间级任务仍可能具有额外信息需求。

---

## Fig. 27. Changes in engineering task sufficiency after structural knowledge reconstruction

### 科学任务

说明额外结构恢复对于实际工程任务状态的具体作用。

### 当前判断

V3已经修复相同分母采用不同横轴的问题。

核心结果正确：

| Baseline | I→S | S→S | I→I | S→I |
|---|---:|---:|---:|---:|
| CCR-Full | 32 | 16 | 0 | 0 |
| Observed-Partial | 4 | 44 | 0 | 0 |

每个基线48条实际重复任务记录。

### 当前不足

下方两个16行矩阵占据过多空间，且大量信息重复。

### 推荐重构

上方保留两基线共同尺度的完整状态迁移。

下方改为更加具有工程解释力的分层分析：

- Building vs. Zone；
- Heating vs. Cooling；
- Uniform vs. Differential。

特别突出：

Observed-Partial的4条不足转充分记录全部来自空间级制冷。

如果H0/H3状态完全重复，可以按实际记录定义进行紧凑汇总，并明确重复条件贡献。

完整16个分层条件的原始矩阵保留Table 11或附板。

不删除零迁移状态。

### 验收标准

读者能够清楚理解EGKR的额外工程价值集中在哪些实际任务中。

---

## Fig. 28. Structural information requirements under different building operating regimes

### 科学任务

通过受控物理结构及实际性能结果，解释内部空间知识为什么对部分分析任务尤其重要。

这是本节最重要的科学发现图之一。

### 当前问题

V3虽然合并了结构歧义及性能结果，但共同观测与两种物理结构之间没有形成明显分支。

四个最重要的平均值没有得到充分强调。

### 推荐结构

**第一部分：One observation, alternative physical configurations**

使用真实同一观测。

明确分支至：

- Stipulated open configuration；
- Stipulated partitioned configuration。

展示真实内部物理结构、空间分隔及热区组织。

可以选择更合适的真实建筑观察角度，但必须保留两个受控案例的完整结果。

**第二部分：Engineering information requirements under operating regimes**

直观展示实际Uniform与Differential运行条件的区别。

可使用已有真实工况设置中的温控、运行时间或空间运行差异作为简洁说明。

无需增加新的运行条件。

**第三部分：Performance consequences**

重点突出：

| Regime | Building cooling error | Zone cooling NMAE |
|---|---:|---:|
| Uniform | 0.102% | 1.023% |
| Differential | 16.114% | 62.203% |

上述结果对应实际Reconstructed相对于Partitioned reference的固定评价方向。

两个实际建筑点均保留。

直接标注上述均值。

**第四部分：Spatial consequence**

展示真实空间热需求差异或共同参考区域误差。

优先使用共同色标。

可以从已有数据中比较Uniform和Differential空间结果，若其表达比当前两个Differential案例并列更加具有研究价值，则采用新的组织方式。

### 关键要求

Open及Partitioned为真实预设物理配置，不是EGKR自动产生的两个正确预测。

C4实际重建来自相应已有研究协议，不能错写为新运行的最终EGKR。

保留相同观测、固定参考方向和实际热工控制。

### 验收标准

本图必须使读者能够理解：

当建筑采用不同运行制度时，为什么内部空间信息可能从影响很小的结构知识，变成具有重要空间性能价值的工程信息。

它不是方法失败说明图，而是一个具有独立科学意义的工程信息需求实验。

---

# 14. Results 5.6：真实公开建筑应用

## Fig. 29. Engineering knowledge reconstruction and BEM generation for a public building model

### 科学任务

展示EGKR在真实公开建筑中的完整工程应用能力。

### 当前问题

V3已经减少重复输入及统一窗口关系，但仍然是一张包含大量相似建筑空间、热区和工程模型的组合板。

主要工程应用内容不够突出。

### 固定研究范围

public_02为实际EGKR成功公开应用。

当前两种输入、两条管线均保留。

```text
Original / Paper-compatible
Original / EGKR
Controlled missing / Paper-compatible
Controlled missing / EGKR
```

实际建筑空间数量：

```text
Original: 30 / 30
Controlled missing: 22 / 15
```

这些是实际模型输出，不是独立真实房间数量。

### 推荐重新组织

**(a) Actual public building and incomplete observation**

真实完整建筑、实际受控缺失区域。

使用真实几何差异高亮，而不是两张几乎相同的整体建筑。

输入经核验相同后不为两条管线重复绘制。

**(b) Reconstructed spatial organization**

重点比较两条管线在两种输入下的实际空间结构。

建筑空间和热区大部分一致时，不必为每个条件反复展示两张相似平面。

可以选取一个真实对应案例说明区别，并保留完整辅助板。

**(c) Actual engineering knowledge and BEM**

选择实际工程构件，例如同一个匹配窗口、宿主边界及所属空间。

在真实建筑中标出其位置。

展示实际知识关系与实际导出BEM的对应。

**(d) Simulated thermal-demand outputs**

展示全部八条实际成功任务的供暖及制冷热需求。

单条记录只绘制一次。

建议采用按相同输入、相同运行制度组织的配对点图。

必要时增加：

```text
EGKR − Paper-compatible
```

的实际需求差值。

不需要让Uniform与Differential之间的大幅需求变化掩盖相同工况下的模型差异。

### 验收标准

图件应成为一个紧凑、具有工程计算内容的真实应用案例，而不是重复展示大量相同建筑几何。

---

## Fig. 30. Engineering transformation outcomes and interoperability assessment

### 科学任务

完整呈现固定公开建筑的实际转换及执行结果。

### 当前判断

V3的状态矩阵已经具有较高完成质量。

只进行必要精修。

### 保留完整统计

| Pipeline | Model completion | Simulation completion |
|---|---:|---:|
| Paper-compatible | 4/8 | 8/16 |
| EGKR | 2/8 | 4/16 |
| Total | 6/16 | 12/32 |

区分：

- Completed；
- Conversion failed；
- Runtime limit；
- Not reached。

20条上游未完成的计划仿真任务不得描述为20次EnergyPlus实际求解失败。

### 优化要求

统一使用Paper-compatible和EGKR正式名称。

明确Geometry和Semantic核验阶段。

如果版面允许，可提供简洁的实际失败类型对应。

详细错误信息继续由Table 12承担。

可以额外提供一个紧凑表格候选版本，方便用户后续决定是否取消独立正文图片。

本轮仍交付Fig. 30。

---

# 15. 补充图及原始证据处理

本轮不要求全面重绘全部补充图。

但对正文中新选择、删除或重新组合的案例，必须完整保留相应证据。

## 15.1 新旧案例

如果主文图采用新定性案例：

- 保存新案例完整证据板；
- 保存原V3案例；
- 记录更换原因；
- 保存实际科学结果及源文件；
- 不删除原案例中的负面结果。

## 15.2 必须维护的补充内容

- Paper-RAEK新建筑候选覆盖与实际恢复诊断；
- X1证据守卫与表达敏感性；
- X3实际知识修订；
- X4固定预算提交；
- X5固定恢复路径；
- 完整任务容差敏感性；
- 公开建筑失败状态；
- public_10窗口兼容性。

## 15.3 已修复内容

S08的ECDF已正确延伸至共同阈值范围。

继续保留正确版本。

S12已建立实际修复窗口身份：

```text
Window_06151d3d54f480c27401
Boundary_627b47bfb69bdde47e4e
```

继续保留同一窗口的6→4顶点实际修复及零对称差证据。

区分1691个最终窗口、26个最终规范窗口修复及52次包含临时与最终阶段的调用。

## 15.4 尚需修复

补充材料中实际采用的原R04评分图必须修正历史0.5及Paper 0.6的不同阈值。

旧补充图中的空间身份、错误图例及明显渲染问题，在正式采用时同步修正。

---

# 16. 本轮重点科研图件的相互关系

## 16.1 信息发现与结构恢复

Fig. 9展示总体来源信息价值。

Fig. 10展示真实信息替代机制。

Fig. 11展示固定样本统计。

Fig. 12–14展示真实结构恢复。

Fig. 15说明证据适配作用。

Fig. 16说明联合结构计算作用。

不要让Fig. 10、12、13和16都变成相似的空间分区比较。

它们应突出不同计算层次。

## 16.2 工程知识

Fig. 17：工程对象关系。

Fig. 18：工程知识依据。

Fig. 19：知识的实际计算操作。

Fig. 20：完整工程转换。

应减少抽象RDF网络的重复。

如果多个图使用同一个真实建筑，可以利用统一工程对象身份增强连续性。

## 16.3 工程性能及任务价值

Fig. 21：年度总体性能。

Fig. 22：动态性能。

Fig. 23：尺度差异。

Fig. 24：实际空间性能。

Fig. 25：局部工程知识与性能对应。

Fig. 26：任务充分状态。

Fig. 27：恢复后任务状态变化。

Fig. 28：信息需求的工程解释。

重点突出空间结构恢复的实际价值。

不要在不同图件中反复展示相同的总体误差比较。

---

# 17. 绘图执行方式

## Phase 1：科学任务与案例审查

完整阅读V4论文实验框架。

逐张打开V3 Fig. 7–30。

针对每张图生成：

```text
scientific_question
current_figure_problem
required_evidence
candidate_cases
selected_case
proposed_panel_structure
expected_scientific_message
```

重点开展Fig. 10、12、16–20、25和29的案例重新审查。

## Phase 2：修复公共绘图模块

优先处理：

- Observed-Partial标记；
- 图谱节点遮挡；
- 知识类型命名；
- 几何状态图例；
- 空间身份；
- 均值及单条记录的区分；
- 子图标题和阅读顺序。

统一修复共享模块，而不是在每张图片中分别打补丁。

## Phase 3：重点工程图重构

优先完成：

```text
Fig. 10
Fig. 16
Fig. 17
Fig. 18
Fig. 19
Fig. 20
Fig. 25
Fig. 28
Fig. 29
```

这部分决定了当前论文是否真正具有工程信息学研究特色。

尤其Fig. 17–19，不允许只调整知识图布局而不增加实际工程解释内容。

## Phase 4：优化成熟统计及几何对照图

完成：

```text
Fig. 7–9
Fig. 11–15
Fig. 21–24
Fig. 26–27
Fig. 30
```

保持已经正确的科学设计。

## Phase 5：候选图件评估

根据实际制作结果，判断：

- 哪些图片已具备正文表达能力；
- 哪些图仍需后续人工精修；
- 哪些主文图具有独立研究价值；
- 哪些图适合转入补充材料；
- 哪些图可以后续组合。

本轮不自动删除正式候选图。

---

# 18. 输出及可复现性要求

## 18.1 主图

输出Fig. 7–30全部24组：

```text
Fig_07.png
Fig_07.pdf
Fig_07.svg
...
Fig_30.png
Fig_30.pdf
Fig_30.svg
```

Fig. 1–6保持V3原始内容。

## 18.2 独立子图

所有主图所需实际工程几何、知识图、统计图和局部细节保留可独立使用的文件。

## 18.3 候选方案

对于存在不同科学表达方案的图片，允许额外制作：

```text
alternative_boards/Fig_XX_Alternative_A
alternative_boards/Fig_XX_Alternative_B
```

尤其是：

- Fig. 17；
- Fig. 18；
- Fig. 19；
- Fig. 25；
- Fig. 28；
- Fig. 29。

只有确实具有不同表达价值时才制作替代版本，不要求机械生成多套方案。

主图目录中仍保留一个推荐版本。

## 18.4 绘图数据

保存每张图完整绘图规格及实际来源：

```text
figure_id
paper_section
experiment_id
scientific_question
source_protocol
source_files
source_commit
case_ids
case_selection_rule
method_roles
statistical_unit
planned_N
effective_N
panel_definitions
geometry_identity_mapping
scientific_checks
```

对新选择的实际工程对象，保存完整身份、几何引用及真实关系。

对统计图保存实际数据系列、建筑级汇总及指标定义。

## 18.5 完整图册

生成：

`figures/paper_v4/index.html`

保持Fig. 1–30正式论文编号。

注明Fig. 1–6为原样保留版本。

Fig. 7–30提供新主图、独立子图、已有证据来源、案例选择说明及替代方案。

---

# 19. 科学与视觉验收

本轮不能仅依赖文件存在、绘图程序成功执行及自动检查通过。

必须逐张实际检查24组新实验图。

## 19.1 必须逐图核验

| 图件 | 核心检查 |
|---|---|
| Fig. 7 | 建筑类型是否具有真实可辨认的几何区别 |
| Fig. 8 | 信息干预及真实删除对象是否可见 |
| Fig. 9 | 来源覆盖、独占覆盖及真实分母 |
| Fig. 10 | 真实跨层信息变化与恢复结果对应 |
| Fig. 11 | 全部配对条件及真实统计区间 |
| Fig. 12 | 物理恢复、空间身份及建筑定位 |
| Fig. 13 | 实际空间拓扑及缺失邻接评价 |
| Fig. 14 | 完整五指标及恢复—误增权衡 |
| Fig. 15 | 真实证据适配对照 |
| Fig. 16 | 相同证据下的联合计算及实际空间变化 |
| Fig. 17 | 几何及知识对象身份对应 |
| Fig. 18 | A/B/C真实内容及知识类型 |
| Fig. 19 | 完整查询路径及真实关系干预 |
| Fig. 20 | 实际工程模型转换顺序 |
| Fig. 21–22 | 年度及时间尺度性能 |
| Fig. 23 | 实际均值、尺度及研究容差 |
| Fig. 24 | 原生热区、共同参考区域及误差 |
| Fig. 25 | 完整方法数据点、对象依赖及空间性能 |
| Fig. 26 | 四象限及真实重复记录 |
| Fig. 27 | 完整状态及相同任务分母 |
| Fig. 28 | 同观测结构配置、工况及参考方向 |
| Fig. 29 | 真实公开建筑完整工程应用 |
| Fig. 30 | 全部实际执行状态 |

## 19.2 重点视觉错误检查

必须实际查看：

- Fig. 19全部Q1–Q4节点；
- Fig. 25的Observed-Partial点；
- 所有图例对应的方法数据；
- 重要局部候选及实际几何；
- 工程对象编号；
- 知识关系名称及方向；
- 色标范围；
- 图件标题及坐标单位；
- 被简化标题删除的重要条件说明。

特别检查在正常论文尺寸下，是否能够辨认实际研究发现。

## 19.3 科学资产保护

记录并验证：

- 最终EGKR冻结方法保持不变；
- 原V4科学资产保持不变；
- Paper冻结资产保持不变；
- 原V1/V2/V3图件及结果保持不变；
- Fig. 1–6原样保留；
- 本轮没有新训练、新结构推断实验或新仿真。

---

# 20. 交付报告

生成以下报告。

## 20.1 EXPERIMENT_FIGURE_REFINEMENT_REPORT.md

逐张记录Fig. 7–30：

1. 论文中的实际科学任务；
2. V3原图的问题；
3. 实验实际研究结果；
4. 原有案例是否合适；
5. 是否重新选择案例；
6. 新版图件的实际设计；
7. 完成的科学表达改进；
8. 数据及对象一致性核验；
9. 尚存问题；
10. 后续建议。

不要仅记录颜色、字体、布局等视觉改动。

## 20.2 CASE_SELECTION_REPORT.md

集中记录重新审查和更换的定性案例。

说明为什么新案例更加适合解释该图的实际工程机制。

保留原案例及未采用案例的真实来源。

## 20.3 FIGURE_CAPTIONS.md

更新Fig. 7–30的正式英文图注初稿。

图注应准确说明：

- 实际实验；
- 真实条件；
- 展示对象；
- 统计范围；
- 核心工程关系。

图注采用自然、积极的科研表达。

必要适用条件和数据口径简洁交代，不需要在每张图中重复大量防御性文字。

## 20.4 SCIENTIFIC_VALIDATION.md

记录：

- 数据提取核验；
- 实际案例身份；
- 真实几何对应；
- 知识关系对应；
- 工程性能数据对应；
- 统计分母；
- 冻结资产状态；
- 已知显示问题修复。

## 20.5 VISUAL_QA.md

记录每张主图及重点独立子图的实际查看情况。

不得以脚本检查代替视觉检查。

## 20.6 FINAL_FIGURE_RECOMMENDATIONS.md

依据本轮实际改进结果提出后续建议。

分类为：

- 已基本达到正文候选要求；
- 需要局部精修；
- 需要进一步人工设计；
- 建议与其他图合并；
- 建议转入补充材料。

尤其对Fig. 25给出明确独立科学价值判断。

Fig. 30是否适合转为正式表格，也给出建议。

但本轮仍完整交付全部24组实验候选图。

---

# 21. 最终执行要求

本轮最重要的目标不是让V3图片变得更加美观，而是使每张图真正具有明确、完整且有说服力的科研表达。

特别强调：

**对于合适的原有图件，进行精修。**

**对于科学内容正确但案例表达不足的图件，重新寻找真实案例。**

**对于图片内容与论文研究任务不匹配的图件，允许重新设计子图结构。**

**对于工程知识图件，应充分展示真实工程几何、实际证据语义、对象依赖及工程计算操作。**

**对于性能图件，应重点体现恢复内部结构信息的实际工程价值。**

允许自主优化绘图方式和真实定性案例，但不得改变实验总体范围、方法定义、真实计算记录及已经确定的论文叙事。

暂时完全不处理Fig. 1–6方法图。

现在开始执行Paper Figures V4实验图件定向重构与精修任务。

最终形成一套科学内容完整、真实工程机制清楚、结果表达有重点、具有正文候选质量且能够继续进行正式论文排版的实验图件集合。