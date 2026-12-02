# Paper Figures V3：面向正式论文的实验图件重构与优化

## 1. 本轮任务目标

当前项目已经完成：

- 最终 EGKR 方法及核心实验；
- Paper Figures V1、V2 两轮科研图表制作；
- SCI Narrative Framework V4 的研究叙事收敛；
- Introduction、Methodology、Experimental Design 和 Results 的整体逻辑确定；
- 正式论文 Fig. 1–30 候选图件规划。

本轮任务以 `paper_fur_SCI_narrative_framework_v4.md` 为主要依据，将已有研究图件和实验数据重新组织为正式论文候选图件集合。

本轮不是继续建立包含大量实验结果的通用图册，而是围绕已经确定的论文研究问题和方法创新，制作具有明确科学任务的论文图件。

最终形成：

| 图件类别 | 编号 | 数量 |
|---|---|---:|
| Introduction | Fig. 1 | 1 |
| Methodology | Fig. 2–6 | 5 |
| Experimental Design | Fig. 7–8 | 2 |
| Results | Fig. 9–30 | 22 |
| 合计 | Fig. 1–30 | 30 |

本轮暂时保留全部30组正文候选图，不提前继续删减。

方法图首先完成逻辑准确、结构清晰的初版，后续进行专门的出版级精修。

实验结果图是本轮主要任务，需要认真分析已有数据、实验目的、实际研究结果及图件之间的关系，完成实质性的重构和优化。

---

# 2. 工作依据及仓库组织

## 2.1 主要输入

首先完整阅读用户提供的：

`paper_fur_SCI_narrative_framework_v4.md`

重点阅读：

- Section 1 Introduction；
- Section 3 Methodology；
- Section 4 Experimental Design；
- Section 5 Results；
- 附录中的 Fig. 1–30 目录；
- V2全部40组图片的去向；
- 引言—方法—实验—图件闭环矩阵；
- 已有实验数据补强与提取计划；
- 科学口径及图表检查事项。

现有图件分支：

`research/paper-figures-v2`

主要图件及绘图数据：

```text
figures/paper_v2/
scripts/paper_figures_v2/
results/paper_figures_v2/
reports/paper_figures_v2/
```

最终研究依据：

```text
research/final-consolidation

reports/final_consolidation/
results/final_consolidation/
configs/final_consolidation/

reports/v4/
results/v4/
configs/v4/

reports/paper_validation/
results/paper_validation/
```

重点读取：

```text
reports/final_consolidation/CORE_METHOD_AND_SCOPE.md
reports/final_consolidation/CORE_RESEARCH_EVIDENCE.md
reports/final_consolidation/CONTRIBUTION_EVIDENCE_INDEX.md
reports/final_consolidation/C1_RECONSTRUCTION.md
reports/final_consolidation/C2_KNOWLEDGE_AND_TRANSFORMATION.md
reports/final_consolidation/C3_ENGINEERING_TASK_SUFFICIENCY.md
reports/final_consolidation/C4_IDENTIFIABILITY_AND_LIMITS.md
reports/final_consolidation/C5_PUBLIC_APPLICATION.md

reports/v4/EXPERIMENT_REPORT_V4.md

reports/paper_figures_v2/FIGURE_REVISION_REPORT.md
reports/paper_figures_v2/FIGURE_CAPTIONS.md
results/paper_figures_v2/plot_data/
```

如V4 Markdown尚未放入仓库，应使用用户提供的实际文件，并在新的研究分支中保存一份原样快照，记录其来源及哈希。

## 2.2 新建工作分支

建议基于当前图件分支建立：

`research/paper-figures-v3`

开始前检查实际Git状态、父提交和分支是否已经存在，避免覆盖已有工作。

建议输出目录：

```text
figures/paper_v3/
    main/
    supplementary/
    individual_panels/
    auxiliary_boards/
    contact_sheets/
    thumbnails/
    index.html

scripts/paper_figures_v3/

results/paper_figures_v3/
    plot_data/
    figure_manifest.csv
    source_mapping.csv
    validation.json

reports/paper_figures_v3/
```

正式论文候选图统一采用：

```text
Fig_01
Fig_02
...
Fig_30
```

原D01、R01、Q01等编号保留在来源映射和补充材料中，不再作为正文候选图编号。

保留V1、V2图件、代码及实验结果，不覆盖或删除。

---

# 3. 本轮基本执行原则

## 3.1 以科学任务组织图件

每张图都应具有明确的：

1. Research question；
2. Experimental setting；
3. Actual evidence；
4. Main finding；
5. Scientific role。

图件不是为了展示所有已有结果。

例如：

- Fig. 9说明不同信息来源的潜在信息价值；
- Fig. 10说明跨层信息如何形成实际结构恢复；
- Fig. 11验证这种信息替代在多个历史建筑中的实际作用；
- Fig. 15独立验证证据适配；
- Fig. 16独立验证结构—空间联合计算；
- Fig. 18展示恢复断言的真实知识角色；
- Fig. 19展示工程知识的实际操作能力；
- Fig. 24展示真实空间性能对应；
- Fig. 28解释内部结构知识的工程需求。

不要将这些不同研究问题简单合并为若干大型图册。

## 3.2 基于已有实验开展制图

本轮原则上不进行：

- 新模型训练；
- 参数搜索；
- 新的结构恢复算法；
- 新的EnergyPlus仿真；
- 新的实验案例筛选；
- 为取得更好图片而改变原有方法及实验设置。

允许进行：

- 已有实验结果提取；
- 已保存几何、候选、空间及知识关系的只读解析；
- 已有逐案例数据的必要统计汇总；
- 已保存空间及热需求数据的评价映射复核；
- 实际几何对象之间的差异计算；
- 绘图身份、显示颜色及坐标的重新组织。

需要额外读取的原始几何、完整RDF、IDF及SQL，可在项目服务器上处理。

若缺少某项必要原始数据，记录具体缺失路径和受影响子图，不允许用其他案例的结果替代，也不允许虚构数据补齐。

## 3.3 论文表达应突出实际方法特点

本轮图件围绕：

**Multi-source information discovery → Evidence interpretation → Structural reconstruction → Operational engineering knowledge → Building performance modeling**

组织。

重点展示我们真正完成的工程方法及其实际优势。

不需要在每张图中放入大量限制性文字或解释其他未研究的问题。

必要的数据范围、统计条件、实验协议及科学口径通过简洁图注、图例和绘图数据说明交代。

完整负面结果、失败状态及未达预期的扩展实验保留在相应表格和补充材料中。

---

# 4. 全部图件的统一设计规范

## 4.1 图件风格

整体采用适合Advanced Engineering Informatics论文的科研出版风格。

重点参考工程信息学、建筑计算、建筑模型转换研究中的实际工程图表达，而不是制作偏商业汇报的流程图。

要求：

- 白色或近白色背景；
- 统一英文字体及数学字体；
- 工程对象、图谱、统计图分别采用合适表达方式；
- 清晰的子图编号 `(a)`, `(b)`, `(c)`；
- 简洁的标题、标签和图例；
- 尽量使用共享图例和共享色条；
- 图内不出现D01、R01等内部实验编号；
- 不保留大面积说明性Note框；
- 不机械使用统一网格排列所有类型子图。

最终组合图优先考虑单栏约85–90 mm和双栏约175–180 mm的实际阅读尺寸。

建议在最终尺寸下正文标签保持约8–10 pt的可读水平。根据实际工程图复杂度灵活调整。

每组图应尽量形成紧凑、有明确阅读顺序的组合。

不要通过缩小字体和间距，将十几张甚至二十几张独立图片强行塞入一张图。

必要的完整案例另外保存为auxiliary boards。

## 4.2 统一方法配色

建立全局固定方法颜色及符号配置。

以下角色在所有统计结果中保持一致：

- Reference；
- Observed-Partial；
- CCR-Full；
- GeometryEvidence；
- Classifier-Cell；
- Adapted-Classifier-Cell；
- Adapted-GEKR；
- EGKR。

颜色的具体选择可以根据实际图片自主优化，但必须统一。

建议Reference使用深灰或黑色，EGKR使用统一的主要强调色，其他对照采用可区分、相对低饱和的颜色。

证据来源、建筑空间身份、物理结构状态及误差色图使用独立的视觉语义，不要与方法颜色混用。

不能在一张图中让蓝色代表GeometryEvidence，而在另一张图中又用蓝色代表EGKR。

## 4.3 建筑空间身份及颜色一致性

这是本轮必须解决的问题。

当前V2部分空间图按照各自模型中的空间索引分配颜色，导致同一参考空间在不同方法、不同恢复状态或不同表示中出现不同颜色。

建立统一的空间显示身份映射模块。

对于有参考结构的建筑：

- 以真实参考空间身份建立固定颜色；
- 使用实际已有IoU匹配关系关联预测空间；
- 对真实空间合并、分裂及未匹配空间采用可区分的专门表达；
- 不将一对多、多对一关系伪装成简单的一一匹配；
- 保存显示身份到实际空间ID的映射表。

对于无独立参考结构的公开建筑：

- 使用实际几何身份及可核验的空间对应；
- 不人工建立未经验证的参考空间真值。

建筑空间、规范化热区及共同参考区域属于不同对象层次，应分别建立对应身份。

## 4.4 真实工程几何表达

建筑几何图优先采用：

- 正交轴测；
- 去顶及局部剖切；
- 实际楼层爆炸图；
- 真实平面图；
- 局部工程构件放大；
- 多状态真实几何差异叠加。

尽量避免大量几乎相同的全透明三维建筑。

建筑结构恢复图应主动突出真实变化对象：

| 几何状态 | 建议表达 |
|---|---|
| 已观测物理墙 | 中性深灰实线 |
| 实际正确恢复墙 | 青绿或其他明确强调色 |
| 仍缺失的参考墙 | 橙色虚线 |
| 实际错误新增墙 | 紫红色 |
| 未接受候选 | 浅灰或独立虚线 |
| 辅助构造边 | 细虚线 |
| 水平面接缝 | 与物理墙不同的线型 |
| 当前重点对象 | 局部高亮 |

参考墙及正确/错误分类仅作为评价层显示，不改变实际输入几何。

涉及同一建筑的前后比较，应保持相同观察方向、平面坐标范围和主要比例尺。

## 4.5 知识图谱表达

知识图谱必须基于实际对象及关系。

允许使用Graphviz或其他网络布局工具，但不应完全依赖默认自动布局。

应根据实际工程语义进行分层和分组：

- Building and storeys；
- Architectural spaces；
- Reconstructed physical elements；
- Evidence assertions；
- Thermal spaces；
- Boundaries and shared interfaces；
- Engineering tasks。

每个显示节点具有真实身份。

图谱中的构件、空间、边界和窗口，应尽可能与对应实际几何建立同一显示编号。

方法图可以使用明确标注的简化模式及示意几何；实验知识图必须来自真实RDF及其几何注册信息。

不得新增实际数据中不存在的知识关系。

## 4.6 统计图表达

根据数据特征选择适当形式：

- 分组均值及分布；
- 配对散点；
- 森林图；
- 离散条件点图；
- 柱状图；
- 热力图；
- 空间误差图；
- 真实时序图；
- 经验累计分布。

不强制所有图采用散点图。

对于明确的计数、均值和比例，可以使用柱状图。

对于建筑级配对实验，优先展示实际建筑差值和已有bootstrap区间。

不按照建筑ID连接为连续折线。

明确：

- 建筑级样本量；
- 重复条件记录数；
- 有效分母；
- NA；
- 实际零值；
- 已有统计区间。

不将不同楼层、条件、工况或通道作为独立建筑样本。

---

# 5. Introduction及Methodology图件

本部分共6组。

当前主要要求真实方法逻辑、核心对象及计算流程正确，不要求进行过度复杂的出版级美化。

---

## Fig. 1. Engineering information gaps and complementary structural evidence in incomplete building design observations

**来源：D03、D04、R03；K07作为工程流程参考。**

### 图件任务

建立全文研究动机：

显式墙体几何不完整，但其他建筑几何载体可能保留相关结构信息。

### 建议结构

三个连续区域：

(a) Incomplete design observations。

展示具有内部结构缺失的多楼层建筑。

(b) Complementary structural evidence。

展示水平面分片、墙体连续性、邻层布局及相关开口等潜在工程证据。

(c) Reconstructed engineering knowledge。

展示恢复后的墙体、空间及其与工程分析模型的关系。

### 修改要求

优先采用真实1196案例或其他已有真实案例作为建筑几何基础。

如果需要简化概念示意，应明确是schematic illustration。

不要将Fig. 1制作成完整方法流程图，也不需要展示大量实验指标。

其核心是研究问题和核心科学洞察。

---

## Fig. 2. Overall framework of evidence-grounded engineering knowledge reconstruction

**来源：最终EGKR实际计算代码及Methodology。**

### 建议结构

将方法分为三个主要区域：

1. Engineering information discovery；
2. Evidence-grounded knowledge reconstruction；
3. Knowledge-consistent transformation and assessment。

保持真实计算顺序：

```text
Observed geometry
→ Geometry normalization and initial spatial recognition
→ Multi-source candidates
→ Evidence scoring
→ Structural hypothesis evaluation
→ Architectural spaces
→ Evidence records and geometric verification
→ Canonical thermal spaces and shared interfaces
→ Engineering knowledge and RDF readback
→ BEM
→ Performance assessment
```

### 重点要求

区分离线证据模型训练与实际推断。

A层实际决策记录、B层事后验证和C层工程依赖应处在实际计算位置。

B层不画成原始选墙输入。

性能评价不画成实际未实现的任务反馈或在线恢复控制。

本图先完成清楚、准确的框架初版。

---

## Fig. 3. Multi-source engineering information discovery and representation-aware evidence interpretation

**来源：D04、R03、R04及实际候选特征实现。**

### 建议结构

(a) Six geometric information sources；

(b) Unified candidate generation and noding；

(c) Multi-source evidence descriptors；

(d) Representation-adapted evidence scoring。

### 重点内容

展示六类实际候选来源：

- Horizontal surfaces；
- Wall extension；
- Collinear gaps；
- Adjacent storeys；
- Opening-host relationships；
- Initial spatial boundaries。

不同来源进入统一候选空间，保留实际来源集合。

14维特征按照工程语义分组。

离线训练部分展示H0–H3几何表达条件与统一证据模型。

不用额外设计复杂的神经网络结构。

---

## Fig. 4. Structural hypothesis evaluation and atomic-cell-based spatial reconstruction

**来源：实际V3/V4原子单元及联合假设记录，R04、R05作为参考。**

### 建议结构

(a) Observed walls and candidate fragments；

(b) Atomic spatial arrangement；

(c) Alternative structural hypotheses；

(d) Connected-component spatial partition；

(e) Hypothesis evaluation and reconstructed spaces。

### 重点内容

直观表达：

选中墙体阻断原子单元之间的连通，其他可连通单元合并形成实际建筑空间。

辅助构造边不是实际恢复墙体。

实际联合评价由候选证据、空间组织、工程条件、空间保持及修改代价等组成。

几何反馈展示实际使用的评价机制。

可以采用简化方法示意，但不添加未启用的V4额外惩罚项，不将0.5阈值作为联合恢复的唯一最终接受条件。

---

## Fig. 5. Role-aware engineering knowledge representation

**来源：K01、K02、K03及真实知识模式。**

### 建议结构

以Wall existence assertion为中心。

左侧为A类实际决策记录。

下方为B类观测验证信息。

右侧为C类工程实体及依赖。

重点展示：

- Candidate identity；
- Decision evidence；
- Geometric verification；
- Reconstruction state；
- Physical element；
- Architectural space；
- Engineering space；
- Engineering dependency。

采用简洁知识模式图，明确实际关系方向。

本图负责介绍方法中的知识表示逻辑。

真实复杂知识图谱实例放在Fig. 17–18，不在此重复。

---

## Fig. 6. Canonical shared-interface construction and knowledge-consistent BEM assembly

**来源：K02、K05、K07以及`src/fur_v5_1/canonical.py`。**

### 建议结构

(a) Architectural spaces；

(b) Canonical thermal spaces；

(c) Shared geometric interface；

(d) Two oppositely oriented engineering boundaries；

(e) Relation-based BEM assembly。

### 重点内容

使用两个相邻工程空间及一个真实或明确示意的共享界面，说明：

同一规范共享界面如何生成具有不同空间归属及相反朝向的两个工程边界。

展示：

- bounds；
- pairedWith；
- hostedBy；
- derivedFrom。

进一步说明工程知识对象及关系如何进入EnergyPlus模型装配。

保持建筑空间和规范热区的实际区别。

0.02 m属于实际坐标聚类容差，不能写成所有规范化位移的严格最大值。

本图可以先采用简洁工程示意，后续再进行精修。

---

# 6. Experimental Design图件

---

## Fig. 7. Representative building models and experimental datasets

**来源：D01、A01。**

### 当前问题

V2中四种新生成建筑类型均使用了`cohort N=12`，容易误解为每种类型有12栋。

同时数据类别排列较为松散，开发、验证、核心评价及应用用途不够明确。

### 本轮研究目标

建立完整数据体系及实际建筑几何特点，说明不同建筑集合分别用于什么研究任务。

### 推荐设计

将数据图分为四类主要建筑集合。

(a) Historical parametric building dataset。

展示具有代表性的历史建筑几何及空间平面。

明确原作者参数化建筑实际划分中的44栋开发、13栋验证和12栋核心历史评价建筑。

(b) Post-freeze controlled building dataset。

分别展示四种实际建筑类型：

| 建筑类型 | 数量 |
|---|---:|
| Repeated grid | 4 |
| Weak grid | 2 |
| Repeated corridor | 4 |
| Locally varying corridor | 2 |

(c) Controlled structural ambiguity cases。

展示两个真实受控案例的基本几何。

(d) Public building models。

展示public_02、04、07、10四个公开建筑的代表性整体模型。

### 具体优化

- 历史建筑采用整体轴测与代表性楼层；
- 新建筑重点显示实际网格和走廊差异；
- 公开建筑使用能够辨认建筑形态的真实几何；
- 不重复展示大量相似平面；
- 未验证的公开建筑物理楼层数保持NA；
- 不将77、124等几何标高数量标成物理楼层。

具体数据数量、训练候选记录及实验用途由Table 3完整报告。

图中重点突出建筑类型与研究用途。

---

## Fig. 8. Controlled structural incompleteness and geometric information interventions

**来源：D03、D04、D05。**

### 当前问题

V2中不同信息条件的整体建筑外观仍然较为相似。

历史X2与新Paper协议虽然已经分开，但几何变化本身不够明显。

### 本轮研究目标

使读者能够直观看出实验实际改变了哪些工程信息，以及哪些几何条件保持不变。

### 推荐设计

三个主要实验设置模块。

### (a) Controlled missing-wall observations

同一实际建筑的完整参考与受控内部墙缺失观测。

突出实际删除的墙体，并保留清楚的完整楼层上下文。

### (b) Horizontal representation intervention

展示实际历史H0和H3。

重点展示：

- 水平面原始分片；
- 合并后的水平面；
- 内部接缝变化；
- 保持的建筑平面域；
- 保持的垂直墙体观测。

优先使用实际几何并集及对称差核验结果。

不使用单纯面积相等替代几何域一致性。

### (c) Cross-storey information intervention

历史X2的实际2×2矩阵：

| | Other-storey observations retained | Other-storey internal walls removed |
|---|---|---|
| H0 | R1 | R2 |
| H3 | R3 | R4 |

目标楼层固定高亮。

其他楼层实际保留或移除的墙体使用清楚的几何差异表达。

同一水平条件内的目标楼层观测保持一致。

### 特别要求

D04中Room/Merged/Arbitrary属于X1表达研究。

不得将其直接替代C1中的H0/H3条件。

新Paper的R1–R4及X1的扩展表达放入补充材料。

Fig. 8不展示最终恢复性能，其任务是说明实验设置。

---

# 7. Results 5.1：Engineering information availability and substitutability

本节包含Fig. 9–11。

三张图分别回答：

- 不同来源能提供多少潜在信息；
- 跨层信息如何形成实际恢复；
- 信息替代在预定建筑集合上具有怎样的实际作用。

---

## Fig. 9. Availability and complementarity of multi-source engineering information

**对应Exp. 1。**

**来源：已有V4 E3信息来源实验。本图需要重点新制。**

### 实验目标

验证潜在建筑结构信息能够分布于不同几何载体中，并说明水平信息表达发生变化后其他工程信息来源的实际价值。

### 数据读取

```text
reports/v4/EXPERIMENT_REPORT_V4.md

results/v4/tables/candidate_pool_cases.csv
results/v4/tables/source_overlap_cases.csv
```

按照实际报告筛选：

```text
split = test
variant = missing_interior_L3_S31
condition = H0 or H3
```

使用预定11栋历史严重内部缺失建筑。

核查实际候选池阶段、有效缺失面积分母及建筑级宏平均。

不直接采用包含Clean、其他缺陷程度或其他建筑条件的总体统计。

### 必须呈现的实际结果

| Source | H0 coverage | H3 coverage |
|---|---:|---:|
| Horizontal evidence | 100.00% | 0.00% |
| Adjacent-storey evidence | 88.95% | 88.95% |
| Opening-host evidence | 24.22% | 24.22% |
| Collinear gaps | 6.75% | 6.75% |
| Wall extension | 4.43% | 4.43% |
| Initial CCR boundary | 0.00% | 0.00% |
| All sources | 100.00% | 91.54% |

H3邻层来源的独占覆盖约为61.10%。

全部数值必须从实际数据重新核对，不将上述参考值直接写死到图中。

### 推荐子图

(a) Source-specific candidate coverage。

采用分组点图或水平条形图，对比H0和H3。

突出水平来源覆盖下降以及跨层来源保持。

(b) Exclusive information coverage。

展示各来源的实际独占覆盖。

重点体现H3中的跨层独占信息。

(c) Pairwise source overlap。

使用H0/H3来源重叠矩阵，展示不同信息来源共同覆盖的真实缺失墙信息。

若归一化为比例，应先按每栋建筑的有效缺失面积计算，再按既定建筑统计口径汇总。

(d) False candidate area。

报告各来源产生的错误候选面积或实际覆盖—错误候选权衡。

### 重要改进

不要使用候选数量代替信息价值。

不同来源的覆盖可发生重叠，不能直接相加。

区分false candidate area和最终false-added wall area。

本图应使读者直接理解：

水平分片信息消失后，其他几何来源仍具有显著潜在结构信息。

这是全文最重要的科学发现图之一。

---

## Fig. 10. Cross-storey evidence and its realized structural recovery

**对应Exp. 2定性结果。**

**来源：R03。**

### 当前问题

R03已经补齐R3/R4的真实恢复结果，但实际邻层支持墙的位置、目标层候选之间的对应及空间身份仍不够清楚。

### 本轮研究目标

通过同一个实际建筑，展示跨楼层观测的变化如何影响目标楼层候选及最终结构恢复。

### 固定案例

使用R03原有1196案例。

目标楼层实际标高：

`z = 13.5 m`

保持原有R3/R4真实结果。

| Condition | Target-storey Space F1 | Target-storey Adjacency F1 |
|---|---:|---:|
| R3 | 1.000 | 1.000 |
| R4 | 0.857 | 0.667 |

### 推荐结构

以R3、R4作为两行，构建共同的四阶段对照：

(a) Multi-storey observations；

(b) Adjacent-storey structural support；

(c) Target-storey candidate pool；

(d) Realized spatial reconstruction。

### 具体优化

- 使用相同三维爆炸视角；
- 目标层高亮保持一致；
- 实际邻层移除墙使用虚线评价叠加；
- 相邻楼层平面与目标楼层平面保持同一空间坐标；
- 根据真实几何对应标出支持区域；
- 实际候选集合分别读取R3、R4自己的prepared和inference；
- 明确区分真实选中候选、未选中候选及最终实际墙体；
- 相同参考空间保持相同颜色；
- 在最终结果旁直接标注目标楼层指标。

实际原始A层证据没有保存精确来源对象身份时，不人为构造具体的原始证据对象链。

可使用真实几何对应的事后评价标识。

本图要做到即使不阅读长篇图注，也能清楚理解R3与R4的输入变化及恢复结果差异。

---

## Fig. 11. Quantitative assessment of cross-source information substitution

**对应Exp. 2定量结果。**

**来源：Q04及X2统计。**

### 当前问题

V2已经采用离散点及森林图，但重要均值较小，四类指标排序不完全一致，主要研究对照不够突出。

### 本轮研究目标

验证跨来源信息替代不仅增加候选可获得性，而且产生实际结构恢复收益。

### 数据读取

```text
results/final_consolidation/X2_cases.csv
results/final_consolidation/X2_substitution_pairs.csv
results/final_consolidation/building_paired_statistics.json
```

全部11栋预定历史建筑。

覆盖及恢复指标有效建筑数为9，空间及邻接指标为11。

### 推荐结构

上半部分：R1–R4的四个指标分布及均值。

- Candidate coverage；
- Missing-wall recovery；
- Space F1；
- Adjacency F1。

下半部分：相同四项指标的实际配对差值与已有95% bootstrap区间。

保留原计划中的四组配对：

- R1−R2；
- R3−R4；
- R1−R3；
- R2−R4。

上下采用相同指标顺序。

### 重点结果

R3−R4：

| Metric | Mean difference | 95% interval |
|---|---:|---|
| Candidate coverage | +0.5370 | [0.3537, 0.6955] |
| Missing-wall recovery | +0.5310 | [0.3475, 0.6955] |
| Space F1 | +0.1416 | [0.0701, 0.2273] |
| Adjacency F1 | +0.3879 | [0.1879, 0.6000] |

### 具体优化

个体建筑采用较小散点。

均值采用更明显的菱形、实心点或其他统一标记。

完全重合数据标注数量。

R3−R4可以使用统一强调色，使主要信息替代对照清楚可见。

不隐藏其他对照的真实差值。

不连接不同配对效应形成趋势折线。

Fig. 10与Fig. 11应形成严格对应的定性及定量验证。

---

# 8. Results 5.2：Evidence-grounded structural and spatial reconstruction

本节包含Fig. 12–16，是结构恢复方法的核心验证部分。

总体恢复、空间拓扑、证据适配和联合结构计算需要分别承担科学任务。

---

## Fig. 12. Qualitative comparison of structural and spatial reconstruction

**对应Exp. 3总体定性结果。**

**来源：R01、部分R02。**

### 当前问题

R01的真实空间恢复表达已经改善，但整体仍偏长。

不同方法之间空间颜色不一致，部分关键恢复墙没有得到突出表达。

R02的0.1 m候选过小，完整局部组合过于复杂。

### 本轮研究目标

通过多个预定建筑展示方法真实恢复的物理结构，以及实际形成的建筑空间。

### 固定案例

优先继承R01的三个主案例：

- 1196 / H3；
- 2193 / H3；
- 5914 / H0。

保留既定第四完整案例附板。

不要根据最终表现重新选择更有利的建筑。

### 推荐主体结构

每个建筑作为一行。

方法及输入作为统一列：

```text
Reference
Observed
CCR-Full
GeometryEvidence
EGKR
```

在行标题附近放置小型完整建筑轴测及目标楼层定位。

主体使用同尺度的实际楼层空间结果。

### 必须优化

- 统一空间身份及颜色；
- 清楚显示实际新增和仍缺失的物理墙；
- 对实际错误新增墙采用单独的评价颜色；
- 主要结果通过空间分区和墙体差异表达；
- 对关键区域加入局部放大；
- 不重复展示大量完整三维模型；
- 全楼F1与所展示楼层分别说明。

### R02的处理

从已有局部案例中抽取必要补充：

- 1072 / c3：0.1 m实际接受片段；
- 5273 / c85：5.4 m实际错误新增墙；
- 1196 / c0：9 m被拒绝候选。

如果主图空间不足，可以将代表性的局部细节作为附板。

完整R02保留至Fig. S2。

必须按照各候选真实来源及实验配置使用，不把其他扩展协议中的候选错写成EGKR总体结果。

0.1 m候选只能显示其实际片段长度，不能将周围整面恢复墙的贡献全部归于该候选。

---

## Fig. 13. Spatial partition and topological correspondence

**对应Exp. 3空间拓扑结果。**

**来源：R05。**

### 本轮研究目标

进一步验证墙体恢复如何形成真实建筑空间组织，以及相邻空间之间的拓扑关系。

本图不重复Fig. 12的大规模建筑案例。

### 固定案例

继承R05的1196建筑及实际中间楼层。

### 推荐结构

四个具有共同空间范围的对照：

(a) Reference；

(b) CCR-Full；

(c) GeometryEvidence；

(d) EGKR。

每个对照同时展示实际空间分区和空间邻接图。

节点位于对应实际空间质心或经明确说明的显示位置。

### 核心改进

- 采用真实空间匹配建立统一编号；
- 全部空间节点，包括孤立节点，均保留；
- 正确邻接、缺失邻接及错误邻接采用独立线型；
- 对未匹配空间设置明确视觉语义；
- 保留实际空间合并与分裂；
- 不将跨层邻接混入当前楼层平面图。

如果显示整栋建筑Adjacency F1，应明确标注为Whole-building F1。

R05中已有整栋建筑指标约为：

- CCR-Full：0.603；
- GeometryEvidence：0.615；
- EGKR：0.930。

若另外计算目标楼层评价，必须基于真实楼层节点及边关系单独计算。

不能使用Fig. 10中R3/R4目标层指标替换这里的总体评价。

本图重点突出空间恢复及拓扑组织，是Methodology 3.4的重要结果支撑。

---

## Fig. 14. Quantitative evaluation of structural and spatial reconstruction

**对应Exp. 3总体定量结果。**

**来源：Q01、Q02及C1完整指标。**

### 当前问题

原Q01主要展示Space F1、Adjacency F1和缺失墙恢复。

错误新增结构、完整物理墙体质量及实际恢复收益之间的关系尚未充分表达。

Q02配对统计又与总体结果存在一定重复。

### 本轮研究目标

建立同时覆盖物理结构、空间结构、拓扑及误增风险的完整定量评价。

### 数据读取

```text
results/final_consolidation/C1_cases.json
results/final_consolidation/C1_summary.csv
results/final_consolidation/building_paired_statistics.json
```

四组核心条件：

- Clean H0；
- Clean H3；
- Severe missing H0；
- Severe missing H3。

Clean为12栋建筑，严重缺失为11栋。

### 五项核心指标

- Missing-wall recall；
- Wall surface F1；
- False-added wall area；
- Space F1；
- Adjacency F1。

### 重点核对的实际结果

Severe missing H3：

| Method | Space F1 | Adjacency F1 | Missing-wall recall | Wall F1 | False-added wall area |
|---|---:|---:|---:|---:|---:|
| CCR-Full | 0.78365 | 0.55065 | 0 | 0.96926 | 0 |
| GeometryEvidence | 0.79160 | 0.54917 | 0.28323 | 0.97538 | 48.91 m² |
| EGKR | 0.97218 | 0.93842 | 0.91794 | 0.99458 | 51.12 m² |

重点展示：

在较为接近的错误新增墙面积水平下，EGKR具有明显更高的实际缺失墙恢复程度。

### 推荐子图组织

(a) Overall spatial reconstruction performance。

展示Space F1及Adjacency F1。

(b) Physical wall reconstruction。

展示Wall surface F1及Missing-wall recall。

(c) Recovery–false addition trade-off。

展示缺失墙恢复与错误新增墙面积之间的真实关系。

(d) Clean-input preservation。

重点表达完整输入下的空间保持及真实错误新增。

(e) Building-paired performance differences。

从Q02抽取关键建筑级配对差值，或将完整配对统计放补充。

### 具体要求

可以根据实际指标分布使用分组点图、均值柱状图及配对森林图。

Clean指标集中在接近1的位置时，可以提供明确标注的局部放大或差值图。

Missing-wall recall在Clean条件下无有效分母，不绘制为0。

Full-V4和EGKR具有经过实际核验的相同结构结果，不重复绘制两套完全相同的主文曲线。

完整数字及全部条件保留Table 7。

---

## Fig. 15. Effects of representation-aware engineering evidence interpretation

**对应Exp. 3证据适配机制。**

**来源：Q03及V4既有机制实验。本图是本轮重点重构对象。**

### 研究目标

独立证明Methodology 3.3中的表示感知证据解释，如何增强潜在工程信息的实际利用能力。

### 主要数据

```text
reports/v4/EXPERIMENT_REPORT_V4.md

results/v4/tables/geometry_cases.csv
results/v4/tables/feature_spatial_cases.csv
results/v4/tables/classifier_cases.csv
results/v4/tables/paired_building_bootstrap.csv
```

重点比较：

- Classifier-Cell；
- V4-Classifier-Cell；
- GEKR-Adapted；
- Full-V4 / EGKR。

其中真正用于独立评价证据适配的核心对照是：

`Classifier-Cell vs. V4-Classifier-Cell`

应控制实际共同候选池及原子空间单元，使用各自已冻结的实际评分模型和分类配置。

### 主要结果

历史严重内部缺失H3：

| Configuration | Space F1 |
|---|---:|
| Frozen Classifier-Cell | 0.79160 |
| Adapted Classifier-Cell | 0.96972 |
| Adapted joint reconstruction | 0.97218 |

### 推荐子图

(a) Evidence degradation under horizontal representation changes。

利用真实H0/H3候选可获得性及原Q03结果展示信息条件变化。

(b) Controlled comparison of frozen and adapted evidence models。

展示相同候选及原子单元下的H0、H3实际恢复结果。

重点包含：

- Missing-wall recall；
- Space F1；
- Adjacency F1。

(c) Building-paired adaptation benefits。

展示各建筑冻结模型与适配模型之间的真实差值。

(d) Evidence interpretation diagnostics。

如现有数据完整，可选择实际评分变化、真实候选覆盖与接受状态之间的关系，进一步解释适配机制。

### 关键科学要求

不要仅比较GeometryEvidence和最终EGKR，再将所有结果差异归于证据适配。

不要将Full-V4中的外围护处理变化混入共同候选池机制对照。

表示适配来自实际H0–H3训练条件及统一证据评分。

不要增加未实现的动态来源权重、在线模型选择或推断时重新训练。

可以从已有候选评分中提取更加直观的历史成功机制案例，但必须使用实际保存的候选身份、概率和状态。

本图应成为全文结构恢复优势的重要机制证据。

---

## Fig. 16. Effects of structural–spatial coupling and joint hypothesis evaluation

**对应Exp. 3联合恢复机制。**

**来源：R04历史案例、V4共同候选池及联合推断消融。本图需要重点新制。**

### 研究目标

在证据模型、候选池及原子空间单元保持一致的情况下，验证联合结构假设评价的实际作用。

### 核心比较

`V4-Classifier-Cell vs. GEKR-Adapted`

相同适配模型及候选评分。

前者直接选择候选并使用原子空间单元。

后者使用实际联合结构假设评价。

### 数据读取

```text
results/v4/tables/geometry_cases.csv
results/v4/tables/paired_building_bootstrap.csv
results/v4/tables/constraint_counterfactual_cases.csv
results/v4/graph_changes.csv

reports/v4/EXPERIMENT_REPORT_V4.md
```

### 已有关键结果

| Scope | Mean Space F1 gain |
|---|---:|
| Historical H0 | +0.00045 |
| Historical H3 | +0.00056 |
| Historical all | +0.00364 |
| Historical I4 | +0.02093 |

历史综合条件：

- 12栋建筑；
- 328条配对条件；
- Space F1增量约0.00364；
- 95%描述性bootstrap区间约[0.00211, 0.00513]；
- Adjacency F1平均增量约0.00898。

历史严重缺失H3的0.96972到0.97218是另一固定子集。

上述综合历史H3及严重缺失H3不能混合为同一统计范围。

### 推荐子图

(a) Actual candidate and atomic-cell configuration。

展示实际原子单元、墙体候选及已有观测。

(b) Independent candidate selection。

展示实际Adapted-Classifier-Cell选择结果。

(c) Joint structural hypothesis evaluation。

展示真实GEKR-Adapted选择及空间分区。

如果实际保存了反馈前后发生变化的案例，可以增加真实工程关系变化及对应结构差异。

(d) Building-level paired mechanism effects。

展示不同信息条件下联合机制的实际配对增量与区间。

(e) Engineering hypothesis diagnostics。

必要时补充已有候选选择、空间分隔及工程反馈记录。

### 真实案例选择规则

优先检查固定候选池消融及`graph_changes.csv`。

对于实际出现非空结构变化的案例，采用可复核的固定选择规则，例如按预定案例及楼层顺序选择首个具有真实差异的有效案例。

不能只挑选提升最大的一例并称其具有普遍代表性。

如果没有保存完整的实际两种结构几何，应报告限制并使用已有真实统计，不虚构联合前后结构。

### 重点修正

历史Horizontal-Robust的直接分类阈值为0.5。

新Paper协议的0.6不适用于该历史机制图。

联合搜索具有实际概率代价、不同初始假设及几何反馈，最终选墙不等同于单一阈值分类。

不要将选定权重为零的V4新增惩罚作为实际增益机制。

本图要清楚体现：

联合计算的工程意义在于组织局部候选形成实际空间结构，其实际收益随信息条件变化。

---

# 9. Results 5.3：Executable engineering knowledge and model transformation

本节包含Fig. 17–20。

需要重点改善V2知识图谱过于自动化、对象身份不清及图件之间重复的问题。

四张图应分别展示真实知识对象、证据角色、知识操作和完整工程过程。

---

## Fig. 17. Geometry-linked engineering knowledge entities and spatial relationships

**对应Exp. 4。**

**来源：K01、K02。**

### 当前问题

K01已经具有真实连通RDF网络，但与右侧建筑空间的编号和楼层定位不完全对应。

K02中成对边界及窗口宿主属于不同实际楼层，单一平面难以完整表达。

### 研究目标

证明恢复建筑结构能够形成具有真实几何身份及工程关系的知识对象。

### 推荐结构

(a) Actual reconstructed building context。

展示真实建筑及知识对象所在楼层。

(b) Geometry-linked engineering entities。

采用局部去顶或跨层剖切，展示：

- Architectural spaces；
- Engineering spaces；
- Reconstructed walls；
- Windows；
- Engineering boundaries；
- Shared interfaces。

(c) Connected engineering knowledge subgraph。

展示与上述实际几何对象对应的真实连通知识网络。

(d) Architectural-to-thermal space correspondence。

展示实际建筑空间与规范热区的映射。

### 关键优化

建立图谱节点与实际几何对象共同的短编号。

所有编号保存到实际URI及几何对象ID的映射表。

优先选择具有真实工程联系的局部对象构建连通网络。

如包含多个楼层，应在几何中同时提供相应定位，不能将所有节点都画成同一个楼层的对象。

共享界面及成对边界使用实际工程对象。

对于实际共面的两个有向边界，可以通过爆炸式显示使其更易辨认，但注明显示偏移。

### 空间映射改进

K02中的一一对应关系可能因空间排序不同形成非对角矩阵。

可根据真实对应关系重排行列，同时保留原始身份。

不要将简单的对象排序差异描述成复杂的空间映射变化。

### 与Fig. 18的区别

Fig. 17主要回答工程对象是什么，以及这些对象在建筑几何中对应什么。

不在本图中完整展开A/B/C证据角色。

---

## Fig. 18. Evidence roles and engineering dependencies of reconstructed structural assertions

**对应Exp. 4。**

**来源：K03。**

### 当前问题

V2知识图整体偏小，真实候选0.1 m片段不易辨认。

A层原始特征采用统一热力图，容易被误读为模型特征重要性。

### 研究目标

围绕同一个实际恢复断言，展示决策依据、观测验证及工程依赖的不同计算角色。

### 固定案例

继承K03实际1196候选37。

核对真实候选身份、几何位置、支持评分及其知识断言。

该候选实际长度为0.1 m，保存评分约为0.977790。

### 推荐结构

以真实Wall existence assertion为中心，采用有工程语义的布局。

(a) Actual geometric locator。

展示候选所在建筑楼层和局部区域。

使用两级放大明确实际0.1 m片段。

(b) A — Decision evidence。

展示实际候选来源族、14维原始证据特征、保存评分及实际决策状态。

特征值采用分组数值表达，不作为特征贡献热力图。

(c) B — Geometric verification。

展示实际后验几何验证对象、来源、适用条件、支持程度及对应几何。

对于真实跨层验证，可以突出实际局部相似性及相邻楼层支持。

(d) C — Engineering dependencies。

展示实际建筑空间、工程空间及任务依赖关系。

### 图谱要求

必须使用实际RDF中的节点及关系方向。

重点核对：

- usedByDecision；
- validatedBy；
- derivedFrom；
- applicableWhen；
- verifiedBy；
- dependsOn；
- boundedByPhysical。

不能将所有dependsOn统一解释为C类关系。

A类原始精确观测对象关联未保存时，应保留实际unknown状态，不能用B类事后计算对象反填。

### 视觉重点

一眼能够区分A、B、C三个角色。

真实断言作为共同连接对象。

与实际几何定位保持清楚对应。

不使用长而窄的通用树形网络作为最终主图。

---

## Fig. 19. Executable engineering knowledge queries and relation-based consistency verification

**对应Exp. 4–5。**

**来源：K04、K05及C1/C2完整核验。**

### 当前问题

K04包含12个较松散的查询子图。

K05主要展示简单图节点和错误文本，缺少实际工程构件的直观说明。

### 研究目标

证明显式工程知识不仅能够查询，还能够实际参与工程模型装配及一致性验证。

### 推荐分为两个主要模块

## 模块一：Executable knowledge queries

围绕真实Q1–Q4展示实际查询内容。

| Query | 工程作用 |
|---|---|
| Q1 | 访问实际恢复断言及决策证据 |
| Q2 | 访问建筑空间对应的物理墙 |
| Q3 | 查询空间、边界及共享界面 |
| Q4 | 查询任务—热区—建筑空间—断言依赖 |

每类查询采用紧凑表达：

查询对象、实际关系路径、代表性返回结果及必要几何对应。

对于通过查询身份进一步解析获得的几何，使用Geometry resolved from query results等准确标签。

不将解析后的所有工程几何称为SPARQL直接返回字段。

完整查询结果另存补充板或表格。

## 模块二：Relation-based transformation verification

使用三类实际工程关系：

- hostedBy；
- bounds；
- pairedWith。

分别展示：

1. 实际工程物理对象；
2. 完整的真实关系；
3. 关系删除后状态；
4. 实际转换拒绝原因；
5. 关系恢复后IDF一致性。

### 必须恢复真实物理构件展示

hostedBy使用真实窗口与宿主边界。

bounds使用实际空间及工程边界。

pairedWith使用实际共享界面及成对边界。

不要仅显示两个抽象节点之间的一条线。

### 关键实际验证

三栋建筑共九次实际关系操作：

- 9/9删除关系后转换被拒绝；
- 9/9恢复关系后IDF与原始IDF一致。

全部46个集成模型：

- 建筑空间保持46/46；
- 原始邻接保持46/46；
- 几何有效性46/46；
- 语义有效性46/46；
- RDF边界回读一致46/46。

### 数据读取

```text
results/final_consolidation/C1_cases.json
results/final_consolidation/C1_independent_architectural_check.json
results/final_consolidation/C2_knowledge_checks.json
results/final_consolidation/C3_IDF_equivalence.json
```

46例完整结果及九次干预详细记录由Table 9承担。

主图可以使用简洁的核验汇总，不要再制作全部为1的低信息密度热力图。

### 关键改进

关系删除后的图中，应准确区分已删除关系与显示该删除操作的虚线提示。

恢复前后应保持相同对象身份及布局。

pairedWith删除一侧关系后，如果真实反向关系仍存在，应保留它。

使用真实程序异常及其简洁解释。

不制造失败状态或替代实验。

---

## Fig. 20. End-to-end engineering model transformation from incomplete design observations

**对应Exp. 5。**

**来源：K07历史建筑部分。**

### 当前问题

K07原包含历史案例和公开案例两条八阶段流程，整体16个子图较为庞大。

子图之间没有充分建立真实过程联系。

### 研究目标

展示完整EGKR工程链路的真实运行实例，与Fig. 2总体方法形成对应。

### 固定案例

继承K07中的历史1196 / H3 / Differential案例。

public_02部分移至Fig. 29。

### 推荐结构

采用一条连续工程过程带，约6–8个实际阶段：

1. Incomplete design model；
2. Multi-source candidate representation；
3. Reconstructed physical structure；
4. Architectural spaces；
5. Canonical thermal spaces and engineering interfaces；
6. Explicit engineering knowledge；
7. Exported EnergyPlus BEM；
8. Simulated thermal-demand output。

可根据实际空间将相邻阶段组合。

### 具体优化

- 使用真实几何和实际知识图谱；
- 突出建筑模型在不同阶段获得了什么新的工程信息；
- 保持空间及关键工程对象身份可追踪；
- 标明完整建筑与所选楼层之间的显示范围切换；
- 使用明确的流程连接，而不是只在标题中添加箭头；
- 最终性能输出使用真实模拟结果。

本图的核心是完整工程过程，而不是重复Fig. 12的恢复对比或Fig. 22的动态性能详细分析。

不得使用Measured thermal output等错误术语。

---

# 10. Results 5.4：Multi-scale building performance fidelity

本节包含Fig. 21–25。

必须区分建筑整体、时间变化、空间尺度、空间分布及局部知识对应五个研究任务。

---

## Fig. 21. Annual thermal-demand correspondence with reference building models

**对应Exp. 6年度性能。**

**来源：E01。**

### 当前问题

V2四张参考—预测散点大量集中在局部区域。

Observed-Partial与EGKR存在重合，难以辨认。

底部相对误差图与E03存在一定重复。

### 研究目标

建立完整BEM的建筑级年度性能保真验证。

### 推荐结构

四个主要对应图：

| | Heating | Cooling |
|---|---|---|
| Uniform | (a) | (b) |
| Differential | (c) | (d) |

横轴为Reference annual thermal demand。

纵轴为Predicted annual thermal demand。

比较Observed-Partial、CCR-Full及EGKR。

### 具体优化

- 保留1:1参考线；
- 各子图x/y轴使用相同物理单位和可比较尺度；
- 使用固定方法颜色；
- 使用不同点形区分三栋建筑；
- 使用辅助符号或重合计数区分H0/H3；
- 通过局部放大或参考残差表示重合区域差异；
- 避免将所有点挤在角落；
- 不以小样本R²及拟合直线作为主要结果；
- 每种方法的每个工况/通道为3栋建筑、6条条件记录。

原E01底部相对误差结果原则上交给Fig. 23，不需要完整重复。

---

## Fig. 22. Monthly and hourly thermal-demand fidelity

**对应Exp. 6动态性能。**

**来源：E02。**

### 当前判断

E02是V2中较为成熟的图件，本轮不需要改变其核心结构。

### 固定案例

1196 / H3 / Differential。

保持原有参考峰值周选择规则。

### 推荐结构

供暖和制冷分别形成一行：

(a) Monthly heating demand；

(b) Reference-peak-week heating demand；

(c) Hourly heating residual；

(d) Monthly cooling demand；

(e) Reference-peak-week cooling demand；

(f) Hourly cooling residual。

### 具体优化

- 各行共享方法图例；
- Reference使用清晰基准线；
- Observed-Partial和EGKR采用不同线型，使重合曲线能够辨认；
- 残差明确采用Prediction minus Reference；
- 零误差参考线清楚；
- 周内时间统一以真实时间索引或经过核验的日期表示；
- 标注真实参考峰值周，不为每个方法单独挑选峰值周；
- 可以在残差图中补充该实际周的MAE或RMSE；
- 区分MWh、kWh和小时平均负荷kW。

所有结果均来自真实已有EnergyPlus输出。

重点是动态变化及残差，避免过度增加重复的年度性能图。

---

## Fig. 23. Building-level and zone-level thermal-demand errors

**对应Exp. 6多尺度性能。**

**来源：E03。**

### 当前问题

V2将5%和10%两条研究容差同时贯穿建筑及空间指标，容易造成不同阈值适用范围的误解。

部分较小误差被统一较大纵轴范围压缩。

### 研究目标

体现恢复内部空间信息对更精细空间级性能分析的实际价值。

### 推荐结构

采用建筑级和空间级两个清楚的统计区域。

可以组织为：

```text
                  Uniform                Differential
             Heating    Cooling       Heating    Cooling

Building       ...        ...           ...        ...

Zone           ...        ...           ...        ...
```

或等价的紧凑分面表达。

### 主要统计对象

- Observed-Partial；
- CCR-Full；
- EGKR。

使用真实三栋建筑值及宏平均。

对同一建筑的H0/H3按实际统计定义处理。

### 关键实际结果

Differential cooling：

| Method | Building annual error | Zone annual NMAE |
|---|---:|---:|
| Observed-Partial | 1.12565% | 10.85360% |
| CCR-Full | 11.25136% | 19.59262% |
| EGKR | 0.32626% | 1.54540% |

### 优化要求

使用较明显的平均值标记及个体建筑点。

必要时直接标注上述主要平均结果。

5%建筑级研究容差只出现在建筑级指标区域。

10%空间级研究容差只出现在空间级指标区域。

不要使两条参考线在所有指标中同时贯穿。

建筑年度相对误差和空间年度NMAE应分别明确命名。

同一指标的不同工况保持可比较坐标范围。

较小误差可采用局部放大，不能通过隐藏大误差改善视觉效果。

本图是EGKR实际工程价值最重要的定量结果之一。

---

## Fig. 24. Spatial thermal-demand distributions and common reference-region errors

**对应Exp. 6空间性能定性结果。**

**来源：E04。**

### 当前判断

V2已经建立正确的三层空间性能表达体系。

本轮重点是提高真实空间比较的可读性及共享色标使用效率。

### 固定主案例

1196 / H3 / Differential / middle storey。

实际楼层标高：

`z = 13.5 m`

使用年度制冷热需求的实际记录，以现有E04制冷结果为主体。

### 推荐结构

方法作为统一列：

```text
Reference | Observed-Partial | CCR-Full | EGKR
```

三个评价层次作为行。

### 第一行：Native thermal-zone demand

展示各方法真实原生热区几何及热需求。

重点体现实际空间划分之间的差异。

### 第二行：Reference-region demand allocation

所有方法采用同一参考区域几何及编号。

展示真实体积重叠映射后的共同区域热需求。

Reference区域不随方法改变。

### 第三行：Signed reference-region error

展示各预测方法的：

`Mapped demand − Reference demand`

使用共享的对称发散色标。

Reference自身误差为零，不必占据一张重复的完整空间图。

该位置可用于共享图例、参考区域覆盖说明或评价映射示意。

### 具体要求

- 第一、二行使用一致的热需求范围，或明确分行色标；
- 所有可比较方法使用共同色标；
- 第三行使用真实负误差和正误差；
- 色标根据实际展示的楼层数据确定；
- 不以整栋建筑其他楼层的数据误判局部色标是否正确；
- 区域身份和编号固定；
- 实际没有空间覆盖的参考区域使用网纹；
- 零映射值与真实零原生热需求明确区分；
- 保存原生总热需求、已映射热需求及未分配部分的核验。

### 建议补充

利用2193中实际存在的空间未覆盖情况制作一张辅助板。

这样可以进一步验证共同参考区域映射的工程作用。

不要为了突出方法优势删除EGKR中局部误差较高的区域。

本图是空间工程性能章节最重要的定性证据，必须重点优化。

---

## Fig. 25. Local correspondence between reconstructed engineering knowledge and thermal performance

**对应Exp. 6局部工程知识—性能追踪。**

**来源：E06。**

### 当前问题

V2的E06为21子图大型组合板。

完整证据较丰富，但局部片段、知识关系及性能图过小。

### 本轮研究目标

在同一实际案例中连接：

恢复候选、工程知识、实际空间组织以及相应空间性能输出。

### 固定案例

保留已有三个预定案例：

- 1196；
- 2193；
- 5914。

不重新选择更容易得到正向结果的局部墙体。

### 数据读取

```text
results/final_consolidation/C3_local_knowledge_performance_traces.json
results/final_consolidation/C3_comparisons.json
results/paper_figures_v2/plot_data/E06.json
```

读取各案例真实候选、A/B证据、工程空间依赖及参考区域对应。

### 推荐结构

为每个案例建立一个紧凑的四阶段模块。

(a) Actual candidate locator。

完整楼层定位、局部候选及其实际长度。

(b) Reconstructed spatial organization。

展示缺失及恢复结构，并标出相关实际空间。

(c) Engineering knowledge correspondence。

显示对应实际断言、决策记录及工程依赖。

(d) Local thermal-demand correspondence。

对比相同参考区域的真实热需求及覆盖情况。

建议每个模块可独立使用，并保留三个完整案例附板。

主图优先制作三个案例的紧凑组合初版，后续再根据论文版面选择。

### 需要特别保留的真实现象

1196：

局部区域中不同方法的热需求误差并非全部单调改善，应保留实际结果。

2193：

CCR对应的两个参考区域因无空间重叠产生零映射值。

该零值不是实际原生房间的零热需求。

5914：

恢复空间结构后，实际相邻区域的热需求分配变化较为明显，值得展示。

### 科学表达要求

0.1 m候选应通过真实几何放大表现。

不能把一个短候选扩大解释为整面恢复墙。

图中展示的是恢复结构、知识依赖及整模型结果之间的局部对应。

不得将不同模型的区域热需求差直接解释为单一墙体的独立因果贡献。

本图暂时保留为正文候选。

允许Codex在完成真实证据表达后提出进一步组合方案，但当前不删除任何预定案例记录。

---

# 11. Results 5.5：Task-dependent engineering value of reconstructed information

本节包含Fig. 26–28。

重点不是增加新的任务恢复算法，而是解释已经恢复的空间工程知识为什么具有实际工程价值。

---

## Fig. 26. Engineering task sufficiency across building and zone scales

**对应Exp. 7.1。**

**来源：S01。**

### 当前问题

V2的四个子图坐标范围存在差异，影响不同工况和性能通道之间的直接比较。

部分重复记录相互覆盖。

### 研究目标

展示实际工程模型在建筑级与空间级任务上的支持程度。

### 推荐结构

四张共同尺度的二维误差图：

- Uniform heating；
- Uniform cooling；
- Differential heating；
- Differential cooling。

横轴：

`Building annual relative error (%)`

纵轴：

`Zone annual NMAE (%)`

真实研究容差：

- Building：5%；
- Zone：10%。

形成四种状态：

- Both sufficient；
- Building only；
- Zone only；
- Neither。

### 具体优化

- 四张图统一横纵坐标范围；
- 使用固定方法颜色；
- 使用不同点形区分建筑；
- 保留H0/H3重复记录及重合数量；
- 四象限使用简洁文字；
- 背景可以轻微区分，但不要使用过重颜色；
- 强化实际研究阈值线；
- 必要时增加左下角统一局部放大；
- 不隐藏超过阈值的真实记录。

本图主要使用C3固定历史建筑。

新Paper E5A作为独立协议的补充证据，不与C3混合计算共同分布。

---

## Fig. 27. Changes in engineering task sufficiency after structural knowledge reconstruction

**对应Exp. 7.1状态迁移。**

**来源：S02。**

### 当前问题

V2中两个相同48条分母的状态图采用各自最大值设定横轴，导致不同比例的柱长无法直接比较。

### 研究目标

明确工程知识恢复带来的实际任务状态变化。

### 核心结果

| Baseline | I→S | S→S | I→I | S→I |
|---|---:|---:|---:|---:|
| CCR-Full | 32 | 16 | 0 | 0 |
| Observed-Partial | 4 | 44 | 0 | 0 |

其中Observed-Partial的4条I→S均来自空间级制冷任务。

### 数据读取

```text
results/final_consolidation/C3_transitions.csv
results/final_consolidation/C3_comparisons.json
```

### 推荐结构

(a) Overall task-state transitions。

使用共同0–48范围的水平条形图，或共同0–100%的堆叠状态图。

同时标注实际数量及比例。

(b) CCR-Full stratified transitions。

(c) Observed-Partial stratified transitions。

后两个子图使用实际分层矩阵展示：

- Building / Zone；
- Heating / Cooling；
- Uniform / Differential；
- H0 / H3。

可以根据矩阵尺寸进行合理分组。

### 具体要求

全部四类迁移状态保留，包括零值。

两基线使用同一状态颜色及横坐标。

明确48条记录对应：

3栋建筑 × 2种信息条件 × 2种工况 × 2种热需求通道 × 2种评价尺度。

不要将48条任务记录称为48个独立建筑。

本图要使读者清楚看到：

恢复工程知识能够提高实际任务充分性，并且相对于已有直接观测模型，其额外工程价值集中于具体空间级任务。

---

## Fig. 28. Structural information requirements under different building operating regimes

**对应Exp. 7.2。**

**来源：L01、L02；S03作为辅助。**

### 当前问题

L01和L02分别展示几何歧义及性能后果。

二者的联系需要进一步加强。

L01中的共同输入分支不够明确，L02中的核心均值不够突出。

### 研究目标

揭示相同观测条件下，内部物理结构对建筑性能分析的作用如何随运行工况及空间尺度变化。

### 数据来源

```text
results/final_consolidation/C4_reused_evidence.json

reports/final_consolidation/C4_IDENTIFIABILITY_AND_LIMITS.md

reports/paper_validation/TASK_SUFFICIENCY.md
```

使用两个实际受控歧义建筑。

### 推荐结构

## 模块一：Common observation and alternative physical configurations

(a) Shared observed geometry。

展示同一真实观测。

(b) Open configuration。

(c) Partitioned configuration。

采用明确分支关系。

分别展示实际物理结构、空间组织及热区。

共同观测身份应经过已有SHA核验。

Open和Partitioned为预设真实物理解释，不画成最终EGKR自动生成的两个正确预测。

## 模块二：Operating-regime-dependent performance discrepancy

(d) Building-level annual cooling error。

(e) Zone-level annual cooling NMAE。

重点展示：

| Regime | Building error | Zone NMAE |
|---|---:|---:|
| Uniform | 0.102% | 1.023% |
| Differential | 16.114% | 62.203% |

上述结果对应实际Reconstructed相对于Partitioned reference的评价。

不能改用其他参考方向的数值后仍使用相同说明。

两栋建筑实际点和均值均保留。

## 模块三：Spatial and temporal consequences

(f) Spatial cooling discrepancy。

展示两个实际歧义案例的空间误差。

可选择真实月度制冷曲线作为辅助结果。

保持真实统一或明确可比的空间色标。

### 具体优化

核心均值应醒目标注。

两种运行制度的差异需要能够直接读取。

如果空间图主要展示Differential工况，应明确标注。

S03的C3真实工况配对变化作为额外辅助统计，必要时放补充。

不将两个实际预设物理配置解释为全部可能建筑结构。

本图的主要研究价值是揭示不同工程任务的内部结构知识需求，不需要将其设计成一张专门说明方法失败的图片。

---

# 12. Results 5.6：Public building applications

本节包含Fig. 29–30。

通过实际公开建筑展示工程转换能力，保留完整工程应用状态。

---

## Fig. 29. Engineering knowledge reconstruction and BEM generation for a public building model

**对应Exp. 8。**

**来源：A02及K07中的public_02。**

### 当前问题

A02包含21个子图。

相同观测被重复绘制，部分知识图显示不同类型的工程关系，无法形成直观比较。

### 研究目标

展示真实公开建筑在原始及受控缺失条件下，通过两条工程管线形成的实际工程模型及性能输出。

### 固定案例

public_02。

实际四种模型条件：

- Original / Paper-compatible；
- Original / EGKR；
- Controlled missing / Paper-compatible；
- Controlled missing / EGKR。

### 推荐结构

## 模块一：Observed inputs

只展示两个真实输入：

- Original；
- Controlled missing。

同一输入不要为不同管线重复绘制。

## 模块二：Model reconstruction comparison

两种输入作为行，两条工程管线作为列。

重点展示实际建筑空间及热区组织。

原始输入：

- Paper-compatible：30个建筑空间；
- EGKR：30个建筑空间。

受控缺失输入：

- Paper-compatible：22个建筑空间；
- EGKR：15个建筑空间。

实际数量是模型输出，不代表独立参考真值。

## 模块三：Engineering knowledge and BEM assembly

选择具有实际工程对应意义的真实知识关系及导出BEM。

对于两条管线，尽量使用相同类别的工程关系进行对照。

如果实际关系类型不同，应准确说明各自展示对象。

重点突出EGKR实际成功的完整工程应用过程。

## 模块四：Simulated annual thermal demand

展示全部八条实际成功任务的年度供暖及制冷热需求。

优先采用按输入条件和运行制度分组的配对点图或条形图。

可以补充同一工况下模型输出之间的实际需求变化。

不要用统一大范围热力图掩盖同一工况下的细小差异。

### 重点要求

原生建筑空间、规范热区、知识图谱及实际导出IDF具有明确身份。

不将公开模型间的需求差异解释为相对于实测真值的准确率。

减少重复几何及完整阶段的反复展示。

---

## Fig. 30. Engineering transformation outcomes and interoperability assessment

**对应Exp. 8完整应用评价。**

**来源：A04。**

### 当前判断

A04现有设计较为合理。

本轮主要优化状态表达、统计分母和实际失败类型说明。

### 研究目标

展示全部四个固定公开建筑、两种输入及两条工程管线的实际执行结果。

### 数据读取

```text
results/final_consolidation/C5_models.json
results/final_consolidation/C5_energy_execution.json
results/final_consolidation/C5_application_audit.json
```

### 必须保留的实际统计

| Pipeline | Model completion | Simulation completion |
|---|---:|---:|
| Paper-compatible | 4/8 | 8/16 |
| EGKR | 2/8 | 4/16 |
| Total | 6/16 | 12/32 |

### 推荐结构

保留真实阶段状态矩阵。

行对应建筑及输入条件。

列对应实际工程阶段及Uniform/Differential求解任务。

Paper-compatible和EGKR分别形成清楚的矩阵。

可以补充紧凑总体执行统计。

### 状态表达

必须明确区分：

- Completed；
- Conversion failed；
- Runtime limit；
- Not reached。

灰色下游状态表示没有进入求解阶段。

20条上游未完成任务不计作20次EnergyPlus求解器失败。

### 具体要求

实际错误分类由日志及Table 12提供。

不将没有经过定位核验的建筑局部区域标为失败构件位置。

public_10实际窗口修复属于Paper-compatible成功导出中的工程兼容性处理，相关图保留Fig. S12，不作为EGKR已成功处理public_10的证据。

本图继续作为正文候选，后续可结合Table 12决定是否转为表格。

---

# 13. 补充材料图件处理

本轮正文重点为Fig. 1–30。

不需要对全部补充材料进行与正文同等规模的重新绘图，但必须保留完整科学证据及可复用子图。

按照V4 Markdown建立以下补充图索引：

| 编号 | 主要内容 | 原图来源 |
|---|---|---|
| Fig. S1 | Additional building models and information conditions | D01、D03–D05、A01 |
| Fig. S2 | Additional qualitative reconstruction results | R01、R02、R05 |
| Fig. S3 | Candidate availability and realized recovery | R04、Q05、原Q06/L03证据 |
| Fig. S4 | Frozen scoring and evidence diagnostics | Q07 |
| Fig. S5 | Evidence validity and representation sensitivity | X01 |
| Fig. S6 | Knowledge revision and recomputation consistency | X02 |
| Fig. S7 | Additional local knowledge–performance correspondence | E06 |
| Fig. S8 | Sensitivity to task tolerances | S04 |
| Fig. S9 | Operating-regime sensitivity | S03 |
| Fig. S10 | Task sufficiency along recovery paths | X04 |
| Fig. S11 | Budget-constrained candidate commitment | X03 |
| Fig. S12 | Public interoperability and window compatibility | A03 |

### 需要修正的重点问题

对于继续使用的S04经验累计分布：

所有方法达到100%后，应继续水平延伸至共同阈值范围的右端。

对于A03窗口修复：

核查实际被修复窗口身份与RDF宿主关系是否一致。

实际计数为：

- 1691个最终窗口；
- 26个最终规范窗口修复；
- 52次包含模板阶段的修复调用。

不混淆这些计数。

对于新Paper实验：

保留R3候选覆盖100%而实际缺失墙恢复为0的真实结果，以及实际冻结评分和守卫诊断。

历史EGKR和Paper-RAEK采用不同实际协议，分别标注。

对于X1、X3、X4、X5：

保留原始实验结果及已经确定的研究定位，不因为本轮主要图件筛选而删除数据，也不将其重新发展为未经验证的核心方法创新。

---

# 14. 必须重新提取的已有实验数据

本轮不能只复用V2渲染结果。

以下四类已有证据必须进行重新提取及核验。

## 14.1 Fig. 9：多来源信息覆盖

提取11栋历史严重内部缺失建筑、H0/H3中的：

- 六类来源覆盖；
- 全来源覆盖；
- 独占覆盖；
- 两两来源重叠；
- 错误候选面积；
- 有效缺失墙分母。

核对V4报告中的实际汇总。

## 14.2 Fig. 15：表示适配机制

提取实际共同候选池及原子空间单元上的冻结/适配证据模型对照。

必须保留实际H0/H3条件、模型角色、候选池身份及真实评价结果。

## 14.3 Fig. 16：结构—空间联合机制

提取Adapted-Classifier-Cell与Adapted-GEKR的真实配对结果。

区分：

- 固定严重缺失H3子集；
- 历史H0；
- 历史H3综合条件；
- 历史I4；
- 历史全部共同条件。

保留实际反馈前后变化记录。

不将不同统计范围直接混合。

## 14.4 Fig. 19：完整工程一致性

从实际46例集成模型读取：

- 原建筑空间保持；
- 物理面保持；
- 原始邻接保持；
- 几何有效性；
- 语义有效性；
- RDF边界回读一致性。

结合三栋建筑的九次关系干预及恢复结果，形成完整知识一致性验证。

对于以上数据，先生成经过核验的紧凑绘图数据及数据清单，再进行绘图。

禁止直接将报告中的几个结果数字硬编码为全部统计数据。

---

# 15. 正文图与候选表格的分工

当前V4已确定Table 1–12。

本轮主要进行图片制作，不需要额外开展完整论文表格排版，但必须确保图片与已有表格证据一致。

| 图表 | 主要分工 |
|---|---|
| Fig. 7–8 / Table 3–6 | 图说明几何条件；表说明完整数据及实验配置 |
| Fig. 14 / Table 7 | 图突出结构恢复及误增现象；表保存完整指标 |
| Fig. 15–16 / Table 8 | 图解释实际机制；表保存完整受控比较及统计 |
| Fig. 19 / Table 9 | 图展示工程知识操作；表保存全部核验结果 |
| Fig. 21–25 / Table 10 | 图展示实际性能；表保存年度、逐时和峰值结果 |
| Fig. 26–28 / Table 11 | 图揭示任务价值；表保存完整状态及评价记录 |
| Fig. 29–30 / Table 12 | 图展示实际应用；表保存完整执行及失败分类 |

为每张图保存完整对应的plot data，方便后续生成或更新正式表格。

不要在本轮额外扩大主文图表数量。

---

# 16. 绘图代码与可复现性

建议建立统一绘图模块，而不是针对每张图重复实现全部基础绘图功能。

至少包含：

```text
common_style.py
geometry_rendering.py
space_identity.py
knowledge_rendering.py
statistical_rendering.py
data_loading.py

methodology_figures.py
dataset_figures.py
information_figures.py
reconstruction_figures.py
knowledge_figures.py
performance_figures.py
task_figures.py
application_figures.py

build_all.py
validate_figures.py
```

具体组织方式允许根据现有V2代码自主优化。

优先继承经过验证的V2数据读取、真实几何渲染及绘图功能。

每组图必须具有独立可复现的生成入口。

每张图的绘图规格应保存：

```text
figure_id
figure_title
section
experiment_id
source_v2_figures
source_experiment
source_files
source_commit
case_ids
conditions
method_roles
statistical_unit
planned_sample_size
effective_sample_size
panel_definitions
selection_rule
display_identity_mapping
scientific_checks
```

对于实际知识图谱，额外保存真实URI、几何引用及实际关系。

对于空间性能图，额外保存：

- 原生热区值；
- 参考区域值；
- 映射权重；
- 覆盖程度；
- 有符号误差；
- 色标范围；
- 未映射热需求核验。

---

# 17. 输出要求

## 17.1 正文候选图

最终完成：

```text
Fig_01.png
Fig_01.pdf
Fig_01.svg

...

Fig_30.png
Fig_30.pdf
Fig_30.svg
```

PNG建议300 dpi以上。

统计图、平面图、知识图及流程图尽可能保留矢量。

实际三维渲染允许合理栅格化，不需要伪称全部内容均为真矢量。

## 17.2 独立子图

保留全部必要独立子图。

```text
individual_panels/Fig_XX/Fig_XX_a.*
individual_panels/Fig_XX/Fig_XX_b.*
...
```

每个子图应能够独立用于后续论文组版。

对于复杂几何图及知识图，特别保留可单独放大审阅的高分辨率结果。

## 17.3 辅助完整案例板

重点保留：

- 多建筑结构恢复；
- R02局部候选；
- 真实知识查询；
- E04额外空间覆盖不足案例；
- E06三个完整局部追踪案例；
- 公开建筑四条件完整转换。

辅助板不计入30张正文候选图。

## 17.4 静态图册

生成完整图册：

`figures/paper_v3/index.html`

按照正式论文章节顺序组织Fig. 1–30。

每组图提供：

- 完整候选图；
- 英文名称；
- 对应章节；
- 原V2来源；
- 独立子图；
- 实验数据来源；
- 图件简要科学任务；
- 当前完成状态。

同时生成全套缩略图及分类contact sheets。

---

# 18. 图件核验要求

## 18.1 全部30组必须逐张实际查看

不得仅通过绘图脚本正常执行或文件存在来判断图件质量。

完成绘图后，实际打开每张完整图片。

重点查看：

- 图中文字；
- 科学对象是否对应；
- 几何差异是否可见；
- 实际曲线及散点是否被遮挡；
- 图例是否清楚；
- 是否存在错误坐标范围；
- 是否存在重复信息；
- 实际出版尺寸是否可读。

对于下列核心图件，必须进一步查看独立高分辨率子图：

```text
Fig. 9
Fig. 10
Fig. 12
Fig. 13
Fig. 14
Fig. 15
Fig. 16
Fig. 17
Fig. 18
Fig. 19
Fig. 20
Fig. 24
Fig. 25
Fig. 27
Fig. 28
Fig. 29
```

## 18.2 重点科学检查

至少完成以下检查：

| 对象 | 核验事项 |
|---|---|
| Fig. 7 | 训练、验证、评价建筑及四种新建筑数量 |
| Fig. 8 | 实际几何干预和不同实验协议 |
| Fig. 9 | 来源覆盖、独占覆盖、重叠及有效分母 |
| Fig. 10–11 | R3/R4真实输入和实际恢复结果 |
| Fig. 12–14 | 空间身份、真实墙体及完整五项评价 |
| Fig. 15 | 实际共同候选池上的证据适配 |
| Fig. 16 | 相同评分的联合机制及统计范围 |
| Fig. 17–18 | 实际几何、RDF对象与关系身份 |
| Fig. 19 | 46例一致性及九次真实关系干预 |
| Fig. 20 | 真实工程计算顺序及模拟结果 |
| Fig. 21–22 | 实际时间尺度、案例及仿真单位 |
| Fig. 23 | 不同评价指标对应的研究容差 |
| Fig. 24 | 原生热区、共同参考区域、覆盖及映射 |
| Fig. 25 | 实际局部候选及性能对象对应 |
| Fig. 26 | 四象限、统一尺度及重复条件 |
| Fig. 27 | 相同48条分母及完整状态迁移 |
| Fig. 28 | 同观测、预设物理结构及实际参考方向 |
| Fig. 29–30 | 公开建筑输出、完整计划分母及未运行状态 |

## 18.3 冻结资产核验

沿用原V2的冻结核验机制。

验证：

- 原V4科学资产未改变；
- Paper冻结资产未改变；
- 最终EGKR实际方法未改变；
- V1/V2原始图件及实验记录未被覆盖；
- 本轮没有新增训练、模型选择或仿真。

记录全部新的绘图数据提取规则及来源文件哈希。

---

# 19. 交付报告

在：

`reports/paper_figures_v3/`

生成以下主要报告。

## 19.1 PUBLICATION_FIGURE_CATALOG.md

完整列出Fig. 1–30。

每张图包括：

- 英文名称；
- 对应论文章节；
- 对应实验；
- 核心科学任务；
- 实际数据来源；
- 原V2图件来源；
- 输出路径。

## 19.2 FIGURE_RECONSTRUCTION_REPORT.md

逐张记录：

1. 原有图件；
2. V2存在的问题；
3. 当前图件应表达的研究结果；
4. 实际采用的子图组织；
5. 数据重新提取情况；
6. 实际修改及优化；
7. 科学核验结果；
8. 当前尚存问题；
9. 后续精修建议。

Fig. 9–30必须分别具有完整记录。

方法图可以采用较简洁的报告方式。

## 19.3 FIGURE_CAPTIONS.md

为全部30组正文候选图提供英文图注初稿。

图注应准确说明：

- 各子图含义；
- 实验条件；
- 数据范围；
- 方法角色；
- 指标和统计口径；
- 必要工程对象关系。

图注不需要重复完整方法论，也不需要使用大量防御性表达。

## 19.4 SOURCE_MAPPING.md

建立：

```text
V2 figure
→ V3 manuscript figure
→ actual experiment
→ data source
→ paper section
```

覆盖原40组V2图。

明确正文使用、部分吸收、完整补充及归档去向。

## 19.5 VISUAL_QA.md

保存全部30组实际查看结果。

重点记录：

- 字体和版面；
- 工程几何；
- 统计表达；
- 空间身份映射；
- 知识对象对应；
- 真实数据一致性；
- 当前出版尺寸下的可读性。

不要用自动检查代替实际图件审查。

## 19.6 NEXT_REFINEMENT_RECOMMENDATIONS.md

根据最终生成结果，对图件进一步提出：

- 基本可以保留；
- 需要局部精修；
- 需要重新组合；
- 可能与其他图合并；
- 可能转入补充材料。

本轮仍必须交付全部30组候选图。

不能在执行过程中直接按照自己的判断删除主文候选图。

---

# 20. 本轮执行优先级

建议按照以下顺序执行。

## Phase 1：核查数据及建立统一图件规范

完整读取V4 Markdown。

建立Fig. 1–30来源映射。

核查重点绘图数据、冻结方法及真实实验条件。

实现统一方法颜色、空间身份及几何状态表达。

## Phase 2：重点补强已有机制实验

优先完成：

```text
Fig. 9
Fig. 15
Fig. 16
```

这三张图是V2尚未充分表达的关键科学证据。

同时补齐Fig. 14完整五项结构指标和Fig. 19完整46例工程一致性验证。

## Phase 3：重构实际工程实验图

重点完成：

```text
Fig. 10–13
Fig. 17–20
Fig. 23–25
Fig. 26–30
```

尤其需要解决真实对象身份、空间对应、知识关系及工程性能结果的关联。

## Phase 4：优化已有成熟统计图

完成Fig. 11、21、22等已有较成熟图件。

不需要为追求变化而重新发明图形表达方式。

## Phase 5：完成方法及实验设置图

完成Fig. 1–8。

方法图当前优先逻辑准确、对象明确。

## Phase 6：逐图审查及完整交付

生成全部30组候选图、独立子图、辅助板、图注、绘图数据及来源映射。

实际打开全部图件。

根据检查结果修正明确问题。

保留后续人工精修空间。

---

# 21. 最终研究与绘图要求

本轮必须充分理解每张图在正式论文中的研究作用。

核心目标不是增加绘图技术复杂度，而是使实际研究结果具有清楚、准确、具有工程意义的表达。

特别强调：

- Fig. 9–11体现多来源工程信息的实际价值；
- Fig. 12–16体现EGKR的证据解释与空间重建机制；
- Fig. 17–20体现显式工程知识及其实际计算能力；
- Fig. 21–25体现真实建筑性能分析；
- Fig. 26–28体现恢复空间知识的实际任务价值；
- Fig. 29–30体现真实工程应用。

允许根据实际图件内容自主优化版式、子图组织、图形类型及几何显示。

但必须保持已经确定的科学问题、实际实验数据和方法定义。

不要机械复刻V2的组合板。

不要为了图片美观改变真实结果。

不要将全部研究成果重新组织成一套与V4叙事不一致的图集。

现在开始执行Paper Figures V3制作任务。

最终形成一套按照正式论文Fig. 1–30排列、具有完整科学证据、可独立组版、可复现并能够继续精修的论文候选图件。