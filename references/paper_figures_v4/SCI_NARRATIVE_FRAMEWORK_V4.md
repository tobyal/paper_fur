# EGKR：SCI 论文叙事框架与写作思路 V4

> **目标期刊：** Advanced Engineering Informatics（AEI）  
> **文档性质：** 论文研究叙事与写作规划；不属于正式论文正文。  
> **研究对象：** paper_fur / Integrated-EGKR  
> **主要依据：** 最终方法实现、Final Consolidation 核心实验及扩展实验、Paper Validation、V4 已有机制实验、Paper Figures V2 图集，以及目标相近的工程信息学与建筑性能建模研究。

> **V4 更新范围：** 保留 Introduction Narrative V2 与 Methodology Narrative V2 的完整技术内容，纳入 Experimental Narrative V2：核心及条件性实验的预期—实际结果—纳入决策、八组实验逐段写作规划、30 组正文候选图（24 组实验图，含 2 组设置图）、12 张连续编号候选表、40 组 V2 图件去向及已有证据补强。更新日期：2026-12-02。

## 文档使用原则

本版本用于锁定整篇论文的研究问题、核心思想、方法组织、段落逻辑和实验验证关系，为下一阶段方法技术描述、正文写作、科研图表收敛提供统一依据。

- 论文以明确的工程问题驱动，重点突出 EGKR 的研究思想、方法特点、实际优势和工程价值。
- 研究边界用于选择合适的研究对象与分析任务，在方法定义、实验设置和讨论中准确交代；正文不采用反复自我否定、处处设置对立或过多使用 “rather than” 的防御性叙事。
- 不按照 V1–V6、Paper-RAEK 等内部研发版本的历史顺序讲述论文；围绕最终方法与实际证据进行学术化组织。
- 不以全面领先全部相关方法为论文目标，而以解决特定工程信息缺口、有效利用隐含信息、形成可操作工程知识并支撑实际性能分析为主线。
- 所有研究结果以实际完成的实验及冻结实现为依据。已有实验可以重新统计、组织和绘图，但不将候选设计、预期结果或探索性机制写成已经验证的核心创新。
- 本版规划为七章、八组主要实验、30 组正文候选图（1 张引言图、5 张方法图、2 张实验设置图、22 张结果图）及 12 张连续编号的正文候选表，另保留补充图表。30 组为本轮候选上限，后续根据实际表达、重复证据及版面在 20–30 张范围内收敛。
- 图表部分规定本轮候选编号、英文名称、实际证据来源、实验任务、保留理由及主文/补充材料去向；暂不锁定具体子图、组合版式或正式 caption。

---

# Title

## 推荐标题

**Evidence-grounded engineering knowledge reconstruction for automated DM–BIM–BEM transformation under incomplete observations**

面向不完整观测的证据驱动工程知识重建与自动化 DM–BIM–BEM 转换。

方法名称：**EGKR — Evidence-grounded Engineering Knowledge Reconstruction**。

仓库中的 Integrated-EGKR 为实际集成实现名称；正式论文以 EGKR 为统一学术名称，并在实验配置与复现说明中明确最终实现和历史冻结恢复模块的对应关系。

## 备选标题

1. **From incomplete design geometry to executable building energy models: Evidence-grounded engineering knowledge reconstruction**
2. **Multi-source evidence-driven engineering knowledge reconstruction for early-stage building performance modeling**

推荐标题同时包含研究思想（Evidence-grounded）、工程信息学主体（Engineering knowledge reconstruction）、完整工程目标（DM–BIM–BEM transformation）和研究问题（Incomplete observations）。第一备选标题更强调从输入到输出的工程故事，第二备选标题更强调多源证据这一方法特点。

---

# Abstract

## 摘要叙事规划

正式摘要暂不撰写。建议采用以下五个层次：

| 摘要层次 | 写作思路 |
| --- | --- |
| Background | 早期建筑设计需要快速、可靠的性能反馈，而工程分析模型需要明确的空间、构件与热工边界信息。 |
| Research problem | 不完整设计观测与工程分析需求之间存在工程信息缺口；相关结构信息还可能隐含于其他几何载体及建筑上下文中。 |
| Proposed method | 提出 EGKR，依次开展多源工程信息发现、考虑表达差异的证据解释、结构与空间重建、显式工程知识组织以及一致性模型转换。 |
| Key findings | 选择能够体现方法特点的代表性实验证据：条件性信息替代、实际结构恢复、工程关系可执行性及空间级性能改善。 |
| Research significance | 建立从隐含设计信息到可执行工程知识及建筑性能分析的连续计算途径，支持早期建筑设计中的多尺度性能评价。 |

摘要不应成为算法模块或实验数字的简单清单，应当围绕工程信息缺口与证据驱动知识重建组织。推荐从下列真实结果中选择少量代表性指标：

- 历史严重内部墙缺失、H3 水平信息退化条件下，Space F1 为 0.97218、Adjacency F1 为 0.93842，体现方法对可获得多源信息的利用能力。
- X2 目标楼层实际观测干预中，R3 相对 R4 的缺失墙恢复率建筑平均增量为 53.10 个百分点，体现跨层信息的条件性替代作用。
- 三栋建筑的九次必要工程关系干预均触发实际转换拒绝，恢复关系后 IDF 一致，体现知识关系的计算作用。
- 共同 BEM 实验的差异化制冷工况下，EGKR 的空间级年度 NMAE 为约 1.55%，相对仅观测模型的 10.85% 具有明确的空间分析价值。

以上数值分别来自不同实验协议，摘要中须保留足够的条件或样本语境，不将其组织为一个统一的泛化性能结论。

# Keywords

Engineering knowledge reconstruction; Engineering information discovery; Building information modeling; Building energy modeling; Geometric evidence; Early-stage building design.

---

# 1. Introduction

> **Introduction Narrative V2（2026-12-02）**：在已锁定的 EGKR 主线、三个贡献和实验体系上开展定向文献检索与论证强化。以下为逐段写作规划、文献使用说明及英文论证底稿，不是最终投稿正文。文献使用稳定的 `[I01]`–`[I21]` 写作索引，完整题名、DOI、用途及核验范围见文末 References。正式稿按首次引用顺序统一编号。

## 1.A 本章叙事目标与核心问题

引言的任务是建立一条具有说服力的研究论证链：从早期建筑设计需要及时性能反馈出发，聚焦不完整设计观测中的空间结构知识缺口，提出多种几何载体与建筑上下文能够提供互补结构证据的研究洞察，进而引出 EGKR 的多源信息发现、证据解释、结构—空间重建、显式工程知识组织及一致性模型转换，最终落实到多尺度建筑性能分析的实际价值。

**核心研究问题：** 如何将不完整建筑设计观测中的显式与隐含信息转化为支持建筑性能建模的工程空间知识？

**核心 Research Gap：** 自动化设计—分析转换中的重要挑战，是在部分内部结构表达不完整时，从可获得的几何观测及其上下文中获取工程分析所需要的空间结构知识，并使这些知识能够进入实际工程模型生成过程。

推荐英文 Gap 表述：

> A remaining challenge in automated design-to-analysis transformation is to recover the spatial knowledge required for engineering analysis from incomplete geometric observations, particularly when relevant structural information is distributed across different geometric representations and building contexts.

**全文核心科学洞察：** Missing explicit geometry does not necessarily imply missing structural information.

这是一项由本文提出并通过自身实验检验的研究洞察。水平面分片、墙体连续性、跨层布局及开口关联等几何载体可能保留与同一结构相关的信息；在适当的观测和建筑条件下，这些信息能够发挥互补作用。我们通过统一候选表示、考虑表达条件的证据解释和结构—空间联合恢复，使其形成工程空间知识，并以角色明确的显式关系组织知识，完成一致性 BEM 生成。

研究边界服务于研究问题选择：具有可识别楼层、基本空间域与外围护信息的设计几何，重点研究内部结构缺失和间接证据利用。引言采用正面的方法价值表达；详细输入条件、数据范围和评价设置由 Methodology / Experimental Design 说明，相关应用范围由 Discussion 集中交代。无需反复使用防御性对比或排他性首创声明。

## 1.B 原参考论文与文献论证策略（写作备忘）

本轮是服务既定叙事的文献深化，不是新的研究选题。每篇文献只承担具体论证功能，不将其算法、数据或应用方向自动加入 EGKR。

### 原论文 Xiao et al. (2026) [I04] 的四个主要作用

- **Introduction / Table 2：** 以 DM、BIM 与 BEM 的信息需求差异建立研究背景。灵活 B-rep 缺少显式空间与拓扑；从几何生成 1LSB、再形成 2LSB 和分析模型是其重要技术路线。我们的研究进一步聚焦内部结构表达不完整时所需空间信息的获得。
- **Section 2.1.3：** VFG、BTG 与 CCR 的空间生成研究说明几何对象、水平边界和墙体闭合关系能够为建筑空间生成提供计算依据。将其作为 EGKR 多源工程证据发现的技术基础。
- **Section 3.2 / Fig. 12：** 拓扑准确性与性能保真度及不同几何错误的性能影响，为我们评价建筑级与空间级热需求、研究内部结构信息的实际作用提供工程研究背景。
- **Section 4.1：** 几何缺陷与模型转换的适用性讨论，为进一步研究结构恢复提供切入点。此处不把原论文的讨论改写为已经证明多来源信息替代的研究结论。

原论文正式发表版：[DOI](https://doi.org/10.1016/j.aei.2026.104824)；可访问全文：[arXiv v2](https://arxiv.org/html/2601.16813v2)。正式引用使用期刊版本，精确章节及图号在终稿时核对。

### 本轮特别重要的新增文献及其作用

| 文献 | 论文实际研究内容 | 在本文引言中的使用方式 |
| --- | --- | --- |
| Lilis et al. (2025) [I11] | 用几何关系推导 BIM 中缺失的语义连接；Section 4.3 区分 primary / derived knowledge gaps，Fig. 6 对比整个管段缺失与几何存在但连接语义缺失。 | P3 的核心研究基础。已有几何可支持语义知识推导；EGKR 进一步研究部分结构几何缺失时其他载体能否支持恢复。原研究中完全缺失且无从推导的基础知识不能直接等同于本文的可恢复信息。 |
| Dogan et al. (2016) [I07] | 内部空间定义尚不明确时，自动从建筑体量生成面向性能模拟的热区。 | P2 的直接工程问题依据。已有自动热区生成处理未明确内部布局；EGKR 利用部分结构及间接证据恢复实际空间组织。 |
| Lilis et al. (2026a) [I09] | 针对 BEM 生成中的表面、冲突和空间定义错误开展几何检查。 | P2 的 Gap 支撑：说明输入几何质量及空间定义对自动分析模型生成的重要性。 |
| Lilis et al. (2026b) [I10] | 利用空间体积及开口体积生成 BEM 所需热工边界。 | P2/P4 的工程转换基础：空间信息是后续热工边界计算的重要输入。 |
| Utkucu & Sacks (2025) [I13] | 统一建筑性能本体与多领域性能建模。 | P4 的显式工程知识基础：建筑对象、空间与关系可以形成支持性能计算的中间表示。 |
| Choi et al. (2026) [I21] | 研究二维平面图房间恢复在功能空间、墙体热区代理和设计负荷评价中的差异。 | P5 的可选补充，说明评价目标与工程用途的重要性；也可在 Related Work 讨论。其热区代理与设计负荷不等同于本文三维 BEM 的年度热需求评价。 |

Lilis (2025) 与 Dogan (2016) 是本轮优先加入引言的两篇研究：前者帮助建立隐含知识推导的研究思想，后者帮助建立内部空间定义不足的工程需求。二者与 Xiao (2026) 共同使研究问题从宽泛的模型互操作收敛为具体的空间结构知识重建问题。

### 四类文献的角色划分

| 角色 | 核心问题 | 优先文献 | 使用位置 |
| --- | --- | --- | --- |
| 工程需求 | 为什么早期设计需要自动化性能建模？ | Purup & Petersen、Wang (2021)、Picco | P1 |
| Research Gap | 空间结构知识为何是自动模型转换中的重要信息缺口？ | Xiao (2026)、Dogan、Ying & Lee、Lilis (2026a/b) | P2 |
| 研究基础 | 几何证据如何获得工程意义并组织为知识？ | Chen (2018)、Xiao (2024)、Lilis (2025)、Wang (2024)、Utkucu & Sacks、Li (2026) | P3–P4 |
| 工程价值 | 为什么恢复内部空间信息值得做？ | Picco、Chen & Hong、Shin & Haberl；Choi 可选 | P5 |

上述文献共同建立一个连续 Gap，而不分别构造多个彼此无关的研究不足。多来源信息的实际互补/替代与恢复效果，由本文已有 V4 来源覆盖、X2、C1 等实验提供证据。文献负责建立研究背景与思想合理性，EGKR 的计算机制和实验负责建立本文的创新与发现。

## 1.C 逐段写作思路

### Paragraph 1 — Performance-driven early-stage building design

**核心任务：** 建立真实工程应用需求，回答为什么需要开展这一研究。

**论证顺序：**

1. 早期建筑设计是空间、形态等参数逐步确定并不断迭代的阶段，性能反馈能够帮助设计决策。
2. 结合建筑师实际工作需求、快速反馈研究及有限输入下的性能建模，说明分析流程应适应不断变化的设计信息。
3. 引出自动化设计模型向工程分析模型转换的重要性，并过渡至 DM–BIM–BEM。

| 建议引用 | 具体支撑内容 | 写作中的使用位置 |
| --- | --- | --- |
| Purup & Petersen (2020) [I01] | 建筑师访谈与实际设计活动、性能工具需求 | 论证分析工具需要适配设计过程 |
| Wang et al. (2021) [I02] | 快速性能反馈的建筑设计实验 | 论证性能反馈对设计活动具有实际价值 |
| Picco et al. (2014) [I03] | 早期有限输入、模型简化及可接受的性能计算误差 | 引出设计信息约束 |
| Xiao et al. (2026) [I04] | 自动设计—分析转换 | 段末过渡到工程模型生成 |

**英文核心句（写作底稿）：**

> Integrating building performance feedback into early-stage architectural design requires computational workflows that can accommodate evolving design information while supporting efficient engineering analysis [I01–I04].

**段落作用：** 建立工程需求。无需用大量建筑能耗宏观统计铺垫，也无需在此提前讨论知识图谱与具体算法。

建议篇幅：120–150 英文词。

### Paragraph 2 — Spatial information requirements in automated design-to-analysis transformation

**核心任务：** 从一般的自动模型转换问题收敛至空间结构信息缺口，建立全文 Research Gap。

**论证顺序：**

1. 自动 CAD/B-rep 到 BIM/BEM 转换已有成熟的研究基础。设计模型以灵活几何表达为主，工程分析模型需要明确的空间、构件及热工关系。
2. 建筑空间及边界信息是 1LSB、2LSB 和可执行 BEM 生成的重要输入。
3. 早期设计中的内部空间分隔可能尚未明确或只有部分结构得到表达；输入几何和空间定义质量会影响模型转换。
4. 将研究重点落在具有部分结构与间接信息的设计观测，明确空间结构信息获取与重建是本文解决的工程知识问题。

| 建议引用 | 具体支撑内容 | 写作中的使用位置 |
| --- | --- | --- |
| Xiao et al. (2026) [I04] | DM/BIM/BEM 的信息差异、空间生成及几何缺陷 | 主研究背景与 Gap |
| Chen et al. (2018) [I05]、Xiao et al. (2024) [I06] | 几何关系与闭合轮廓形成建筑空间 | 已有自动空间生成基础；可视篇幅移至 P3 |
| Dogan et al. (2016) [I07] | 内部空间定义未知时的概念设计热区生成 | 直接证明工程研究场景的现实性 |
| Ying & Lee (2021) [I08] | 第二级空间边界可能缺失或定义不正确 | BEM 对空间、边界及关系信息的需求 |
| Lilis et al. (2026a) [I09] | BEM 生成中的几何、空间定义错误 | 输入质量与转换问题的依据 |
| Lilis et al. (2026b) [I10] | 由空间和开口体积计算热工边界 | 建筑空间作为后续分析模型的关键信息 |

**英文论证底稿（后续扩写与润色）：**

> Recent advances in automated design-to-analysis transformation have established computational workflows for converting architectural geometry into structured building information and executable building energy models [I04–I06]. These transformations require the identification of building spaces, physical boundaries and spatial relationships that are essential for constructing energy analysis models [I08, I10]. During early-stage design, however, the available geometric descriptions may contain incomplete internal structures or partially defined spatial organizations [I04, I07, I09]. Recovering the spatial information required for engineering model generation therefore constitutes an important knowledge acquisition problem in automated building performance modeling.

**段落落脚点：** Engineering knowledge acquisition from incomplete design observations。这里不声称所有现有自动转换方法都不能处理缺失结构；明确本文所关注的研究对象和获取任务即可。

建议篇幅：160–190 英文词。

### Paragraph 3 — Implicit and complementary structural information

**核心任务：** 提出全文最重要的研究洞察，从问题转向我们的方法设计。

**论证顺序：**

1. 已有几何拓扑图、空间识别及几何语义丰富研究说明，几何对象之间的关系具有工程信息获取价值。
2. Lilis (2025) 的知识缺口分类为“显式表达与可推导信息”的区别提供基础。进一步聚焦部分结构几何缺失的情景。
3. 以实际建筑为例：目标墙体即使未被完整表达，其潜在位置及空间分隔仍可能受到楼板/顶板分片、墙体端点、相邻楼层布局和开口等不同几何信息的支持。
4. 某类几何表达变化可能使相应证据减少，但其他来源仍可提供相关结构信息，由此形成多源信息发现与考虑表示差异的证据解释思路。
5. 将多来源信息互补/替代作为本文的重要研究洞察及后续验证对象，自然进入结构与空间重建。

| 建议引用 | 具体支撑内容 | 写作中的使用位置 |
| --- | --- | --- |
| Chen et al. (2018) [I05] | 基于 B-rep 几何拓扑及局部特征的空间识别 | 建立几何关系具有工程信息意义的依据 |
| Xiao et al. (2024) [I06] | 闭合轮廓与空间生成 | 说明墙体、空间边界之间的计算联系 |
| Lilis et al. (2025) [I11] | 几何关系检查、primary/derived knowledge gaps | 本段最关键的知识推导研究基础 |
| Belsky et al. (2016) [I17，可选] | BIM 语义丰富 | 学术背景补充，也可放入 Related Work |

**英文论证底稿：**

> Geometric relationships provide an important basis for deriving building knowledge. Graph-based spatial recognition and geometric semantic enrichment have demonstrated that engineering information can be extracted from relationships among building elements [I05, I06, I11]. This study builds on the observation that relevant structural information may also be distributed across multiple geometric carriers and spatial contexts. For instance, horizontal surface partitions, geometric connectivity and recurring storey configurations may provide complementary evidence of the underlying spatial organization. Such information offers opportunities to reconstruct missing structural knowledge from the available design observations.

**段落核心句：** This study builds on the observation that structural information can be implicitly distributed across different geometric carriers, offering complementary evidence for the reconstruction of building spaces under incomplete observations.

**对应图件：Fig. 1. Engineering information gaps and complementary structural evidence in incomplete building design observations.**

图的论证职责（非绘图任务）：使读者理解同一建筑中显式内部结构不完整、其他几何载体仍可能提供结构支持、基于这些证据形成工程空间知识及可执行分析模型之间的联系。Fig. 1 建立研究问题与洞察，Fig. 2 承担完整方法流程。图件来源仍为 D03、D04、R03、K07。

**段落作用：** 从信息缺口转向潜在工程信息的发现与利用。引用建立合理性，本文的 V4、X2、C1 等实验负责证明实际信息覆盖、条件性替代和恢复效果。

建议篇幅：150–180 英文词。

### Paragraph 4 — Evidence-grounded engineering knowledge reconstruction

**核心任务：** 将多源几何证据进一步提升为工程知识重建，建立 EGKR 核心方法的合理性。

**论证顺序：**

1. 局部几何候选只有与整体空间组织建立实际计算联系，才能形成具有空间分隔意义的恢复结构。
2. 自动工程模型生成需要将恢复的墙体、建筑空间、边界、共享界面及构件关联组织为显式工程关系。
3. 已有工程知识图谱、建筑性能本体及统一图表示研究说明这类结构化中间表示具有工程计算用途。
4. EGKR 将恢复断言、实际决策证据、进一步几何验证及工程依赖组织在同一知识表示中，支持真实查询、验证和模型生成。
5. 过渡至工程知识在后续分析模型中的实际用途。

| 建议引用 | 具体支撑内容 | 写作中的使用位置 |
| --- | --- | --- |
| Xiao et al. (2026) [I04] | 知识图作为 DM–BIM–BEM 的中间表示 | 继承完整工程转换研究目标 |
| Lilis et al. (2025) [I11] | 几何语义推导及图谱构建 | 从证据到工程知识的研究基础 |
| Wang et al. (2024) [I12] | 由几何关系推导 HVAC 拓扑并生成 BEM | 几何—工程知识—模型生成的连续计算思路 |
| Utkucu & Sacks (2025) [I13] | 面向建筑性能建模的统一本体 | 显式工程关系及分析用途 |
| Li et al. (2026) [I14] | CUGER 的统一建筑图及性能计算 | 结构化表示的实际计算价值 |

**英文论证底稿：**

> Translating complementary geometric evidence into engineering models involves the reconstruction of physical structures, spatial organization and explicit engineering relationships. Recent studies have demonstrated the value of knowledge graphs and ontology-based representations in connecting geometric information, building topology and performance modeling [I04, I12–I14]. Building on this foundation, an evidence-grounded knowledge representation can link reconstructed structural elements with their decision evidence, geometric verification and engineering dependencies. Such a representation provides a basis for accessing, validating and computationally utilizing reconstructed building knowledge during model transformation.

**段落落脚点：** Evidence-grounded and operational engineering knowledge。后续 Methodology 清楚给出 A 层实际决策记录、B 层恢复后几何验证、C 层工程依赖之间的计算关系；引言重点说明研究思想与工程用途。

建议篇幅：150–180 英文词。

### Paragraph 5 — Engineering value of reconstructed spatial knowledge

**核心任务：** 解释为什么恢复内部空间知识具有工程价值，并建立多尺度性能评价的研究必要性。

**论证顺序：**

1. 空间组织、热区及空间之间的热工关系影响建筑性能模型。
2. 既有热区划分和模型简化研究表明，空间信息粒度与实际工程分析需求密切相关。
3. 对于需要空间分辨率和差异化运行条件的分析任务，恢复内部空间结构可以提供更丰富的工程信息支持。
4. 引出通过建筑级、空间级和不同工况下的真实热工仿真，评价恢复知识的工程作用。

| 建议引用 | 具体支撑内容 | 写作中的使用位置 |
| --- | --- | --- |
| Picco et al. (2014) [I03] | 简化模型的信息需求与模拟误差 | 说明模型信息要求与工程分析目标相关 |
| Chen & Hong (2018) [I15] | 热区划分影响 UBEM 热负荷及能耗模拟 | 说明空间分区的热工价值 |
| Shin & Haberl (2019) [I16] | 热区划分及 HVAC/性能模拟的研究基础 | 说明热区组织对工程分析的重要性 |
| Shin & Haberl (2022) [I20，可选] | 实际自动热区划分及负荷计算研究 | 补充热区组织与分析结果的联系 |
| Xiao et al. (2026) [I04] | 拓扑与性能保真度的联系 | 连接原论文及本文多尺度评价 |
| Choi et al. (2026) [I21，可选] | 房间恢复的任务相关评价与负荷分配 | 近期研究补充；也可置于 Related Work |

**英文论证底稿：**

> Spatial organization plays an important role in determining the information requirements of building performance models. Previous studies have demonstrated the influence of thermal zoning and model abstraction on simulated building performance [I03, I15, I16]. Reconstructing internal spatial information is particularly valuable for engineering tasks requiring spatially resolved thermal-demand analysis and differentiated operating conditions. Evaluating the reconstructed knowledge through building- and zone-level performance simulations can therefore reveal its practical contribution to early-stage engineering analysis.

**段落核心句：** Reconstructing spatial information is particularly valuable for engineering analyses that require differentiated thermal conditions and spatially resolved performance information.

**段落作用：** 突出 EGKR 能够为更精细的空间性能分析提供信息支持。任务充分性是本文方法的工程价值评价，不将其提前组织成另一条独立算法主线。对应现有 E03、E04、S01、S02、L02 等证据。

建议篇幅：110–140 英文词。

### Paragraph 6 — The proposed EGKR framework

**核心任务：** 正式提出研究方法，回应前面五段已经建立的工程需求与研究洞察。

**论证顺序：**

1. 提出 Evidence-grounded Engineering Knowledge Reconstruction (EGKR)，面向不完整设计观测开展自动 DM–BIM–BEM 转换。
2. 从多种几何信息载体与建筑上下文发现工程信息，将来源、候选和表示相关证据统一组织并计算支持评分。
3. 通过墙体结构假设与原子空间单元的耦合形成建筑空间与物理结构。
4. 组织恢复断言、实际决策证据、几何验证及工程依赖，形成可操作的工程知识。
5. 根据显式工程关系生成可执行的 BEM，通过多尺度性能评价验证工程价值。
6. 明确输入、输出及完整工程计算过程。

**英文开头（写作底稿）：**

> Motivated by these observations, this study proposes an Evidence-grounded Engineering Knowledge Reconstruction (EGKR) framework for automated DM–BIM–BEM transformation under incomplete building design observations.

本段介绍本文方法，不再重复大量文献综述或另设研究 Gap。保留工程信息发现、知识重建和一致性转换三个连续计算区域；完整框架见 Fig. 2。

建议篇幅：140–170 英文词。

### Paragraph 7 — Research contributions

**核心任务：** 将前六段的论证落实为三项相互依赖的贡献，保持上一版 SCI 论文框架的贡献结构及 Methodology、Results 对应关系。

#### Contribution 1. Recoverability-aware engineering information discovery and evidence interpretation

**中文：面向信息可恢复性的多源工程信息发现与证据解释方法。**

- 利用水平面分片、几何连续性、跨层结构、开口关联和初始空间边界等互补信息来源，建立统一候选表示。
- 通过考虑几何表达条件的证据解释支持缺失内部结构恢复，体现多来源工程信息的实际利用能力。
- 贡献重点在于工程信息获取、统一描述与使用机制；对应 P2–P3 建立的工程信息缺口与核心洞察。

英文贡献表述方向：

> A multi-source engineering information discovery and representation-aware evidence interpretation method is developed to exploit complementary structural information embedded in building design geometry. The method integrates geometric connectivity, horizontal surface information and cross-storey contexts into a unified candidate representation, enabling the recovery of missing internal structural information.

主要证据：D03、D04、D05、R03、Q03、Q04、V4 信息来源分析与证据适配结果；对应 Methodology 3.2–3.3、Exp. 1–3。

#### Contribution 2. Evidence-grounded structural and engineering knowledge reconstruction

**中文：基于工程证据的结构—空间重建及显式知识表达方法。**

- 将墙体结构假设与原子空间单元耦合，使局部证据形成具有实际空间组织的建筑结构。
- 将恢复对象组织为具有身份、决策证据、后验几何验证及工程依赖的知识断言，支持结构化解释、工程查询及计算使用。
- 对应 P4 建立的知识重建与实际工程关系组织需求，是论文核心方法主体。

英文贡献表述方向：

> An evidence-grounded knowledge reconstruction method is proposed to couple structural hypotheses with atomic spatial cells and establish geometrically consistent building spaces. Reconstructed structural elements are organized into explicit knowledge assertions linking decision evidence, geometric verification and engineering dependencies, supporting their interpretation and computational use.

主要证据：R01、R02、R04、R05、Q01、Q02、K01、K02、K03、K04；对应 Methodology 3.4–3.5、Exp. 3–4。

#### Contribution 3. Knowledge-consistent transformation and task-dependent multi-scale engineering assessment

**中文：基于工程知识的一致性模型转换与任务相关多尺度性能评价方法。**

- 利用工程空间、边界、共享界面及开口宿主关系，生成实际可执行的建筑性能模型。
- 通过实际查询、关系干预及一致性核验体现知识的工程计算能力。
- 结合建筑级、空间级、多工况与实际热需求计算，评价恢复空间知识的工程任务价值。
- 对应 P4–P5 的工程知识利用和空间级性能分析需求。

英文贡献表述方向：

> A knowledge-consistent model transformation framework is established to generate executable building energy models from reconstructed engineering knowledge. Multi-scale performance assessment further characterizes the engineering value of recovered spatial information across different analysis scales and operating conditions.

主要证据：K05、K07、E01–E04、E06、S01–S04、L01、L02、A 系列；对应 Methodology 3.6–3.7、Exp. 5–8。

三个贡献的依赖关系：第一项提供工程信息，第二项形成工程知识，第三项实现工程计算及工程价值评价。贡献名在正式写作中与后文术语统一，不因此次引言文献补充而改变方法模块或实验内容。

## 1.D 引言完整论证链及引文分配

| 段落 | 需要读者理解的问题 | 形成的关键认识 | 主要引用索引 | 与本文后续的联系 |
| --- | --- | --- | --- | --- |
| P1 | 为什么需要早期建筑性能分析？ | 设计过程需要及时的性能反馈 | I01、I02、I03、I04 | 工程应用需求 |
| P2 | 自动性能建模的信息障碍在哪里？ | 工程分析所需的空间结构及边界信息可能未完整表达 | I04、I07、I08、I09、I10；I05/I06 可补充 | 研究问题、Fig. 1 |
| P3 | 缺失信息为什么仍具有恢复潜力？ | 多种几何载体及建筑上下文能够提供潜在互补结构证据 | I05、I06、I11；I17 可选 | Contribution 1、Exp. 1–3 |
| P4 | 如何使潜在信息形成可执行知识？ | 结构恢复、显式证据和工程依赖形成连续计算关系 | I04、I11、I12、I13、I14 | Contribution 2、Exp. 3–5 |
| P5 | 恢复空间信息的实际价值是什么？ | 支撑更精细的空间及多工况性能分析 | I03、I15、I16、I04；I20/I21 可选 | Contribution 3、Exp. 6–7 |
| P6 | 本文如何解决研究问题？ | EGKR 的完整计算框架 | 本文方法为主 | Fig. 2、Methodology |
| P7 | 本文的核心创新是什么？ | 信息发现、知识重建、工程应用三项连续贡献 | 本文方法及实验为主 | 三项贡献与八组实验 |

**完整逻辑：** 工程需求 → 空间结构知识缺口 → 隐含且互补的结构证据 → 证据驱动知识重建 → 空间级工程分析价值 → EGKR 完整方法 → 三项贡献。

写作时最重要的连接是 P2 到 P3：P2 证明问题存在，P3 提出利用已有信息解决问题的思想；P4 使该思想形成具有明确 AEI 属性的工程知识计算方法；P5 落实工程价值。P1–P6 的建议篇幅合计约 830–1010 英文词，贡献另行组织，正式稿按篇幅优化。核心候选文献约 16 篇，建议实际引言选用约 12–16 篇；不要为了满足数量机械堆砌引用。

## 1.E 写作前的重点精读与引文核验

- **Gap 组：** Xiao (2026) 的 Introduction、Table 2、Section 2.1.3、3.2、4.1；Dogan (2016) 的输入假设及自动热区研究目标；Lilis (2026a/b) 的空间定义问题和空间—边界计算关系。
- **研究基础组：** Lilis (2025) Section 4.3 / Fig. 6，特别区分完全缺失的基础对象与可由几何推导的语义关系；Chen (2018) 的 BTG；Xiao (2024) 的 CCR；Wang (2024) 的几何关系和 HVAC 拓扑；Utkucu & Sacks (2025) 的本体化分析模型；Li (2026) 的统一图表达。
- **工程价值组：** Picco (2014)、Chen & Hong (2018)、Shin & Haberl (2019) 的模型简化与热区划分研究；可选 Choi (2026) 的任务相关评价与负荷分配。其价值在于强化本文性能评价的合理性，不新增实验任务。

引用核验原则：在正式写作前逐句检查引用是否直接支撑所述事实；对于多源证据的替代能力、A/B/C 角色组织和任务充分性结果，使用本文自己的真实方法与实验作为主要依据。当前为定向文献检索，核心文献题名、作者线索及 DOI 已核对出版记录，原论文 arXiv 全文及 Lilis (2025) 的关键段落已核查；部分文章仍以摘要或可访问章节为依据，具体技术细节和定量结论需在正式投稿时核对全文。引言不需要为每个方法组件分别寻找一个新的 Gap。

---

# 2. Related work

## 本章叙事目标

以相同或相近工程研究目标为主组织相关工作，说明我们的研究如何建立在已有自动模型转换、工程信息丰富及建筑性能模型研究之上。相关工作不是单纯寻找已有方法的不足，也不以通用机器学习或图搜索算法论文为主线。

## 2.1. Automated building design-to-analysis transformation

### Paragraph 1 — Geometry-based building model transformation

- 介绍从 CAD、B-rep 及建筑设计几何自动生成 BIM 和 BEM 的研究。
- 重点分析 Xiao et al.（2024）的 CCR 空间生成方法及 Xiao et al.（2026）的完整 DM–BIM–BEM 框架。
- 归纳几何清洗、楼层投影、空间轮廓识别、边界生成及工程模型转换的主要研究思想。
- 将 CCR 作为本研究已有空间生成技术基础及实际工程比较对象。

### Paragraph 2 — Graph-based and unified building representations

- 介绍建筑几何到统一图表示、面向性能分析的结构化中间模型及工程模型互操作研究。
- 重点参考 CUGER、VECTOR2BEM，以及空间与开口几何生成第二级热工边界的相关工作。
- 突出中间结构化工程表示对跨模型转换、工程计算及后续编辑的价值。

### Paragraph 3 — Research opportunity

- 说明灵活设计表达下工程信息可能分布于不同几何对象及上下文。
- 对隐含工程信息进行发现与恢复，可以为自动空间生成和工程模型转换提供更多信息支持。
- 引出 Engineering information discovery from incomplete design geometry。

## 2.2. Engineering information enrichment and knowledge representation

### Paragraph 1 — Engineering information acquisition and enrichment

- 介绍工程语义补充、缺失属性匹配、几何关系恢复及工程拓扑重建。
- 重点讨论 Wang et al. 的几何关系检查与 HVAC 拓扑知识构建、Forth & Borrmann 的 BIM 语义丰富研究。
- 说明从已有信息获得目标工程任务所需信息是自动工程建模的重要研究方向。

### Paragraph 2 — Explicit engineering knowledge representation

- 介绍建筑本体、RDF、知识图谱、工程对象与关系表示。
- 分析空间、构件、系统拓扑、边界与工程依赖如何支持互操作、查询、一致性检查及工程计算。
- 将显式知识的研究价值与真实工程操作联系起来。

### Paragraph 3 — Evidence-grounded knowledge reconstruction

- 进一步讨论如何将恢复依据、恢复对象及工程依赖建立联系。
- 引出具有实际决策记录、后验几何验证及工程依赖的知识组织。
- 收敛到 Evidence-grounded and operational engineering knowledge。

## 2.3. Information requirements for building performance analysis

### Paragraph 1 — Building model abstraction and thermal zoning

- 介绍建筑性能模型简化、热区划分、楼层表达及模型信息粒度研究。
- 参考 Picco et al.、Chen & Hong、Shin & Haberl 等相关研究，说明空间组织具有实际热工意义。

### Paragraph 2 — Multi-scale and operation-dependent performance analysis

- 介绍建筑级、空间级、年度、逐时与峰值热需求等工程任务。
- 说明不同运行条件及任务尺度对工程模型信息提出不同需求。
- 将工程模型几何与热工关系的研究价值连接到实际分析目标。

### Paragraph 3 — Research opportunity

- 将工程任务信息需求与前面的信息发现、知识重建过程连接起来。
- 通过实际 BEM 生成及多尺度计算，研究恢复知识对具体工程任务的价值。
- 引出 Task-dependent engineering value of reconstructed knowledge。

## 本章写作收敛关系

| 相关研究方向 | 本文进一步研究的内容 |
| --- | --- |
| 自动建筑模型转换 | 不完整观测中的多源隐含工程信息发现 |
| 工程信息获取与知识表达 | 基于证据的结构—空间重建及可操作知识组织 |
| 性能模型及信息需求 | 恢复工程知识的多尺度性能分析价值 |

## 重点参考文献与借鉴思路（写作备忘）

本表保留 V1 文献分析的主要线索。V2 新增的引言核心文献、具体引用用途和 DOI 见第 1 章及文末 References 的 I01–I21 索引；本章原有研究组织保持不变。正式 References 需按投稿要求统一核对与编号。

| 文献 | 工程研究目标或主要思路 | 本文借鉴点 |
| --- | --- | --- |
| Xiao et al. (2026), *A fully automated DM-BIM-BEM pipeline enabling graph-based intelligence, interoperability, and performance-driven early design*, AEI. [DOI](https://doi.org/10.1016/j.aei.2026.104824) / [开放全文](https://arxiv.org/html/2601.16813v2) | 贯通灵活 B-rep 设计几何、建筑空间、统一知识表示及实际性能模型。 | 主要参照论文；继承完整工程转换目标、方法组织和结构—性能验证思路，并进一步研究不完整结构及隐含工程信息。 |
| Xiao et al. (2024), *A CAD-BEM geometry transformation method for face-based primary geometric input based on closed contour recognition*, Building Simulation. [DOI](https://doi.org/10.1007/s12273-023-1081-6) | 通过闭合轮廓识别实现面几何向工程空间及 BEM 转换。 | 明确 CCR 基线及空间恢复的工程问题；进一步利用其他几何来源支持缺失分隔。 |
| Li et al. (2026), *From geometry to graph: Automation of building performance modeling via convex graph encoding*, Automation in Construction. [DOI](https://doi.org/10.1016/j.autcon.2026.106815) | 统一几何处理、异构图表示与空间级性能应用。 | 通过实际工程计算体现结构化图表示的价值。 |
| Wang et al. (2024), *A knowledge graph-based framework to automate the generation of building energy models using geometric relation checking and HVAC topology establishment*, Energy and Buildings. [DOI](https://doi.org/10.1016/j.enbuild.2024.115035) | 从不完善工程信息恢复拓扑并生成分析模型。 | 以特定工程信息缺口为研究对象，建立从几何关联到实际工程语义的计算过程。 |
| Forth & Borrmann (2024), *Semantic enrichment for BIM-based building energy performance simulations using semantic textual similarity and fine-tuning multilingual LLM*, Journal of Building Engineering. [DOI](https://doi.org/10.1016/j.jobe.2024.110312) | 面向性能仿真补充空间类型及热工属性。 | 将缺失工程信息的获取与真实性能计算目标相连接。 |
| Lilis et al. (2026), *Automated generation of building energy model geometry from BIM-derived space and opening volumes*, Automation in Construction. [DOI](https://doi.org/10.1016/j.autcon.2026.106840) | 由空间与开口体积生成工程热工边界。 | 说明建筑空间、热区及工程边界需要进行面向任务的组织。 |
| Liao et al. (2026), *Semi-automated reconstruction and editing of building energy models from vector floor plans*, Automation in Construction. [DOI](https://doi.org/10.1016/j.autcon.2026.106882) | 矢量平面图、结构化拓扑中间表示及可编辑 BEM。 | 强化结构化中间表示与后续工程计算、修改的联系。 |
| Picco et al. (2014); Chen & Hong (2018); Shin & Haberl (2022) | 早期性能模型简化、热区划分、楼层表达及自动热区生成。 | 为任务尺度、运行制度与内部空间信息需求的研究提供基础；后续逐篇补全正式文献信息。 |

---

# 3. Methodology

> **Methodology Narrative V2（2026-12-02）**：本章在 Introduction Narrative V2 已确定的研究问题、科学洞察和三项贡献基础上，对实际 Integrated-EGKR 进行方法定型。以下保留完整方法分析、真实计算机制、数学表达、逐段写作思路、技术表格及对应实验，是后续正式 SCI 方法正文的写作依据；不是最终投稿正文，也不代表重新训练或修改算法。

## 本章叙事目标与方法创新定位（写作备忘）

### 研究问题与方法任务

引言的核心思想是 **Missing explicit geometry does not necessarily imply missing structural information.** 即显式几何的缺失，并不一定意味着相关结构信息的缺失。

方法研究对象为 **spatial engineering knowledge embedded in incomplete design observations**，即隐含于不完整建筑设计观测中的空间工程知识。EGKR 建立 Geometry（观测几何）、Structure（潜在墙体、空间分隔与邻接）和 Engineering knowledge（恢复断言、工程对象、关系与依赖）之间的计算联系，最终形成可执行的建筑性能模型。

| 引言认识 | 方法需求 | 对应方法 |
| --- | --- | --- |
| P2–P3：结构信息可能分布于不同几何载体 | 发现潜在结构信息并建立统一候选表示 | 3.2 |
| P3：多来源信息具有互补作用 | 在不同几何表达条件下解释和利用多源证据 | 3.3 |
| P4：局部证据需要形成空间知识 | 将墙体假设、空间分区、恢复断言与工程依赖贯通 | 3.4–3.5 |
| P4：明确的工程关系支持分析模型生成 | 从恢复空间建立一致工程界面，并实际读取知识关系装配模型 | 3.6 |
| P5：不同分析任务具有不同信息需求 | 建立可比的空间性能对应及任务评价 | 3.7 |

全文方法以 **Information discovery → Evidence interpretation → Knowledge reconstruction → Engineering utilization** 为递进逻辑，不按内部版本演化顺序或软件工具清单组织。三个总体计算阶段仍与 Introduction 的贡献保持一致：

1. **Engineering information discovery（3.2–3.3）**：多源工程候选及其统一表示、考虑表达条件的证据解释。
2. **Engineering knowledge reconstruction（3.4–3.5）**：结构—空间联合恢复、具有明确角色的工程知识形式化。
3. **Knowledge-consistent transformation and assessment（3.6–3.7）**：规范共享工程界面、基于显式工程关系的模型装配及多尺度工程评价。

### 原参考论文及 AEI 方法风格对应

Xiao et al. (2026) [I04] 的 Section 2 Method 按 DM-to-BIM（面分类、几何处理、1LSB/2LSB 生成）、BIM-to-BEM（本体及 KG–IDF 对应）和验证方法组织。其重要写作特点是按工程对象的变化和真实输入输出关系组织计算，显式知识与下游模型装配相连，并针对不同阶段开展验证。本研究继承其工程计算目标与这种组织方式，采用自身的信息发现—知识重建—知识利用层次，不机械复制原有章节名称。

| 原论文的方法环节 | EGKR 对应环节 | 本文方法重点 |
| --- | --- | --- |
| Face classification and cleansing | Geometry normalization and storey-wise representation | 形成多源证据的共同观测基础 |
| First-level space boundary generation | Multi-source discovery and structural–spatial reconstruction | 从不完整观测恢复潜在内部结构和空间 |
| Second-level space boundary generation | Canonical engineering interfaces and boundaries | 从恢复空间构造一致热工边界与共享界面 |
| Ontology definition | Role-aware engineering knowledge representation | 关联恢复断言、实际决策、几何验证与工程依赖 |
| KG–IDF alignment | Knowledge-consistent BEM assembly | 实际读回工程对象、几何和关系以装配 BEM |
| Energy model fidelity / validation | Multi-scale task-dependent assessment | 空间对应、性能保真及工程任务价值 |

相关方法基础按既定文献键引用：[I04–I06] 支撑面式设计几何、几何关系及空间识别；[I08, I10] 支撑热工边界与空间表示；[I11–I14] 支撑几何知识推导、显式工程知识及工程计算；[I03, I15, I16] 支撑模型粒度与性能评价。原论文全文：[arXiv v2](https://arxiv.org/html/2601.16813v2)；正式版本：[DOI](https://doi.org/10.1016/j.aei.2026.104824)。期刊研究定位参考 [AEI Aims & Scope](https://www.sciencedirect.com/journal/advanced-engineering-informatics/about/aims-and-scope)。不把这些研究中的算法自动加入 EGKR，引用仅服务于已有方法的研究基础和研究机会。

AEI 风格的关键是工程知识的获取、形式化、使用与验证。对应关系为：多源候选（knowledge acquisition）；候选证据、断言及对象关系（knowledge formalization）；证据解释和空间假设评价（computational reasoning）；RDF 查询和模型装配（knowledge utilization）；结构、知识与热需求实验（engineering validation）。具体算法、数学公式与图谱应说明工程含义及计算作用。

### 方法创新与基础技术的分工

| 层次 | 实际技术 | 写作定位 |
| --- | --- | --- |
| 基础计算 | 几何规范化、初始 CCR、布尔运算、Logistic 模型、RDF、EnergyPlus | 支撑实现，交代必要计算和引用 |
| 核心机制 1 | 多来源候选节点化及来源统一记录 | 信息获取 |
| 核心机制 2 | 跨水平表达条件训练的证据解释 | 实际恢复优势的重要来源 |
| 核心机制 3 | 墙体选择与原子空间单元连通分区的耦合、联合假设评价 | 工程结构形成 |
| 核心机制 4 | 以墙体存在断言为中心的 A/B/C 知识组织 | 工程知识形式化与可查询性 |
| 核心机制 5 | 规范共享界面及真实关系驱动的 BEM 装配 | 工程知识的实际计算使用 |
| 工程评价 | 共同参考区域、多尺度热需求、任务充分性 | 恢复知识的工程价值与信息需求 |

三项贡献不变。方法创新主体是前述五项机制之间的连续计算联系，尤其是表示条件适配、结构与空间耦合、恢复知识的真实身份及角色表达和基于工程关系的转换。普通分类器、RDF 格式、求解器本身不单独作为创新声明；同样，任务充分性是完整框架的工程价值评价环节。

**技术依据：** 以下公式根据 `research/final-consolidation` 的实际启用代码和冻结配置学术化整理。数学符号用于论文解释，不要求在程序中同名出现。具体数值容差、训练及运行设置以冻结文件为准；正式正文写作前需核对所选版本、字段定义和单位。此次未重跑原算法和 EnergyPlus。

---

## 3.1. Overall framework and problem formulation

**本节任务：** 定义工程信息恢复对象、统一符号、方法输入输出及三阶段计算框架。以真实计算关系承接 Introduction P2–P6。

### Paragraph 1 — Engineering problem formulation

从不完整设计观测与工程分析所需空间知识之间的信息缺口出发，定义本文实际处理的输入。观测 $O$ 为以平面墙及水平楼板为主、楼层和基本空间域可识别、具备可利用外围护的单表面 B-rep 设计几何。现有物理面、洞及开口来自实际观测，缺失内部结构通过候选恢复；材料、运行制度、天气和理想负荷等热工设置记为 $\theta$，由工程分析条件提供。参考几何和参考性能用于训练标签或实验评价。正文集中在此定义工程对象，不重复讨论与研究目标无关的输入形式。

输出为恢复后的物理墙体及建筑空间、邻接关系、知识断言及工程对象、规范化热区、工程边界、可执行 BEM 及其性能评价结果。

### Paragraph 2 — Engineering knowledge reconstruction objects

首先明确贯穿后续章节的对象和基本符号，避免候选、真实恢复墙、空间、工程边界混用。

| 符号 | 工程对象与定义 |
| --- | --- |
| $O$, $O_l$ | 建筑观测及楼层 $l$ 的观测；包含实际几何面和开口 |
| $\Omega_l$ | 楼层 $l$ 的可利用平面空间域 |
| $\mathcal N(l)$ | 相邻观测楼层集合 |
| $\mathcal S$ | 多源候选来源类型集合 |
| $\mathcal C_l$, $c_i$ | 楼层统一候选集合及候选墙体片段 |
| $\mathbf f_i$, $p_i$ | 实际证据特征向量及候选支持评分 |
| $\mathcal A_l$, $G_l^A$ | 原子空间单元及其共享边界图 |
| $S$, $P_l(S)$ | 当前选中候选集合及由其确定的空间分区 |
| $\mathcal P^A$, $\mathcal P^T$ | 建筑空间及规范化热工空间集合 |
| $\alpha_i$, $\mathcal G$ | 墙体存在断言及 RDF 知识表示 |
| $I$, $B$, $Z$ | 共享工程界面、有向工程边界及热区 |
| $M_{\mathrm{BEM}}$, $\tau$ | 工程分析模型及特定性能任务 |

统一区分四类空间对象：初始 CCR 空间为候选与可靠性特征提供上下文；原子空间单元为多个假设提供共同计算内核；重建建筑空间由墙体选择确定；规范热工空间用于后续一致边界构造。建筑空间与热工空间分别保存。

### Paragraph 3 — Overall computational framework

按真实计算依赖解释三阶段，而非将几何、分类、图谱和模拟作为彼此独立的工具。统一候选和证据评分进入结构与空间假设评价；结构结果形成断言、决策记录和验证信息；空间规范化及界面构造进一步实例化工程对象及依赖；通过实际知识回读生成 BEM，最终进行多尺度评价。

### Paragraph 4 — Input–output dependencies

真实计算链（框架图与伪代码应遵守此顺序）：

```text
Input building observations
  → Geometry normalization
  → Evidence-supported envelope completion and initial CCR spaces
  → Multi-source candidate generation and noding
  → Representation-aware evidence scoring
  → Atomic spatial arrangement and bounded structural hypothesis evaluation
  → Reconstructed physical faces and architectural spaces
  → Actual decision records and post-reconstruction geometric verification (A/B)
  → Canonical thermal spaces and shared engineering interfaces
  → Engineering entities and dependencies (C)
  → RDF-based engineering view / model readback
  → Executable EnergyPlus BEM
  → Multi-scale performance and task assessment
```

3.5 介绍统一知识模式及 A/B/C 角色；3.6 介绍计算中如何构造并实例化 C 层工程对象，再进行工程回读。B 层几何验证在结构选择后发生；3.4 中真实几何反馈则参与结构选择。不要在总体框架中把二者混为一条反馈回路。任务评价使用生成后的 BEM 及参考输出，不作为冻结结构推断的停止信号。

**Fig. 2. Overall framework of evidence-grounded engineering knowledge reconstruction.**

**对应贡献及实验：** Contributions 1–3；Exp. 1–8。代码入口：[`src/fur_final/structural.py`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/src/fur_final/structural.py)、[`src/fur_final/knowledge.py`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/src/fur_final/knowledge.py)、`scripts/final_consolidation/core.py`、`energy.py`。全文框架应以 Integrated-EGKR 实际执行为准，历史测量复用及冻结等价性在 4.3 说明。

---

## 3.2. Multi-source engineering information discovery

**对应 Contribution 1。核心机制一：多源工程信息的统一候选表示。**

**研究思想：** 同一潜在工程结构可以在多个几何载体中保留线索，例如水平面接缝、墙体连续性及邻层布局。通过统一的几何候选对象保留来源关联，为后续多源证据解释建立共同基础。这一节是 Introduction P3 的具体计算实现。

### Paragraph 1 — Distributed geometric information carriers

根据实际代码介绍六种候选来源，说明各自利用何种观测、提供何种潜在结构线索。引用 [I04–I06, I11] 作为几何关系和空间识别、知识推导的基础。

| 来源（论文用名） | 实际来源键 | 工程信息及计算方式 |
| --- | --- | --- |
| Horizontal surfaces | `v1_horizontal` | 继承已有水平分片相关候选生成；水平面边界及接缝提供潜在墙位置 |
| Wall continuation | `wall_extension` | 已有墙体端点及方向支持的延伸候选 |
| Collinear gaps | `collinear_gap` | 共线墙体之间的缺失连接 |
| Cross-storey configurations | `adjacent_storey` | 上下相邻观测层的墙线投影到当前目标层 |
| Opening associations | `opening_host` | 开口/玻璃面位置支持潜在宿主墙 |
| Initial spatial boundaries | `initial_ccr` | 初始 CCR 空间边界提供潜在分隔信息 |

这六种是候选来源，3.3 中证据特征组按实际特征含义组织，3.5 中后验验证的五个 family 也是另一套语义角色；保持其各自的实际定义。多个来源可以支持同一候选。

### Paragraph 2 — Normalization and spatial domain construction

介绍生成候选所需的共同几何基础。实际结构入口先执行 V3 规范化，更新墙面、洞口位置和法向（`normalize()`），再进入 EvidenceAware 外部恢复与 CCR。规范化参数在冻结代码中给出（当前 `normalize` 默认 tolerance = 0.65 m，正文按 `snap_geometry` 的实际行为说明，不能将其直接等同于所有几何比较的容差）。

楼层域由同层下、上水平面并集的交集定义，可写作：

$$
\Omega_l=U_l^-\cap U_l^+,
\qquad U_l^\pm=\bigcup_{f\in H_l^\pm}\operatorname{proj}_{xy}(f).
$$

$H_l^\pm$ 为按相应标高获取的水平面集合，保留多边形洞；程序使用 0.025 m 标高匹配容差、面积条件并记录上下覆盖差异。观测墙线形成楼层内部结构网络。

EvidenceAware 外围护候选利用观测端点、开口或邻层支持进行筛选（实际规则为至少一个端点受支持，或 opening coverage ≥ 0.5，或 adjacent coverage ≥ 0.5），随后以处理后的几何重新生成初始 CCR 空间及最终候选。该步骤提供恢复计算所需的合理外围护上下文；它不是本文独立的普遍外围护重建主张。原作者 CCR 是已有空间生成基础，最终原子单元恢复将进一步利用潜在内部结构证据。

### Paragraph 3 — Source-specific information extraction

用统一的候选生成算子分别表达各来源。每一来源先生成原始候选，再裁剪至实际楼层域、扣除已观测墙线，过滤过短片段和基本外围边界候选。相邻楼层信息通过其墙线在共同平面坐标中的对应提供结构候选，同时保留实际楼层范围。

令 $W_l^{obs}$ 为处理后已存在的墙线网络，$\Phi_s$ 为来源 $s$ 的候选构建算子，概念化表达为：

$$
\mathcal C_l^{raw}=\bigcup_{s\in\mathcal S}
\operatorname{Clip}_{\Omega_l,W_l^{obs}}
\bigl(\Phi_s(O_l,O_{\mathcal N(l)})\bigr).
$$

其中 $\operatorname{Clip}$ 概括实际裁剪、差集及筛选操作，六个具体算子以 `generate()` 及其调用函数为依据。正式稿给出关键几何规则和来源定义即可；常规布尔运算无需重复介绍数学基础。

### Paragraph 4 — Unified candidate construction

对不同来源原始线段计算并集、交点及端点节点化，形成统一几何片段，并按几何重叠核查保留每个片段的所有来源类别。

$$
\mathcal C_l=\operatorname{Node}(\mathcal C_l^{raw}),\qquad
c_i=(g_i,z_i^-,z_i^+,\mathcal S_i).
$$

其中 $g_i$ 为候选平面线段、$z_i^-,z_i^+$ 为楼层上下标高、$\mathcal S_i\subseteq\mathcal S$ 为该候选的实际来源集合。候选长度 $L_i=|g_i|$，对应候选面面积为 $A_i=L_i(z_i^+-z_i^-)$. 代码记录候选 ID、端点、层高、来源、初始空间身份及特征。节点化后的有效片段阈值为 >0.04 m；来源归属通过对片段的覆盖 >0.98（相应匹配容差 1e-5 m）确定。候选生成阶段、一般证据覆盖和工程界面阶段使用各自实际容差。

候选来源之间不是互斥分类。相同位置的多来源证据通过同一对象关联，后续统一评分，而不是将多个来源重复计算为多面物理墙。

### Paragraph 5 — Engineering interpretation of candidate availability

本节末尾解释统一候选空间如何利用信息的分布性：当某个几何载体的表达变化时，其他载体仍可能提供相应位置的结构候选。候选覆盖的实际评估在 Exp. 1，跨层观测的实际替代作用在 Exp. 2，候选如何成为恢复结构在 Exp. 3。

写作中区分 **candidate availability（潜在信息位置可获得）** 与 **realized recovery（实际选中且形成恢复结构）**，自然引出 3.3 的证据解释。

**Fig. 3. Multi-source engineering information discovery and representation-aware evidence interpretation.**

**对应实验：** Exp. 1（Fig. 9，来源覆盖、独占覆盖、来源重叠）；Exp. 2（Fig. 10–11，历史 X2 R1–R4 实际观测干预）；Exp. 3（Fig. 12–16，实际恢复与机制验证）。代表性已有证据：严重内部缺失 H3 下水平来源覆盖 0、邻层来源 88.948%、全部来源 91.541%，邻层独占覆盖 61.104%；X2 R3−R4 的实际目标层覆盖及恢复增量分别 0.53703、0.53104。V4 全楼候选统计与 X2 目标层结果分别报告。

**主要实现：** [`src/fur_v3/candidates.py`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/src/fur_v3/candidates.py)、`src/fur_v4/exterior.py`、`src/fur_v2/m2_recovery`、`src/fur_v4/recoverability.py`（参考型评价，非推断入口）。

---

## 3.3. Representation-aware engineering evidence interpretation

**对应 Contribution 1。核心机制二：考虑几何表达差异的工程证据解释。**

**研究思想：** 当同一物理域的水平面表达发生变化时，候选所具有的证据组合及支持程度也会变化。利用跨表达条件训练的统一证据模型，使剩余工程证据参与对潜在结构的解释。这是实际 H3 恢复优势的重要来源，应在方法中给予独立篇幅。

### Paragraph 1 — Geometric representation and evidence variability

利用同一楼层真实水平覆盖、不同分片表达的例子，解释水平接缝的保留与合并如何改变局部结构证据。由此引出统一多源证据描述以及在多种水平表达条件下训练同一评分模型的思想。H0–H3 的具体干预在 4.2 统一定义。推断时直接根据观测计算证据，不依赖 H 条件标签，也不进行测试时重训练。

### Paragraph 2 — Geometric evidence descriptors

正式定义实际 14 维特征，按工程含义归组。所有特征由候选、楼层上下文和初始空间计算。令 $\rho_\delta(g,W)$ 表示线段 $g$ 与几何网络 $W$ 的缓冲覆盖比例：

$$
\rho_\delta(g,W)=\min\left(1,\frac{|g\cap\operatorname{buffer}_\delta(W)|}{\max(|g|,\epsilon)}\right).
$$

空网络时取零。`coverage()` 默认 $\delta=0.025$ m（平端缓冲）；其他具体判断采用实际传入参数。设 $W_l$ 为本层墙网，$W_N$ 为邻层墙线并集，$H_l^-,H_l^+$ 的边界并集为 $L_l^-,L_l^+$，$W_o$ 为开口墙线，$W_{CCR}$ 为本层初始空间边界并集，$\mathcal P_i^0$ 为包含候选中点的初始空间集合，$\mathbf d_i$ 为候选单位方向。

**Table 1. Definition and engineering interpretation of multi-source evidence descriptors.**（V4 候选编号。）

| 特征组 | 实际特征 | 计算定义 / 工程含义 |
| --- | --- | --- |
| Horizontal evidence | `floor_seam` | $\rho(g_i,L_l^-)$，下水平面边界支持 |
| Horizontal evidence | `ceiling_seam` | $\rho(g_i,L_l^+)$，上水平面边界支持 |
| Horizontal evidence | `dual_seam` | 前两者最小值，双侧水平边界同时支持 |
| Geometric connectivity | `endpoint_support` | 两端中距已有墙线或域边界 <0.03 m 的端点比例 |
| Geometric connectivity | `continuation` | 满足近共线方向（绝对点积 >0.999）且距候选 <0.03 m 的观测墙，取 $\min(1,L_w/L_i)$ 的最大值；无则 0 |
| Cross-storey evidence | `repetition` | $\rho(g_i,W_N)$，邻层墙网对候选的对应覆盖 |
| Cross-storey evidence | `layout_similarity` | $[\rho(W_l,W_N)+\rho(W_N,W_l)]/2$，本层与邻层布局的双向线网覆盖；无邻层时 0 |
| Element association | `opening_support` | $\rho(g_i,W_o)$，开口对潜在宿主的支持 |
| Spatial evidence | `ccr_boundary` | $\rho(g_i,W_{CCR})$，初始空间边界支持 |
| Spatial evidence | `ccr_reliability` | 在 $\mathcal P_i^0$ 中取初始空间边界被观测墙覆盖的最大比例；无对应空间时 0 |
| Spatial evidence | `potential_split` | 至少一个相关初始空间中，候选两端靠近其边界（<0.03 m）且候选与原边界覆盖 <0.1 时为 1，否则 0 |
| Geometric attributes | `log_length` | $\log(1+L_i)$，候选尺度 |
| Geometric attributes | `relative_length` | $L_i/\max(\sqrt{\lvert\Omega_l\rvert},1)$，相对楼层域尺度 |
| Geometric attributes | `axis_alignment` | $\max(\lvert d_{ix}\rvert,\lvert d_{iy}\rvert)$，相对于平面坐标轴的方向对齐程度 |

正式写作说明：`floor_seam` 和 `ceiling_seam` 实际按楼层上下标高的水平多边形边界并集计算，名称是几何特征代理；不要将它们重新定义成只包含严格验证的物理分片接缝。`layout_similarity` 使用整体墙网覆盖，与 3.5 B 层排除目标片段后的局部适用性验证不同。实际特征顺序由冻结 `FEATURES` 及模型文件确定，论文表按工程含义分组可重排。

### Paragraph 3 — Representation-adapted evidence learning

介绍训练样本构造、参考标签、建筑级划分、面积权重、标准化和模型选择。实际训练在 `scripts/v4/train.py` 完成，冻结模型见 `configs/v4/models/Horizontal-Robust.json`。

- 用候选线段与完整参考墙的对应覆盖构造训练标签，覆盖 ≥0.9 为正类、≤0.1 为负类，中间样本不进入该训练；实际 `labels()` 使用相应楼层高度及 0.03 m 覆盖容差。参考只用于训练标签及实验评价。
- 在开发建筑的 H0–H3 实际水平表达条件训练；建筑划分保持一致，所有同一建筑的条件归属同一划分。
- 候选面积为 $A_i=L_i(z_i^+-z_i^-)$. 每栋建筑内部按候选面积归一化，再按训练记录数统一缩放，以避免候选碎片数量主导训练。设 $\mathcal I_b$ 是建筑 $b$ 的训练候选记录，权重可写成 $w_i\propto A_i/\sum_{j\in\mathcal I_b}A_j$，实际代码使权重和等于训练记录数。StandardScaler 与 Logistic 模型拟合均采用该权重。
- 验证阶段比较既定正则化与阈值配置，以先按条件、再按建筑等权的候选面积 F1 为主选择指标，其余选择规则见冻结记录。当前使用 Horizontal-Robust。

| 冻结配置项 | 实际值 |
| --- | --- |
| 特征数量 | 14 |
| 开发建筑 | 44 |
| 验证建筑 | 13 |
| 训练候选记录 | 25,676 |
| 验证候选记录 | 11,482 |
| 训练水平表达条件 | H0、H1、H2、H3 |
| 评分模型 | Standardized logistic regression |
| 正则化 C | 3.0 |
| 验证选定的直接分类阈值 | 0.5 |
| 验证选择目标 | Condition/building-macro candidate-area F1 |

训练条件、模型配置及候选分母在 4.1–4.3 集中核对。25,676 和 11,482 是实际候选训练及验证记录，并非独立建筑。该机制的创新在于工程证据形式化和对不同表达条件的训练适配。

### Paragraph 4 — Evidence scoring

用实际训练均值和尺度进行标准化，然后计算冻结支持评分。避免符号 $\sigma$ 同时代表标准差与 Sigmoid，建议使用 $\mathbf s$ 表示特征尺度。

$$
\widetilde{\mathbf f}_i=\frac{\mathbf f_i-\boldsymbol\mu}{\mathbf s},
\qquad p_i=\operatorname{sigmoid}\bigl(\operatorname{clip}(\mathbf w^\mathsf T\widetilde{\mathbf f}_i+b,-30,30)\bigr).
$$

其中 $\boldsymbol\mu,\mathbf s,\mathbf w,b$ 由冻结模型提供。$p_i$ 为候选的统计支持评分，随后进入真实结构假设评价。此处不把该数值解释为独立测量的物理真值确定度。

### Paragraph 5 — Structural hypothesis input

将候选几何、来源集合、特征向量和支持评分共同传入结构—空间联合推断。验证选定的 0.5 是直接判别配置中的阈值，完整 EGKR 最终选择由 3.4 的联合假设计算决定。其初始假设包含多个不同阈值的候选集合，最终选择与简单逐候选阈值规则不同。

**对应方法图：Fig. 3**（与 3.2 共用）。**对应实验：** Exp. 3 机制对照 / Fig. 15–16 / Table 8，历史 H3 下 Frozen Classifier-Cell 0.79160 → V4-Classifier-Cell 0.96972 → GEKR-Adapted 0.97218；这些是相同严重缺失子集的 V4 机制结果。不同协议的新 Paper-RAEK（0.6 阈值）用于补充机制诊断，不能代替最终模型配置。Exp. 1–2 为证据来源设计提供前置验证。

**实现依据：** [`scripts/v4/train.py`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/scripts/v4/train.py)、[`configs/v4/models/Horizontal-Robust.json`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/configs/v4/models/Horizontal-Robust.json)、`src/fur_v3/evidence.py`、`src/fur_v4/evidence.py`、`src/fur_v4/recoverability.py`、`reports/v4/EXPERIMENT_REPORT_V4.md`。

---

## 3.4. Evidence-grounded structural and spatial reconstruction

**对应 Contribution 2。核心机制三：墙体假设与原子空间单元的联合计算。**

**研究思想：** Local evidence is interpreted in the context of spatial organization. 单个候选墙体具有工程支持，并不自动形成完整的空间分隔；多个候选可能共同闭合空间，或某些候选两侧仍可绕行连通。因此，利用统一原子空间内核将局部墙体支持转化为整体空间组织。方法特色是实际的结构—空间计算耦合。

### Paragraph 1 — Atomic spatial arrangement

介绍楼层域 $\Omega_l$、已存在墙线、全部候选线及辅助延伸线构成统一二维线网；通过平面多边形化得到原子空间单元。实际 `build()` 使用 1e-5 m 网格精度；通过延伸有限墙线与候选线并裁剪到楼层域形成辅助排列边。保留实际几何域内有效单元及其面积、周长、初始空间归属和闭合候选组合。

$$
\mathcal A_l=\{a_1,\ldots,a_{n_l}\},\quad
G_l^A=(\mathcal A_l,\mathcal E_l).
$$

共享边界图的边 $e\in\mathcal E_l$ 保存实际单元对、共享线段和长度 $\ell_e$、已观测墙支持标志 $o_e$、候选身份集合 $C_e$，并区分 observed / candidate / auxiliary。实际实现按共享边界片段的线覆盖识别相应候选及已有墙；辅助边仅参与计算排列，不自行生成物理墙。所有假设在共同原子空间上评价。

### Paragraph 2 — Structural–spatial coupling

定义任一选择集合 $S\subseteq\mathcal C_l$ 对单元连通性的作用。观测墙或选中的候选墙可以阻断相应共享边界，其他共享边界允许合并。

$$
\mathcal E_{\mathrm{blocked}}(S)=\{e\in\mathcal E_l:o_e=1\ \lor\ C_e\cap S\neq\varnothing\},
$$
$$
P_l(S)=\operatorname{CC}\left(\mathcal A_l,\mathcal E_l\setminus\mathcal E_{\mathrm{blocked}}(S)\right).
$$

`partition()` 使用并查集获得连通分量并计算相应空间面积、周长、候选实际分隔长度、未形成分隔的选中边、辅助切割长度及初始空间保持评价。对每个连通分量进行原子多边形并集形成建筑空间。相同候选可以构成不同组合，共同决定最终空间组织。已接受但可绕行的候选片段与真正分隔两个空间的候选片段有不同工程含义。

### Paragraph 3 — Engineering hypothesis evaluation

按实际 `optimize()` 的计算组成介绍联合目标，而不是重新设计目标函数。对每个候选，证据代价使用评分对数优势并按实际长度加权：

$$
J_{\mathrm{ev}}(S)=\sum_{i\in S}\log\frac{\max(1-p_i,10^{-9})}{\max(p_i,10^{-9})}\min(3,\sqrt{L_i}).
$$

设候选假设形成的空间 $k$ 的面积为 $A_k$、周长为 $P_k$，则代码中的空间形状基础代价为：

$$
J_{\mathrm{part}}(S)=\sum_k\max(0,1-A_k)+0.01\sum_k\max\left(0,\frac{P_k^2}{4\pi\max(A_k,10^{-6})}-12\right).
$$

工程几何代价为 $J_{\mathrm{eng}}=0.15L_{\mathrm{dangling}}+10L_{\mathrm{aux}}$；前者为被选候选阻断边界但单元仍连通的长度，后者为实际不同空间之间未受观测或选中候选支持的辅助边界长度（按程序计算）。已有空间保持代价可概括为：

$$
J_{\mathrm{pres}}(S)=\sum_{r\in\mathcal P^0}\eta_r\max(0,n_r(S)-1),
$$

其中 $\eta_r$ 为初始 CCR 空间边界的观测可靠性，$n_r(S)$ 为该初始空间内原子单元所对应的不同恢复分区数。修改代价为 $J_{\mathrm{mod}}=\sum_{i\in S} L_i$。

综合目标：

$$
\begin{aligned}
J(S)={}&J_{\mathrm{ev}}(S)+\lambda_p J_{\mathrm{part}}(S)+\lambda_e J_{\mathrm{eng}}(S)\\
&+\lambda_r J_{\mathrm{pres}}(S)+\lambda_m J_{\mathrm{mod}}(S).
\end{aligned}
$$

| 实际冻结权重（V3 联合引擎） | 值 |
| --- | ---: |
| $\lambda_p$ partition | 2.0 |
| $\lambda_e$ engineering | 2.0 |
| $\lambda_r$ preservation | 0.5 |
| $\lambda_m$ modification | 0.04 |
| $\lambda_f$ feedback | 3.0 |

这些项是实际工程计算定义，不是新引入的物理规律。公式中的单位、几何精度和数值常量与冻结代码一致；正式论文可把分项定义与参数放入方法表/补充材料。最终 V4 的额外两个重评分项（`nonseparating_weight`, `preservation_weight`）均取零，不能与上面实际启用的 V3 工程与保持权重混淆；实际保留的是原有联合目标、反馈和选择规则。

### Paragraph 4 — Bounded hypothesis search

介绍结构假设生成及有限计算过程。初始候选选择包括空集、全集和评分阈值 0.35、0.5、0.65、0.8 对应的集合；从闭合候选组合与局部候选增删产生新假设。候选数 ≤7 时尝试枚举，仍遵守实际评价预算；其他情形采用有界搜索，从当前排名靠前的候选组合进行闭合组增删和单候选翻转。候选遍历优先考虑接近 0.5 的评分。所有已评价集合通过键去重。

| 搜索参数 | 实际冻结值 |
| --- | ---: |
| `hypothesis_budget_per_storey` | 192 |
| `beam_width` | 6 |
| `search_rounds` | 3 |
| `near_tie_energy` | 0.15 |
| 工程反馈评价的前序候选假设数 | 至多 6 |

正式图或算法伪代码重点展示“候选集合—分区—评价—新假设”，说明局部结构组合如何影响工程空间，不将有限搜索写成全局最优求解。

### Paragraph 5 — Engineering geometric feedback

在前序候选假设池中构造实际空间边界，进一步检查开口宿主、过小空间以及未实现分隔的候选长度。实际反馈项为：

$$
F(S)=\lambda_f\left(N_{\mathrm{unhosted}}+N_{\mathrm{tiny}}+0.1L_{\mathrm{redundant}}\right),
\qquad J'(S)=J(S)+F(S).
$$

其中未获得空间边界覆盖（coverage <0.9）的开口计数为 $N_{\mathrm{unhosted}}$，面积 <1 m² 的空间计数为 $N_{\mathrm{tiny}}$，$L_{\mathrm{redundant}}$ 为选中候选长度减去实际分隔长度的非负部分之和。实际在原 top-six 反馈池上计算，再对近似并列集合（与最小更新代价差 ≤0.15）优先选择较短的新增墙总长度，并按实际代价与候选 ID 排序决胜。

强调此阶段反馈发生于结构选择过程中，和 3.5 的几何验证有不同计算角色。最终方法没有根据后续 EnergyPlus 热需求重调结构规则。

### Paragraph 6 — Reconstructed physical and spatial entities

将选中候选转换为真实物理面（对应 `v3_candidate_<id>`），结合最终连通分区生成建筑空间与建筑邻接。初始 CCR 空间、原子计算单元、最终建筑空间、规范热工空间各自保留其实际语义和几何身份。结构输出成为下一节知识断言及工程模型构造的输入。

**Fig. 4. Structural hypothesis evaluation and atomic-cell-based spatial reconstruction.**

**对应实验：** Exp. 3，Fig. 12–16 / Table 7–8。代表性真实结果：严重内部缺失 H3 中 EGKR Space F1 0.97218、Adjacency F1 0.93842、Missing-wall recall 0.91794。机制对照应保留 `Classifier-Cell`、`V4-Classifier-Cell` 与 `GEKR-Adapted`，将评分适配与联合计算的实际作用分开。V4 共有 328 条历史配对条件、12 栋建筑的综合统计中 GEKR-Adapted 相对 V4-Classifier-Cell 的建筑平均 Space F1 差为 0.00364（已有描述性 95% bootstrap 区间 0.00211–0.00513），可作为联合机制辅助证据。原 C1 的 46 输入是另一个核心子集，区间不跨协议挪用。展示完整输入保护、典型真实恢复和邻接；选定零新增权重的重评分不另作创新。

**实现依据：** [`src/fur_v3/spatial_hypotheses.py`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/src/fur_v3/spatial_hypotheses.py)、[`src/fur_v3/joint_reconstruction.py`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/src/fur_v3/joint_reconstruction.py)、`src/fur_v3/pipeline.py`、`src/fur_v4/reasoning.py`、`configs/v3/protocol.json`、`configs/v4/reasoning_selection.json`。

---
## 3.5. Role-aware engineering knowledge representation

**对应 Contribution 2。核心机制四：具有明确决策、验证与工程依赖角色的工程知识形式化。**

**研究思想：** 将恢复结构组织为可识别、可查询、可核验并具有工程计算用途的知识对象。在同一表示中区分恢复结果的形成依据、进一步观测验证和工程依赖。该节直接落实 Introduction P4；相关基础见 [I04, I11–I14]。重点不是构建更大的图，而是建立具有实际工程含义的身份、状态和关系。

### Paragraph 1 — Engineering knowledge assertion model

以实际 `WallExistenceAssertion` 为恢复知识的中心对象。候选墙线对应具有几何位置、楼层与候选来源的潜在结构；断言记录其当前计算状态，并在被选中时关联生成的物理面。可以将其学术化表达为：

$$
\alpha_i=(\iota_i,g_i,d_i,\mathcal E_i^A,\mathcal E_i^B,\mathcal D_i^C),
$$

其中 $\iota_i$ 为断言身份，$g_i$ 为关联几何，$d_i$ 为当前状态，$\mathcal E_i^A$、$\mathcal E_i^B$ 分别为实际决策记录及可用的后验验证信息，$\mathcal D_i^C$ 为相关工程依赖。$\alpha_i$ 是对真实图结构的形式化概括，并非额外虚构的程序对象；B 层可能尚未查询。

所有候选均保存断言，实际选中为 `AcceptedForReconstruction`（状态 Supported），未选中为 `Unresolved`。恢复断言表达当前模型中的工程结构判断，通过独立的物理面实体与几何模型关联；接受状态不等同于独立实测物理真值，未解决状态不等同于确定不存在墙。这一状态定义在此集中说明，正文后续可直接使用准确术语。

### Paragraph 2 — Representation of actual decision evidence (A)

A 类（Actual decision evidence）保存实际冻结恢复中用于计算的候选来源族、14 维特征、支持评分、选择结果及观测输入身份。`actual:<key>` 对应决策记录，墙体断言通过 `usedByDecision` 与该记录建立真实关系，同时保留 `dependsOn`；记录依赖实际输入 `Observation`。候选 key 根据楼层标高和排序后的端点计算几何摘要。

原始冻结过程并未持久化所有特征与精确观测对象之间的逐条身份关联，因此保存的 `exactOriginalObservationAssociation` 为 Unknown，同时可以访问原实际特征及来源族。该安排明确区分可追溯的真实决策记录与后来形成的对象级验证信息。

### Paragraph 3 — Observation-grounded evidence verification (B)

B 类（Geometric evidence validation）在结构恢复后，利用当前观测对候选断言查询进一步的几何支持或冲突，建立具有实际来源、几何支持范围、适用条件、支持强度和验证状态的证据记录。所有选中候选与固定前三个未选中候选进入该验证查询（其余候选仍保留 A 及当前状态）。

| 后验验证类型 | 实际计算思想 | 工程含义 |
| --- | --- | --- |
| `horizontal` | 同标高、不同且非重叠水平面间的真实共享接缝，排除外围域边界 | 检查水平分片对潜在结构的支持 |
| `connection` | 实际同层墙端点连接及共线方向，按观测锚点与候选长度关系计算支持程度 | 评价结构延续信息 |
| `cross` | 相邻层墙对应、候选邻域内排除目标片段后的上下文相似性 | 检查跨层信息的适用性 |
| `opening` | 开口位置及潜在宿主支持 | 核查构件关联 |
| `conflict` | 根据实际观测几何及代码定义形成冲突记录 | 记录相应验证中的反向证据 |

选择一个真实跨层验证案例说明实际计算过程。对于候选 $g_i$，代码定义局部搜索域 $D_i$（候选缓冲半径为 $\max(3,0.3\sqrt{|\Omega_l|})$ m），将候选自身的 0.10 m 缓冲范围排除后，取得目标层与相邻层的局部墙网 $W_l^*,W_{l'}^*$。在两个局部上下文长度均 >0.5 m 时计算：

$$
\eta_{i,l'}=\frac{\rho(W_l^*,W_{l'}^*)+\rho(W_{l'}^*,W_l^*)}{2}.
$$

实际相邻楼层判定及覆盖容差按 `EvidenceContext.evidence()`；跨层适用条件为 $\eta_{i,l'}\geq0.5$。候选与邻层墙的重叠支持线、真实来源对象及适用性条件一起进入验证记录。这里的局部相似性与 3.3 的原始整体 `layout_similarity` 特征各自具有明确作用。

可将每条 B 记录概括为 $e=(s,g_e,O_e,\mathrm{origin},r,q,\pi)$，其中 $s$ 为验证族、$g_e$ 为支持几何、$O_e$ 为观测身份集合、$r$ 为几何支持程度、$q$ 为适用条件、$\pi$ 为支持/冲突极性。真实关系包括 `validatedBy`、`derivedFrom`、`sharesOriginWith`、`applicableWhen`、`verifiedBy`、`supports` 和 `contradicts`。具体条件、可靠度计算及观察来源按实际记录展示。B 层提供进一步可查验的工程证据，而实际选择已由 3.4 完成。

### Paragraph 4 — Engineering dependency representation (C)

C 类（Engineering dependencies）组织恢复结构与建筑空间、热区、共享工程界面及性能任务之间的计算关系。选中候选关联真实物理面；根据同层位置及建筑空间边界与该候选缓冲区域的实际相交长度（当前代码 >0.02 m）建立 `architectural space → wall assertion / physical face` 关系。规范化热区与建筑空间按体积重叠建立映射：

$$
V_{za}^{AT}=|P_z^T\cap P_a^A|\max\left(0,\min(z_z^+,z_a^+)-\max(z_z^-,z_a^-)\right).
$$

这里 $P$ 表示对应平面多边形，标高范围表示其竖向空间。实际 $V_{za}^{AT}>10^{-6}$ m³ 时记录热区到建筑空间的 `dependsOn` 及重叠体积。建筑空间、规范化热区保持各自的工程身份。该映射用于知识依赖；3.7 的预测—参考区域映射是另外一个性能评价过程。

工程边界与其空间、共享界面通过真实关系连接；窗口与宿主边界建立对应；年度 heating/cooling 任务关联各工程空间，并可追踪到建筑空间及恢复断言。C 层表明计算对象与结构知识之间的明确依赖，并不将依赖路径本身解释为特定构件的热敏感性。共享界面的实例化过程见 3.6。

### Paragraph 5 — Unified semantic and geometric representation

将 A、B、C 组织为统一知识模式及工程实体。采用 RDF 保存对象身份、类别、状态、属性和谓词；通过 `geometryRef`、`geometryVersion` 关联几何数据注册表。实际几何注册以内容 SHA256 形成版本标识，RDF 保存所指几何记录的身份和版本；JSON 几何与 RDF 是关联的计算表示。不能把仅存在于几何注册表的顶点宣称为直接存入 RDF 的逐顶点三元组。

| 信息角色 | 工程问题 | 实际计算用途 |
| --- | --- | --- |
| A — Decision evidence | 恢复结果如何形成？ | 访问实际决策特征、来源族、评分及选中状态 |
| B — Geometric validation | 哪些观测可进一步核验？ | 查验几何来源、适用性、支持和冲突 |
| C — Engineering dependency | 恢复知识关联哪些工程计算对象？ | 访问空间、边界、共享界面及任务依赖 |

A 与 B 的关系分离在 `separate_roles()` 中实际完成：把恢复断言指向 B 验证组的 `dependsOn` 改为 `validatedBy`，保留指向 A 决策记录的 `dependsOn`。`dependsOn` 也存在于 B 内部的验证条件/来源等依赖中，不能将所有该谓词概括为 C。正式方法图以真实断言为中心，区分实际决策、验证及工程依赖的关系方向。

**Table 2. Engineering knowledge entities and computational relations.**（与 3.6 共用。）

| 知识对象 / 工程类型 | 实际属性或关系 | 计算用途 |
| --- | --- | --- |
| Observation | `geometryRef`, `geometryVersion`, `derivedFrom` | 记录可访问的实际观测几何、来源 |
| EvidenceAssertion (A) | `frozenFeatures`, `candidateSourceFamilies`, `probability`, `evidenceRole` | 保存真实恢复决策记录 |
| EvidenceAssertion / EvidenceGroup (B) | `applicableWhen`, `supports`, `contradicts`, `verifiedBy`, `derivedFrom` | 表达进一步几何验证及依据 |
| ApplicabilityCondition | `holds`, `criteria`, `dependsOn` | 保存适用性条件和实际观测依赖 |
| EvidenceOrigin / EvidenceValidation | `physicalSourceKey`, `computedFromObservedGeometry` | 保存验证来源和验证记录 |
| WallExistenceAssertion | `existenceState`, `selectedInCurrentModel`, `usedByDecision`, `validatedBy` | 表达候选恢复断言及其状态 |
| Physical face | `engineeringType=Face`, `originalId`, `dependsOn` | 关联实际已恢复或观测物理几何 |
| Building / Storey | `inBuilding` | 组织工程楼层层次 |
| ArchitecturalSpace | `dependsOn`, `boundedByPhysical` | 关联空间及恢复结构 |
| Engineering Space (thermal zone) | `inStorey`, `dependsOn`, `adjacentZone` | 工程空间身份、建筑空间对应及拓扑 |
| SharedInterface | `connects`, `canonical_geometry`（几何记录） | 保存共同规范化界面及空间归属 |
| Boundary | `bounds`, `pairedWith`, `derivedFrom`, `correspondsTo`（实际存在时） | 空间归属、配对、来源及物理几何关联 |
| Window | `hostedBy`, `derivedFrom`（实际存在时） | 确定宿主及对应观测来源 |
| KnowledgeGoal / engineering task | `dependsOn` | 追踪年度热需求任务所关联的工程空间及相关断言 |

表中类型名称按真实 RDF 的基础 `Entity` / `KnowledgeAssertion` / `KnowledgeGoal` 等及 `engineeringType` / `entityType` / `evidenceType` 分层组织；不能把所有表格行都直接标成独立的 RDF class，也不要求每个对象均具有表中全部可选关系。正式制图需以真实 RDF 和 geometry registry 核验对象及关系。

### Paragraph 6 — Knowledge access and verification operations

介绍从角色明确的知识表示中获取实际工程信息的查询机制。可结合一组简短的真实 SPARQL 示例（全文不必逐条列出 URI），并在 Exp. 4 展示真实执行结果。查询分别包括：

| 查询 | 实际关系路径 | 主要用途 |
| --- | --- | --- |
| Q1 | 已选断言 `usedByDecision` → A 记录 | 决策依据访问 |
| Q2 | 建筑空间 `boundedByPhysical` → 物理墙面 | 物理结构关联 |
| Q3 | 工程边界 `bounds` → 空间、`derivedFrom` → 共享界面 | 工程边界及界面追踪 |
| Q4 | 任务 `dependsOn` → 热区 → 建筑空间 → 断言 | 工程任务依赖查询 |

真实工程图中的几何对象可通过身份进一步解析、定位并绘制。查询返回行数是实际执行记录，核心评价是关系的工程意义和计算用途。保守的知识修订/重算实验可在 Discussion 或补充材料提供延伸证据。

**Fig. 5. Role-aware engineering knowledge representation.**

**对应实验：** Exp. 4 / Fig. 17–19 / Table 9（真实对象、A/B/C 及 Q1–Q4）；Exp. 5（工程关系实际使用）。C1 全部 46 个历史输入的结构等价性以及 C2 三栋建筑真实查询构成主要证据。K01–K05 对应图件的重点为真实连通、几何身份对应及角色语义。

**实现依据：** [`src/fur_final/knowledge.py`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/src/fur_final/knowledge.py)、`src/fur_v6/evidence_graph.py`、`src/fur_v6/evidence_semantics.py`、`src/fur_v5_r3/knowledge_graph.py`、[`scripts/final_consolidation/knowledge_checks.py`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/scripts/final_consolidation/knowledge_checks.py)、[`reports/final_consolidation/C2_KNOWLEDGE_AND_TRANSFORMATION.md`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/reports/final_consolidation/C2_KNOWLEDGE_AND_TRANSFORMATION.md)。

---

## 3.6. Canonical engineering interfaces and knowledge-consistent BIM–BEM transformation

**对应 Contribution 3。核心机制五：规范共享工程界面及显式关系驱动的模型装配。**

本轮唯一调整方法小节名称的位置。新增 “Canonical engineering interfaces” 是为准确表达已有工程实现，不增加新的研究模块。工程知识模式见 3.5；本节具体说明如何从重建建筑空间实例化工程对象并形成具有几何和语义一致性的 BEM。[I04, I08, I10, I12, I13] 提供空间边界、工程关系与分析模型生成的相关基础。

### Paragraph 1 — Architectural-to-thermal space representation

明确重建建筑空间 $\mathcal P^A$ 与规范热工空间 $\mathcal P^T$ 的对象区别。由于相邻空间的表达可能包含微小坐标差异、短边或窄连接，直接分别生成边界会产生数值不一致。实际代码采用全体空间共享的坐标规范化映射，保留原建筑空间，构造工程分析表示：

$$
\mathcal P^T=\mathcal R(\mathcal P^A).
$$

`thermal_spaces()` 采用共同 x/y 坐标映射，初始坐标聚类直径容差为 0.02 m；通过受保护坐标和共同单调映射维持窄连接及小空间，进行最多四轮保护检测。代码对塌缩、无效多边形、实质洞口消失等情况明确检查或拒绝。记录面积差、对称差、体积差、Hausdorff 位移、洞口及坐标变化等。由于保护及单调调整也可能移动坐标，不能将 0.02 m 聚类直径直接写成所有空间的最终位移上界。当前方法保持空间 ID，对规范化工程表示的实际变化进行审计；原建筑空间独立保存。

### Paragraph 2 — Canonical shared-interface construction

本节最值得强化的工程机制是：**one numerical interface, two directed boundaries**。由共同几何表示生成共享工程界面，再从同一界面导出归属不同空间的有向边界。

水平界面：对共享标高处下方空间顶面与上方空间底面的多边形计算交集，将共同部分作为双方界面；未被其他空间覆盖的部分按位置形成相应外部边界。竖向界面：针对相应高度区间内全部活跃热区建立共同墙线网络，节点化共享线段并识别实际空间归属，向竖直方向构造工程界面。多边形分解使用实际共用计算过程（正交情形条带、其他适用情形约束三角剖分），并检查面积保持。界面计算与归属同时完成，以建立一致几何基础。

设 $Z_i,Z_j$ 为两个相关工程空间，可用以下概括表示内部界面：

$$
I_{ij}=\operatorname{Interface}(Z_i,Z_j),
$$

其中 $I_{ij}$ 可能对应分解后的多个实际界面片。每一界面片由统一计算产生几何与归属，不对相邻两侧分别独立求取近似多边形。

### Paragraph 3 — Directed engineering boundary generation

从同一个实际共享界面形成具有不同空间归属和相反顶点顺序的两个有向边界：

$$
B_{ij}=\operatorname{Boundary}(I_{ij},Z_i),\qquad B_{ji}=\operatorname{Boundary}(I_{ij},Z_j),
$$

$$
\operatorname{vertices}(B_{ji})=\operatorname{reverse}(\operatorname{vertices}(B_{ij})).
$$

每个边界记录所属热区、边界类型、内外部条件、对应边界身份及共享界面来源。外部或地面边界按实际单侧归属及标高条件构造；界面归属超过两侧时程序拒绝。窗口从现有面与工程边界几何构造，并将其法向与真实宿主边界协调。

工程关系实例化采用实际身份：共享界面基于归属空间及规范几何建立稳定 ID；边界由所属空间及其共享界面身份形成 ID；窗口由宿主边界及顶点几何形成 ID。通过 `derivedFrom`、`bounds`、`pairedWith`、`hostedBy` 等形成明确计算对应。在 3.5 已定义角色及关系模式的基础上，本节生成实际工程对象及 C 层依赖。

### Paragraph 4 — Geometric and semantic consistency checking

将工程模型的几何一致性与语义一致性分开介绍，再说明它们如何共同支撑后续模型生成。实际 `computational_checks()` 对规范化工程空间计算以下项目：

| 几何检查 | 实际条件 |
| --- | --- |
| 内部配对边界 | 互反引用、同一几何反向顶点序列 |
| 最小边长 | ≥0.01 m |
| 闭合面积向量残差 | <1e-6 m² |
| 体积残差 | 绝对值 <1e-5 m³ |
| 表面积残差 | 绝对值 <1e-5 m² |

可形式化为对热区边界面积向量求和及闭合体积、表面积的一致性检验；以实际几何空间的面积、周长及高度计算预期体积/面积。空间重叠、无效面、洞口和窗口宿主由实际流程分别检查。具体数值为当前冻结计算容差，不是行业验收规范。

语义检查采用原工程 KG 的类型与关系约束（包括 SHACL 及附加几何一致性检查），随后真实 RDF 回读与装配程序再次核查关键关系。`bounds` 要求有效且唯一的空间所有者；`hostedBy` 要求有效且唯一的边界宿主；`pairedWith` 对内部边界要求唯一配对及互反，外部边界不能具有内部配对；楼层归属、对应几何等按实际检查。准确区分 `canonical.finish` 中已执行的 SHACL 检查和后续 RDF 装配的关系检查，不声称所有 A/B/C 扩展知识均经过同一完整 SHACL 规则集合验证。

### Paragraph 5 — RDF-based engineering model assembly

说明工程知识实际用于模型生成的过程，而不仅是后续展示。`engineering_view()` 从可用 RDF Entity 提取工程类型、对象身份及几何引用，读取真实谓词及关系属性构造工程视图；`kg_geometry()` 根据实际关系提取工程空间、边界及窗口。若缺少必要归属、宿主或互反配对，转换程序触发实际异常。具体关系的工程作用为：

| 关系 | 主要实际用途 |
| --- | --- |
| `bounds` | 确定 IDF 边界的 Zone_Name |
| `pairedWith` | 确定内部表面相邻对象及互反引用 |
| `hostedBy` | 确定窗口 Building_Surface_Name |
| `derivedFrom` | 保存共享界面或物理几何来源；支持工程追踪 |
| `inStorey`, `inBuilding` | 组织工程空间与楼层层次 |
| `dependsOn` | 知识和工程对象依赖追踪 |

前三种关系是 C2 实际删除—恢复干预中直接参与 BEM 回读的必要关系；其余关系的实际作用依据各自查询或装配代码说明，避免将所有谓词都当成同等性质的 IDF 直接输入。与 3.5 的 Table 2 形成对应。

### Paragraph 6 — Executable BEM generation

介绍最终 EnergyPlus 模型生成。已有热工模板提供材料构造、热区及运行/HVAC 理想负荷设置；最终建筑热工表面和窗几何由实际工程知识视图重建，而模板中原表面/窗被替换。工程模型的几何和关系来自前述结构及知识过程，材料、工况和气象为明确提供的分析设置。共同 BEM 接口适用于正式性能对照，统一设置见 4.5。公开案例中特定导出兼容性修复（如保持覆盖的共线窗口顶点清理）按 C5 真实情况另行记录。

$$
M_{\mathrm{BEM}}=\mathcal T(\mathcal G,\theta),\qquad y_\tau=\mathcal F_\tau(M_{\mathrm{BEM}}).
$$

$\mathcal G$ 概括实际 RDF 工程知识及身份链接几何，$\theta$ 为外部工程分析设置。$\mathcal F_\tau$ 为实际 EnergyPlus 计算及任务结果提取。方法以可执行的分析模型为输出；工程任务的具体价值由 3.7 及 Results 验证。

**Fig. 6. Canonical shared-interface construction and knowledge-consistent BEM assembly.** 本轮正式预留独立方法图，突出规范共享界面、有向边界及实际知识装配。与 Fig. 5 的知识模式及 Fig. 17–20 的真实工程验证形成分工。

**对应实验：** Exp. 5 / Fig. 19–20 / Table 9；Exp. 6 / Fig. 21–25；Exp. 8 / Fig. 29–30。现有 C1 的 46/46 模型通过几何有效、语义有效、建筑空间和原始邻接保持、RDF 边界回读一致核验；C2 三栋建筑三类关系共 9 次实际删除均触发转换拒绝，恢复后 9/9 IDF 哈希一致；C3 Full-V4 与 Integrated 在共同 BEM 下 12/12 对应 IDF 一致。三组证据分别体现模型一致性、关系可执行性和可复现装配。

**实现依据：** [`src/fur_v5_1/canonical.py`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/src/fur_v5_1/canonical.py)、[`src/fur_v5_1/engineering.py`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/src/fur_v5_1/engineering.py)、`src/fur_v2/m5_knowledge/__init__.py`、[`src/fur_v5_r3/knowledge_graph.py`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/src/fur_v5_r3/knowledge_graph.py)、[`src/fur_v2/m6_transformation/__init__.py`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/src/fur_v2/m6_transformation/__init__.py)、`src/fur_v3/simulation.py`、`scripts/final_consolidation/energy.py`、`results/final_consolidation/C1_cases.json`。

---

## 3.7. Task-dependent engineering assessment

**对应 Contribution 3。定位：面向空间结构差异的工程性能对应与任务相关价值评价。**

恢复的空间结构不同会产生不同热区数量和划分，因而需要在共同评价空间上建立实际性能对应。该节给出本文的工程评价定义，而不是将参考性能作为结构推断的目标函数。这样自然连接 Introduction P5 的空间信息工程价值与 Results 中实际仿真、任务充分性及结构歧义研究。[I03, I15, I16, I21] 可作为分析粒度及任务相关评价的研究基础。

### Paragraph 1 — Engineering task representation

定义评价任务 $\tau=(s,c,r,\varepsilon_\tau)$，其中 $s$ 为建筑/空间尺度，$c$ 为 heating/cooling 通道，$r$ 为实际运行制度，$\varepsilon_\tau$ 为任务容忍误差。年度热需求是充分性判断的主要指标；逐时热量及峰值平均负荷作为补充性能指标。具体阈值、工况和模拟参数集中在 4.4–4.5。用统一任务定义描述不同工程信息需求。

### Paragraph 2 — Reference-region correspondence

考虑实际预测热区集合 $\mathcal Z^p=\{Z_1^p,\ldots,Z_m^p\}$ 及参考集合 $\mathcal Z^r=\{Z_1^r,\ldots,Z_n^r\}$，定义预测与参考体积的几何重叠：

$$
V_{ij}^{pr}=\operatorname{Vol}(Z_i^p\cap Z_j^r),\qquad
w_{ij}=\frac{V_{ij}^{pr}}{\operatorname{Vol}(Z_i^p)}.
$$

实际实现使用平面多边形交集面积乘以非负竖向重叠高度。对预测热区 $i$ 的每小时热需求 $Q_i^p(t)$，向共同参考区域 $j$ 分配：

$$
\widehat Q_j(t)=\sum_{i=1}^m w_{ij} Q_i^p(t).
$$

对于参考区域不重叠的情况，$\sum_jw_{ij}\leq1$（实际代码检查 >1.00001 的异常）；未分配热量单独保留为

$$
Q_{\mathrm{unmapped}}(t)=\sum_i\left(1-\sum_j w_{ij}\right)Q_i^p(t).
$$

因此原生预测热需求可由共同区域分配与未映射余量核对。参考区域覆盖记录为 $\kappa_j=\sum_i V_{ij}^{pr}/\operatorname{Vol}(Z_j^r)$。零覆盖时，共同区域分配可以为零，含义是未获得对应的预测热区覆盖。该计算为已求解性能在共同空间上的体积比例分配，不会产生新的局部热区仿真结果。原生热区热需求与共同评价区热需求分别展示；实际覆盖度及未映射热量随结果报告。

### Paragraph 3 — Multi-scale engineering performance assessment

令 $Q_i^p=\sum_tQ_i^p(t)$，$Q_j^r=\sum_tQ_j^r(t)$，$\widehat Q_j=\sum_t\widehat Q_j(t)$。定义建筑级年度相对误差：

$$
e_B=\frac{\left|\sum_i Q_i^p-\sum_j Q_j^r\right|}{\sum_j Q_j^r},
$$

及共同参考区域年度 NMAE：

$$
e_Z=\frac{\sum_j|\widehat Q_j-Q_j^r|}{\max(\sum_j Q_j^r,10^{-8})}.
$$

建筑级使用原生预测热需求总和，空间级使用共同参考区域上的分配。实际建筑相对误差在参考总需求 ≤1e-8 时为 None；按各指标实现报告分母及 NA。逐时 MAE/RMSE 根据建筑总量序列或共同参考区域逐时误差计算，峰值指标基于每小时平均热负荷。年度及逐时热量单位为 kWh（图件可换算 MWh）；峰值负荷为 kW。输出是既定参数下的 Ideal Loads supply-air heating/cooling 热需求，不等同于实测 HVAC 耗电量。

### Paragraph 4 — Task sufficiency characterization

基于实际参考型误差定义任务状态：

$$
\operatorname{Suff}(M,\tau)=
\begin{cases}
1,&e_\tau(M)\leq\varepsilon_\tau,\\
0,&e_\tau(M)>\varepsilon_\tau.
\end{cases}
$$

仅在相应误差有效时定义状态。当前研究设定的建筑级年度容忍为 5%、空间级年度 NMAE 为 10%，其他敏感性阈值见 4.4。比较基线与恢复模型的实际状态，包括 I→S、S→S、I→I 和 S→I。明确不同尺度指标的定义及相应阈值，不把阈值当成普遍工程标准。

### Paragraph 5 — Engineering value of recovered information

将结构恢复效果通过实际 EnergyPlus 输出联系到不同空间尺度、运行制度及热需求通道。依次从年度与动态性能保真、空间映射、任务状态及受控结构歧义进行评价。在具有不同恢复阶段的辅助实验中，使用既有固定路径研究实际任务状态变化。任务充分性评估通过参考模型结果进行，属于工程知识价值的验证过程；不将其作为已实现的无参考在线停止判据。

**对应实验：** Exp. 6 / Fig. 21–25 / Table 10（实际多尺度性能）；Exp. 7 / Fig. 26–28 / Table 11（任务充分性、运行条件及歧义）；Fig. S7–S10（完整局部追踪、阈值、工况、固定路径）。在共同 BEM 的 Differential cooling 下，Observed-Partial 建筑误差 1.13% / 空间 NMAE 10.85%，CCR-Full 为 11.25% / 19.59%，EGKR 为 0.33% / 1.55%。两类基线的 48 条重复任务记录及其状态变化分别统计，独立建筑数为 3。两个规定结构歧义案例进一步揭示运行制度与空间信息需求的实际联系。

**实现依据：** [`src/fur_v2/evaluation/energy.py`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/src/fur_v2/evaluation/energy.py)、[`src/fur_paper/task_sufficiency.py`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/src/fur_paper/task_sufficiency.py)、`scripts/final_consolidation/energy.py`、`reports/final_consolidation/C3_ENGINEERING_TASK_SUFFICIENCY.md`、`C4_IDENTIFIABILITY_AND_LIMITS.md`。

---

## Methodology 的模块依赖及写作重点

| 章节 | 主要输入 | 主要输出 | 写作重点 | 对应贡献 |
| --- | --- | --- | --- | --- |
| 3.1 Overall framework | 工程问题与观测 | 统一计算对象及方法框架 | 工程信息缺口及输入输出 | 1–3 |
| 3.2 Information discovery | 建筑观测、空间域及初始空间 | 统一多源候选 | 信息载体的统一获取 | 1 |
| 3.3 Evidence interpretation | 候选及观测上下文 | 14 维特征与支持评分 | 跨水平表达训练适配 | 1 |
| 3.4 Structural reconstruction | 候选、评分与原子单元 | 物理面、空间及拓扑 | 墙体—空间耦合、联合评价及反馈 | 2 |
| 3.5 Knowledge representation | 恢复结构及观测 | 断言、A/B/C 知识模式与实际查询 | 对象身份、角色与工程依赖 | 2 |
| 3.6 Canonical interfaces / transformation | 恢复空间、知识模式及工程设置 | 规范界面、实际工程实体、RDF 回读及 BEM | 几何和语义一致性、实际关系计算 | 3 |
| 3.7 Task assessment | 实际预测及参考性能 | 多尺度工程任务评价 | 共同参考区域与恢复信息价值 | 3 |

建议方法章内部篇幅分配：3.1 约 8%，3.2 约 16%，3.3 约 16%，3.4 约 20%，3.5 约 20%，3.6 约 14%，3.7 约 6%。该比例是写作资源分配建议，并非固定字数。3.2–3.5 为主要创新展开，3.6 体现真实知识利用，3.7 建立工程价值评价；共享工程界面仍应获得足够技术解释。普通工具介绍从简，优先写清计算输入输出、工程含义及实现机制。

## Introduction–Methodology–Results 统一对应矩阵（写作备忘）

| 引言提出的问题 / 研究认识 | 实际方法 | 实验设计 | 关键已有证据 | 图表 |
| --- | --- | --- | --- | --- |
| P2–P3：缺失结构可能具有间接信息 | 3.2 多源候选发现、3.3 证据描述 | Exp. 1–2；水平面表达改变、来源覆盖、真实 R1–R4 观测干预 | H3 水平来源覆盖 0、邻层 88.95%、全部 91.54%；X2 R3−R4 恢复 +53.10 个百分点 | Fig. 3, 9–11 |
| P3–P4：多源信息如何成为有效结构？ | 3.3 表达适配、3.4 原子单元和结构假设 | Exp. 3；完整/缺失 H0/H3，总体性能和共同内核机制对照 | H3 Space/Adjacency F1 0.97218/0.93842；冻结到适配 Classifier-Cell 0.79160→0.96972；适配联合 0.97218 | Fig. 3–4, 12–16, Table 7–8 |
| P4：恢复结构如何形成工程知识？ | 3.5 断言、A/B/C、身份及实际查询 | Exp. 4；真实结构保持、RDF 对应及 Q1–Q4 | 46/46 原建筑空间保持，三栋建筑真实决策、物理对象、边界及任务依赖查询 | Fig. 5, 17–19 |
| P4：工程关系如何参与一致性生成？ | 3.6 规范共享界面及 RDF 回读 | Exp. 5；全体集成模型核验、必要关系删除与恢复 | 46/46 几何/语义/回读核验，9/9 实际拒绝及恢复 IDF 等价，12/12 共同 BEM IDF 等价 | Fig. 6, 19–20, Table 9 |
| P5：内部空间知识具有什么工程价值？ | 3.6 真实 BEM、3.7 多尺度性能和任务定义 | Exp. 6–7；共同 BEM、Uniform/Differential、空间映射与受控歧义 | 差异化制冷空间 NMAE 10.85%→1.55%（Observed→EGKR）；受控歧义 Uniform 1.02% / Differential 62.20% | Fig. 21–28, Table 10–11 |
| P6：完整框架如何用于实际设计观测？ | 3.1–3.6 完整链路 | Exp. 8；固定四个公开案例及两条管线 | public_02 两种输入实际模型与仿真成功；完整应用状态保留 | Fig. 29–30, Table 12 |

八组既有实验结构保持不变。加强三类此前已完成但表达不足的证据：V4 各来源覆盖、独占与重叠；冻结/适配/联合机制的配对对照；C1 的 46 例工程模型有效性及回读一致性。它们分别补强 3.2、3.3–3.4 和 3.5–3.6 的技术描述，无需重新开展大型实验。实验结果解释始终与具体实现、数据及配对条件相对应。

## 方法实现核对索引（写作备忘）

主要分支：[research/final-consolidation](https://github.com/tobyal/paper_fur/tree/research/final-consolidation)。最终协议见 [`configs/final_consolidation/protocol.json`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/configs/final_consolidation/protocol.json)，核心方法见 [`CORE_METHOD_AND_SCOPE.md`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/reports/final_consolidation/CORE_METHOD_AND_SCOPE.md)，贡献对应见 [`CONTRIBUTION_EVIDENCE_INDEX.md`](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/reports/final_consolidation/CONTRIBUTION_EVIDENCE_INDEX.md)。

| 技术内容 | 代码 / 配置 / 实际证据 |
| --- | --- |
| 最终冻结恢复 | `src/fur_final/structural.py`, `configs/v4/frozen_protocol.json` |
| 多源候选、域及特征 | `src/fur_v3/candidates.py`, `src/fur_v4/exterior.py`, `src/fur_v4/information.py` |
| 证据模型学习及评分 | `scripts/v4/train.py`, `src/fur_v3/evidence.py`, `src/fur_v4/evidence.py`, `configs/v4/models/Horizontal-Robust.json`, `configs/v4/model_selection.json` |
| 来源与真实恢复机制验证 | `src/fur_v4/recoverability.py`, `reports/v4/EXPERIMENT_REPORT_V4.md`, `reports/final_consolidation/extensions/X2_INFORMATION_SUBSTITUTION.md` |
| 原子单元及联合推断 | `src/fur_v3/spatial_hypotheses.py`, `joint_reconstruction.py`, `pipeline.py`, `src/fur_v4/reasoning.py`, `configs/v3/protocol.json`, `configs/v4/reasoning_selection.json` |
| A/B/C 及知识表达 | `src/fur_final/knowledge.py`, `src/fur_v6/evidence_graph.py`, `evidence_semantics.py`, `src/fur_v5_r3/knowledge_graph.py` |
| 工程空间与共同界面 | `src/fur_v5_1/canonical.py`, `engineering.py`, `src/fur_v2/m5_knowledge/__init__.py` |
| 知识回读与模型装配 | `src/fur_v5_r3/knowledge_graph.py`, `src/fur_v2/m6_transformation/__init__.py`, `scripts/final_consolidation/knowledge_checks.py` |
| 实际性能计算 | `src/fur_v3/simulation.py`, `scripts/final_consolidation/energy.py`, `simulation.py` |
| 性能对应与任务评价 | `src/fur_v2/evaluation/energy.py`, `src/fur_paper/task_sufficiency.py` |
| 结构、知识和工程一致性证据 | `results/final_consolidation/C1_cases.json`, `C1_independent_architectural_check.json`, `C2_knowledge_checks.json`, `C3_IDF_equivalence.json` |
| 对照研究的 Paper-RAEK 协议 | `reports/paper_validation/METHOD_INTEGRATION.md`, `src/fur_paper/paper_pipeline.py`, `configs/paper_validation/evidence_model.json` |

**正式写作约定：** EGKR 为论文统一方法名，Integrated-EGKR 为实际集成名称；冻结 Full-V4 是其实际恢复基础。Paper-RAEK、X1–X5 为各自独立的机制研究或辅助验证。在 4.3 中集中说明配置关系，不在正文反复罗列内部研发版本。所有实现细节均基于真实启用的计算；保留三项贡献、引言叙事及原有八组实验设计。方法图与公式应先通过本章计算依赖核对，再进行正文语言组织。

---

# 4. Experimental design

## 本章叙事目标

统一定义数据集、信息干预、比较方法、评价指标、统计单位及热工模拟设置。使 Results 主要用于解释实验结果和研究发现，避免在结果章节反复说明实验协议。

## 4.1. Building datasets

### Paragraph 1 — Historical parametric building models

- 介绍原作者公开参数化建筑数据、实际几何表达、参考空间及结构信息来源。
- 说明原始 72 栋唯一参数化建筑的划分：44 栋开发、13 栋验证、15 栋历史评价；最终 V4 使用 44+13+12 栋，共 69 栋，核心历史评价采用其中 12 栋（另外三栋历史建筑未纳入该核心评价）。同一建筑的全部缺陷与信息条件始终位于同一划分。
- 证据模型 Horizontal-Robust 在 44 栋开发建筑的 H0–H3 条件拟合，实际 25,676 条候选训练记录；13 栋验证建筑的 11,482 条候选记录用于配置评价，验证条件按原协议。候选记录数不作为独立建筑数。
- 说明历史严重内部缺失实验为 11 栋，C1 的 24 个 clean H0/H3 输入与 22 个严重缺失 H0/H3 输入合计 46 个输入。历史评价集合为已在研发阶段接触的固定历史建筑。

### Paragraph 2 — Controlled generated building models

- 介绍冻结后生成的网格与走廊建筑，覆盖重复网格、弱重复网格、重复走廊和局部变化走廊。
- 说明新建筑用于研究信息可获得性、候选解释及分布变化条件下的机制表现。
- 介绍实际 Paper E1 及相关性能实验的数据子集与冻结协议；不将 Paper-RAEK 的结果直接标成最终 Integrated-EGKR 的统一盲测结果。

### Paragraph 3 — Controlled structural configurations

- 介绍两个受控结构歧义案例及同一观测下 Open 和 Partitioned 两种预设物理配置。
- 说明该数据用于研究隐藏内部结构的可辨识性及不同任务的信息需求。

### Paragraph 4 — Public building models

- 介绍 `public_02`、`public_04`、`public_07`、`public_10` 四个公开模型及其几何组织特点。
- 说明其用途为真实工程转换与互操作评估，保持公开模型的实际来源及参考信息可用性。

| 数据集合 | 当前唯一案例数量 | 主要研究用途 |
| --- | ---: | --- |
| Evidence-model development | 44 | H0–H3 证据模型拟合；25,676 条训练候选记录 |
| Validation and configuration selection | 13 | 证据模型与冻结配置选择；11,482 条验证候选记录 |
| Historical reconstruction evaluation | 12 | 核心结构恢复、信息替代及性能分析 |
| Post-freeze generated buildings | 12 | 工程信息发现、候选判别机制及迁移条件 |
| Controlled ambiguity cases | 2 | 结构可辨识性与任务相关信息需求 |
| Public building models | 4 | 实际工程转换与互操作评估 |

补充口径：44/13/12 为原作者参数化数据中 V4 实际采用的互斥建筑划分，并非在原 12 栋核心历史集合上重新开展训练；其他各研究的案例复用关系以其协议为准，不直接对不同研究的全部建筑及条件数量求和。新建筑四类的数量为 4、2、4、2（依次为 repeated grid、weak grid、repeated corridor、locally varying corridor）。共同 BEM 核心性能实验选择历史集合中的三栋固定建筑，而非额外新增三个独立建筑。公开模型的几何标高计数与物理楼层数量不同，未可靠核验的楼层数保留 NA。

**Fig. 7. Representative building models and experimental datasets.**

- **图件来源：** D01、A01。
- **科学任务：** 建立数据集类别、几何特点及研究用途；区分开发/验证与核心评价，说明参考数据可用性。
- **本轮收敛决定：** 保留数据概览；公开建筑整体模型并入，不在应用章节重复全部概览。

**Table 3. Characteristics and research purposes of building datasets.**

## 4.2. Controlled engineering information conditions

### Paragraph 1 — Incomplete structural observations

- 介绍完整建筑与受控内部墙体缺失观测。
- 说明实际墙体删除规则、缺失程度及固定输入条件；核心严重缺失采用既有 L3/S31 协议。
- 说明完整参考几何仅用于候选覆盖、墙体、空间及拓扑评价。

### Paragraph 2 — Horizontal representation conditions

- H0：原始观测几何及其水平分片表达。
- H1：在同标高按正水平法向组进行合并；H2：按负水平法向组进行合并。两者是基于法向的实际几何表达干预，不能无歧义等同于仅对物理楼板或仅对物理顶板的操作。
- H3：对同标高全部水平多边形进行合并，去除内部表达接缝并保持实际并集域与洞，垂直面保持相应观测状态。
- 3.3 的最终证据模型以 H0–H3 为训练条件；主要实验结果关注 H0 与 H3，其他干预及验证条件依原 V4 协议。实际并集范围、对称差、内部接缝及面数可由 `data/v4/geometry_audits/` 和 `information_cases.csv` 复核。
- 解释 H0/H3 如何为研究几何表达、信息可获得性及恢复能力提供受控对照。
- 如涉及其他 H/I 条件，按各自实际干预定义单独说明。

### Paragraph 3 — Cross-storey information intervention

历史 X2 的 R1–R4 条件如下：

| 条件 | 水平几何表达 | 其他楼层内部墙观测 |
| --- | --- | --- |
| R1 | H0 | 保留 |
| R2 | H0 | 移除 |
| R3 | H3 | 保留 |
| R4 | H3 | 移除 |

- 实际改变其他楼层的观测墙信息，保持目标楼层观测及楼层平面域。
- 通过配对对照研究不同信息来源的补充作用，重点关注 R3–R4。
- 水平信息缺失及跨层信息移除分别改变实际输入，而非仅删除一个抽象模型模块。

### Paragraph 4 — Additional controlled conditions

- 介绍新生成建筑的 actual intervention、access intervention 与 FixedPool 机制对照；完整协议及结果主要放补充材料，正文只在需要解释候选可得性与实际利用差异时简要引用。
- 介绍相同观测下 Open/Partitioned 两种预设结构及运行制度控制。
- 将不同实验协议及方法角色清楚定义在实验设置中，为结果解释建立正确语境。

**Fig. 8. Controlled structural incompleteness and geometric information interventions.**

- **图件来源：** D03、D04、D05；实际 H0/H3 和历史 X2 输入。
- **科学任务：** 说明真实内部墙缺失、水平表达变化与 R1–R4 观测干预。
- **本轮收敛决定：** 保留实际设置；D04 的 X1 Room/Merged/Arbitrary 不等同于 C1 H0/H3，新 Paper 协议及 X1 的其他表达放补充。

**Table 4. Definitions of controlled geometric information conditions.**

**实验设置收敛说明：** Fig. 8 以实际历史核心 H0/H3、目标层与其他楼层的 X2 干预为主体。D04 中 Room/Merged/Arbitrary 的等覆盖对照出自 X1，仍可用于 Fig. 1 的科学动机及补充表达条件，但其任意分片与碎片化不作为 C1/X2 的相同协议。H3 使用真实几何并集及对称差核验；相等面积本身不代替区域等价性。

## 4.3. Comparison methods and experimental configurations

### Paragraph 1 — Geometry-based comparison methods

介绍 CCR-Full 和 GeometryEvidence 的实际实现、输入及研究作用。CCR-Full 对应原作者公开 CCR 路线的实现；GeometryEvidence 使用冻结 V3 评分和直接阈值选墙、再以 CCR 进行空间生成，是本项目的几何证据恢复对照，不作为另一篇独立发表算法。实际 H0 复用及其他条件运行路径以 V4 记录为准。

### Paragraph 2 — Mechanism-controlled configurations

- 介绍冻结证据模型、适配证据模型、共同候选池与共同原子空间单元等已有机制对照。
- 重点说明 `Classifier-Cell`、`V4-Classifier-Cell`（论文可称 Adapted-Classifier-Cell）与 `GEKR-Adapted`（论文可称 Adapted-GEKR）的共同候选/原子单元对照。前两者比较评分模型适配，后两者比较相同适配评分下的直接选择与联合计算。
- `GEKR-V3` 使用原冻结证据和联合引擎；`V4-Evidence` 使用适配证据及 CCR；`GEKR-V4` 在原共同假设池上采用最终选定零额外惩罚，`Full-V4` 再采用实际 EvidenceAware 外部恢复。正文优先使用能形成明确控制关系的已有对照，完整配置保留于复现表。
- 最终模型 Horizontal-Robust 为标准化 14 维特征的 Logistic 评分（C=3、验证选定直接分类阈值 0.5）；联合搜索的预算 192/层、beam 6、rounds 3、近似并列 0.15。该直接分类阈值与联合选择状态分开。
- 固定池、反馈及其他消融均使用各自原有的实验配置。

### Paragraph 3 — Proposed EGKR framework

- 介绍最终 Integrated-EGKR 继承冻结 Full-V4 的结构恢复结果，并在统一工程表示中集成恢复断言、A/B/C 角色及一致性转换。
- 明确结构指标评价与工程模型生成的关系。
- 对实际等价的结构结果及 IDF 使用一致的统计和报告口径。

### Paragraph 4 — Performance assessment references

- Reference：使用完整参考结构形成共同 BEM，用于模型与性能保真评价。
- Observed-Partial：仅利用实际观测墙及空间域构建工程模型，刻画已有直接观测的工程任务支持能力。
- 通过共同 BEM 转换及运行配置，使恢复后的模型与已有对照具有一致的评价基础。

| 方法或配置 | 实际研究作用 |
| --- | --- |
| CCR-Full | 已有自动空间生成路线的主要对照 |
| GeometryEvidence | 冻结 V3 评分、直接阈值选墙、CCR 空间生成 |
| Classifier-Cell | 冻结 V3 评分、直接阈值选墙、共同原子单元分区 |
| Adapted-Classifier-Cell（V4-Classifier-Cell） | 适配证据模型、直接阈值、共同原子单元 |
| Adapted-GEKR（GEKR-Adapted） | 同适配证据、同共同原子单元，启用原联合引擎 |
| Full-V4 | 最终冻结恢复配置：EvidenceAware 外部处理、Horizontal-Robust 与实际联合推断 |
| EGKR（Integrated-EGKR） | 最终结构恢复、知识集成及共同工程转换 |
| Paper-RAEK | 新生成建筑机制研究的独立冻结协议：Original-domain-V6 评分、0.6 阈值、支持/冲突守卫及其实际空间内核 |
| Paper-compatible | 公开建筑应用中的已有兼容转换管线 |
| Observed-Partial | 仅利用直接观测的工程模型 |
| Reference | 完整参考结构与参考性能 |

**Table 5. Comparison methods and mechanism-controlled experimental configurations.**

## 4.4. Evaluation metrics

### Paragraph 1 — Engineering information availability metrics

定义实际缺失墙候选覆盖率、来源独占覆盖、来源重叠及错误候选面积。明确楼层域、缺失墙参考及分母范围，来源覆盖可重叠。候选覆盖属于可获得性评价，实际墙体恢复另行统计。

### Paragraph 2 — Structural and spatial reconstruction metrics

正式保留五项核心结构指标：Missing-wall recall、Wall surface F1、False-added wall area、Space F1 和 Adjacency F1。物理墙体质量、缺失恢复程度、误增风险和空间/拓扑是不同评价层次，全部从相同真实评价记录读取。说明实际空间匹配规则、IoU 阈值及拓扑评价。完整输入中无缺失墙分母的指标保持 NA。

### Paragraph 3 — Engineering knowledge and transformation metrics

介绍结构保持、几何与语义一致性、RDF 回读、真实查询、必要关系干预、模型转换完成情况及 IDF 一致性。依据 3.6 中真实几何检查（反向配对、最小边长、闭合面积向量及面积/体积残差）、原工程 KG 的语义检查与实际 RDF 装配检查，报告全部 46 个 C1 集成模型的核验结果，以及 C2 三种关系在三栋建筑中的九次干预结果。

### Paragraph 4 — Building performance metrics

按照 3.7 已给出的定义报告建筑年度相对误差、共同参考区域空间年度 NMAE、逐时 MAE/RMSE、峰值误差。本节集中交代评估单位、有效分母及统计方式；参考映射权重、性能分配及任务状态公式只在 3.7 完整定义。明确热需求及逐时平均负荷的物理单位，区分热需求与设备实际用电。

### Paragraph 5 — Task sufficiency and statistical analysis

- 建筑级年度误差 5%、空间级年度 NMAE 10% 的研究容差及实际敏感性阈值。
- 优先采用建筑级宏平均与建筑级配对统计；重复楼层、条件、工况及性能通道属于同一建筑的重复评价记录。
- 说明原有建筑级 bootstrap 区间及统计协议，有效分母按对应实验与指标分别报告。
- 真正零值、无缺失分母、未覆盖区域、转换失败与未运行任务分别处理。

## 4.5. Building energy simulation settings

### Paragraph 1 — Common BEM construction

介绍共同工程转换接口及其规范化热区、共享界面、边界和 IDF 构造；说明比较模型的工程设置与共同表示依据。

### Paragraph 2 — Physical and thermal configurations

说明材料、热工参数、气象文件、运行设置、Ideal Loads 及 EnergyPlus 实际版本、求解设置等。精确配置从仓库对应协议与实际 IDF 核对。

### Paragraph 3 — Operating regimes

介绍 Uniform 和 Differential 两种运行制度及其工程意义：通过不同空间运行设置研究内部结构知识对于实际热需求计算的作用。Differential 实际使用观测水平几何包围盒中点划分四个区域，设置不同日程、设定温度及人员/照明/设备密度，并按原生热区与这些区域的面积比例聚合运行设置（不额外划分热区）；详细配置依据 `src/fur_v3/simulation.py` 及实际 IDF 核对。

### Paragraph 4 — Spatial correspondence and performance comparison

说明共同参考区域的守恒映射、覆盖率及建筑级和空间级性能比较。报告共同 BEM、外围护核验、固定外围护控制与 IDF 等价性等实验控制依据；相同 IDF、引擎和气象下复用的求解结果按实际记录统计。

**Table 6. Building energy simulation settings and evaluation criteria.**

---

# 5. Results

> **Experimental Narrative V2（2026-12-02）：** 保留六个 Results 小节与八组主要实验，以最终 EGKR 实际方法及已经确定的引言为依据。先确认实验目的及实际证据，再决定正文候选图；不以图件视觉质量或单项指标排名决定实验去留。

## 本章叙事目标

依次验证信息发现、证据利用与结构恢复、知识可执行性、实际建筑性能以及任务相关工程价值，最终通过公开建筑应用展示完整工程链路。结果组织依据研究问题与方法能力，而非仓库内部版本或实验执行时间。

| Results 章节 | 实验 | 核心研究问题 |
| --- | --- | --- |
| 5.1 Engineering information availability and substitutability | Exp. 1–2 | 工程信息从哪里获得，能否相互补充？ |
| 5.2 Evidence-grounded structural and spatial reconstruction | Exp. 3 | 如何将多源信息转化为实际建筑结构？ |
| 5.3 Executable engineering knowledge and model transformation | Exp. 4–5 | 恢复结构如何形成可查询、可验证、可执行的知识？ |
| 5.4 Multi-scale building performance fidelity | Exp. 6 | 工程模型能否支持实际多尺度性能分析？ |
| 5.5 Task-dependent engineering value of reconstructed information | Exp. 7 | 恢复知识在哪些任务和运行条件下具有工程价值？ |
| 5.6 Public building applications | Exp. 8 | 方法如何应用于实际公开建筑？ |

## 实验收敛的判断原则（写作备忘）

本轮不重新开发算法，也不因预期不符而更换样本或调整既有研究规则。原 Final Consolidation 已区分核心确认 C1–C5 与条件性扩展 X1–X5；以当时的研究任务和纳入条件为依据，详见附录 B.1–B.2。

| Results 小节 | 候选结果图 | 数量 | 验证职责 |
| --- | --- | ---: | --- |
| 5.1 | Fig. 9–11 | 3 | 研究思想与实际信息替代 |
| 5.2 | Fig. 12–16 | 5 | 结构恢复、证据适配及联合机制 |
| 5.3 | Fig. 17–20 | 4 | 工程知识形成、查询、关系操作与模型转换 |
| 5.4 | Fig. 21–25 | 5 | 年度、动态、空间及局部性能验证 |
| 5.5 | Fig. 26–28 | 3 | 工程任务价值及信息需求深化 |
| 5.6 | Fig. 29–30 | 2 | 公开工程应用 |
| 合计 | Fig. 9–30 | 22 | 加 Fig. 7–8 为 24 组实验候选图 |

主文优先完整呈现 C1–C4 及 X2；C5 作为真实公开应用；X3 归入基础修订一致性，X5 归入任务需求讨论；X1、X4 不发展为新的核心方法贡献。Paper-RAEK 的独立新建筑机制研究保存完整结果并作辅助分析。上述取舍不删除原实验数据和负面记录。

## 5.1. Engineering information availability and substitutability

### Experiment 1 — Engineering information availability under different geometric representations

**研究问题：** 不同几何载体能提供哪些潜在建筑结构信息？水平面表达变化如何影响信息可获得性？

**实验设计**

| 项目 | 内容 |
| --- | --- |
| 数据 | 11 栋历史严重内部墙缺失建筑 |
| 信息条件 | H0、H3；其他既有 H/I 条件作为辅助证据 |
| 研究变量 | 水平几何表达、实际工程信息来源 |
| 信息来源 | 水平面、邻层墙、墙体延伸、共线间隙、开口、初始空间边界 |
| 评价指标 | 候选覆盖、独占覆盖、来源重叠、错误候选面积 |
| 已有实验来源 | V4 E1–E5，重点使用候选来源及覆盖分析 |
| 数据依据 | `reports/v4/EXPERIMENT_REPORT_V4.md` 及相应来源统计、逐案例覆盖与重叠记录 |

**代表性实际结果**

| 信息来源 | H0 候选覆盖率 | H3 候选覆盖率 |
| --- | ---: | ---: |
| Horizontal evidence | 100.00% | 0.00% |
| Cross-storey evidence | 88.95% | 88.95% |
| Opening-host evidence | 24.22% | 24.22% |
| Collinear gaps | 6.75% | 6.75% |
| Wall extension | 4.43% | 4.43% |
| Initial CCR boundary | 0.00% | 0.00% |
| All sources | 100.00% | 91.54% |

H3 中邻层来源的独占覆盖约为 61.10%。来源覆盖具有重叠，不能直接相加；完整来源、候选面积及错误候选量均从已有统计读取。

**逐段写作思路**

- **Paragraph 1：** 介绍相同楼层几何域下的 H0/H3 表达差异及其对潜在工程信息的影响。
- **Paragraph 2：** 展示各来源候选覆盖，突出水平证据减少后邻层及其他几何载体仍能提供结构线索的实际现象。
- **Paragraph 3：** 分析来源重叠、独占覆盖及互补作用；将同一位置的多来源线索与统一候选表示联系起来。
- **Paragraph 4：** 总结 EGKR 多源工程信息发现的设计依据，过渡到实际信息替代与恢复实验。

**实验预期与纳入判断：** 原实验旨在确定水平信息表达变化后的候选来源瓶颈。实际 H3 水平来源覆盖为 0，而邻层与全来源池仍能覆盖较多真实缺失墙，且邻层具有独占信息，达到信息可获得性研究目的。候选覆盖和实际恢复由 Exp. 1 与 Exp. 2/3 分别检验。该实验直接支撑引言“隐含与互补结构信息”及 3.2 的统一候选机制，必须保留。

**Fig. 9. Availability and complementarity of multi-source engineering information.**

- **图件来源：** V4 E3 来源覆盖、独占覆盖、来源重叠；D04/Q03 仅作表达与条件参考。
- **科学任务：** 在 H0/H3 下评价各信息来源提供的潜在工程结构信息，说明多源候选的互补价值。
- **本轮收敛决定：** 核心必留；从 V4 已有逐案例统计提取；11 栋历史严重内部缺失建筑，必须包含错误候选面积和真实有效分母。

**证据提取要求：** `results/v4/tables/candidate_pool_cases.csv` 与 `source_overlap_cases.csv` 为已完成的逐案例记录；按报告筛选历史严重内部缺失 L3/S31、H0/H3 的 11 栋建筑，核对原候选池阶段及墙体面积分母。全条件汇总 `candidate_pools.csv` / `source_overlaps.csv` 不可直接替换这一子集。独占覆盖与来源重叠按实际几何定义报告，不将可重叠覆盖相加。

### Experiment 2 — Cross-source engineering information substitution

**研究问题：** 水平面信息退化时，保留其他楼层墙体观测能否为目标层的实际结构恢复提供有效信息支持？

**实验设计**

| 项目 | 内容 |
| --- | --- |
| 数据 | 11 栋历史严重内部缺失建筑 |
| 实验条件 | 历史 X2 R1–R4 |
| 实际干预 | H0/H3 水平表达、其他楼层内部墙观测保留或移除 |
| 固定对象 | 目标楼层观测及全部楼层平面域 |
| 评价指标 | Candidate coverage、Missing-wall recovery、Space F1、Adjacency F1 |
| 统计方法 | 目标楼层评价、建筑级配对差及已有 bootstrap 区间 |
| 已有实验来源 | X2 Information Substitution |
| 数据依据 | `reports/final_consolidation/extensions/X2_INFORMATION_SUBSTITUTION.md`；`X2_cases.csv`、`X2_substitution_pairs.csv`、`building_paired_statistics.json` |

**代表性实际结果**

| 指标 | R3−R4 建筑平均增量 | 描述性 95% bootstrap 区间（原比例尺度） | 有效建筑数 |
| --- | ---: | --- | ---: |
| Candidate coverage | +53.70 个百分点 | [0.3537, 0.6955] | 9 |
| Missing-wall recovery | +53.10 个百分点 | [0.3475, 0.6955] | 9 |
| Space F1 | +0.14156 | [0.0701, 0.2273] | 11 |
| Adjacency F1 | +0.38788 | [0.1879, 0.6000] | 11 |

覆盖和实际恢复具有 9 栋有效建筑；空间及邻接指标评价全部 11 栋。两栋建筑目标层无缺失面积，其恢复相关分母为 NA。上述结果属于历史 X2 目标层干预，与 Exp. 1 中整栋建筑的覆盖结果采用不同评价范围。

**逐段写作思路**

- **Paragraph 1：** 概括实际观测干预及 R1–R4 组合。
- **Paragraph 2：** 以真实建筑案例展示 R3/R4 相邻楼层信息、目标层候选及最终空间结构之间的联系。
- **Paragraph 3：** 分析四种信息条件的实际候选、墙体与空间结果。
- **Paragraph 4：** 重点讨论 R3−R4 的配对收益，建立跨层上下文在水平信息退化条件下的实际恢复价值。
- **Paragraph 5：** 将信息替代现象与 EGKR 的多源证据设计建立联系，引出结构恢复性能。

**实验预期与纳入判断：** X2 原预期要求候选可获得性及实际结构恢复均有明确增益；实际 R3−R4 同时获得覆盖、真实恢复及空间/拓扑收益，达到原先条件性替代机制的纳入要求。建议将 X2 提升为核心实验，独立保留定性与定量两张图。保留其他楼层观测的真实干预效应，不将它等同于纯粹关闭某一特征的独立因果效应。

真实 R03 案例（1196 目标层）中 R3 的 Space F1 / Adjacency F1 为 1.000 / 1.000，R4 为 0.857 / 0.667。该案例负责展示实际工程过程；Q04 负责全部计划建筑的统计结果。

**Fig. 10. Cross-storey evidence and its realized structural recovery.**

- **图件来源：** R03。
- **科学任务：** 通过 1196 真实目标层 R3/R4 对照说明跨层观测如何形成候选及实际空间恢复。
- **本轮收敛决定：** 核心必留；独立定性图。目标层 Space F1 1.000/0.857，Adjacency F1 1.000/0.667。

**Fig. 11. Quantitative assessment of cross-source information substitution.**

- **图件来源：** Q04、X2 配对记录。
- **科学任务：** 用全部 11 栋预定历史建筑验证 R1–R4 的互补作用；重点比较 R3−R4。
- **本轮收敛决定：** 核心必留；候选覆盖及恢复有效 n=9，空间/邻接 n=11；同时保留全部四种配对对照。

**本节落点：** 不同几何载体能够为缺失工程结构提供互补信息，多源工程信息发现为证据驱动结构恢复提供实际基础。

## 5.2. Evidence-grounded structural and spatial reconstruction

### Experiment 3 — Structural reconstruction performance and mechanism analysis

**研究问题：** EGKR 能否利用可获得的工程信息恢复缺失墙体、建筑空间及相应邻接关系？其实际恢复收益由哪些方法机制支持？

**实验设计**

| 项目 | 内容 |
| --- | --- |
| 核心数据 | 12 栋历史建筑、46 个实际输入 |
| 输入条件 | Clean H0/H3、Severe missing H0/H3 |
| 主要方法 | CCR-Full、GeometryEvidence、EGKR |
| 核心指标 | Missing-wall recall、Wall surface F1、False-added wall area、Space F1、Adjacency F1；报告完整输入保持 |
| 机制对照 | 冻结与适配证据模型、共同原子单元、联合恢复及已保存的反馈对照 |
| 定性内容 | 实际墙体恢复、楼层空间分区、局部细节及空间邻接 |
| 进一步诊断（补充） | 冻结后 12 栋新建筑的独立 Paper E1 协议；完整 Q05、Q07 等保存于补充材料 |
| 已有实验来源 | C1、V4 E4–E6、Paper E1 |
| 数据依据 | `C1_RECONSTRUCTION.md`、V4 实验报告、Paper Validation `INFORMATION_RECOVERABILITY.md` |

**代表性实际结果：历史严重内部缺失 H3**

| 方法 | Missing-wall recall ↑ | Wall surface F1 ↑ | False-added wall area ↓ (m²) | Space F1 ↑ | Adjacency F1 ↑ |
| --- | ---: | ---: | ---: | ---: | ---: |
| CCR-Full | 0 | 0.96926 | 0 | 0.78365 | 0.55065 |
| GeometryEvidence | 0.28323 | 0.97538 | 48.91 | 0.79160 | 0.54917 |
| EGKR（冻结 Full-V4 结构） | 0.91794 | 0.99458 | 51.12 | 0.97218 | 0.93842 |

以上为 11 栋历史 H3 严重内部缺失建筑的宏平均；物理墙体指标来自 `C1_cases.json`。EGKR 在与 GeometryEvidence 相近的平均错误新增面积水平下，将缺失墙恢复率从 28.32% 提高至 91.79%，同时提高墙体 F1、空间 F1 与邻接 F1。这是具体的恢复—误增权衡结果，不作统计等效性或每栋建筑都保持相同误增的宣称。CCR 无显式补墙，误增为零与缺失恢复为零共同解释。

**完整输入与 H0 条件的结构保持及恢复（Table 7 保留完整五指标）：**

| 条件 | 方法 | n | Space F1 | Adjacency F1 | Missing-wall recall | Wall surface F1 | False-added area (m²) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Clean H0 | CCR-Full | 12 | 0.99731 | 0.99390 | NA | 1.00000 | 0 |
| Clean H0 | GeometryEvidence | 12 | 0.99577 | 0.98943 | NA | 0.99715 | 53.86 |
| Clean H0 | EGKR | 12 | 0.99577 | 0.98943 | NA | 0.99690 | 59.13 |
| Clean H3 | CCR-Full | 12 | 0.99506 | 0.98254 | NA | 1.00000 | 0 |
| Clean H3 | GeometryEvidence | 12 | 0.99352 | 0.97807 | NA | 0.99760 | 44.83 |
| Clean H3 | EGKR | 12 | 0.99577 | 0.98943 | NA | 0.99749 | 46.86 |
| Missing H0 | CCR-Full | 11 | 0.78365 | 0.55065 | 0 | 0.96926 | 0 |
| Missing H0 | GeometryEvidence | 11 | 0.99001 | 0.96952 | 0.99579 | 0.99663 | 62.55 |
| Missing H0 | EGKR | 11 | 0.99246 | 0.98251 | 0.99765 | 0.99647 | 65.97 |

完整输入的缺失墙恢复率无有效分母，保留 NA。结构保持是完整评价的一部分；不隐藏少量错误新增及负配对差值。

**代表性机制对照：相同历史严重内部缺失 H3 条件**

| 配置 | Space F1 |
| --- | ---: |
| Frozen Classifier-Cell | 0.79160 |
| Adapted-Classifier-Cell | 0.96972 |
| Adapted joint reconstruction（GEKR-Adapted） | 0.97218 |

机制分析重点：历史 H3 中证据模型的表达条件适配带来了主要恢复收益；共同原子单元基础上的联合计算进一步组织候选与空间分隔，并可结合原有其他条件下的配对消融说明其作用。完整输入与 H0 条件的结果一并呈现。正式写作时，C1 对 Full-V4 的真实结构继承与集成等价性应在方法配置中一次交代。上述 `GEKR-Adapted` 与 C1 的 `Full-V4` 在该严重缺失 H3 子集具有相同的 Space F1，但属于各自真实配置；机制对照不直接将 Full-V4 的外部处理变化归因于联合引擎。

**加强 Fig. 15–16 / Table 8 的现有机制证据（无需新增实验）：** 按以下实际控制逻辑组织 V4 E4–E6：GeometryEvidence（冻结评分 + CCR）→ Classifier-Cell（同冻结评分 + 原子单元）→ V4-Classifier-Cell（适配评分 + 原子单元）→ GEKR-Adapted（同适配评分 + 联合引擎）。Full-V4 为完整恢复结果，另行报告。必要时使用 V4 E6 的共享反馈假设池消融，不把不同候选或不同假设池的结果归于单一目标项。应完整呈现 H0/H3 的正、零、负变化。

| 已有 V4 综合配对证据 | 平均建筑 Space F1 差值 | 描述性 95% bootstrap 区间 |
| --- | ---: | --- |
| GEKR-V3 − Classifier-Cell | +0.00329 | [0.00146, 0.00550] |
| GEKR-Adapted − V4-Classifier-Cell | +0.00364 | [0.00211, 0.00513] |
| GEKR-V4 − GEKR-Adapted | 0 | [0, 0] |

来源：`reports/v4/EXPERIMENT_REPORT_V4.md` Section 7。该综合结果基于 12 栋历史建筑、328 条配对条件，按建筑聚类重采样 2,000 次，不等同于 C1 的 46 输入或单一 H3 子集。C1 建筑内 H 平均的 10,000 次 bootstrap 按自身定义报告。可在正文以简洁机制表和实际结构示例解释联合计算的作用，其他完整消融放补充材料。

**联合机制的条件差异（Fig. 16）：** 依据 `results/v4/tables/paired_building_bootstrap.csv`，GEKR-Adapted 相对 V4-Classifier-Cell 在共同候选和适配评分基础上的建筑级 Space F1 增量如下。

| V4 历史统计范围 | 配对条件数 | 建筑数 | 平均 Space F1 差值 | 95% bootstrap 区间 |
| --- | ---: | ---: | ---: | --- |
| H0 全部既有条件 | 52 | 12 | +0.00045 | [0.00000, 0.00135] |
| H3 全部既有条件 | 46 | 12 | +0.00056 | [0.00000, 0.00169] |
| 全部历史条件 | 328 | 12 | +0.00364 | [0.00211, 0.00513] |
| I4 组合退化 | 23 | 12 | +0.02093 | [0.01326, 0.02933] |

综合历史条件的 Adjacency F1 差值约 +0.00898，[0.00460, 0.01401]。H3 严重内部缺失 11 栋子集的 0.96972→0.97218 与上表 H3 所有 46 条条件是不同统计范围。共同池消融、反馈和联合机制的独立作用必须按其自身配对报告；V4 后加两个重评分项的最终权重为零。原报告中辅助切割长度项在已记录的假设中为零，不把其解释为独立性能增益。已有受控结果可支持真实联合机制的工程意义，无需新增算法研究。

**实验预期与纳入判断：** C1 已达到确认冻结结构恢复和集成的预期，尤其在水平表达退化情况下方法能有效利用证据；完整输入保持及误增风险需一并报告。证据适配达到明确的正向机制预期，是 H3 恢复收益主要来源；墙体—空间耦合与联合计算具有实际计算作用及较小、条件相关的独立收益，因此分别安排 Fig. 15 和 Fig. 16，避免以整体精度代替机制验证。

**逐段写作思路**

- **Paragraph 1 — Qualitative structural reconstruction：** 展示不同建筑的实际墙体、空间及拓扑重建结果。以真实几何对比建立读者对方法工作效果的认识。
- **Paragraph 2 — Overall reconstruction performance：** 比较完整与缺失条件的主要结构指标，突出研究所关注的严重内部缺失及水平信息退化条件下的优势。
- **Paragraph 3 — Building-level paired comparison：** 展示建筑级差值及实际样本分布，用配对统计支持方法在相应条件下的恢复能力。
- **Paragraph 4 — Representation-aware evidence interpretation：** 分析冻结和适配证据模型、共同原子单元及完整联合恢复对照，解释性能收益与方法设计之间的关系。
- **Paragraph 5 — Structural and spatial coupling：** 分析实际候选、物理墙体与空间分隔、邻接恢复的计算对应，突出局部证据在整体空间组织中的作用。
- **Paragraph 6 — Candidate availability and evidence interpretation（辅助诊断）：** 简要说明候选可获得性、证据判别、结构选择与空间实现是连续但不同的计算阶段。独立冻结 Paper-RAEK 在新建筑 actual R3 候选覆盖 100% 而真实缺失墙恢复为零；完整 Q05、Q07 和类型分组结果移至 Fig. S3–S4 及补充表，不作为最终 EGKR 的主要性能对照或主文核心图。

**Fig. 12. Qualitative comparison of structural and spatial reconstruction.**

- **图件来源：** R01、部分 R02。
- **科学任务：** 实际参考、缺失观测、CCR-Full、GeometryEvidence、EGKR 的墙体与空间结构对照。
- **本轮收敛决定：** 核心必留；R02 局部正确恢复、错误新增及拒绝案例作为补充或局部证据；完整 R02 放补充。

**Fig. 13. Spatial partition and topological correspondence.**

- **图件来源：** R05。
- **科学任务：** 验证物理结构恢复与实际空间分区、邻接关系、孤立节点及真实匹配的对应。
- **本轮收敛决定：** 核心必留；独立于 Fig. 12 的墙体恢复展示；区分整栋与目标层指标。

**Fig. 14. Quantitative evaluation of structural and spatial reconstruction.**

- **图件来源：** Q01、Q02、C1_cases.json。
- **科学任务：** 报告完整/缺失 H0/H3 的五项结构指标及建筑级配对，重点表达恢复率与错误新增面积的权衡。
- **本轮收敛决定：** 核心必留；Q02 配对统计并入或放补充；不重复绘制 Full-V4 与 EGKR 等价结果。

**Fig. 15. Effects of representation-aware engineering evidence interpretation.**

- **图件来源：** Q03、V4 E4–E6 的冻结/适配对照。
- **科学任务：** 控制共同候选与原子单元，验证表示适配本身的作用；比较 H0/H3 及已有相关条件。
- **本轮收敛决定：** 核心必留；使用实际 Classifier-Cell 与 V4-Classifier-Cell。联合及完整方法仅作为后续对照，不把整体差异全归于适配。

**Fig. 16. Effects of structural–spatial coupling and joint hypothesis evaluation.**

- **图件来源：** 部分 R04、V4 E6 共同候选池和假设池消融。
- **科学任务：** 控制评分及原子单元，展示实际直接选择、联合计算及工程反馈；按条件报告建筑级配对效应。
- **本轮收敛决定：** 核心必留；用 GEKR-Adapted 对 V4-Classifier-Cell。历史 H3 子集和综合 H3 46 条条件的差值不得混用；I4 为独立复杂退化条件。

**Table 7. Structural and spatial reconstruction performance.**

**Table 8. Mechanism-controlled evaluation of evidence interpretation and joint reconstruction.**

**本节落点：** 通过统一多源证据及空间组织计算，EGKR 将潜在工程信息转化为实际恢复墙体、建筑空间及拓扑，为工程知识重建奠定物理结构基础。

## 5.3. Executable engineering knowledge and model transformation

### Experiment 4 — Engineering knowledge reconstruction and executable queries

**研究问题：** 恢复后的物理结构如何形成具有实际身份、证据角色与工程依赖的知识对象，并支持对不同层次工程信息的真实访问？

**实验设计**

| 项目 | 内容 |
| --- | --- |
| 数据 | C1 全部集成模型及 C2 三栋固定查询案例 |
| 研究对象 | 恢复墙、建筑空间、工程空间、边界、共享界面、窗口、工程任务 |
| 知识组织 | A 决策证据、B 几何验证、C 工程依赖 |
| 评价内容 | 物理结构保持、对象身份及几何对应、RDF 回读、实际查询 |
| 查询类型 | Q1–Q4 |
| 已有实验来源 | C1 Integration、C2 Knowledge Queries |
| 数据依据 | `C2_KNOWLEDGE_AND_TRANSFORMATION.md`、`C2_knowledge_checks.json`、实际 RDF 及知识关系记录 |

| 查询 | 实际工程用途 |
| --- | --- |
| Q1 | 查询已接受恢复断言及其实际决策证据 |
| Q2 | 查询建筑空间及其物理墙体关联 |
| Q3 | 查询工程边界、对应空间及共享界面来源 |
| Q4 | 查询工程任务、热区、建筑空间及相关恢复断言的依赖路径 |

**逐段写作思路**

- **Paragraph 1：** 说明真实恢复结构如何组织为明确的工程知识对象，介绍集成结构及对象一致性结果。
- **Paragraph 2：** 通过实际建筑几何与知识图对象的对应展示建筑空间、墙体、开口、边界与共享界面关系。
- **Paragraph 3：** 以真实候选断言为中心，解释实际决策记录、后验几何验证及工程依赖的角色组织。
- **Paragraph 4：** 展示 Q1–Q4 的实际查询对象、返回关系及工程用途；必要时将查询返回对象与后续解析的实际几何区分。
- **Paragraph 5：** 总结显式知识在恢复结果解释、检查及工程模型装配中的作用，过渡到关系干预实验。

**实验预期与纳入判断：** C2 已实现明确的实际恢复断言、A/B/C 角色、几何身份关联及四类真实 RDF 查询，达到工程知识计算表达的预期。不要以实体数量或查询行数代替实际工程能力。真实对象对应与证据角色分别采用 Fig. 17、18，查询代表性结果汇入 Fig. 19，完整查询可在补充材料复核。

**Fig. 17. Geometry-linked engineering knowledge entities and spatial relationships.**

- **图件来源：** K01、K02。
- **科学任务：** 实际建筑几何、物理构件、空间、热区、共享界面与知识实体的身份及关系对应。
- **本轮收敛决定：** 核心必留；真实连通实例，不以节点数量衡量知识质量。

**Fig. 18. Evidence roles and engineering dependencies of reconstructed structural assertions.**

- **图件来源：** K03。
- **科学任务：** 围绕真实恢复断言展示 A 决策证据、B 事后观测验证与 C 工程依赖。
- **本轮收敛决定：** 核心必留；与 Fig. 17 分工，具体解释知识形成依据及使用角色。

### Experiment 5 — Knowledge-consistent engineering transformation

**研究问题：** 显式工程关系如何参与实际模型装配、工程一致性检查及可复现的 BEM 生成？

**实验设计**

| 项目 | 内容 |
| --- | --- |
| 数据 | C1 全部 46 个集成模型的一致性核验；C2 三栋固定历史建筑的关系干预；C3 对应共同 BEM 等价性核验 |
| 工程关系 | `hostedBy`、`bounds`、`pairedWith` |
| 实验方法 | 实际移除必要关系 → 执行转换检查 → 恢复关系 → 再生成 IDF |
| 干预数量 | 9 次 |
| 核心指标 | 转换响应、工程关系一致性、恢复后的 IDF 一致性 |
| 工程展示 | 真实历史建筑完整 DM–BIM–BEM 计算过程 |
| 已有实验来源 | C2、C3 IDF Equivalence |

**代表性实际结果**

| 验证内容 | 实际结果 |
| --- | ---: |
| C1 集成模型实际完成 | 46/46 |
| C1 规范化工程模型几何有效 | 46/46 |
| C1 工程知识语义有效 | 46/46 |
| C1 原建筑空间及原始邻接保持 | 46/46 |
| C1 RDF 边界回读一致 | 46/46 |
| C2 实际关系移除触发转换拒绝 | 9/9 |
| C2 关系恢复后 IDF 与原始输出一致 | 9/9 |
| C3 共同表示下 Full-V4 / Integrated 的 IDF 一致 | 12/12 |

验证来源：`results/final_consolidation/C1_cases.json`、`C1_independent_architectural_check.json`、`C2_knowledge_checks.json`、`C3_IDF_equivalence.json`。按照“Model consistency → Relation operationality → Reproducible assembly”三个证据层次组织 Exp. 5。46 条输入属于 12 栋固定历史建筑；9 条关系干预属于三栋固定建筑；12 条 IDF 等价性记录属于共同 BEM 的对应条件。三类核验分别报告，不能视为独立新求解或额外建筑。

**逐段写作思路**

- **Paragraph 1：** 介绍建筑空间、工程边界、窗口及规范共享界面如何通过真实工程关系进行装配，并报告 46 个集成模型的几何、语义、原建筑空间及邻接、RDF 边界回读一致性，建立整体工程模型有效性。
- **Paragraph 2：** 分析三种必要关系的实际干预过程及转换响应，具体呈现知识关系对工程计算的作用。
- **Paragraph 3：** 分析关系恢复后的 IDF 一致性，建立可验证、可复现模型生成的工程证据。
- **Paragraph 4：** 展示一个真实历史建筑从设计观测、多源候选、恢复结构、知识表示到 BEM 和模拟热需求的完整过程。
- **Paragraph 5：** 总结知识一致的工程转换能力，自然引入后续实际性能分析。

**实验预期与纳入判断：** 46/46 几何及语义核验和结构保持、九次实际关系删除与恢复、共同 BEM 的等价导出，共同满足知识一致性及可操作性验证目的。X3 的九次基础修订重算一致性可作为 Table 9 的辅助记录，详细运行成本及修订图谱转入补充材料。此处强调模型一致性、关系操作和完整转换三种能力。

**Fig. 19. Executable engineering knowledge queries and relation-based consistency verification.**

- **图件来源：** K04、K05、C1/C2 一致性核验。
- **科学任务：** 真实 Q1–Q4 查询；hostedBy、bounds、pairedWith 删除与恢复，显示工程关系的操作性。
- **本轮收敛决定：** 核心必留；46 个模型完整核验、9/9 拒绝与恢复 IDF 等价主要汇总于 Table 9；查询全量结果放补充。

**Fig. 20. End-to-end engineering model transformation from incomplete design observations.**

- **图件来源：** K07 历史不完整建筑部分。
- **科学任务：** 以真实运行过程展示从观测、候选、恢复、知识、热区/边界到实际 IDF 及模拟热需求。
- **本轮收敛决定：** 核心必留；public_02 移到 Fig. 29，避免重复公开应用流程。

**Table 9. Engineering knowledge operations and transformation consistency.**

**本节落点：** 工程知识重建使恢复结果能够进入实际查询与模型生成，显式对象关系构成可验证的工程计算基础。这是全文需要重点突出的 AEI 方法价值。

## 5.4. Multi-scale building performance fidelity

### Experiment 6 — Building and zone-level thermal performance evaluation

**研究问题：** 从恢复结构及工程知识生成的 BEM 能否提供具有实际参考一致性的建筑及空间性能计算？

**实验设计**

| 项目 | 内容 |
| --- | --- |
| 固定历史建筑 | 1196、2193、5914 |
| 输入条件 | Severe missing H0/H3 |
| 模型角色 | Reference、Observed-Partial、CCR-Full、Full-V4、EGKR |
| 运行制度 | Uniform、Differential |
| 性能通道 | Heating、Cooling |
| 评价尺度 | Building、Zone |
| 时间尺度 | Annual、Monthly、Hourly、Peak |
| 仿真工具 | EnergyPlus |
| 仿真计划 | 54 条共同 BEM 任务 |
| 实验控制 | 共同规范化转换、外围护与空间域核验、固定外围护控制、IDF 等价性 |
| 已有实验来源 | C3 Engineering Task Sufficiency |
| 数据依据 | `C3_comparisons.json`、`C3_envelope_audit.json`、`C3_IDF_equivalence.json`、`C3_fixed_envelope_comparison.json`、`C3_local_knowledge_performance_traces.json` |

54 条计划任务均成功完成。额外 8 条固定外围护控制与对应 Integrated 模型生成相同 IDF，属于模型一致性控制证据；实际求解源数量按缓存与去重审计说明。共同转换设置不意味着所有比较模型的实际工程几何完全相同。

**代表性实际结果：Differential cooling，三栋建筑宏平均**

| 方法 | Building annual relative error ↓ | Zone annual NMAE ↓ |
| --- | ---: | ---: |
| Observed-Partial | 1.13% | 10.85% |
| CCR-Full | 11.25% | 19.59% |
| EGKR | 0.33% | 1.55% |

**逐段写作思路**

- **Paragraph 1 — Annual building performance fidelity：** 分析年度供暖及制冷热需求与参考模型的对应关系，建立整体性能分析能力。
- **Paragraph 2 — Temporal performance correspondence：** 分析月度、参考峰值周逐时需求及残差，结合逐时和峰值误差验证实际动态性能。
- **Paragraph 3 — Multi-scale performance evaluation：** 比较建筑级年度相对误差和空间级 NMAE，重点分析内部结构恢复所提供的细粒度工程分析价值。
- **Paragraph 4 — Spatial thermal demand distribution：** 展示原生热区、共同参考区域热需求及有符号误差；通过真实建筑空间呈现局部计算结果。
- **Paragraph 5 — Local engineering knowledge and performance correspondence：** 结合 E06 真实案例，将恢复候选、空间依赖、共同参考区域及实际热需求建立对应。2193 的零映射对应无重叠区域；局部追踪用于整模型计算结果的工程解释。
- **Paragraph 6 — Engineering performance implications：** 总结 EGKR 对建筑整体及空间级性能分析的支持，过渡到不同任务所需工程信息的研究。

**实验预期与纳入判断：** C3 的实际共同 BEM 仿真及多尺度评价达到预期，特别是空间级任务取得具有实际工程意义的改善。年度总量验证、动态性能、尺度差异、空间分布和局部知识—性能对应承担不同科学作用，暂时各保留独立图。固定外围护的 8 条控制与对应 Integrated 的 IDF 相同，32/32 尺度—通道记录一致及充分；共同表示下 Full-V4 与 Integrated 12/12 对应 IDF 相同，属于共享求解源的工程一致性证据。图中使用模拟热需求与逐时平均负荷，不采用实测或实际 HVAC 用电术语。

**Fig. 25 的具体研究定位：** 现有 E06 版面不足不是删除科学内容的依据。完整保留 1196、2193、5914 三个真实追踪案例，后续根据可读性决定展示哪些局部。1196 中部分区域并非每个误差都改善；2193 CCR 的两个参考区域为零映射且实际空间覆盖为零；0.1 m 候选片段不归因整段墙及整个局部性能变化。该图连接工程知识与真实计算结果，属于候选主文图，若后续表达不理想则转 Fig. S7。

**Fig. 21. Annual thermal-demand correspondence with reference building models.**

- **图件来源：** E01。
- **科学任务：** 建筑年度供暖/制冷热需求与参考模型的对应，建立常规工程保真验证。
- **本轮收敛决定：** 保留；三栋建筑及重复条件分开计数，不以小样本 R² 作为主要证据。

**Fig. 22. Monthly and hourly thermal-demand fidelity.**

- **图件来源：** E02。
- **科学任务：** 月度需求、参考峰值周逐时结果及残差，验证动态性能。
- **本轮收敛决定：** 保留独立图；完整逐时、峰值统计列于 Table 10。

**Fig. 23. Building-level and zone-level thermal-demand errors.**

- **图件来源：** E03。
- **科学任务：** 从建筑总量误差深化到共同参考区域的空间 NMAE，体现恢复知识的细粒度性能价值。
- **本轮收敛决定：** 核心必留；Uniform/Differential、heating/cooling 均保留；5%/10% 容差分别适用相应指标。

**Fig. 24. Spatial thermal-demand distributions and common reference-region errors.**

- **图件来源：** E04。
- **科学任务：** 通过真实几何展示原生热区热需求、共同参考区域分配、有符号空间误差及覆盖程度。
- **本轮收敛决定：** 核心必留；补齐 Observed-Partial；区分未覆盖与真实零需求，色标按展示范围核对。

**Fig. 25. Local correspondence between reconstructed engineering knowledge and thermal performance.**

- **图件来源：** E06。
- **科学任务：** 在同一真实局部案例中连接恢复断言、相关工程空间与共同参考区域实际热需求。
- **本轮收敛决定：** 正文暂留、优先级低于 Fig. 23–24；1196/2193/5914 全部追踪保留，后续看实际表达再选。不是单墙性能因果效应。

**Table 10. Multi-scale thermal-demand evaluation.**

**本节落点：** 通过恢复内部建筑结构及一致性工程转换，EGKR 提供支持更加精细的空间级性能分析的信息基础；多尺度性能结果进一步揭示工程知识的实际作用。

## 5.5. Task-dependent engineering value of reconstructed information

### Experiment 7 — Engineering task sufficiency and information requirements

本实验包括两个正文核心子实验（7.1、7.2）和一个辅助子实验（7.3），从实际恢复模型的工程任务结果进一步研究内部结构知识在不同评价尺度及运行工况下的价值。正文图件集中于 C3 与 C4；固定恢复路径、完整阈值敏感性及工况配对细节保留在补充材料及 Discussion。

### Experiment 7.1 — Multi-scale engineering task sufficiency

**研究问题：** 仅观测模型及恢复模型在建筑级和空间级任务上具有怎样的实际支持能力？额外恢复的信息如何改变任务状态？

**实验设计**

| 项目 | 内容 |
| --- | --- |
| 数据 | 三栋 C3 固定建筑 |
| 方法角色 | Observed-Partial、CCR-Full、EGKR |
| 任务尺度 | Building、Zone |
| 研究阈值 | 建筑年度误差 5%；空间年度 NMAE 10% |
| 对照关系 | CCR-Full → EGKR；Observed-Partial → EGKR |
| 任务状态 | Sufficient / Insufficient |
| 统计单位 | 每个基线 48 条记录：3 建筑 × 2 信息条件 × 2 工况 × 2 通道 × 2 尺度 |
| 已有实验来源 | C3 transitions 与 S 系列结果 |

**实际结果**

| 基线 | I→S | S→S | I→I | S→I |
| --- | ---: | ---: | ---: | ---: |
| CCR-Full | 32 | 16 | 0 | 0 |
| Observed-Partial | 4 | 44 | 0 | 0 |

相对于 Observed-Partial 的四条不足转充分记录全部来自空间级制冷任务。该现象集中体现内部结构恢复对更高空间信息需求任务的具体价值；已充分任务也构成有意义的工程信息需求证据。

**逐段写作思路**

- **Paragraph 1：** 建立建筑级与空间级任务的共同评价框架及充分性状态。
- **Paragraph 2：** 分析两种评价尺度之间的关系，展示建筑级任务充分但空间级仍具有额外信息需求的情况。
- **Paragraph 3：** 展示两个实际基线的完整状态迁移与分层统计。
- **Paragraph 4：** 重点讨论恢复内部空间信息对更加精细的空间级制冷任务所提供的具体支持。

**实验预期与纳入判断：** 任务状态研究已达到预期。Observed-Partial 有 44/48 条原本充分的记录，其余四条改善集中在空间级制冷，直接体现针对更高空间信息需求任务的恢复价值。CCR-Full 的 32 条改善反映完整模型对照的工程收益。两个对照必须同时保留。

**Fig. 26. Engineering task sufficiency across building and zone scales.**

- **图件来源：** S01。
- **科学任务：** 在建筑/空间二维评价中分析 5%/10% 容差下的任务支持能力。
- **本轮收敛决定：** 核心必留；新 Paper E5A 仅为独立协议的辅助证据。

**Fig. 27. Changes in engineering task sufficiency after structural knowledge reconstruction.**

- **图件来源：** S02。
- **科学任务：** 完整呈现两个基线的任务状态迁移，揭示恢复知识对更高空间信息需求任务的价值。
- **本轮收敛决定：** 核心必留；CCR 32/48、Observed 4/48 不足转充分；两基线同分母、三栋独立建筑。

补充机制证据：Paper E5A 的四栋固定新建筑在 Differential 下，Reconstructed 的建筑级供暖 4/4 达标、空间供暖 2/4 达标；该结果可用于支持尺度需求现象，按独立 Paper-RAEK 协议标注，不与 C3 合并为 EGKR 主文统计。

### Experiment 7.2 — Operating-condition-dependent information requirements

**研究问题：** 建筑运行制度如何影响内部空间结构知识的工程价值？相同观测下的不同物理配置对实际任务具有怎样的影响？

**实验设计**

| 项目 | 内容 |
| --- | --- |
| 数据 | C3 历史共同 BEM 建筑及 C4 两个受控歧义案例 |
| 工况 | Uniform、Differential |
| 物理配置 | 各实际恢复模型、预设 Open / Partitioned 结构 |
| 实验控制 | 对 C4 核验同一观测路径与 SHA，外围护、热工及气象设置保持相应一致，运行制度按实验设计变化 |
| 指标 | 建筑年度误差、空间年度 NMAE、实际月度及空间热需求 |
| 已有实验来源 | C3、C4；C4 继承 Paper E5B 的真实结果 |

**代表性实际结果：C4，以 Partitioned reference 为固定评价方向**

| 工况 | 建筑级年度制冷误差 | 空间级年度制冷 NMAE |
| --- | ---: | ---: |
| Uniform | 0.102% | 1.023% |
| Differential | 16.114% | 62.203% |

**逐段写作思路**

- **Paragraph 1：** 分析共同 BEM 实验中相同模型在两种工况下的实际误差变化，保留上升、下降及持平结果。
- **Paragraph 2：** 通过真实受控案例说明同一观测可以对应不同隐藏物理结构，建立空间分隔与热区组织的实际对应。
- **Paragraph 3：** 分析 Uniform/Differential 下建筑级和空间级性能差异，连接真实热需求及共同区域误差。
- **Paragraph 4：** 提炼任务相关工程信息需求的研究发现，解释恢复内部空间知识为什么对部分运行条件和空间任务具有重要价值。

本子实验是工程信息需求的深化分析，具有独立科学价值，宜与任务充分性共同构成正面的研究结果。

**实验预期与纳入判断：** C4 同观测下的预设物理结构实验达到其任务信息需求研究目的。两种结构共享实际观测及控制条件，统一工况与差异工况的空间制冷误差差异非常明显。它提供的是内部空间知识工程价值的正面研究发现；以同观测、不同物理结构与真实热工结果的对应构成 Fig. 28。受控案例使用无窗外围护、固定评价方向，两个真实求解情景不描述成算法自动穷举获得的全部物理解释。

**Fig. 28. Structural information requirements under different building operating regimes.**

- **图件来源：** L01、L02、部分 S03。
- **科学任务：** 同观测 Open/Partitioned 的实际受控物理配置及 Uniform/Differential 热需求，解释任务对结构知识的需求。
- **本轮收敛决定：** 核心必留；固定 Partitioned reference 的评价方向，保留两案例；S03 全量工况分析放补充。

### Experiment 7.3 — Engineering value along the recovery path

**研究问题：** 随着结构恢复阶段逐步推进，实际工程任务误差及充分状态如何变化？

**实验设计**

| 项目 | 内容 |
| --- | --- |
| 路径 | K0 → K1 → K2 → K3 |
| 固定建筑 | 1196、2193、5914 |
| 评价任务 | 建筑级、空间级供暖及制冷，两种运行制度 |
| 路径记录 | 24 |
| 评价内容 | 实际空间结构、性能误差变化、首次充分状态 |
| 已有实验来源 | X5 Recovery Path Sufficiency |

**实际结果**

| 首次充分状态 | 路径数 |
| --- | ---: |
| K0 | 22 |
| K1 | 0 |
| K2 | 0 |
| K3 | 2 |

另有四条误差非单调路径。1196 为初始已经充分且继续恢复的真实案例；5914 为最终恢复后空间级制冷首次达到充分的案例。

**逐段写作思路**

- **Paragraph 1：** 介绍已有固定恢复路径及各阶段真实模型。
- **Paragraph 2：** 分析结构恢复推进过程中的任务误差变化。
- **Paragraph 3：** 对比初始充分任务和最终才充分的空间级制冷任务。
- **Paragraph 4：** 讨论恢复程度与任务信息需求之间的联系，为早期设计逐步丰富信息的工程意义提供辅助证据。

**实验预期与纳入判断：** X5 原预期包括具有解释力的中间恢复状态；实际没有 K1/K2 首次充分的记录，但初始充分与最终充分的任务差异及非单调路径仍有价值。保持固定恢复顺序与所有实际状态，不提升为最小充分知识发现机制。正文可在 Discussion 引用关键结果，完整 X04 转入 Fig. S10。S04 的容差敏感性为 Fig. S8，S03 的完整工况配对为 Fig. S9。

**Table 11. Engineering task sufficiency and state transitions.**

**本节落点：** 通过实际工程计算，说明内部空间知识的价值与分析任务的尺度、通道和运行条件相联系，从完整模型生成进一步深化到工程信息需求研究。

## 5.6. Public building applications

### Experiment 8 — Engineering application and interoperability

**研究问题：** 所提出的工程知识重建与转换过程如何在实际公开设计模型中运行，并提供可执行的建筑工程分析模型？

**实验设计**

| 项目 | 内容 |
| --- | --- |
| 公开案例 | `public_02`、`public_04`、`public_07`、`public_10` |
| 输入条件 | Original、Controlled missing |
| 实际管线 | Paper-compatible、EGKR（Integrated-EGKR） |
| 工程阶段 | 几何处理、空间生成、工程知识、边界验证、IDF 导出、实际模拟 |
| 计划模型条件 | 16 |
| 计划仿真任务 | 32 |
| 主要成功展示 | `public_02` 的两种输入、两条管线 |
| 互操作细节（补充） | `public_10` 的 Paper-compatible 导出及真实窗口修复；不是 EGKR 成功案例 |
| 已有实验来源 | C5 Public Application |

**实际运行结果**

| 工程管线 | 模型转换完成 | 计划仿真任务成功 |
| --- | ---: | ---: |
| Paper-compatible | 4/8 | 8/16 |
| Integrated-EGKR | 2/8 | 4/16 |
| 合计 | 6/16 | 12/32 |

`public_02` 在 Original 输入下两条管线均生成 30 个建筑空间，Controlled missing 下分别生成 22 和 15 个建筑空间。对真实空间划分、工程模型及模拟结果进行展示，采用实际模型输出及转换状态评价其工程用途。完整失败记录及预算限制通过阶段状态矩阵和配套表格呈现。

**逐段写作思路**

- **Paragraph 1 — Public building application settings：** 介绍四个公开建筑及其实际几何特征。
- **Paragraph 2 — End-to-end public building transformation：** 重点展示 public_02 的原始与缺失输入条件下实际建筑空间、知识关系、工程热区及 BEM 生成过程。
- **Paragraph 3 — Engineering model and performance outputs：** 展示两条管线及不同输入的工程模型和实际热需求，讨论空间表示及工程输出的具体差异。
- **Paragraph 4 — Interoperability and engineering applicability：** 汇总全部计划条件的实际执行状态，交代几何处理、空间组织及导出兼容性等实际工程条件；区分上游失败、预算超限与未进入求解的任务。
- **Paragraph 5 — Engineering application implications：** 总结真实工程案例对 EGKR 完整计算过程与早期建筑性能分析价值的展示作用。

**实验预期与纳入判断：** C5 部分达到预期。public_02 已完成两种输入下的实际 EGKR 工程链路，适合作为主要应用案例。四个固定模型的全部执行状态保留完整分母；20 条未完成计划仿真属于上游转换失败或预算超限，不能当作 EnergyPlus 已启动后求解失败。Fig. 30 暂为正文候选，后续允许转为 Table 12。public_10 的成功与窗口顶点兼容修复属于 Paper-compatible 管线，A03 进入补充材料，不占用 EGKR 核心方法应用图。

**Fig. 29. Engineering knowledge reconstruction and BEM generation for a public building model.**

- **图件来源：** A02、K07 public_02 部分。
- **科学任务：** 真实公开建筑原始与受控缺失条件下的空间、知识、工程模型及模拟输出。
- **本轮收敛决定：** 保留独立工程应用示例；两管线 30/30、22/15 空间为输出而非参考真值。

**Fig. 30. Engineering transformation outcomes and interoperability assessment.**

- **图件来源：** A04。
- **科学任务：** 完整四个公开建筑、两种输入及两条管线的阶段执行状态。
- **本轮收敛决定：** 保留候选；后续若需减图可转为 Table 12；完整失败及未进入求解状态不得从分母剔除。

**Table 12. Public building transformation and simulation outcomes.**

**本节落点：** 将前面受控实验中验证的研究机制落实到真实公开建筑的完整工程计算过程，形成与原参考论文相近的工程应用闭环。

---

# 6. Discussion

## 本章叙事目标

Discussion 主要承担研究发现深化、工程信息学意义提炼与应用价值讨论，不是结果章节的重复，也不是集中堆积各种自我否定表述。研究适用条件及未来发展统一、准确地交代。

## 6.1. Implicit engineering information and representational flexibility

### Paragraph 1 — Engineering information beyond explicit geometry

- 结合 Exp. 1–2 的候选覆盖和实际信息干预，讨论工程信息为何可以通过不同几何载体及建筑上下文得到表达。
- 突出几何表达形式、隐含工程结构及信息可获得性之间的关系。

### Paragraph 2 — Complementarity and representation-aware interpretation

- 结合 H0/H3、R1–R4 和真实证据适配对照，讨论多源信息互补与证据解释的作用。
- 讨论候选可获得性、证据模型的利用能力及最终结构生成之间的联系。
- 结合新建筑候选诊断，说明如何理解不同建筑组织与信息条件对恢复机制的影响。

### Paragraph 3 — Implications for early-stage design representation

- 讨论灵活的早期建筑表达如何为后续工程信息获取提供潜在基础。
- 将工程信息发现与设计模型丰富过程、面向分析的模型转换联系起来。
- 提炼方法对于具有楼层组织规律及隐含结构线索的建筑设计模型的应用意义。

## 6.2. From structural reconstruction to operational engineering knowledge

### Paragraph 1 — Engineering meaning of reconstructed structures

讨论恢复的物理构件、建筑空间与拓扑如何获得可用于工程计算的对象身份及关系，并成为后续规范化工程模型的基础。

### Paragraph 2 — Evidence roles and engineering dependencies

- 从 A/B/C 知识组织出发，讨论实际决策、观测验证和工程依赖的不同作用及统一表示价值。
- 结合真实候选及对象关系，说明恢复信息如何获得可查询和可验证的工程知识形式。

### Paragraph 3 — Knowledge-consistent transformation

- 结合必要关系删除与恢复实验，讨论工程语义与实际模型装配之间的联系。
- 说明工程关系如何支持一致性检查及可复现的 BEM 生成。
- 突出 AEI 关注的显式工程知识与知识密集型工程活动。

### Paragraph 4 — Engineering knowledge management implications

- 结合 X3 已有知识修订实验，讨论设计观测变化、知识关系修订及模型重新生成的一致性价值。
- 保留实际 9 次修订的一致性证据；后续高效局部更新可作为工程扩展方向。
- 本段不另行确立独立的增量计算创新。

## 6.3. Task-dependent value and practical engineering implications

### Paragraph 1 — Task-specific information requirements

- 综合建筑与空间级性能结果、任务状态迁移及容差敏感性，讨论不同分析任务对于内部结构知识的实际需求。
- 说明恢复信息可以提供更加细粒度的空间性能分析能力。

### Paragraph 2 — Operating conditions and spatial information

- 结合 C4 同观测不同结构的受控性能实验，讨论运行制度与空间知识需求之间的关系。
- 将内部结构的工程价值从静态几何准确性拓展至具体工程计算需求。

### Paragraph 3 — Information reconstruction along design development

- 结合 X5 固定恢复路径结果，讨论早期设计信息逐步丰富过程中的任务支持变化。
- 初始充分及最终恢复后充分两类现象共同说明信息需求具有任务差异。
- 将 X4 预算分配作为可选补充探索，后续研究可进一步发展任务导向的信息获取机制。

### Paragraph 4 — Practical applications and future development

- 总结真实公开建筑应用及其对完整工程链路的验证。
- 集中说明输入模型范围、历史实验与新建筑协议、复杂建筑几何兼容性及当前研究规模。
- 提出后续在多种建筑结构分布、复杂几何处理及任务导向知识获取等方向的工程拓展。

## Discussion 的研究提升

| 层次 | 需要提炼的研究意义 |
| --- | --- |
| 信息层 | 理解建筑灵活几何表达中包含的潜在工程信息及其互补作用。 |
| 知识层 | 建立实际恢复证据、物理结构、显式工程知识与模型计算之间的联系。 |
| 工程层 | 理解不同性能任务对建筑内部结构信息的实际需求。 |

---

# 7. Conclusion

## 逐段写作思路

### Paragraph 1 — Research problem and proposed framework

简要回顾早期设计观测与工程分析需求之间的信息缺口，概括本文提出的 EGKR 及其从隐含信息到可执行工程模型的完整计算过程。

### Paragraph 2 — Engineering information discovery and reconstruction

总结多源信息发现、水平表达条件适配、跨层信息替代及实际结构—空间恢复的主要结果，突出方法对既有设计信息的利用能力。

### Paragraph 3 — Executable engineering knowledge and performance analysis

总结恢复断言、A/B/C 知识角色、工程查询、实际关系干预和一致性 BEM 生成，并报告建筑级与空间级性能分析中的关键工程结果。

### Paragraph 4 — Engineering implications

总结工程知识重建对早期建筑设计与性能分析的实际意义，突出任务尺度及运行条件相关的信息需求，回到本文研究目标：建立从不完整设计观测、工程信息发现、知识重建到实际建筑性能计算的自动化途径。

结论保持简洁，不重新展开全部实验、提出未经验证的新方法或复述完整相关工作。

---

# Declarations

正式稿按照目标期刊最新要求准备 CRediT author statement、Declaration of competing interest、Funding、Acknowledgments 及其他必要声明。本规划不预填未经确认的作者、资助或利益冲突信息。

# Data and code availability

- 主要研究仓库：[paper_fur](https://github.com/tobyal/paper_fur)。
- 最终研究代码及实验：[research/final-consolidation](https://github.com/tobyal/paper_fur/tree/research/final-consolidation)。
- 论文候选图表：[research/paper-figures-v2 / figures/paper_v2](https://github.com/tobyal/paper_fur/tree/research/paper-figures-v2/figures/paper_v2)。
- 完整原始几何、RDF、IDF、SQL、逐时结果及去重求解记录以实际项目服务器归档为准。
- 正式提交前确定可公开的数据、复现脚本、依赖版本、固定提交标识、参考数据授权及最终图件位置。

# References

## 引言文献索引（Introduction Narrative V2）

本索引为写作阶段稳定引用键，不是投稿时最终参考文献序号。I01–I16 是上一轮确定的核心候选库，I17–I21 是已核对的补充候选。引言中可选择最直接的 12–16 篇；完整 Related Work 的其他文献见第 2 章写作备忘。Lilis 的 2026a / 2026b 为本文暂定区分方式，最终按参考文献管理软件规则整理。

### 核心候选文献

| 写作索引 | 文献及出版信息 | 在本文中支撑的内容 | 使用位置 |
| --- | --- | --- | --- |
| I01 | Purup, P. B., & Petersen, S. (2020). *Requirement analysis for building performance simulation tools conformed to fit design practice*. Automation in Construction, 116, 103226. [DOI](https://doi.org/10.1016/j.autcon.2020.103226) | 早期设计活动与适合建筑师的性能工具需求。 | P1 |
| I02 | Wang, C., Lu, S., Chen, H., Li, Z., & Lin, B. (2021). *Effectiveness of one-click feedback of building energy efficiency in supporting early-stage architecture design: An experimental study*. Building and Environment, 196, 107780. [DOI](https://doi.org/10.1016/j.buildenv.2021.107780) | 快速性能反馈的实际设计实验及工程价值。 | P1 |
| I03 | Picco, M., Lollini, R., & Marengo, M. (2014). *Towards energy performance evaluation in early stage building design: A simplification methodology for commercial building models*. Energy and Buildings, 76, 497–505. [DOI](https://doi.org/10.1016/j.enbuild.2014.03.016) | 有限输入、模型简化与性能计算要求。 | P1、P5 |
| I04 | Xiao, J., Wang, Q., Li, Y., Yu, Z., Zhou, H., & Lin, B. (2026). *A fully automated DM-BIM-BEM pipeline enabling graph-based intelligence, interoperability, and performance-driven early design*. Advanced Engineering Informatics, 75, 104824. [DOI](https://doi.org/10.1016/j.aei.2026.104824) · [开放全文 arXiv v2](https://arxiv.org/html/2601.16813v2) | 主要参考论文；设计—分析转换、空间生成、知识表示及拓扑—性能联系。 | P1、P2、P4、P5 |
| I05 | Chen, H., Li, Z., Wang, X., & Lin, B. (2018). *A graph- and feature-based building space recognition algorithm for performance simulation in the early design stage*. Building Simulation, 11, 281–292. [DOI](https://doi.org/10.1007/s12273-017-0412-x) | BTG、几何关系及局部特征用于空间识别。 | P2/P3 |
| I06 | Xiao, J., Zhou, H., Yang, S., et al. (2024). *A CAD-BEM geometry transformation method for face-based primary geometric input based on closed contour recognition*. Building Simulation, 17, 335–354. [DOI](https://doi.org/10.1007/s12273-023-1081-6) | 面几何、闭合轮廓及建筑空间生成；CCR 技术基础。 | P2/P3 |
| I07 | Dogan, T., Reinhart, C., & Michalatos, P. (2016). *Autozoner: an algorithm for automatic thermal zoning of buildings with unknown interior space definitions*. Journal of Building Performance Simulation, 9(2), 176–189. [DOI](https://doi.org/10.1080/19401493.2015.1006527) | 内部空间边界尚未明确时的工程性能建模需求；热区生成基础。 | P2 |
| I08 | Ying, H., & Lee, S. (2021). *Generating second-level space boundaries from large-scale IFC-compliant building information models using multiple geometry representations*. Automation in Construction, 126, 103659. [DOI](https://doi.org/10.1016/j.autcon.2021.103659) | 第二级空间边界缺失、错误及其在性能模型中的作用。 | P2 |
| I09 | Lilis, G. N., Wang, M., Katsigarakis, K., & Rovas, D. (2026a). *BIM geometric error detection for building energy model generation*. Journal of Building Engineering, 115667. [DOI](https://doi.org/10.1016/j.jobe.2026.115667) | 表面、几何冲突、空间定义问题与 BEM 生成的关系。 | P2 |
| I10 | Lilis, G. N., Bouquerel, M., Wang, M., Katsigarakis, K., Korolija, I., & Rovas, D. (2026b). *Automated generation of building energy model geometry from BIM-derived space and opening volumes*. Automation in Construction, 185, 106840. [DOI](https://doi.org/10.1016/j.autcon.2026.106840) | 利用空间及开口体积生成热工边界，支撑空间知识的工程用途。 | P2/P4 |
| I11 | Lilis, G. N., Wang, M., Katsigarakis, K., Mavrokapnidis, D., Korolija, I., & Rovas, D. (2025). *BIM-based semantic enrichment and knowledge graph generation via geometric relation checking*. Automation in Construction, 173, 106081. [DOI](https://doi.org/10.1016/j.autcon.2025.106081) · [开放全文存档](https://discovery.ucl.ac.uk/id/eprint/10205692/) | 几何关系推导缺失语义知识；Section 4.3 / Fig. 6 区分 primary / derived knowledge gaps。 | P3、P4 |
| I12 | Wang, M., Lilis, G. N., Mavrokapnidis, D., Katsigarakis, K., Korolija, I., & Rovas, D. (2024). *A knowledge graph-based framework to automate the generation of building energy models using geometric relation checking and HVAC topology establishment*. Energy and Buildings, 325, 115035. [DOI](https://doi.org/10.1016/j.enbuild.2024.115035) | 几何关系、工程拓扑与 BEM 生成的连续知识计算。 | P4 |
| I13 | Utkucu, D., & Sacks, R. (2025). *Ontology for holistic building performance modeling and analysis*. Automation in Construction, 175, 106197. [DOI](https://doi.org/10.1016/j.autcon.2025.106197) | 面向建筑性能分析的显式知识表示与本体化模型。 | P4 |
| I14 | Li, Y., Xiao, J., Zhou, H., & Lin, B. (2026). *From geometry to graph: Automation of building performance modeling via convex graph encoding*. Automation in Construction, 183, 106815. [DOI](https://doi.org/10.1016/j.autcon.2026.106815) | CUGER 统一图表示连接建筑几何、工程仿真与空间级性能应用。 | P4 |
| I15 | Chen, Y., & Hong, T. (2018). *Impacts of building geometry modeling methods on the simulation results of urban building energy models*. Applied Energy, 215, 717–735. [DOI](https://doi.org/10.1016/j.apenergy.2018.02.073) | 热区划分及楼层建模影响建筑负荷、设备容量与模拟能耗。 | P5 |
| I16 | Shin, M., & Haberl, J. S. (2019). *Thermal zoning for building HVAC design and energy simulation: A literature review*. Energy and Buildings, 203, 109429. [DOI](https://doi.org/10.1016/j.enbuild.2019.109429) | 热区组织的工程定义、建模与性能分析基础。 | P5 |

### 补充文献及相关工作衔接

| 写作索引 | 文献及出版信息 | 使用建议 |
| --- | --- | --- |
| I17 | Belsky, M., Sacks, R., & Brilakis, I. (2016). *Semantic enrichment for building information modeling*. Computer-Aided Civil and Infrastructure Engineering, 31(4), 261–274. [DOI](https://doi.org/10.1111/mice.12128) | P3 可选；主要用于 Related Work 2.2，语义丰富与工程互操作。 |
| I18 | Forth, K., & Borrmann, A. (2024). *Semantic enrichment for BIM-based building energy performance simulations using semantic textual similarity and fine-tuning multilingual LLM*. Journal of Building Engineering, 95, 110312. [DOI](https://doi.org/10.1016/j.jobe.2024.110312) | Related Work 2.2，说明面向性能建模的语义属性补充。 |
| I19 | Liao, X., Li, B., Li, N., Du, C., Zhang, S., Li, G., & Tang, C. (2026). *Semi-automated reconstruction and editing of building energy models from vector floor plans*. Automation in Construction, 185, 106882. [DOI](https://doi.org/10.1016/j.autcon.2026.106882) | Related Work 2.1，结构化中间表示、矢量平面图重建与 BEM 生成。 |
| I20 | Shin, M., & Haberl, J. S. (2022). *A procedure for automating thermal zoning for building energy simulation*. Journal of Building Engineering, 46, 103780. [DOI](https://doi.org/10.1016/j.jobe.2021.103780) | P5 或 Related Work 2.3，自动热区组织及负荷计算。 |
| I21 | Choi, H., Lee, C., Lee, J., Han, C., Yu, S., & Kim, J. (2026). *When Is a Room Error an HVAC Error? A Task-Aware Evaluation Framework for Floor-Plan Room Reconstruction Using Thermal-Zone Proxies and Design Loads*. Buildings, 16(23), 4703. [DOI](https://doi.org/10.3390/buildings16234703) · [期刊全文（2026-11-24）](https://www.mdpi.com/2075-5309/16/23/4703) | P5 可选或 Related Work 2.3，支持结构恢复评价与工程目标之间的联系；明确其设计负荷及热区代理设置。 |

## 引用管理与核验说明

- 本轮已通过出版商页面、DOI 或可访问文献记录核对上述核心候选文献的题名及 DOI，并核查 Xiao (2026) 可访问全文和 Lilis (2025) Section 4.3 的关键内容。其余论文按实际可访问的摘要或章节使用，不声称全部精读全文。
- 完整作者列表、卷期及文章号在正式 References / BibTeX 整理时由 DOI 元数据复核；I06 的完整作者列表、I09 的卷期以及 I21 的 DOI 登记状态等仍需提交前确认。I21 可直接访问期刊页面，其页面在本轮检索中标注 DOI 登记中。
- 上一轮提到的 Schlueter & Thesseling、O'Brien et al.、Mediavilla et al. 等仍可作为相关工作补充检索线索；本轮不将未明确核对完整书目信息的条目放入核心编号库。
- 英文论证底稿中的 `[Ixx]` 是写作占位键，不能直接作为投稿引用编号；需要导入文献管理软件，按最终出现顺序重排。
- 相关研究证明各自的工程问题与方法基础；EGKR 的多源信息实际替代、结构恢复性能、A/B/C 知识表示及任务充分性依据本文真实实验。避免把前人的研究结果写成本文的创新，或把本文的机制发现提前归给其他文献。
- 本索引主要服务 Introduction 和 Related Work。除相应文献引用位置外，本轮不扩展研究方法、实验或最终论文图表体系。

# Supplementary materials

保留所有原始实验与完整 V2 图册。主文之外的候选包括 Paper-RAEK 新建筑机制诊断（Q05/Q07）、表达与证据守卫（X01）、基础知识修订与运行时间（X02）、固定预算探索（X03）、恢复路径（X04）、阈值敏感性（S04）、完整工况分析（S03）及特定窗口兼容性（A03），并保留定性案例、实际查询、完整配对统计、共同 BEM 及外围护控制。辅助结果仅在对应 Discussion 论证需要时引用，不新增核心方法或研究贡献。具体 Fig. S1–S12 见附录 D。

---

# 写作规划附录（内部研究指导，不作为正式论文正文附录编号）

## A. 全文核心思想与叙事逻辑

### A.1. 三个研究层次的主次关系

| 研究层次 | 在论文中的作用 |
| --- | --- |
| Engineering information recoverability | 核心研究发现与方法设计依据 |
| Evidence-grounded engineering knowledge reconstruction | 研究主体、核心计算方法与创新 |
| Knowledge-consistent model transformation | 完整工程目标与计算实现 |
| Task-dependent engineering assessment | 方法价值验证与科学发现深化 |

**知识重建是主体，工程模型转换是目标，任务充分性是工程价值。**

本文的基本故事是：早期设计表达与工程分析之间存在信息缺口，而隐含工程信息可从多个几何来源及建筑上下文得到支持。EGKR 通过证据发现与解释恢复建筑结构，通过原子空间和物理墙体关系形成建筑空间，通过显式知识表达组织恢复依据和工程依赖，最终通过一致性转换生成可执行的 BEM。多尺度实际性能计算进一步说明恢复知识的任务相关价值。

### A.2. 四项应当重点突出的实际方法优势

1. **Multi-source information utilization：** 统一利用水平面、几何连续性、跨层结构等潜在工程信息，发挥信息来源之间的互补作用；实际优势在历史 H3 与 X2 干预实验中得到体现。
2. **Structure-aware spatial reconstruction：** 将局部墙体证据与原子空间、实际分隔及建筑拓扑建立计算耦合，形成具有物理结构支持的建筑空间。
3. **Operational engineering knowledge：** 组织实际恢复断言、决策证据、后验验证和工程依赖，支持真实 RDF 查询、关系一致性检查及模型装配。
4. **Multi-scale engineering analysis support：** 通过一致性模型转换实现实际 EnergyPlus 热需求计算，增强空间级性能任务的工程信息支持，并评价不同任务的信息需求。

### A.3. 三个研究发现及其证据

| 研究发现 | 方法落实 | 代表性证据 |
| --- | --- | --- |
| 工程信息分布于多种几何载体，并存在条件性互补与替代 | 多源候选、统一片段、表达条件适配 | Exp. 1 H0/H3 来源覆盖；Exp. 2 R3−R4 实际恢复增量 53.10 个百分点；Exp. 3 H3 恢复性能 |
| 工程信息通过结构化解释及显式关系获得实际计算意义 | 墙体—空间计算、恢复断言、A/B/C 知识、RDF 回读 | C1 46/46 结构保持；Q1–Q4；C2 九次关系干预及恢复后的 IDF 一致 |
| 恢复知识的工程价值与分析任务及运行条件相关 | 共同 BEM、空间映射、多尺度性能及充分性 | C3 空间制冷 NMAE；S02 双基线迁移；C4 同观测结构歧义；X5 恢复路径 |

### A.4. 与原参考论文的关系

原论文 Xiao et al.（2026）是本研究最重要的工程方法参照。继承其从灵活设计几何、建筑空间与工程知识到实际性能模型的完整工程转换思想，并聚焦结构信息不完整时的隐含信息发现与知识重建。

| 原论文的研究结构 | EGKR 对应研究结构 |
| --- | --- |
| 早期建筑性能驱动设计 | 不完整设计观测下的性能驱动建模 |
| DM–BIM–BEM 总体框架 | EGKR 总体框架 |
| 几何处理及空间生成 | 多源信息发现、证据解释、结构与空间联合重建 |
| 统一中间工程知识 | 恢复断言、决策/验证/依赖角色及工程对象 |
| BIM–BEM 转换 | 通过实际工程关系实现知识一致的转换 |
| 结构与拓扑验证 | 信息来源、实际恢复、空间与邻接评价 |
| 性能保真验证 | 年度、空间、逐时及峰值性能评价 |
| 工程应用与讨论 | 任务相关信息需求及公开建筑工程应用 |

重点借鉴原论文的端到端工程链路、真实建筑案例及拓扑—性能评价思路。本文进一步研究隐含信息如何在不完整观测中被发现、解释、组织与用于实际工程模型生成，而非将原论文的所有研究任务设置为全面竞争目标。

### A.5. AEI 的研究定位

本文应突出工程知识获取与显式表达、知识计算及真实工程应用的连续关系。

| 工程信息学研究维度 | 本文对应内容 |
| --- | --- |
| Engineering knowledge acquisition | 多源隐含工程信息发现 |
| Computational interpretation | 证据评分与结构—空间联合恢复 |
| Explicit knowledge representation | 断言、A/B/C 角色、稳定对象身份 |
| Executable engineering knowledge | 真实查询、关系操作、工程模型回读与装配 |
| Engineering application | DM–BIM–BEM 转换及实际模拟 |
| Qualitative and quantitative validation | 真实几何、知识关系、机制干预及多尺度性能 |

---

## B. 八组实验的统一验证矩阵

| 实验 | 核心问题 | 主要数据 | 已有实验来源 | 论文贡献 |
| --- | --- | --- | --- | --- |
| Exp. 1 Information availability | 工程信息从哪里获得 | 11 栋历史建筑 | V4 信息来源分析 | Contribution 1 |
| Exp. 2 Information substitution | 不同信息能否相互补充 | 11 栋历史建筑 | X2 | Contribution 1 |
| Exp. 3 Structural reconstruction | 多源证据能否形成实际建筑结构 | 12 栋历史建筑、46 个输入；新建筑机制诊断 | C1、V4、Paper E1 | Contributions 1–2 |
| Exp. 4 Knowledge reconstruction | 恢复结构如何形成显式工程知识 | 集成模型及 3 栋查询案例 | C2 | Contribution 2 |
| Exp. 5 Knowledge-consistent transformation | 工程关系如何支持实际模型生成 | C1 46 输入核验；3 栋建筑、9 次关系干预；12 条共同 BEM 等价记录 | C1、C2、C3 | Contributions 2–3 |
| Exp. 6 Performance fidelity | 生成模型能否支持实际性能计算 | 3 栋建筑、54 条计划仿真任务 | C3 | Contribution 3 |
| Exp. 7 Task-dependent value | 工程知识在不同任务中的价值 | 3 栋历史建筑、2 个受控歧义案例 | C3、C4、X5 | Contribution 3 |
| Exp. 8 Engineering application | 方法在真实公开建筑中的运行过程 | 4 个公开模型 | C5 | Contribution 3 |

注：Contribution 1–3 为论文贡献编号，C1–C5 为仓库内部核心实验编号。各数据集合的实际重叠及实验协议依第 4 章定义。

实验顺序：发现工程信息 → 验证信息互补 → 验证实际结构恢复 → 形成显式工程知识 → 验证知识可执行性 → 验证工程性能 → 深化任务价值 → 实际工程应用。

---

## B.1. 核心确认实验的预期—实际—纳入判断

依据原研究任务 [RESEARCH_BRIEF.md](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/references/final_consolidation/RESEARCH_BRIEF.md)、[核心证据](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/reports/final_consolidation/CORE_RESEARCH_EVIDENCE.md) 与 [贡献证据索引](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/reports/final_consolidation/CONTRIBUTION_EVIDENCE_INDEX.md)；本轮基于真实结果而非图是否漂亮作出决定。

| 内部实验 | 原始研究目的 | 实际证据 / 结果 | 是否达到原预期 | 正式论文处理 |
| --- | --- | --- | --- | --- |
| C1 结构恢复 | 确认有效恢复及集成保持 | 12 栋 46 输入；H3 severe Space/Adjacency F1 0.97218/0.93842、缺失墙恢复 0.91794；46/46 物理墙及原建筑空间等价 | 达到 | Exp. 3 主体，Fig. 12–16；全量结构、误增及配对报告 |
| C2 工程知识 | 形成可查询、可验证、可用于实际转换的工程知识 | Q1–Q4、A/B/C、46/46 几何/语义/回读、9/9 关系删除拒绝及恢复 IDF 等价 | 达到 | Exp. 4–5 核心，Fig. 17–20 |
| C3 工程任务 | 确认恢复知识的实际工程性能价值 | 54/54 任务，差异化制冷空间 NMAE 10.85%→1.55%（Observed→EGKR），双基线状态迁移 32/48、4/48 | 达到 | Exp. 6、7.1，Fig. 21–27 |
| C4 结构可辨识性 | 揭示隐藏结构及任务相关信息需求 | 两个同观测预设结构；Uniform 0.102%/1.023%、Differential 16.114%/62.203%（建筑/空间制冷） | 达到 | Exp. 7.2 正面研究发现，Fig. 28 |
| C5 公开建筑应用 | 完成实际公开模型转换及求解 | EGKR 2/8 模型、4/16 任务；Paper-compatible 4/8 模型、8/16 任务；public_02 两输入成功 | 部分达到 | Exp. 8 工程应用，Fig. 29–30，完整分母及失败记录 |

核心 C1–C4 完整进入正文；C5 保留真实工程应用及全部执行情况。论文贡献保持原三项，不将任一验证指标或软件操作单独扩展为新贡献。

## B.2. 条件性扩展实验的纳入决策

依据 [EXTENSION_EVIDENCE_INDEX.md](https://github.com/tobyal/paper_fur/blob/research/final-consolidation/reports/final_consolidation/extensions/EXTENSION_EVIDENCE_INDEX.md) 与原任务中的事前纳入原则。原始扩展的积极、持平和负面结果均保留；决定的是其在当前论文的科学角色。

| 扩展 | 原预期与准入条件 | 实际结果 | 本轮判断及去向 |
| --- | --- | --- | --- |
| X1 Evidence validity | 同模型风险控制或表达一致性收益，保持真实恢复 | 11 栋、176 条受控记录；Arbitrary Statistical-only→Both：误增 706.43→660.97 m²，恢复 0.91609→0.90564，Space F1 0.85275→0.85123；其他表达亦有取舍 | 不升为独立核心守卫；X01→Fig. S5。D04 等覆盖的表达问题仍为 Fig. 1/8 的科学素材，按实际协议使用 |
| X2 Information substitution | 候选覆盖与实际恢复均改善 | 11 栋，覆盖/恢复有效 9 栋；R3−R4 +0.53703/+0.53104，空间 F1 +0.14156，邻接 +0.38788 | 达到条件性历史替代预期；提升为 Exp. 2，R03/Q04→Fig. 10–11，核心保留 |
| X3 Knowledge revision | 依赖定位、无关结构保持及重算一致性/计算节约 | 3 栋×3 事件，9/9 IDF 一致；有物理未编辑楼层，但实际保守全楼重算 | 保留基础可验证修订；Table 9、Discussion 6.2、X02→Fig. S6；不建立独立增量效率贡献 |
| X4 Task-aware acquisition | 相同可比预算的工程任务收益及风险控制 | 2 栋；64 配对中 24 改善、32 持平、8 退化，11 改善且实际提交长度不增；新增证据查询为 0 | 预计算候选预算分配诊断；X03→Fig. S11，不纳入主文独立任务驱动恢复 |
| X5 Recovery-path sufficiency | 有意义的中间充分状态或可解释的任务阶段差异 | 24 条路径中 22 条 K0 已充分，2 条首次 K3，K1/K2 无首次充分；4 条非单调 | 保留任务相关恢复价值辅助研究；X04→Fig. S10、Discussion 6.3；不建立最小中间知识贡献 |

详细报告路径：`reports/final_consolidation/extensions/X1_EVIDENCE_VALIDITY.md`、`X2_INFORMATION_SUBSTITUTION.md`、`X3_KNOWLEDGE_REVISION.md`、`X4_TASK_AWARE_ACQUISITION.md`、`X5_RECOVERY_PATH_SUFFICIENCY.md`。内部扩展 X3 对应 V2 图 X02、X4 对应 X03、X5 对应 X04，避免图号与实验编号混淆。

### 冻结后生成建筑的独立诊断

- 12 栋新建筑 Paper-RAEK 的 actual R3 候选覆盖达 100%，实际恢复为零；结果用于解释“信息可获得—证据判别—结构实现”的区别，完整 Q05、Q07 和类型分组转入 Fig. S3–S4。与最终 EGKR 的冻结 V4 联合恢复属于不同实际协议。
- 新建筑 E5A 四个固定案例的 Differential 建筑级供暖 4/4 达标而空间级供暖 2/4 达标，可补充说明任务尺度差异；完整数据保持独立，不并入 C3 的 48 条重复任务记录。
- 相关来源 `reports/paper_validation/INFORMATION_RECOVERABILITY.md`、`TASK_SUFFICIENCY.md`、`METHOD_INTEGRATION.md`；两受控歧义案例的真实结果进入 C4 核心任务信息需求实验。

## B.3. 图件数量与主文/补充分配

| 部分 | 数量 | 正文候选图号 |
| --- | ---: | --- |
| Introduction | 1 | Fig. 1 |
| Methodology | 5 | Fig. 2–6 |
| Experimental Design | 2 | Fig. 7–8 |
| Results 5.1 | 3 | Fig. 9–11 |
| Results 5.2 | 5 | Fig. 12–16 |
| Results 5.3 | 4 | Fig. 17–20 |
| Results 5.4 | 5 | Fig. 21–25 |
| Results 5.5 | 3 | Fig. 26–28 |
| Results 5.6 | 2 | Fig. 29–30 |
| 总计 | 30 | 24 组实验候选图（含设置）+6 组动机/方法图 |

与 V3 原 21 组相比增加 9 组：共享工程界面独立方法图，以及将过度合并的机制与性能结果适当拆开。不是增加新的研究问题。后续先形成 Fig. 1–30 候选集合，再依据真实表达选择合并、转表或转补充；优先可调整 Fig. 25（局部追踪）和 Fig. 30（状态表）。

## C. 正文候选图件目录（30 组）

以下为本轮统一候选编号，非正式排版或最终 Caption。每张图均与正文研究问题及实际证据对应；完整逐图任务见 Section 4–5。

### C.1. 研究动机与方法图（6 组：引言 1，方法 5）

| 图号 | 英文名称 | 章节 / 实验 | 现有证据来源 | 科学任务与纳入决定 |
| --- | --- | --- | --- | --- |
| Fig. 1 | Engineering information gaps and complementary structural evidence in incomplete building design observations | 1. Introduction | D03、D04、R03；K07 作为真实流程参考 | 研究动机；显式内部结构缺失与隐含多源信息并存，建立核心洞察。 新制动机图；引用真实案例时保留实际信息条件。 |
| Fig. 2 | Overall framework of evidence-grounded engineering knowledge reconstruction | 3.1 | 最终 EGKR 实际计算顺序及方法代码 | 总体框架；贯通信息发现、证据解释、结构—空间恢复、A/B/C 知识组织、共享界面与 BEM。 新制方法图；性能评价在后端，B 层事后验证不画成原始选墙依据。 |
| Fig. 3 | Multi-source engineering information discovery and representation-aware evidence interpretation | 3.2–3.3 | D04、R03、R04 的相关素材；真实候选与 14 维特征 | 统一多源候选及来源组织，解释跨水平表达训练适配与实际评分。 新制方法图；与 Fig. 9、10、11、15 对应。 |
| Fig. 4 | Structural hypothesis evaluation and atomic-cell-based spatial reconstruction | 3.4 | R01、R04、R05；实际原子单元与联合假设 | 候选选择、原子单元连通分量与建筑空间的真实耦合，以及实际联合评价与反馈。 新制方法图；与 Fig. 12–16 对应。 |
| Fig. 5 | Role-aware engineering knowledge representation | 3.5 | K01、K02、K03；真实知识模式 | 形式化恢复断言、A/B/C 角色、对象身份及依赖。 独立方法图；方法模式与 Fig. 17–18 的真实实例区分。 |
| Fig. 6 | Canonical shared-interface construction and knowledge-consistent BEM assembly | 3.6 | K02、K05、K07；canonical.py、engineering_view、kg_geometry | 规范热区、共同几何界面、相反朝向的边界及实际 RDF 装配。 新增独立方法图；不再将共享界面附在 Fig. 5 中。3.7 以公式及 Fig. 24 说明映射。 |

### C.2. 实验设置图（2 组）

| 图号 | 英文名称 | 章节 / 实验 | 现有证据来源 | 科学任务与纳入决定 |
| --- | --- | --- | --- | --- |
| Fig. 7 | Representative building models and experimental datasets | 4.1 | D01、A01 | 建立数据集类别、几何特点及研究用途；区分开发/验证与核心评价，说明参考数据可用性。 保留数据概览；公开建筑整体模型并入，不在应用章节重复全部概览。 |
| Fig. 8 | Controlled structural incompleteness and geometric information interventions | 4.2 | D03、D04、D05；实际 H0/H3 和历史 X2 输入 | 说明真实内部墙缺失、水平表达变化与 R1–R4 观测干预。 保留实际设置；D04 的 X1 Room/Merged/Arbitrary 不等同于 C1 H0/H3，新 Paper 协议及 X1 的其他表达放补充。 |

### C.3. 实验结果图（22 组）

| 图号 | 英文名称 | 章节 / 实验 | 现有证据来源 | 科学任务与纳入决定 |
| --- | --- | --- | --- | --- |
| Fig. 9 | Availability and complementarity of multi-source engineering information | 5.1 / Exp. 1 | V4 E3 来源覆盖、独占覆盖、来源重叠；D04/Q03 仅作表达与条件参考 | 在 H0/H3 下评价各信息来源提供的潜在工程结构信息，说明多源候选的互补价值。 核心必留；从 V4 已有逐案例统计提取；11 栋历史严重内部缺失建筑，必须包含错误候选面积和真实有效分母。 |
| Fig. 10 | Cross-storey evidence and its realized structural recovery | 5.1 / Exp. 2 | R03 | 通过 1196 真实目标层 R3/R4 对照说明跨层观测如何形成候选及实际空间恢复。 核心必留；独立定性图。目标层 Space F1 1.000/0.857，Adjacency F1 1.000/0.667。 |
| Fig. 11 | Quantitative assessment of cross-source information substitution | 5.1 / Exp. 2 | Q04、X2 配对记录 | 用全部 11 栋预定历史建筑验证 R1–R4 的互补作用；重点比较 R3−R4。 核心必留；候选覆盖及恢复有效 n=9，空间/邻接 n=11；同时保留全部四种配对对照。 |
| Fig. 12 | Qualitative comparison of structural and spatial reconstruction | 5.2 / Exp. 3 | R01、部分 R02 | 实际参考、缺失观测、CCR-Full、GeometryEvidence、EGKR 的墙体与空间结构对照。 核心必留；R02 局部正确恢复、错误新增及拒绝案例作为补充或局部证据；完整 R02 放补充。 |
| Fig. 13 | Spatial partition and topological correspondence | 5.2 / Exp. 3 | R05 | 验证物理结构恢复与实际空间分区、邻接关系、孤立节点及真实匹配的对应。 核心必留；独立于 Fig. 12 的墙体恢复展示；区分整栋与目标层指标。 |
| Fig. 14 | Quantitative evaluation of structural and spatial reconstruction | 5.2 / Exp. 3 | Q01、Q02、C1_cases.json | 报告完整/缺失 H0/H3 的五项结构指标及建筑级配对，重点表达恢复率与错误新增面积的权衡。 核心必留；Q02 配对统计并入或放补充；不重复绘制 Full-V4 与 EGKR 等价结果。 |
| Fig. 15 | Effects of representation-aware engineering evidence interpretation | 5.2 / Exp. 3 | Q03、V4 E4–E6 的冻结/适配对照 | 控制共同候选与原子单元，验证表示适配本身的作用；比较 H0/H3 及已有相关条件。 核心必留；使用实际 Classifier-Cell 与 V4-Classifier-Cell。联合及完整方法仅作为后续对照，不把整体差异全归于适配。 |
| Fig. 16 | Effects of structural–spatial coupling and joint hypothesis evaluation | 5.2 / Exp. 3 | 部分 R04、V4 E6 共同候选池和假设池消融 | 控制评分及原子单元，展示实际直接选择、联合计算及工程反馈；按条件报告建筑级配对效应。 核心必留；用 GEKR-Adapted 对 V4-Classifier-Cell。历史 H3 子集和综合 H3 46 条条件的差值不得混用；I4 为独立复杂退化条件。 |
| Fig. 17 | Geometry-linked engineering knowledge entities and spatial relationships | 5.3 / Exp. 4 | K01、K02 | 实际建筑几何、物理构件、空间、热区、共享界面与知识实体的身份及关系对应。 核心必留；真实连通实例，不以节点数量衡量知识质量。 |
| Fig. 18 | Evidence roles and engineering dependencies of reconstructed structural assertions | 5.3 / Exp. 4 | K03 | 围绕真实恢复断言展示 A 决策证据、B 事后观测验证与 C 工程依赖。 核心必留；与 Fig. 17 分工，具体解释知识形成依据及使用角色。 |
| Fig. 19 | Executable engineering knowledge queries and relation-based consistency verification | 5.3 / Exp. 4–5 | K04、K05、C1/C2 一致性核验 | 真实 Q1–Q4 查询；hostedBy、bounds、pairedWith 删除与恢复，显示工程关系的操作性。 核心必留；46 个模型完整核验、9/9 拒绝与恢复 IDF 等价主要汇总于 Table 9；查询全量结果放补充。 |
| Fig. 20 | End-to-end engineering model transformation from incomplete design observations | 5.3 / Exp. 5 | K07 历史不完整建筑部分 | 以真实运行过程展示从观测、候选、恢复、知识、热区/边界到实际 IDF 及模拟热需求。 核心必留；public_02 移到 Fig. 29，避免重复公开应用流程。 |
| Fig. 21 | Annual thermal-demand correspondence with reference building models | 5.4 / Exp. 6 | E01 | 建筑年度供暖/制冷热需求与参考模型的对应，建立常规工程保真验证。 保留；三栋建筑及重复条件分开计数，不以小样本 R² 作为主要证据。 |
| Fig. 22 | Monthly and hourly thermal-demand fidelity | 5.4 / Exp. 6 | E02 | 月度需求、参考峰值周逐时结果及残差，验证动态性能。 保留独立图；完整逐时、峰值统计列于 Table 10。 |
| Fig. 23 | Building-level and zone-level thermal-demand errors | 5.4 / Exp. 6 | E03 | 从建筑总量误差深化到共同参考区域的空间 NMAE，体现恢复知识的细粒度性能价值。 核心必留；Uniform/Differential、heating/cooling 均保留；5%/10% 容差分别适用相应指标。 |
| Fig. 24 | Spatial thermal-demand distributions and common reference-region errors | 5.4 / Exp. 6 | E04 | 通过真实几何展示原生热区热需求、共同参考区域分配、有符号空间误差及覆盖程度。 核心必留；补齐 Observed-Partial；区分未覆盖与真实零需求，色标按展示范围核对。 |
| Fig. 25 | Local correspondence between reconstructed engineering knowledge and thermal performance | 5.4 / Exp. 6 | E06 | 在同一真实局部案例中连接恢复断言、相关工程空间与共同参考区域实际热需求。 正文暂留、优先级低于 Fig. 23–24；1196/2193/5914 全部追踪保留，后续看实际表达再选。不是单墙性能因果效应。 |
| Fig. 26 | Engineering task sufficiency across building and zone scales | 5.5 / Exp. 7.1 | S01 | 在建筑/空间二维评价中分析 5%/10% 容差下的任务支持能力。 核心必留；新 Paper E5A 仅为独立协议的辅助证据。 |
| Fig. 27 | Changes in engineering task sufficiency after structural knowledge reconstruction | 5.5 / Exp. 7.1 | S02 | 完整呈现两个基线的任务状态迁移，揭示恢复知识对更高空间信息需求任务的价值。 核心必留；CCR 32/48、Observed 4/48 不足转充分；两基线同分母、三栋独立建筑。 |
| Fig. 28 | Structural information requirements under different building operating regimes | 5.5 / Exp. 7.2 | L01、L02、部分 S03 | 同观测 Open/Partitioned 的实际受控物理配置及 Uniform/Differential 热需求，解释任务对结构知识的需求。 核心必留；固定 Partitioned reference 的评价方向，保留两案例；S03 全量工况分析放补充。 |
| Fig. 29 | Engineering knowledge reconstruction and BEM generation for a public building model | 5.6 / Exp. 8 | A02、K07 public_02 部分 | 真实公开建筑原始与受控缺失条件下的空间、知识、工程模型及模拟输出。 保留独立工程应用示例；两管线 30/30、22/15 空间为输出而非参考真值。 |
| Fig. 30 | Engineering transformation outcomes and interoperability assessment | 5.6 / Exp. 8 | A04 | 完整四个公开建筑、两种输入及两条管线的阶段执行状态。 保留候选；后续若需减图可转为 Table 12；完整失败及未进入求解状态不得从分母剔除。 |

**待补强的已有证据：** Fig. 9（V4 来源覆盖/独占/重叠）、Fig. 15（冻结与适配严格对照）、Fig. 16（联合计算独立消融）；Fig. 14 增加 C1 全指标，Fig. 19/Table 9 加入 46 个模型一致性。全部已有数据，不需要新增求解、训练或扩大实验。

---

## D. Supplementary figures 候选目录

| 图号 | 英文名称 | 当前主要来源 |
| --- | --- | --- |
| Fig. S1 | Additional building models and controlled geometric information conditions | D01、D03、D04、D05、A01 |
| Fig. S2 | Additional qualitative structural reconstruction and local geometric recovery results | R01、R02、R05 及完整案例附板 |
| Fig. S3 | Candidate availability, evidence interpretation and realized structural recovery across building configurations | R04、Q05、原 Q06 补充表及 L03 证据 |
| Fig. S4 | Frozen candidate scoring and engineering evidence diagnostics | Q07、R04 |
| Fig. S5 | Evidence validity and representation sensitivity under alternative geometric expressions | X01 |
| Fig. S6 | Engineering knowledge revision and recomputation consistency | X02（内部实验 X3），原 K06、X05 证据 |
| Fig. S7 | Additional local engineering knowledge dependencies and neighboring thermal-demand correspondence | E06 完整案例板；若 Fig. 25 最终转补充，则在此保留全部内容 |
| Fig. S8 | Sensitivity of engineering task sufficiency to evaluation tolerances | S04 |
| Fig. S9 | Engineering performance sensitivity to building operating regimes | S03 |
| Fig. S10 | Task sufficiency along fixed structural recovery paths | X04 |
| Fig. S11 | Budget-constrained candidate commitment and engineering task performance | X03 |
| Fig. S12 | Public building interoperability and window geometry compatibility | A03、公开应用诊断 |

完整补充表同时保存：来源配对统计、新生成建筑分组结果、共同 BEM 与外围护控制、知识关系修订、一致性验证、公开建筑失败分类及其他原始扩展实验记录。

---

### D.1. 全部 40 组 V2 图件的去向核对

| V2 图号 | 正文候选去向 | 本轮处理 |
| --- | --- | --- |
| D01 | Fig. 7 | 核心保留；数据类型与样本数修正 |
| D03 | Fig. 8（Fig. 1 素材） | 真实干预设置 |
| D04 | Fig. 1、8 | 抽取核心几何表达证据，X1 特有条件另列 |
| D05 | Fig. 8 | 历史干预保留；新 Paper 协议补充 |
| R01 | Fig. 12 | 核心定性重建 |
| R02 | Fig. 12 | 有价值局部并入，完整图补充 |
| R03 | Fig. 10 | 独立保留 |
| R04 | Fig. 16 | 历史机制案例；新建筑诊断补充 |
| R05 | Fig. 13 | 独立保留 |
| Q01 | Fig. 14 | 核心总体性能，补五项物理/空间指标 |
| Q02 | Fig. 14 | 建筑级配对统计并入或补充 |
| Q03 | Fig. 15 | 结合 V4 严格适配对照 |
| Q04 | Fig. 11 | 独立保留 |
| Q05 | Fig. S3 | 候选可得与实际恢复诊断 |
| Q07 | Fig. S4 | 新建筑实际判别机制 |
| K01 | Fig. 17 | 与 K02 组织真实工程知识网络 |
| K02 | Fig. 17 | 真实几何身份及关系对应 |
| K03 | Fig. 18 | 独立保留 A/B/C |
| K04 | Fig. 19 | 代表性真实查询并入，完整查询补充 |
| K05 | Fig. 19 | 关系操作验证 |
| K07 | Fig. 20、29 | 历史过程及公开案例分开，减少重复 |
| E01 | Fig. 21 | 年度性能独立保留 |
| E02 | Fig. 22 | 动态性能独立保留 |
| E03 | Fig. 23 | 多尺度性能核心证据 |
| E04 | Fig. 24 | 空间热需求独立保留 |
| E06 | Fig. 25（Fig. S7） | 局部工程追踪暂留正文候选 |
| S01 | Fig. 26 | 任务充分性独立保留 |
| S02 | Fig. 27 | 双基线状态迁移 |
| S03 | Fig. 28、Fig. S9 | 关键工况分析并入，完整数据补充 |
| S04 | Fig. S8 | 阈值敏感性 |
| L01 | Fig. 28 | 同观测预设结构 |
| L02 | Fig. 28 | 真实工况性能差异 |
| A01 | Fig. 7 | 公开模型几何并入数据集 |
| A02 | Fig. 29 | 真实应用案例 |
| A03 | Fig. S12 | Paper-compatible 的实际窗口兼容性 |
| A04 | Fig. 30 | 完整应用状态，后续可转 Table 12 |
| X01 | Fig. S5 | X1 守卫辅助证据 |
| X02 | Fig. S6、Table 9 | X3 基础修订一致性；不保留正文独立图 |
| X03 | Fig. S11 | X4 固定预算探索 |
| X04 | Fig. S10、Discussion | X5 恢复路径 |

32 组 V2 图的全部或部分内容用于正文候选图；8 组不再作为正文图件来源（其中 X02 仍提供表格证据）。V1、V2 以及完整负面结果、失败记录和已取消独立图件的数据均保留。该映射只是正式论文候选选择，当前不覆盖、删除或改动实际绘图文件。

---

## E. 正文候选表格目录（12 张）

两张方法定义表由 V3 的 Table M1/M2 改为 Table 1–2；原 10 张实验表顺延为 Table 3–12。以下为 V4 全文统一候选编号。

| 表号 | 英文名称 | 章节 | 科学内容 |
| --- | --- | --- | --- |
| Table 1 | Definition and engineering interpretation of multi-source evidence descriptors | 3.3 | 14 维特征定义与实际工程含义 |
| Table 2 | Engineering knowledge entities and computational relations | 3.5–3.6 | 实际知识对象、关系及计算用途 |
| Table 3 | Characteristics and research purposes of building datasets | 4.1 | 开发、验证、评价和应用数据及其复用关系 |
| Table 4 | Definitions of controlled geometric information conditions | 4.2 | 实际观测干预与协议 |
| Table 5 | Comparison methods and mechanism-controlled experimental configurations | 4.3 | 对照配置、冻结模型及共同控制 |
| Table 6 | Building energy simulation settings and evaluation criteria | 4.5 | 共同热工设置、运行制度及研究容差 |
| Table 7 | Structural and spatial reconstruction performance | 5.2 | 完整条件、缺失条件、五项结构指标与建筑级统计 |
| Table 8 | Mechanism-controlled evaluation of evidence interpretation and joint reconstruction | 5.2 | 实际适配、联合及配对消融 |
| Table 9 | Engineering knowledge operations and transformation consistency | 5.3 | 46 例有效性、九次关系干预、IDF 等价及基础修订 |
| Table 10 | Multi-scale thermal-demand evaluation | 5.4 | 年度、逐时、峰值及共同 BEM 控制 |
| Table 11 | Engineering task sufficiency and state transitions | 5.5 | 两基线完整状态、尺度、运行制度及歧义结果 |
| Table 12 | Public building transformation and simulation outcomes | 5.6 | 完整公开建筑状态、实际成功分母及失败分类 |

图表分工：完整数字、分母、条件和统计范围由表承担；结果图负责突出最重要的实际科学现象。后续可结合版面处理 Fig. 30 与 Table 12 等重复证据，但不得删减完整计划分母。Table 7、8、9 为核心恢复性能、机制和知识一致性证据。

---

## F. 篇幅及方法—实验—贡献对应

### F.1. 阶段性篇幅分配

| 章节 | 建议占比 |
| --- | ---: |
| Introduction | 10% |
| Related work | 10% |
| Methodology | 30% |
| Experimental design | 10% |
| Results | 30% |
| Discussion | 7% |
| Conclusion | 3% |

该比例仅用于研究写作阶段的篇幅规划，并非 AEI 官方限制。

### F.2. 方法—实验—工程价值

| 方法创新或特点 | 实际验证 | 工程价值 |
| --- | --- | --- |
| 多源工程信息发现 | Exp. 1–2，来源覆盖及信息干预 | 利用已有设计信息 |
| 考虑表达差异的证据解释 | Exp. 3，H3 及证据适配对照 | 增强潜在工程信息的实际利用 |
| 结构与空间联合恢复 | Exp. 3，墙体、空间及邻接评价 | 生成具有物理结构意义的空间模型 |
| 显式工程知识表示 | Exp. 4，对象关系及实际查询 | 形成可查询、可验证的工程知识 |
| 规范共享工程界面与知识一致的模型转换 | Exp. 5，46 例几何/语义/回读一致性、实际关系干预及 IDF 一致性 | 支持实际工程模型装配与再生成 |
| 任务相关性能评价 | Exp. 6–7，多尺度性能与任务充分性 | 揭示内部结构恢复的实际工程价值 |
| 实际工程应用 | Exp. 8，公开建筑转换与模拟 | 展示完整方法的工程运行过程 |

---

## F.3. 引言—方法—实验—候选图件统一闭环（V4）

| 引言研究认识 | Methodology | Results | 正文候选图 |
| --- | --- | --- | --- |
| P2–P3：不完整几何中仍可能包含隐含结构信息 | 3.2 多源工程信息发现 | 5.1 / Exp. 1 来源覆盖及互补 | Fig. 9 |
| P3：不同工程信息来源具有互补作用 | 3.2–3.3 | 5.1 / Exp. 2 实际跨层信息替代 | Fig. 10–11 |
| P3–P4：多源证据需要有效解释 | 3.3 表达条件适配 | 5.2 / Exp. 3 受控证据适配 | Fig. 15 |
| P4：局部候选形成实际空间组织 | 3.4 原子单元及联合恢复 | 5.2 / Exp. 3 实际结构、空间及联合机制 | Fig. 12–14、16 |
| P4：恢复结构需要形成明确工程知识 | 3.5 A/B/C 与几何身份 | 5.3 / Exp. 4 真实对象、断言及角色 | Fig. 17–18 |
| P4：显式工程关系支持计算 | 3.5–3.6 共享界面、查询及装配 | 5.3 / Exp. 4–5 知识操作与工程一致性 | Fig. 19–20 |
| P5：内部空间信息具有实际工程价值 | 3.6–3.7 共同 BEM 及多尺度评价 | 5.4 / Exp. 6 年度、动态及空间性能 | Fig. 21–25 |
| P5：工程任务具有不同信息需求 | 3.7 任务尺度、运行制度与容差 | 5.5 / Exp. 7 充分性及结构歧义 | Fig. 26–28 |
| P6：工程知识重建服务实际设计分析 | 完整 EGKR | 5.6 / Exp. 8 真实公开建筑转换 | Fig. 29–30 |

## F.4. 六项最需要重点分析的研究发现

1. **不同几何载体的互补信息价值（Fig. 9）：** H3 水平来源覆盖为零，邻层来源仍有 88.95% 覆盖，且具有独占信息；为统一多源候选提供科学依据。
2. **跨层信息的实际结构恢复价值（Fig. 10–11）：** 固定目标层实际干预使缺失墙恢复建筑平均增加 53.10 个百分点，并改善空间和邻接结果。
3. **表达适配与实际结构恢复机制（Fig. 14–16）：** 历史严重缺失 H3 的共同控制下，Space F1 0.79160→0.96972→0.97218；适配为主要收益来源，联合机制具有真实空间组织作用及条件相关的独立收益。完整输入和误增风险一并报告。
4. **恢复结构形成可操作工程知识（Fig. 17–20）：** 实际几何身份、A/B/C、46/46 模型有效性与九次真实关系操作证明工程知识具有实际计算用途。
5. **内部结构恢复增强细粒度性能分析（Fig. 23–24、27）：** 差异化制冷共同参考区域误差与任务迁移体现恢复信息对于空间级任务的实际工程价值。
6. **结构信息需求随任务和工况变化（Fig. 26、28）：** 受控同观测多结构及不同工况的真实模拟，进一步解释为什么需要恢复空间结构知识。

这些发现按前三项 Contribution 的连续过程组织，不增加六项独立贡献；Fig. 21–22 与 Fig. 29–30 支撑真实工程验证和应用，Fig. 25 为局部解释辅助候选。

## F.5. 已有实验数据补强与提取计划

| 优先级 | 图表 | 已有证据 / 数据路径（相对于最终分支） | 需要完成的工作 |
| --- | --- | --- | --- |
| 最高 | Fig. 9 | `reports/v4/EXPERIMENT_REPORT_V4.md` §5；`results/v4/tables/candidate_pool_cases.csv`、`source_overlap_cases.csv` | 筛选历史严重内部缺失 11 栋、H0/H3，恢复六来源、全来源、独占覆盖、错误候选面积及来源重叠；核对候选阶段、分母、宏平均 |
| 最高 | Fig. 15 / Table 8 | V4 报告 §3–4、6–7；`results/v4/tables/geometry_cases.csv`、`feature_spatial_cases.csv`、`classifier_cases.csv` | 提取冻结/适配 Classifier-Cell 的严格共同候选及共同内核对照；原 Q03 与受控证据匹配，区分完整方法外部处理 |
| 很高 | Fig. 16 / Table 8 | `results/v4/tables/paired_building_bootstrap.csv`、`geometry_cases.csv`、`constraint_counterfactual_cases.csv`；`results/v4/graph_changes.csv` | 提取相同评分、原子单元、候选池下的联合机制，按范围报告配对差；真实反馈池例子，不新增零权重项或人为替换候选 |
| 很高 | Fig. 19 / Table 9 | `results/final_consolidation/C1_cases.json`、`C1_independent_architectural_check.json`、`C2_knowledge_checks.json`、`C3_IDF_equivalence.json` | 汇总 46 例几何、语义、结构及回读一致，九次必要关系干预及 12 条共同 IDF 等价；记录 X3 基础修订一致性 |
| 高 | Fig. 14 / Table 7 | `results/final_consolidation/C1_cases.json`、`C1_summary.csv`、`building_paired_statistics.json` | 补足墙体 F1、错误新增墙面积及完整输入保持；图和表按真实四组条件及建筑级统计核对 |
| 常规 | Fig. 21–30 / Table 10–12 | `results/final_consolidation/C3_comparisons.json`、`C3_local_knowledge_performance_traces.json`、`C3_transitions.csv`、`C4_reused_evidence.json`、`C5_models.json`、`C5_energy_execution.json` | 使用已有 V2 绘图数据及真实仿真记录重组；保持年度/逐时/空间语义与实际任务分母 |

本阶段仅进行证据筛选和写作规划。以上属于已有科学结果的提取、核对与表达改进；大体积几何、RDF、IDF、SQL、逐时数据以服务器既有资产为准，不凭汇总图生成虚构中间结果。后续制图时如有缺失中间数据，先检查实际已有文件并记录缺项。

---

## G. 后续写作时的科学口径与图表检查事项

本节是内部执行备忘，用于确保正式方法与图表准确。它不要求正文采用重复的防御性表达。应将必要条件融入方法定义、实验设置及相应结果，并在 Discussion 集中讨论适用性。

| 对象 | 后续写作及制图核对要求 |
| --- | --- |
| 最终结构恢复 | EGKR 继承冻结 Full-V4 的实际结构恢复结果；方法表述与真实算法及启用参数一致。 |
| 表达条件适配 | 说明实际训练条件与评分特征，突出 H3 的真实适配收益；不添加未实现的在线来源权重机制。 |
| 联合搜索 | 使用实际 V3 联合目标、反馈及有界搜索；V4 新增两项重评分的最终权重为零。直接分类阈值不能替代联合假设的最终选择。 |
| 规范共享界面 | 以 3.6 的真实工程几何及关系检查说明一致性；0.02 m 为坐标聚类直径容差，并非所有最终位移的严格上界；区分原建筑空间、规范热区及共同参考评价区域。 |
| A/B/C 角色 | A 为实际决策记录，B 为结构恢复后计算的验证，C 为工程依赖。知识层的图和流程保持真实计算顺序。 |
| 任务评价 | 使用真实参考型评价及研究容差；工程任务充分性不是无参考在线停止判据。 |
| 历史与新建筑 | 保留实际建筑范围、方法版本及对应协议，完整呈现新建筑候选覆盖与实际恢复的关系。 |
| 重复记录 | 对条件、工况、通道、评价尺度、模型和求解源区分统计单位。 |
| 公开工程案例 | 展示真实成功、失败及未进入求解状态；未验证物理楼层保持 NA；模型输出空间数不作为独立准确率真值。 |
| X1、X3、X4、X5 | 作为实际机制与讨论证据：几何表达敏感性、修订一致性、预计算候选预算分配、固定恢复路径。不额外设置未得到验证的鲁棒性、加速或全局最小知识贡献。 |
| D01 | 修正四类新生成建筑的数量表达，区分各类型与整个队列的 12 栋。 |
| R04 | 核查历史 Horizontal-Robust 的 0.5 与新 Paper 0.6 的不同评分阈值；历史联合搜索的实际选择状态独立标注。 |
| K 系列 | 图谱、几何构件、楼层及空间显示身份需要真正对应；使用实际 RDF 关系及后验验证身份。 |
| E03 | 5% 与 10% 参考线分别对应实际适用的建筑及空间指标。 |
| E04/E06 | 保留原生热区、共同参考区域、覆盖率及真实误差的区别；不把零映射写为原生零热需求。 |
| S02 | 两个相同 48 条分母的状态图采用一致横轴。 |
| S04 | ECDF 到达 100% 后延伸至共同阈值上限。 |
| A03 | 核查实际修复窗及 RDF 窗口身份，统一宿主与几何对应；52 次调用与 26 个最终修复窗口分别统计。 |

写作语气示例：正面阐述多源证据与显式工程依赖如何支持结构恢复及一致性 BEM 生成，直接描述实现能力及工程价值；方法的具体输入条件、实际数据范围和进一步发展问题由适当章节承担。

---

## H. 最终研究主线确认

**研究问题：** 设计观测与工程分析需求之间的信息缺口。

**研究思想：** 发现不同几何载体和建筑上下文中的隐含工程信息，通过统一证据表示利用其互补作用。

**核心方法：** 证据驱动的结构—空间重建与具有明确证据角色的工程知识组织。

**工程实现：** 基于实际工程对象与关系的一致性 DM–BIM–BEM 转换。

**最终价值：** 支持实际多尺度建筑性能分析，揭示恢复工程知识在不同分析任务和运行条件下的工程作用。

论文核心故事可以凝练为：

> 从不完整设计几何中发现隐含工程信息，利用多源证据恢复建筑结构，将恢复结果组织为可执行工程知识，并通过一致性模型转换支持多尺度建筑性能分析。

## I. 版本说明与后续工作

- 本文件为 **SCI Narrative Framework V4（Introduction Narrative V2 + Methodology Narrative V2 + Experimental Narrative V2）**。V1 确定整体叙事及八组实验，V2 深化引言与 21 篇核心/补充文献索引，V3 完整扩写七节方法与真实公式，V4 在此基础上收敛实验和图表。
- V4 保持研究问题、题目、三项贡献、Introduction、Related Work、Methodology 的技术主体以及 Discussion、Conclusion、References 不变；方法部分仅同步候选图表编号和实验对应，新增独立共享界面方法图 Fig. 6。
- V4 更新 Section 4–5：八组实验、六个 Results 小节、实验预期与实际结果、核心及扩展纳入判断、已有机制证据补强、每张实验候选图的科学任务与来源、各小节逐段写作思路。原 21 组候选图扩展至 30 组，实验部分 24 组（含 2 张设置图）；Table M1/M2 与原实验表改为连续 Table 1–12。附录保留 40 组 V2 图件的完整去向、12 组补充图候选及闭环证据矩阵。
- 保留 V1–V3 原文件及全部现有图册。30 组是阶段性候选上限，最终在 20–30 张范围内根据论文实际表达进一步选择；Fig. 25、30 可以后续合并或转补充/表格。此时不锁定子图版式，不改动真实图件。
- 本轮未新增实验、重新训练、修改冻结代码或重新执行服务器端几何/ EnergyPlus；统计数值依据之前核查的实际仓库记录和 V3，图件与实验机制按已确定分析整理。涉及大体积原始数据、逐张高分辨率制图与最终论文引用的细节仍需在执行中核验；部分文献全文细节待正式引用核查。
- 下一阶段：首先建立与 Fig. 1–30 及 Table 1–12 对应的候选图表集合，把已有 V2 图件和 V4 机制数据放入相应位置，实际审查科学表达、重复和可读性，再决定最终组合与正文写作。不进行新一轮通用算法探索。
