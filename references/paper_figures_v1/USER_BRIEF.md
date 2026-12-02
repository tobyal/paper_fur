我重新核对了当前项目的研究进程，以及 `paper_fur` 仓库中从 V1 到 V6、Paper-RAEK，再到 **Integrated-EGKR（Final Consolidation）** 的实验结果。

这次任务不应该再沿用 V1 阶段的 19 张实验图，也不应该按照历次方法迭代的顺序组织论文图表，而应该围绕最终收敛的三个研究层次重新组织：

- **信息可恢复性**：不完整建筑几何中，哪些工程信息能够通过现有观测及间接证据得到恢复。
- **工程知识表达与模型转换**：如何将恢复的信息组织成可查询、可验证、可执行的工程知识，并支撑 DM–BIM–BEM 转换。
- **工程任务充分性**：恢复的工程信息是否足以支持实际建筑性能计算，以及这种充分性如何受到评价尺度、运行工况和信息可辨识性的影响。

这一版图表应当尽可能充分地呈现研究证据，包括真实几何定性图、知识图谱、定量表格、数据分析图、工程应用案例和必要的局限性分析。暂时不限制最终论文中的图表数量，后续在正式撰写论文时再进行组合、删减和重新编号。

说明：我能够读取「实验分析」的相关项目上下文摘要，并已核查 [最终收敛分支](https://github.com/tobyal/paper_fur/tree/research/final-consolidation?utm_source=chatgpt.com) 的 C1–C5、X1–X5 实验报告，但无法直接读取该历史对话中完整的逐项图表清单。因此，以下 prompt 是基于最终仓库证据和已经明确的研究方向重新组织的完整执行方案，而不是对先前清单的逐字复述。

另外，参考论文《A Fully Automated DM-BIM-BEM Pipeline Enabling Graph-Based Intelligence, Interoperability, and Performance-Driven Early Design》的图表组织方式，其核心特征是将建筑几何、空间拓扑、知识表达、模型转换、定量评价、性能仿真和实际工程应用贯穿起来，而不是仅仅展示算法指标。因此，我们也需要特别重视真实建筑模型及其中间转换结果的可视化。

[image](https://www.google.com/s2/favicons?domain=https://arxiv.org\&sz=32)

arxiv.org+2



下面的内容可以直接作为 Codex 的执行 prompt。

# **Prompt：paper_fur 论文第一版完整实验图表制作**

## **一、任务背景与总体目标**

当前项目 `paper_fur` 已经完成多轮方法探索、实验验证、核心方法收敛及补充实验，现阶段正式进入论文实验图表制作阶段。

本研究计划面向 **Advanced Engineering Informatics（AEI）** 投稿，参考论文为：

**A Fully Automated DM-BIM-BEM Pipeline Enabling Graph-Based Intelligence, Interoperability, and Performance-Driven Early Design**

参考论文地址：

[https://arxiv.org/html/2601.16813v2](https://arxiv.org/html/2601.16813v2?utm_source=chatgpt.com)

本次任务不是重新开展方法研发，也不是进一步追求实验指标的提升，而是基于目前已经完成的真实实验结果，制作一套完整、高质量、可复现、能够充分支撑后续论文撰写的科研图表。

当前为第一版图表制作阶段，因此遵循以下原则：

**先保证研究证据的完整性，再考虑最终论文图表的数量与篇幅。**

可以适当制作具有不同展示方式、不同分析角度的候选图表。后续我们将根据实际图表效果及论文叙事，对它们进行筛选、合并、删减和重新组织。

本阶段需要实际完成：

1. 数据集及实验条件展示图。
2. 真实建筑几何与空间重建定性图。
3. 工程知识图谱与工程关系展示图。
4. DM–BIM–BEM 实际转换结果图。
5. 核心定量实验表格。
6. 信息可恢复性与机制分析图。
7. 建筑性能仿真结果图。
8. 工程任务充分性分析图。
9. 可辨识性与方法适用边界分析图。
10. 实际工程应用案例图。
11. 必要的补充实验图表。

所有图表必须实际生成，而不是仅给出图表设计方案。

## **二、项目环境与前置阅读**

### **2.1 项目位置**

GitHub 仓库：

[https://github.com/tobyal/paper_fur](https://github.com/tobyal/paper_fur?utm_source=chatgpt.com)

最终研究分支：

```
research/final-consolidation
```

服务器工作目录：

```
ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur
```

本地项目目录：

```
E:\0-paper_projects\paper_fur
```

优先基于当前服务器已有的完整实验产物进行图表生成。

注意：GitHub 和本地仓库主要保留代码、配置、紧凑实验结果、报告及部分定性图。完整建筑几何、中间知识图谱、IDF、SQL、逐时仿真结果等大体量数据位于服务器。

不能因为本地缺少原始数据而直接放弃相关图表，也不能使用模拟数据替代真实实验结果。

### **2.2 必须阅读的文件**

正式开展图表制作之前，必须系统阅读以下文件及其关联实现。

最终研究报告：

```
reports/final_consolidation/
    CORE_RESEARCH_EVIDENCE.md
    CORE_METHOD_AND_SCOPE.md
    CONTRIBUTION_EVIDENCE_INDEX.md
    C1_RECONSTRUCTION.md
    C2_KNOWLEDGE_AND_TRANSFORMATION.md
    C3_ENGINEERING_TASK_SUFFICIENCY.md
    C4_IDENTIFIABILITY_AND_LIMITS.md
    C5_PUBLIC_APPLICATION.md
    REPRODUCIBILITY.md
```

补充实验报告：

```
reports/final_consolidation/extensions/
    EXTENSION_EVIDENCE_INDEX.md
    X1_EVIDENCE_VALIDITY.md
    X2_INFORMATION_SUBSTITUTION.md
    X3_KNOWLEDGE_REVISION.md
    X4_TASK_AWARE_ACQUISITION.md
    X5_RECOVERY_PATH_SUFFICIENCY.md
```

前一阶段论文验证报告：

```
reports/paper_validation/
    EXPERIMENT_REPORT.md
    CONTRIBUTION_EVIDENCE_INDEX.md
    INFORMATION_RECOVERABILITY.md
    EXECUTABLE_KNOWLEDGE_REASONING.md
    TASK_SUFFICIENCY.md
    REAL_BUILDING_VALIDATION.md
    METHOD_INTEGRATION.md
```

同时阅读 V4 的实验报告及方法实现，理解当前冻结结构恢复方法的来源。

重点检查：

```
src/fur_final/
scripts/final_consolidation/
configs/final_consolidation/
results/final_consolidation/
results/paper_validation/compact/
results/v4/
experiments/final_consolidation/
```

仔细检查现有绘图代码、几何渲染方式、中间结果文件、实验指标计算逻辑，以及原始仿真结果的实际保存路径。

不要直接沿用 V1–V6 中所有历史图表。只有与当前研究主线相关的历史证据，才可以纳入本轮图表体系。

## **三、当前论文的研究主线**

本次所有图表必须围绕当前已经收敛的研究主线组织。

研究的核心问题不再是单纯提出一个精度更高的建筑空间重建算法，也不是证明知识图谱天然能够提高重建精度。

我们关注的是：

**如何从信息不完整的建筑设计模型中恢复可获得的工程信息，将其组织为可执行的工程知识，并进一步判断这些知识是否足以支撑具体的工程分析任务。**

整体研究过程为：

```
Incomplete Design Geometry
          ↓
Observable Engineering Information
          ↓
Geometric and Cross-storey Evidence
          ↓
Recoverable Building Structure
          ↓
Executable Engineering Knowledge
          ↓
Consistent BIM–BEM Transformation
          ↓
Engineering Task Evaluation
          ↓
Task Sufficiency and Applicability Limits
```

主要研究内容分为三个层次。

### **3.1 Contribution 1：Engineering Information Recoverability**

研究建筑几何中工程信息的可获得性及可恢复性。

重点关注：

- 直接可观测的建筑信息。
- 水平面分片提供的间接信息。
- 跨楼层重复结构提供的信息。
- 不同信息来源之间的替代关系。
- 候选信息的可获得性与实际结构恢复之间的区别。
- 无法通过当前观测唯一确定的建筑结构。
- 已有恢复方法的适用条件与迁移边界。

相关核心证据：

- C1 Reconstruction。
- X2 Information Substitution。
- Paper Validation E1。
- C4 Identifiability。

### **3.2 Contribution 2：Executable Engineering Knowledge and Consistent Transformation**

研究如何将恢复的建筑结构转化为可追溯、可查询、可验证、可执行的工程知识。

重点关注：

- 实际恢复过程中使用的决策证据。
- 事后重新查询获得的验证证据。
- 建筑空间、构件、边界、共享界面及窗口宿主关系。
- 工程知识与建筑能耗模型之间的实际依赖。
- 工程关系破坏后能否被转换程序识别。
- 工程知识恢复后是否能够重新生成一致的 BEM。
- 建筑空间与规范化热区之间的区别。

相关核心证据：

- C2 Knowledge and Transformation。
- C1 Integration Equivalence。
- X3 Knowledge Revision。
- C5 Public Application。

### **3.3 Contribution 3：Engineering Task Sufficiency**

研究恢复后的建筑信息是否能够支撑具体工程任务。

重点关注：

- 建筑级年度热需求。
- 空间级年度热需求。
- 逐时供暖与制冷表现。
- 峰值负荷表现。
- 不同运行工况下的信息需求。
- 建筑结构恢复对任务充分性的实际作用。
- 建筑整体计算准确与局部空间计算准确之间的区别。
- 同一观测对应不同物理结构时的工程性能差异。

相关核心证据：

- C3 Engineering Task Sufficiency。
- C4 Identifiability and Limits。
- Paper Validation E5。
- X5 Recovery Path Sufficiency。

所有图表均需明确服务于上述某个研究问题，而不是因为仓库中存在某些数据就机械地进行绘制。

## **四、图表任务的优先级**

将本轮图表划分为三个级别。

| 优先级 | 定义                    | 执行要求       |
| --- | --------------------- | ---------- |
| P0  | 支撑论文核心研究主线的图表         | 必须完成       |
| P1  | 用于机制解释、工程过程展示及证据增强的图表 | 原则上全部完成    |
| P2  | 条件性扩展、局限性及历史实验辅助图表    | 尽可能完成，独立归档 |

这里的优先级仅用于制图任务管理，不代表最终论文中的图表编号和取舍。

不得因为实验结果不符合预期，就自动将其降为无价值结果或删除。

# **五、第一部分：数据集、建筑模型及实验条件展示**

这一部分重点参考原论文中建筑数据集展示、几何处理示例和真实建筑转换结果的组织方式。

## **Fig. D01：Overview of Building Datasets**

**优先级：P0**

制作一张完整的建筑数据集概览图。

尽可能包含：

- 原作者公开参数化建筑。
- 不同楼层数量及空间复杂程度的建筑。
- 后续生成的网格型受控建筑。
- 走廊型受控建筑。
- 局部变化或弱重复结构建筑。
- C4 中用于结构歧义研究的建筑。
- C5 中使用的实际公开建筑模型。

每类建筑选择具有代表性的实际案例，展示其三维几何。

需要标注：

- 数据类别。
- 案例数量。
- 数据来源。
- 研究用途。
- 是否具有独立参考结构。
- 是否属于历史已接触数据或冻结后生成的新建筑。

建议采用多行多列组合图。

注意不要将不同版本中重复使用的建筑累加为新的独立样本。

## **Fig. D02：Statistical Characteristics of Building Models**

**优先级：P1**

对实际使用的建筑数据进行统计分析。

候选统计指标包括：

- 楼层数量。
- 建筑空间数量。
- 建筑表面数量。
- 内部墙面数量。
- 建筑面积。
- 建筑体积。
- 知识图节点及边数量。
- 建筑结构复杂程度。

根据实际可用字段，采用直方图、散点图、箱线图或经验累计分布图。

原作者建筑、冻结后生成的新建筑、公开应用建筑分别统计。

不同数据集缺少某项指标时，不强行合并。

## **Fig. D03：Controlled Incompleteness of Building Geometry**

**优先级：P0**

展示同一建筑从完整几何到不完整观测几何的变化过程。

重点展示：

- 完整参考建筑。
- 内部墙体缺失。
- 水平面表达变化。
- 邻层内部墙信息缺失。
- 不同程度的间接信息保留。

采用：

- 三维建筑视图。
- 局部楼层剖切视图。
- 二维平面视图。
- 局部细节放大图。

缺失部分使用统一颜色标记。

必须明确参考结构仅用于评价，不作为推断输入。

可以额外展示早期 V1 的缝隙、偏移、墙面缺失等实验条件，但与最终核心实验分开组织，不应喧宾夺主。

## **Fig. D04：Horizontal Geometric Representations**

**优先级：P0**

重点展示水平面表达方式对工程信息的影响。

包括：

- 原始具有空间分片信息的水平面。
- 同标高水平面合并后的几何。
- 随机或任意重新分片的水平面。
- 相同物理覆盖范围但不同几何表达方式的情况。

要求使用真实实验几何。

建议同时展示：

1. 三维楼层模型。
2. 水平面的二维投影。
3. 水平面接缝。
4. 内部真实墙体位置。
5. 接缝与真实结构之间的对应关系。

重点表达：

**几何覆盖范围相同，不意味着提供的工程信息相同；存在几何接缝，也不意味着该接缝一定代表物理隔墙。**

## **Fig. D05：Controlled Information Availability Conditions**

**优先级：P0**

展示 X2 和 Paper Validation E1 的不同信息来源条件。

针对各自实验协议，分别表达 R1–R4：

| Condition | Horizontal evidence   | Cross-storey evidence |
| --------- | --------------------- | --------------------- |
| R1        | Available             | Available             |
| R2        | Available             | Removed               |
| R3        | Removed or suppressed | Available             |
| R4        | Removed or suppressed | Removed               |

需要通过真实几何展示这些信息是如何被保留、移除或限制使用的。

尤其区分：

- 实际修改观测几何的 actual intervention。
- 保留观测几何但限制信息访问的 access intervention。
- 共同候选池控制实验。

不得将不同版本中的 H0/H3、R1–R4 和候选池控制简单视作完全相同的实验设置。

# **六、第二部分：工程信息恢复的定性结果**

这一部分是本轮图表制作的重点之一。

不能只展示三维建筑整体外观，还要展示真实的局部恢复过程和空间拓扑变化。

## **Fig. R01：Qualitative Comparison of Building Structure Reconstruction**

**优先级：P0**

制作多案例、多方法的空间结构恢复对比图。

建议包含：

```
Reference
Incomplete observation
CCR-Full
GeometryEvidence
Integrated-EGKR
```

根据实际证据，可加入 Full-V4，但必须明确其与 Integrated-EGKR 的冻结结构等价关系，不重复包装为两个独立准确率优势。

案例至少覆盖：

- 简单建筑。
- 多楼层建筑。
- 内部空间较复杂建筑。
- 水平面信息完整的案例。
- 水平面信息退化的案例。
- 具有跨层替代证据的案例。

每个案例尽可能同时展示：

- 三维空间重建结果。
- 目标楼层平面结果。
- 真实缺失墙。
- 恢复的墙体。
- 未成功恢复的墙体。
- 错误新增的墙体。

建议至少完成 4–6 个典型案例的独立渲染及组合图。

不得仅选择 Integrated-EGKR 效果最好的建筑。

## **Fig. R02：Local Reconstruction Details**

**优先级：P0**

展示典型局部区域中的实际结构恢复差异。

建议包含以下类型：

- 基线无法恢复的内部隔墙。
- 水平面接缝支持的墙体恢复。
- 通过相邻楼层获得支持的墙体恢复。
- 恢复墙体后形成的新空间分隔。
- 错误分隔或过度恢复情况。
- 存在候选但未被最终接受的墙体。

每个案例通过局部放大图突出关键位置。

使用相同的坐标范围、相机角度和比例。

不要使用人为绘制的墙体代替算法真实输出。

## **Fig. R03：Cross-storey Evidence and Structural Recovery**

**优先级：P0**

重点展示当前具有实验支持的跨楼层信息替代机制。

建议从 X2 中选取具有代表性的真实案例，展示：

```
Upper-storey observation
           ↓
Target-storey incomplete observation
           ↓
Lower-storey observation
           ↓
Cross-storey supported candidates
           ↓
Actual recovered walls
           ↓
Recovered spaces
```

尽可能采用三维楼层爆炸图。

在相邻楼层之间用连线或半透明投影表示真实存在的对应关系。

需要标注：

- 目标恢复楼层。
- 观测墙体。
- 跨层支持墙体。
- 候选恢复墙体。
- 最终实际恢复墙体。
- 仍未恢复的墙体。

注意：跨层对应关系如果属于事后验证，应明确标记，不得冒充原始算法决策过程中记录的精确依赖。

## **Fig. R04：Candidate Generation and Actual Recovery**

**优先级：P0**

展示候选可获得性与实际结构恢复之间的区别。

建议依次展示：

1. 不完整建筑观测。
2. 实际生成的候选墙体集合。
3. 候选的来源类别。
4. 候选评分或支持程度。
5. 最终接受的候选。
6. 未被接受的候选。
7. 空间重建结果。

该图必须至少包含：

- 一个实际恢复成功的历史案例。
- 一个候选存在但实际恢复失败的新建筑案例。

重点表达：

```
Candidate availability ≠ Actual wall recovery
Actual wall recovery ≠ Correct spatial separation
```

该图可以成为连接信息可恢复性与后续适用边界分析的重要证据。

## **Fig. R05：Spatial Topology Reconstruction**

**优先级：P0**

针对相同案例，展示不同方法生成的空间邻接图。

建议采用：

- 建筑平面与空间图叠加。
- 三维建筑空间与邻接连线叠加。
- 参考邻接图与预测邻接图并列。
- 正确邻接、缺失邻接和错误邻接的差异图。

节点应来自真实空间位置或真实空间关系。

尽可能将空间颜色、编号与 Fig. R01 中保持一致。

不要用完全随机的图布局替代具有空间对应关系的建筑拓扑展示。

## **Fig. R06：Architectural Spaces and Thermal Zones**

**优先级：P1**

展示建筑空间与后续 BEM 规范化热区之间的区别。

包括：

- 原始建筑空间。
- 空间重建结果。
- 规范化后的热区。
- 共享边界关系。
- 建筑空间与热区之间的映射。

若一个建筑空间在转换阶段被进一步细分为多个热区，需要明确显示该映射关系。

不得将规范化热区数量增加解释为恢复了更多真实建筑房间。

# **七、第三部分：工程信息可恢复性的定量分析**

## **Fig. Q01：Overall Structural Reconstruction Performance**

**优先级：P0**

基于 C1，展示当前核心结构恢复实验结果。

主要指标：

- Space F1。
- Adjacency F1。
- Missing Wall Recall。
- 其他已有且定义明确的结构指标。

对比方法：

- CCR-Full。
- GeometryEvidence。
- Full-V4。
- Integrated-EGKR。

重点区分：

- Clean H0。
- Clean H3。
- Severe interior missing H0。
- Severe interior missing H3。

建议制作多个子图，并展示建筑级原始数据点。

不要仅绘制总体均值柱状图。

需要能够看到不同建筑之间的差异，以及完整输入保护与缺失条件恢复之间的关系。

数据来源：

```
results/final_consolidation/C1_cases.json
results/final_consolidation/C1_summary.csv
results/final_consolidation/building_paired_statistics.json
```

## **Fig. Q02：Building-wise Paired Reconstruction Improvements**

**优先级：P0**

对核心重建结果进行建筑级配对分析。

建议采用：

- Paired dot plot。
- Dumbbell plot。
- 配对差值散点图。
- 带置信区间的森林图。

重点分析：

- Integrated-EGKR 相对 CCR-Full。
- Integrated-EGKR 相对 GeometryEvidence。
- H0 与 H3 条件下的收益差异。

应同时展示正向改善、零改善和负向变化。

Full-V4 与 Integrated-EGKR 的等价关系可以通过一致性统计展示，不应人为制造配对收益。

## **Fig. Q03：Influence of Horizontal Information Availability**

**优先级：P0**

分析水平面信息可用性对结构恢复结果的影响。

重点比较历史 H0 与 H3：

- 候选墙体覆盖。
- 实际缺失墙恢复。
- Space F1。
- Adjacency F1。

同时结合 GeometryEvidence 与冻结 Full-V4 的真实结果，展示当水平分片信息减少后，不同方法的实际表现。

如果使用 Paper Validation 的随机分片结果，应放入独立子图，避免将不同实验协议直接合并。

## **Fig. Q04：Information Source Substitution**

**优先级：P0**

这是当前核心机制分析图之一。

基于 X2 实际观测干预实验，分析 R1–R4 信息来源组合。

主要展示：

- Candidate coverage。
- Missing wall recovery。
- Space F1。
- Adjacency F1。

建议制作两种展示方式：

第一种：R1–R4 四种条件的指标变化图。

第二种：逐建筑配对差值图。

重点分析：

- R1−R2：已有水平信息时的跨层信息作用。
- R3−R4：水平信息不足时的跨层信息作用。
- R1−R3：存在跨层信息时的水平信息作用。
- R2−R4：不存在跨层信息时的水平信息作用。

数据来源：

```
results/final_consolidation/X2_cases.csv
results/final_consolidation/X2_substitution_pairs.csv
results/final_consolidation/building_paired_statistics.json
```

没有目标缺失墙面积的案例，恢复率应保留为 NA，不得补零。

重点呈现历史条件下的真实替代作用，而不是宣称跨层证据具有普遍可迁移性。

## **Fig. Q05：Candidate Availability versus Realized Recovery**

**优先级：P0**

制作候选覆盖率、实际恢复率与空间分隔恢复率之间的关系图。

建议包括：

- Candidate coverage vs. Missing wall recovery。
- Missing wall recovery vs. Space F1。
- Missing wall recovery vs. Adjacency F1。
- Candidate coverage vs. Separation recovery。

需要将历史建筑与冻结后生成的新建筑分开标记。

尤其需要保留：

- 候选覆盖很高且实际恢复良好的情况。
- 候选覆盖很高但实际恢复率很低的情况。
- 实际恢复存在但空间分隔没有改善的情况。

不要对来自不同实验协议、不同方法的记录直接拟合一条统一趋势线并作因果解释。

## **Fig. Q06：Recoverability across Building Types**

**优先级：P1**

分析不同建筑结构类型对工程信息恢复的影响。

建议包括：

- Repeated grid。
- Weak grid。
- Repeated corridor。
- Locally varying corridor。
- Historical parametric buildings。

展示：

- Candidate coverage。
- Missing wall recovery。
- False added wall area。
- Space F1。
- Adjacency F1。

应使用 Paper Validation 中已有的事前分组。

不能根据实验是否成功重新定义建筑类型或所谓可恢复区域。

## **Fig. Q07：Candidate Rejection and Failure Mechanisms**

**优先级：P1**

基于已有候选诊断结果，分析为什么部分新建筑中存在候选但没有发生实际恢复。

重点展示：

- 真候选的评分分布。
- 冻结分类阈值。
- 支持守卫满足情况。
- 最终候选接受状态。
- 真候选拒绝原因。
- 已有线性模型的特征 logit 分解。

特别关注 Paper Validation actual R3 条件下，候选覆盖达到 100%，但 Paper-RAEK 实际缺失墙恢复率为零的现象。

需要明确特征贡献仅表示冻结模型中的数值贡献，不代表独立因果效应。

该图主要用于方法适用边界解释，不作为核心方法优越性的证据。

# **八、第四部分：工程知识表达与实际转换机制**

这一部分应突出 AEI 所关注的工程信息表达、知识可执行性及工程数据之间的关联。

不要仅绘制抽象的知识图谱概念示意。

必须充分利用已有 RDF、真实关系查询、工程状态和转换结果。

## **Fig. K01：Engineering Knowledge Graph of an Actual Building**

**优先级：P0**

从实际建筑案例中提取真实工程知识子图。

展示节点类型：

- Building。
- Storey。
- Architectural space。
- Thermal zone。
- Wall。
- Slab。
- Window。
- Boundary。
- Shared interface。
- Candidate assertion。
- Engineering task。

展示实际存在的关系，例如：

- contains。
- bounds。
- hostedBy。
- pairedWith。
- dependsOn。
- validatedBy。

具体名称必须与当前 RDF 实现一致。

建议采用两个子图：

- 完整建筑的工程知识层次概览。
- 某个局部空间及其真实构件关系的详细子图。

避免展示几百个无意义重叠的节点。

可以提供完整图谱统计及单独的原始图谱文件，但论文候选图应具有清晰的表达重点。

## **Fig. K02：Geometry–Knowledge Correspondence**

**优先级：P0**

建立真实建筑几何对象与工程知识图谱节点之间的可视化对应关系。

建议左侧展示实际建筑的局部三维结构，右侧展示对应知识子图。

通过颜色和编号对应：

- 空间与空间节点。
- 墙面与边界节点。
- 窗口与宿主墙。
- 相邻空间与共享界面。
- 恢复构件与证据断言。

必须由实际对象 ID、几何索引或已核验关系建立对应。

不能为了图形美观而人为添加不存在的关系。

## **Fig. K03：Decision Evidence, Verification and Engineering Dependencies**

**优先级：P0**

展示当前知识层的 A、B、C 三类信息。

重点表达：

**A：Decision evidence**

实际恢复过程中使用的候选来源、特征、概率及选择决策。

**B：Verification evidence**

基于当前观测重新查询得到的事后验证信息。

**C：Engineering dependencies**

建筑空间、热区、边界、共享界面及工程任务之间的真实依赖。

建议选择一个完整的实际恢复构件，展示其从决策依据到工程关系的全过程。

必须区分：

- `dependsOn`：实际依赖。
- `validatedBy`：事后验证。

原始算法没有保存的精确证据关联使用 Unknown 表示，不进行事后补造。

选中候选应表达为 AcceptedForReconstruction，而不是物理真值已得到独立确认。

## **Fig. K04：Executable Engineering Knowledge Queries**

**优先级：P1**

展示 C2 中实际执行的 Q1–Q4 查询。

分别体现：

- Q1：选墙决策依据。
- Q2：建筑空间与物理墙的依赖。
- Q3：空间、边界与共享界面。
- Q4：工程任务、热区、建筑空间及相关断言。

建议每类查询制作一个真实实例。

包括：

- 查询对象。
- 查询路径。
- 关键返回结果。
- 对应建筑几何。
- 工程用途。

可以使用局部知识图与简化表格结合的方式。

不得将 Q4 中的依赖路径直接解释为某面墙对热需求的因果敏感性。

## **Fig. K05：Knowledge Intervention and Transformation Consistency**

**优先级：P0**

展示 C2 中工程关系破坏与恢复实验。

三类关系：

```
hostedBy
bounds
pairedWith
```

建议组织为：

```
Valid engineering knowledge
          ↓
Remove a required relation
          ↓
Actual transformation rejection
          ↓
Restore the required relation
          ↓
Identical IDF generation
```

需要结合实际案例，展示：

- 被删除的真实关系。
- 对应物理构件或空间。
- 转换程序的实际拒绝状态。
- 恢复关系后的转换结果。
- IDF 一致性核验结果。

定量部分展示全部 9 次实际关系干预。

该图不能画成手工模拟的错误检测流程，必须引用真实执行记录。

数据来源：

```
results/final_consolidation/C2_knowledge_checks.json
results/final_consolidation/knowledge_role_reconciliation.json
```

## **Fig. K06：Knowledge Revision and Recalculation**

**优先级：P1**

基于 X3 的真实执行记录，展示知识状态变化与后续模型重算。

包括：

- 增加直接墙体观测。
- 撤回事后支持证据。
- 修改邻层墙体对应。
- 知识状态变化。
- 受影响工程关系。
- 重算后的建筑模型。
- IDF 一致性。

当前实现属于保守全楼重算，因此不能将该图描述为已经实现高效局部增量更新。

效率结果若无优势，则如实记录。

## **Fig. K07：End-to-end DM–BIM–BEM Transformation**

**优先级：P0**

这是本轮最重要的工程过程定性图之一。

参考原论文真实建筑转换结果的展示形式，使用同一建筑案例，依次展示：

```
Incomplete DM
     ↓
Geometric evidence
     ↓
Recovered physical structure
     ↓
Architectural spaces
     ↓
Engineering knowledge graph
     ↓
Shared boundaries and thermal zones
     ↓
EnergyPlus-ready BEM
     ↓
Actual simulated thermal demand
```

至少制作：

- 一个历史参数化建筑的完整转换案例。
- 一个实际成功的公开建筑转换案例。

每个步骤应使用对应阶段的真实输出。

建议制作横向过程组合图，并额外保存每个阶段的独立高分辨率图像。

特别注意：

这是一张真实实验过程展示图，不是最终论文的抽象总体方法框架图。

# **九、第五部分：建筑性能仿真结果**

这一部分必须体现从工程信息恢复到实际工程计算的完整关联。

需要直接使用真实 EnergyPlus 结果。

重点读取：

```
results/final_consolidation/C3_comparisons.json
results/final_consolidation/C3_transitions.csv
results/final_consolidation/C3_envelope_audit.json
results/final_consolidation/C3_IDF_equivalence.json
results/final_consolidation/C3_fixed_envelope_comparison.json
results/final_consolidation/C3_local_knowledge_performance_traces.json
```

以及相应服务器端 IDF、SQL、逐时和逐空间结果。

## **Fig. E01：Annual Heating and Cooling Demand Fidelity**

**优先级：P0**

参考原论文建筑性能预测值与参考值对比形式，绘制年度供暖、制冷热需求一致性图。

建议采用 Predicted vs. Reference 散点图。

对比角色：

- Reference。
- Observed-Partial。
- CCR-Full。
- Integrated-EGKR。

Full-V4 可以作为等价对照，但不重复统计相同求解结果。

分别展示：

- Annual heating demand。
- Annual cooling demand。

如实际数据支持，可进一步分别展示：

- Uniform operating conditions。
- Differential operating conditions。

添加 1:1 参考线。

可报告已有定义下的 MAE、RMSE、R² 和相对误差。

对于样本规模较小的结果，避免将高 R² 解释为普遍预测能力。

## **Fig. E02：Multi-temporal Thermal Demand Comparison**

**优先级：P0**

展示不同时间尺度下的真实 EnergyPlus 计算结果。

建议包含：

- 年度热需求。
- 月度热需求。
- 日尺度热需求。
- 典型供暖时段逐时热需求。
- 典型制冷时段逐时热需求。

选择 C3 固定建筑案例，使用相同参考与预测模型。

典型时段采用事前明确的规则确定，例如：

- 参考供暖峰值所在日期。
- 参考制冷峰值所在日期。
- 固定日历月份或代表周。

不要根据某种方法表现最好的时段进行选择。

所有年度成功仿真应检查 8,760 小时输出及对应时间索引。

## **Fig. E03：Building-level and Zone-level Performance**

**优先级：P0**

这是工程任务充分性分析的基础图。

分别展示：

- Building annual relative error。
- Zone annual NMAE。
- Heating demand。
- Cooling demand。
- Uniform conditions。
- Differential conditions。

建议采用多个子图，突出不同评价尺度下的误差差异。

不能只显示建筑总量误差。

重点展示建筑整体误差较小，但局部空间误差仍然较大的真实案例。

## **Fig. E04：Spatial Distribution of Thermal Demand**

**优先级：P0**

制作建筑空间热需求分布可视化。

建议以真实建筑平面或三维空间为底图，对各空间进行颜色映射。

分别展示：

```
Reference
Observed-Partial
CCR-Full
Integrated-EGKR
```

可视化内容包括：

- 年度供暖热需求。
- 年度制冷热需求。
- 空间级误差。
- 典型时段的空间负荷。

由于不同方法生成的空间划分可能不同，应优先使用当前研究已经实现的守恒空间映射。

必须明确区分：

- 模型原生热区结果。
- 映射到共同参考区域后的评价结果。

不得将评价映射后的空间解释为算法真实重建的空间。

## **Fig. E05：Hourly and Peak-load Performance**

**优先级：P1**

分析不同方法在动态工程任务中的表现。

主要指标：

- Hourly RMSE。
- Hourly MAE（如已定义并可从原始结果一致计算）。
- Peak-load error。
- Peak heating demand。
- Peak cooling demand。

建议采用箱线图、建筑级配对图及代表性峰值时段曲线。

注意峰值指逐时平均负荷峰值，不得直接称作瞬时设计负荷。

## **Fig. E06：From Local Structure Recovery to Thermal Performance**

**优先级：P0**

这是连接 Contribution 1、Contribution 2 和 Contribution 3 的关键案例图。

利用 C3 已保存的局部知识与性能追踪记录，展示：

```
Missing internal partition
          ↓
Actual supporting evidence
          ↓
Recovered wall
          ↓
Changed spatial separation
          ↓
Updated engineering boundaries
          ↓
Corresponding thermal demand results
```

建议同时展示：

- 缺失墙体局部几何。
- 实际恢复墙体。
- 对应工程知识子图。
- 相邻空间。
- 参考热需求。
- 恢复前后的热需求差异。

应尽可能体现建筑几何、工程知识与性能计算之间的连续关系。

但必须明确：

该实验提供局部结构与性能之间的对应追踪，不构成单面墙体独立因果效应的证明。

## **Fig. E07：Common BEM and Fixed-envelope Control**

**优先级：P1**

展示 C3 中共同 BEM 条件与外围护控制实验。

重点核验和展示：

- 外围护面积。
- 建筑体积。
- 窗口面积。
- 空间域。
- 共享界面。
- IDF 一致性。
- 真实性能结果。

特别关注固定外围护控制与对应 Integrated 模型形成相同 IDF 的情况。

不人为放大微小数值差异，也不将缓存复用描述为独立新增仿真。

# **十、第六部分：工程任务充分性分析**

这一部分是当前论文与常规建筑模型转换研究形成区别的重要内容。

应该在图表表达上予以充分重视。

## **Fig. S01：Engineering Task Sufficiency Map**

**优先级：P0**

建立二维工程任务充分性分析图。

横坐标：

```
Building-level annual relative error
```

纵坐标：

```
Zone-level annual NMAE
```

采用当前研究中的预设容忍阈值：

- Building error：5%。
- Zone NMAE：10%。

由此形成四个区域：

| 区域                                        | 含义          |
| ----------------------------------------- | ----------- |
| Building sufficient / Zone sufficient     | 两种尺度均充分     |
| Building sufficient / Zone insufficient   | 建筑级充分，空间级不足 |
| Building insufficient / Zone sufficient   | 建筑级不足，空间级充分 |
| Building insufficient / Zone insufficient | 两种尺度均不足     |

使用不同标记区分：

- 方法角色。
- 运行工况。
- 供暖与制冷。
- 数据集来源。

必要时使用多个子图，避免信息过度拥挤。

重点体现：

**建筑整体计算充分，不代表空间级工程信息充分。**

阈值必须标记为研究中的任务容忍假设，而不是行业强制标准。

## **Fig. S02：Task Sufficiency Transition**

**优先级：P0**

分析结构恢复后工程任务状态的实际变化。

状态定义：

```
I → S：Insufficient to Sufficient
S → S：Sufficient to Sufficient
I → I：Insufficient to Insufficient
S → I：Sufficient to Insufficient
```

基于 C3，分别比较：

- CCR-Full → Integrated-EGKR。
- Observed-Partial → Integrated-EGKR。

建议同时制作：

- 状态迁移矩阵。
- 状态迁移 Sankey 图或等价流向图。
- 各尺度、通道、工况下的分组统计图。

需要正确体现当前结果：

相对 CCR-Full，有 32/48 条状态记录由不足转为充分。

相对 Observed-Partial，有 4/48 条状态记录由不足转为充分。

必须明确这些记录来自三栋建筑的不同条件、尺度及热需求通道，不代表 48 栋独立建筑。

不应只展示 CCR 对照，而忽略更有解释价值的 Observed-Partial 对照。

## **Fig. S03：Sufficiency under Different Operating Conditions**

**优先级：P0**

分析 Uniform 与 Differential 工况下，工程任务对建筑空间信息的需求变化。

建议比较：

- 建筑级供暖。
- 建筑级制冷。
- 空间级供暖。
- 空间级制冷。

可以采用配对图、热力图、误差差值图。

同一物理模型应在相同尺度、相同通道下进行工况比较。

重点说明运行制度变化可能导致对隐藏内部结构的敏感性发生变化，而不是所有建筑在差异化工况下都会以相同幅度退化。

## **Fig. S04：Task Sufficiency Threshold Sensitivity**

**优先级：P1**

使用已有阈值敏感性实验结果，分析不同容忍条件下的任务达标比例。

分别展示：

- 建筑级误差阈值。
- 空间级 NMAE 阈值。
- Heating。
- Cooling。
- 不同模型角色。

建议采用累计达标比例曲线。

必须标记有效评价记录数与建筑数。

不能通过事后选择最有利的阈值来证明方法性能。

当前核心阈值应在图中明确标出。

## **Fig. S05：Structural Accuracy versus Engineering Task Error**

**优先级：P1**

分析结构准确率与工程性能误差之间的关系。

可选择：

- Space F1 vs. Building heating error。
- Space F1 vs. Zone heating NMAE。
- Adjacency F1 vs. Zone cooling NMAE。
- Missing wall recovery vs. Thermal demand error。

重点识别：

- 结构恢复改善且任务误差下降。
- 结构恢复改善但任务原本已经充分。
- 结构误差较大但建筑整体任务仍然充分。
- 结构恢复较好但某项任务仍不充分。

如果 C3 样本不足以支持可靠回归，则以建筑分组散点和描述性关系为主。

不强行进行相关性显著性检验或因果拟合。

# **十一、第七部分：可辨识性及适用边界**

## **Fig. L01：Identical Observations with Different Physical Structures**

**优先级：P0**

基于 C4 的两个实际歧义案例，制作同一观测对应不同物理解释的定性图。

建议组织为：

```
                Identical observation
                    /          \
                   /            \
      Open configuration    Partitioned configuration
```

展示：

- 完全相同的观测几何。
- Open 参考结构。
- Partitioned 参考结构。
- 不同的建筑空间划分。
- 不同的工程拓扑。
- 对应的实际 BEM。

需要核验：

- 观测 SHA 相同。
- 外围护条件相同。
- 开口假设相同。
- 热工参数相同。
- 气象与运行条件相同。

该图用于说明观测信息可能不足以唯一确定真实内部结构。

不要将其描述为算法从同一观测中成功预测出两个真实结构。

## **Fig. L02：Thermal Consequences of Structural Ambiguity**

**优先级：P0**

与 Fig. L01 对应，展示不同物理解释导致的实际工程性能差异。

重点比较：

- Uniform 下的建筑制冷误差。
- Uniform 下的空间制冷误差。
- Differential 下的建筑制冷误差。
- Differential 下的空间制冷误差。

需要从真实数据中核验并重现已有结果：

| Operating condition | Building cooling error | Zone cooling NMAE |
| ------------------- | ---------------------- | ----------------- |
| Uniform             | 约 0.10%                | 约 1.02%           |
| Differential        | 约 16.11%               | 约 62.20%          |

这些是相对于 Partitioned reference 的现有比较结果。

不可将 Open 和 Partitioned 两种参考方向混合平均。

同时制作对应案例的真实热需求曲线和空间负荷分布图，以直观展示结构歧义对不同工程任务的影响。

## **Fig. L03：Historical Recoverability versus Transfer Limitations**

**优先级：P0**

将已有历史条件下的信息替代结果与冻结后新建筑的迁移结果进行并列展示。

例如：

- 历史建筑中，移除水平信息后，跨层证据仍提供实际恢复收益。
- 新建筑中，候选虽然可获得，但冻结判别模型未实现相应恢复。

必须明确：

这两部分使用的具体方法、数据分布及实验协议存在区别。

建议分别绘制子图，不直接计算不具有严格可比性的跨实验配对差值。

该图用于说明研究所发现的条件性恢复机制，以及其当前迁移边界。

## **Fig. L04：Representative Failure Cases**

**优先级：P1**

系统展示具有代表性的失败和退化案例。

包括：

- 缺少有效候选。
- 候选评分不足。
- 支持守卫拒绝。
- 几何接缝导致错误新增墙体。
- 恢复错误造成过度空间分隔。
- 不同几何表达导致的稳定性问题。
- 建筑级充分但空间级不足。
- 公开建筑转换失败。

每类失败尽可能提供真实几何、实际指标和明确失败原因。

不要使用人为构造的示意失败代替真实运行失败。

# **十二、第八部分：实际建筑工程应用**

这一部分重点参考原论文中的真实建筑案例、实际转换效果和工程应用验证。

当前 C5 的公开案例虽然没有独立结构真值，而且存在实际转换失败，但仍然是重要的工程适用性证据。

## **Fig. A01：Overview of Public Building Applications**

**优先级：P0**

展示四个固定公开建筑案例：

```
public_02
public_04
public_07
public_10
```

对每个建筑尽可能提供：

- 三维建筑原始几何。
- 建筑内部空间结构的可见部分。
- 典型楼层。
- 几何复杂程度。
- 实际转换状态。

保留原始案例编号。

没有经过核实的真实建筑名称不得自行添加。

## **Fig. A02：Successful Public Building Transformation**

**优先级：P0**

重点展示 `public_02` 的成功转换过程。

包括：

- Original observation。
- Controlled missing observation。
- Reconstructed geometry。
- Architectural spaces。
- Thermal zones。
- Engineering knowledge representation。
- Actual BEM。
- Annual simulation output。

对 Paper-compatible 和 Integrated-EGKR 可以进行并列展示。

如两种方法生成的空间数量不同，应如实标注。

由于不存在独立结构真值，不得将空间数量更多或更少直接解释为更准确。

## **Fig. A03：Complex Building Transformation and Interoperability**

**优先级：P1**

展示 `public_10` 的 Paper-compatible 成功转换结果。

重点表现：

- 复杂建筑几何。
- 多空间转换。
- 较大规模的工程知识关系。
- 实际窗口宿主关系。
- EnergyPlus-ready model。
- 窗口几何兼容性修复。

如果能够获得实际几何及相关 IDF，可制作窗口局部放大图，展示冗余共线顶点删除前后几何覆盖保持一致的结果。

必须同时标注 Integrated-EGKR 在该案例中的失败状态。

不得将 Paper-compatible 的成功结果归属于 Integrated-EGKR。

## **Fig. A04：Public Application Success and Failure Matrix**

**优先级：P0**

对 C5 全部公开应用任务进行系统统计。

建议采用矩阵形式：

```
Building × Input condition × Pipeline × Processing stage
```

处理阶段包括：

- Geometry processing。
- Structural reconstruction。
- Semantic validation。
- BEM export。
- EnergyPlus simulation。

状态包括：

- Successful。
- Conversion failed。
- Runtime-budget exceeded。
- Not reached。
- Solver failed（若实际存在）。

需要分别统计：

- 两条管线的模型转换完成数。
- 两条管线的求解任务成功数。
- 实际执行与未进入求解器的任务数。
- 不同失败原因。

数据来源：

```
results/final_consolidation/C5_models.json
results/final_consolidation/C5_energy_execution.json
results/final_consolidation/C5_application_audit.json
```

## **Fig. A05：Engineering Application Failure Diagnostics**

**优先级：P1**

展示 C5 中真实工程转换失败原因。

重点包括：

- 几何孔洞或拓扑异常。
- 重复空间 ID。
- MultiPolygon 处理问题。
- 热区规范化过程中拓扑保护触发。
- 计算资源或运行预算限制。

如果能够定位失败的真实建筑部位，制作局部几何诊断图。

如果仅有错误日志而无法定位几何部位，则展示错误类别及实际发生阶段，不人为补造几何原因。

# **十三、第九部分：补充实验与扩展研究图表**

这些图表独立保存在补充研究目录。

其目的不是将所有探索结果都写入论文主线，而是保留可用于后续分析、讨论及补充材料的证据。

## **Fig. X01：Evidence Validity and Representation Sensitivity**

**优先级：P2**

基于 X1 展示：

- 不同证据适用性守卫。
- 错误新增墙面积。
- 真实缺失墙恢复率。
- 不同几何分片表达下的结果。
- 误增抑制与真实恢复损失之间的权衡。

不得将 X1 描述为已经验证具有普遍分片不变性。

## **Fig. X02：Knowledge Revision Consistency and Runtime**

**优先级：P2**

基于 X3 展示：

- 全量重算。
- 保守依赖重算。
- 几何一致性。
- 知识状态一致性。
- IDF 一致性。
- 实际运行时间。

若无运行速度优势，应直接展示无速度优势的实际结果。

## **Fig. X03：Budget-constrained Candidate Selection**

**优先级：P2**

基于 X4 展示：

- 不同候选预算。
- 结构恢复质量。
- 工程任务误差。
- 实际恢复墙长度。
- 任务充分性状态。
- 改善、相同及退化记录。

必须说明该实验基于预计算候选的预算分配，并非已经实现在线信息获取系统。

## **Fig. X04：Recovery Path and Task Sufficiency**

**优先级：P2**

基于 X5 的实际恢复路径展示：

```
K0 → K1 → K2 → K3
```

每个阶段显示：

- 实际恢复的几何信息。
- 结构恢复程度。
- 工程任务误差。
- 是否达到任务充分阈值。

重点保留：

- 初始状态已经充分的情况。
- 最终阶段首次充分的情况。
- 误差非单调变化的情况。

不得人为制造 K1 或 K2 首次充分的案例。

不得将有限恢复路径解释为全局最小工程知识集合。

## **Fig. X05：Computational Efficiency and Scalability**

**优先级：P2**

如果现有实验记录满足公平比较要求，展示：

- 运行时间。
- 内存消耗。
- 建筑空间数量。
- 建筑表面数量。
- 图规模。
- 各阶段实际计算开销。

优先使用相同环境、相同输入及相同统计口径的记录。

不能混合缓存命中时间、失败提前退出时间和完整实际运行时间，进而宣称方法更高效。

## **Fig. X06：Historical Experimental Evolution**

**优先级：P2**

整理 V1–V6、Paper-RAEK、Integrated-EGKR 的历史探索结果。

该图仅作为内部研究分析和可能的补充材料候选。

必须明确各版本的：

- 实验范围。
- 对照方法。
- 数据条件。
- 方法目标。
- 实验协议差异。

不建议将历史不同实验的均值画成一条持续提升的性能曲线，因为这些版本并不全部具有严格可比性。

# **十四、第十部分：完整定量实验表格**

除了上述图片，还需要生成系统的论文候选表格。

所有表格同时保存机器可读版本及论文排版版本。

## **Table T01：Dataset and Experimental Protocol**

**优先级：P0**

统计实际使用的数据集及实验协议。

建议字段：

| Dataset | Buildings | Inputs | Geometry types | Reference available | Research purpose |
| ------- | --------- | ------ | -------------- | ------------------- | ---------------- |

应区分历史数据、冻结后生成数据、结构歧义案例及公开应用建筑。

## **Table T02：Overall Structural Reconstruction Results**

**优先级：P0**

基于 C1。

建议包含：

| Condition | Method | Space F1 ↑ | Adjacency F1 ↑ | Missing wall recall ↑ |
| --------- | ------ | ---------- | -------------- | --------------------- |

分开报告：

- Clean H0。
- Clean H3。
- Severe missing H0。
- Severe missing H3。

完整输入中没有缺失墙的条件，Missing Wall Recall 保留 NA。

## **Table T03：Building-level Paired Comparisons**

**优先级：P0**

基于建筑级配对统计。

建议包含：

| Comparison | Condition | Metric | Buildings | Mean difference | SD | 95% CI |
| ---------- | --------- | ------ | --------- | --------------- | -- | ------ |

不得把同一建筑的多个实验条件视为独立建筑样本。

## **Table T04：Information Availability and Substitution**

**优先级：P0**

基于 X2。

建议包含：

| Condition | Horizontal evidence | Cross-storey evidence | Candidate coverage | Missing recovery | Space F1 | Adjacency F1 |
| --------- | ------------------- | --------------------- | ------------------ | ---------------- | -------- | ------------ |

同时形成一张独立配对差值表：

| Contrast | Valid buildings | Coverage gain | Recovery gain | Space F1 gain | Adjacency gain |
| -------- | --------------- | ------------- | ------------- | ------------- | -------------- |

## **Table T05：Executable Knowledge and Transformation Validation**

**优先级：P0**

基于 C2。

建议包含：

| Case | Q1 | Q2 | Q3 | Q4 | Intervention rejection | Restored IDF equivalence |
| ---- | -- | -- | -- | -- | ---------------------- | ------------------------ |

可以补充：

- 建筑空间一致性。
- 热区一致性。
- 共享界面一致性。
- 边界一致性。
- 窗口宿主一致性。

## **Table T06：Engineering Performance Evaluation**

**优先级：P0**

基于 C3 的共同 BEM 实验。

建议包含：

| Method | Condition | Operating regime | Building heating error ↓ | Building cooling error ↓ | Zone heating NMAE ↓ | Zone cooling NMAE ↓ |
| ------ | --------- | ---------------- | ------------------------ | ------------------------ | ------------------- | ------------------- |

另行生成逐时误差和峰值误差表。

## **Table T07：Engineering Task Sufficiency**

**优先级：P0**

建议包含：

| Baseline | Scale | Channel | I→S | S→S | I→I | S→I | Valid records |
| -------- | ----- | ------- | --- | --- | --- | --- | ------------- |

同时给出总体迁移结果与细分结果。

记录数与独立建筑数必须分别报告。

## **Table T08：Identifiability and Operating-condition Sensitivity**

**优先级：P0**

基于 C4。

建议包含：

| Case | Reference configuration | Operating regime | Building error | Zone NMAE | Task status |
| ---- | ----------------------- | ---------------- | -------------- | --------- | ----------- |

供暖与制冷通道分别统计。

## **Table T09：Public Building Application Results**

**优先级：P0**

基于 C5。

建议包含：

| Building | Input | Pipeline | Model generated | Geometry valid | Semantic valid | IDF exported | Simulation success | Failure reason |
| -------- | ----- | -------- | --------------- | -------------- | -------------- | ------------ | ------------------ | -------------- |

需要完整保留四栋公开建筑的全部预定条件。

## **Table T10：Cross-domain Transfer and Limitations**

**优先级：P1**

基于 Paper Validation 的新建筑实验。

建议包含：

| Building type | Method | Candidate coverage | Missing recovery | False wall area | Space F1 | Adjacency F1 |
| ------------- | ------ | ------------------ | ---------------- | --------------- | -------- | ------------ |

应突出候选覆盖、判别和实际恢复之间的差异。

## **Table T11：Extension Study Results**

**优先级：P2**

分别总结 X1–X5。

建议包含：

| Extension | Research question | Experimental evidence | Observed result | Applicability boundary |
| --------- | ----------------- | --------------------- | --------------- | ---------------------- |

该表主要用于内部研究分析与补充材料规划。

## **Table T12：Experiment Execution and Reproducibility**

**优先级：P1**

对核心实验的执行情况进行审计式统计。

包括：

- 实验任务成员数。
- 独立建筑数量。
- 计划转换数量。
- 成功转换数量。
- 求解成功数量。
- 转换失败数量。
- 实际求解源数量。
- 精确缓存复用情况。
- 通过 8,760 小时检查的结果数量。
- 冻结模型及代码一致性核验情况。

注意不要把相同 IDF、气象、引擎条件下复用的求解结果当成新的独立实验。

# **十五、统一科研制图规范**

## **15.1 整体风格**

所有图表面向 AEI 等高水平工程信息学期刊的论文发表需求。

整体风格：

- 专业。
- 清晰。
- 简洁。
- 工程属性突出。
- 信息层次明确。
- 具有统一的视觉语言。

避免：

- PPT 风格的大色块。
- 大量渐变。
- 无意义装饰。
- 过度阴影。
- 不必要的三维统计柱状图。
- 字体大小不统一。
- 图例过于复杂。
- 建筑几何与统计图采用完全不同的配色体系。

第一版不仅要做到结果可见，还应达到能够直接用于论文初稿的质量。

## **15.2 建筑几何展示规范**

针对三维建筑、墙面、空间及 BEM 模型：

- 使用白色或浅色背景。
- 优先使用正交投影。
- 同一案例不同方法保持相机位置一致。
- 同一案例保持比例尺一致。
- 优先采用等轴测视角及楼层爆炸视图。
- 必要时使用剖切、透明外围护或局部放大。
- 对比图应保持目标楼层及观察范围一致。
- 避免由于遮挡使内部恢复结构不可见。

推荐使用实际 B-rep、OBJ、JSON 几何、空间多边形和真实边界数据生成图像。

可根据当前环境自主采用：

- PyVista。
- VTK。
- Trimesh。
- Matplotlib。
- Open3D。
- Blender。
- Shapely。
- 其他适合建筑几何展示的工具。

不限制具体实现工具，以真实、清晰、可复现为原则。

## **15.3 统一几何语义配色**

建议采用以下语义配色体系：

| 对象         | 建议颜色    |
| ---------- | ------- |
| 原始观测墙体     | 中性灰     |
| 参考真实结构     | 深灰或黑色轮廓 |
| 已恢复正确墙体    | 蓝色      |
| 实际缺失但未恢复墙体 | 橙红色     |
| 错误新增墙体     | 紫红色     |
| 未确定候选墙体    | 浅橙色虚线   |
| 水平面证据      | 浅绿色     |
| 跨楼层证据      | 紫色      |
| 共享界面       | 青绿色     |
| 透明开口及窗面    | 浅蓝色     |

具体颜色可以根据实际渲染效果自主微调。

但所有图表中相同语义应尽量保持一致。

对于参考真值仅用于评价的内容，明确标记，避免和算法观测混淆。

## **15.4 统一方法配色**

建议为以下核心方法角色设置固定颜色：

```
Reference
Observed-Partial
CCR-Full
GeometryEvidence
Full-V4
Integrated-EGKR
```

Integrated-EGKR 使用具有辨识度的主色，但不能通过极度弱化其他方法来人为突出其优势。

Full-V4 与 Integrated-EGKR 的结构等价性可以使用相近颜色或明确标注。

Paper-RAEK、V6 及其他历史方法仅在对应实验中出现，不必强行加入所有对比图。

## **15.5 定量图表规范**

统一：

- 方法名称。
- 指标名称。
- 数值精度。
- 坐标轴单位。
- 图例顺序。
- 子图编号。
- 统计区间表达。

优先考虑：

- 配对散点图。
- 箱线图叠加原始数据。
- 森林图。
- 热力图。
- 散点相关图。
- 时间序列曲线。
- 状态迁移矩阵。

根据实际数据选择最合理的表现方式。

对于样本量较小的实验，尽可能显示全部建筑级数据点。

不要使用过度平滑的曲线掩盖数据波动。

## **15.6 字体与语言**

所有科研图片和论文候选表格使用英文。

推荐字体：

- Times New Roman。
- Arial。
- Helvetica。
- 可用且与期刊排版相符的替代字体。

所有图表字体应在最终论文排版尺寸下仍清晰可读。

建议：

- 单栏宽度约 85–90 mm。
- 双栏宽度约 175–185 mm。
- 最终图中文字原则上不小于 7–8 pt。

第一版可以额外保存尺寸较大的展示版本，但同时保证具备论文尺寸下的可读性。

每张图提供独立英文 caption。

图表设计说明、执行报告和研究证据解释使用中文。

# **十六、数据真实性与统计要求**

这是本次任务的强制要求。

## **16.1 不得修改冻结方法**

不得为了得到更美观或更符合预期的图片：

- 修改冻结分类器。
- 调整恢复阈值。
- 修改工程约束。
- 调整仿真运行设置。
- 更改测试案例集合。
- 删除不利实验结果。
- 重新定义已有评价指标。
- 将失败结果替换为成功结果。

现有实验数据、报告和方法代码应保持不变。

所有新绘图脚本和分析代码放入独立目录。

如果某张图确实需要重新导出中间数据，可以在冻结算法、原始输入和参数保持不变的条件下进行可视化重放。

该行为必须记录，不能算作新的独立验证实验。

## **16.2 严格区分实验来源**

必须区分：

- 历史已接触建筑。
- 冻结后新生成建筑。
- 公开工程应用案例。
- 受控结构歧义案例。
- 真实仿真结果。
- 历史复用结果。
- 实际重新求解结果。
- 缓存复用结果。

所有数据均须具有明确来源。

不能将不同版本的实验数字直接拼接形成更好看的总体性能结果。

## **16.3 保持统计单位一致**

对于重复测量数据，优先采用建筑级统计。

例如：

```
先在每栋建筑内部汇总有效条件
再在不同建筑之间进行统计
```

C1 与 X2 使用现有建筑级配对统计及相应 bootstrap 设置。

其他实验沿用各自原有的统计协议。

如需增加描述性统计，应明确标注其属于后续分析，而不是原始预设实验。

不能将：

- 不同楼层。
- 不同缺陷条件。
- 不同运行工况。
- 不同热需求通道。
- 同一建筑的多个评价尺度。

全部作为独立建筑样本进行统计检验。

## **16.4 正确处理失败与 NA**

必须明确区分：

- 实际零值。
- 不适用。
- 缺少数据。
- 转换失败。
- 求解失败。
- 未进入求解阶段。

不能将 NA 直接替换为零。

不能将转换失败的模型标记为零热需求。

不能仅统计成功案例而隐去计划分母。

## **16.5 正确表达建筑性能指标**

EnergyPlus Ideal Loads 输出应标记为：

```
Heating demand
Cooling demand
Thermal demand
```

不得直接表述为真实 HVAC 用电或实际建筑总能源消耗。

对于空间映射后的误差结果，必须明确其为共同参考区域下的评价，不表示预测模型拥有真实参考空间。

# **十七、图表与当前研究证据的一致性要求**

制图期间应重点核验以下已经明确的事实。

这些数字用于结果一致性检查，不能直接硬编码为绘图数据。

| 实验         | 已核验的核心结果                                   | 必须遵守的解释边界        |
| ---------- | ------------------------------------------ | ---------------- |
| C1         | 46/46 输入保持原冻结建筑空间一致                        | 不代表知识集成带来新增结构精度  |
| C2         | 9/9 工程关系破坏触发实际转换拒绝，恢复后 IDF 一致              | 不代表 RDF 存储本身提升精度 |
| C3         | 54/54 工程任务成功                               | 仅对应固定受控实验        |
| C3         | 相对 CCR 为 32/48 条不足转充分                      | 记录来自三栋建筑         |
| C3         | 相对 Observed-Partial 为 4/48 条不足转充分          | 大部分仅观测模型已经满足对应任务 |
| C3 control | 8/8 固定外围护控制与对应模型 IDF 一致                    | 不是八次独立新增求解       |
| C4         | 差异工况下结构歧义导致约 16.11% 建筑制冷误差及 62.20% 空间 NMAE | 特定歧义案例与运行条件      |
| C5         | 16 个模型条件中 6 个完成，32 条求解计划中 12 条成功           | 不存在独立结构准确率真值     |
| X2         | 历史条件下真实缺失恢复平均增量约 0.53104                   | 条件性历史证据，不证明普遍迁移  |
| Paper E1   | actual R3 候选覆盖为 100%，Paper-RAEK 实际缺失墙恢复为零  | 候选存在不代表实际可恢复     |
| X3         | 重算一致，但没有局部增量效率优势                           | 不宣称高效增量更新        |
| X5         | 未发现首次充分位于 K1/K2 的案例                        | 不支持全局最小知识结论      |

如果实际读取的数据与这些报告数字不一致，必须定位原因，记录差异，并以可验证的原始实验数据及其正确统计口径为依据。

不得强制调整结果以匹配预期数字。

# **十八、输出目录与文件组织**

建议创建独立分支：

```
research/paper-figures-v1
```

从当前最终研究分支建立，不覆盖原实验分支及其结果。

建议采用以下目录结构：

```
paper_fur/
├── scripts/
│   └── paper_figures_v1/
│       ├── build_all.py
│       ├── extract_plot_data.py
│       ├── style.py
│       ├── geometry_rendering.py
│       ├── knowledge_rendering.py
│       ├── validate_figures.py
│       └── ...
│
├── figures/
│   └── paper_v1/
│       ├── 01_datasets/
│       ├── 02_reconstruction/
│       ├── 03_recoverability_analysis/
│       ├── 04_engineering_knowledge/
│       ├── 05_energy_performance/
│       ├── 06_task_sufficiency/
│       ├── 07_identifiability/
│       ├── 08_public_applications/
│       ├── 09_extensions/
│       ├── individual_panels/
│       └── contact_sheets/
│
├── results/
│   └── paper_figures_v1/
│       ├── plot_data/
│       ├── tables/
│       ├── figure_manifest.csv
│       ├── table_manifest.csv
│       ├── case_selection.json
│       └── data_audit.json
│
└── reports/
    └── paper_figures_v1/
        ├── FIGURE_DESIGN.md
        ├── FIGURE_CATALOG.md
        ├── FIGURE_CAPTIONS.md
        ├── TABLE_CATALOG.md
        ├── CONTRIBUTION_FIGURE_MAPPING.md
        ├── FIGURE_GENERATION_REPORT.md
        ├── FIGURE_RECOMMENDATIONS.md
        └── REPRODUCIBILITY.md
```

具体结构可以根据项目现状合理调整。

但必须保证原始实验、绘图数据、绘图代码和最终图片之间能够相互追溯。

# **十九、每张图表的交付要求**

## **19.1 图片格式**

对于每张正式统计图，原则上保存：

```
figure_name.png
figure_name.pdf
figure_name.svg
```

对于建筑三维渲染图：

- 保存原始高分辨率 PNG。
- 保存真实几何或场景配置。
- 保存对应绘图脚本。
- 组合图可以额外输出 PDF 或 SVG。

如果 PDF/SVG 中包含嵌入的三维渲染位图，应如实记录其不是完整矢量图。

PNG 推荐输出 300–600 dpi，并保证实际像素尺寸满足论文使用需求。

不得仅通过修改 dpi 元信息，将低分辨率图片伪装为高质量图片。

## **19.2 独立子图**

对于所有多子图组合，额外保存各独立 panel。

例如：

```
Fig_R01.png
Fig_R01.pdf

Fig_R01_a_reference.png
Fig_R01_b_observation.png
Fig_R01_c_ccr.png
Fig_R01_d_geometry.png
Fig_R01_e_integrated.png
```

这样后续可以自由调整论文组合方式。

## **19.3 原始绘图数据**

每张图必须具有对应的原始绘图数据。

例如：

```
Fig_Q04_plot_data.csv
Fig_S02_plot_data.json
Fig_R01_case_manifest.json
```

数据应包含足够的信息，使后续可以重新生成完全对应的图表。

不能只保存最终绘图结果。

## **19.4 表格格式**

所有正式表格建议保存：

```
table_name.csv
table_name.tex
table_name.md
```

CSV 为原始可分析版本。

LaTeX 版本建议采用 booktabs 风格。

Markdown 版本用于实验报告阅读及后续讨论。

不要求将所有定量表格制作成图片。

## **19.5 Figure manifest**

每张图均需记录：

```
figure_id
figure_title
priority
research_contribution
related_experiment
source_files
source_cases
source_commit
plot_data_path
generation_script
output_paths
selection_rule
statistical_unit
supported_claim
interpretation_limit
generation_status
```

任何来自历史版本的图表数据都必须标记来源版本及对应实验协议。

# **二十、图表筛选与论文叙事映射**

所有图表制作完成后，需要提供一份独立的图表组织建议。

文件：

```
CONTRIBUTION_FIGURE_MAPPING.md
```

按照以下结构整理：

| Figure | Research question | Evidence provided | Suggested paper section | Priority |
| ------ | ----------------- | ----------------- | ----------------------- | -------- |

同时给出三套后续论文图表候选组织方式。

### **Scheme A：完整工程转换叙事**

按照原论文较为接近的结构组织：

```
Data and experimental settings
          ↓
Structural recovery
          ↓
Engineering knowledge and transformation
          ↓
Energy model fidelity
          ↓
Task sufficiency
          ↓
Engineering applications
```

### **Scheme B：三个核心贡献叙事**

```
Information recoverability
          ↓
Executable engineering knowledge
          ↓
Engineering task sufficiency
```

### **Scheme C：精简论文主图方案**

从全部图表中选取最具有表达力的约 10–15 组组合图，以及必要的核心定量表格。

说明：

- 哪些图适合进入主文。
- 哪些图适合放入补充材料。
- 哪些图可以合并。
- 哪些图存在重复表达。
- 哪些图虽然结果真实，但叙事价值较低。
- 哪些负面结果必须保留以界定研究范围。

注意：这里仅给出建议，不执行最终删减。

# **二十一、Codex 的自主探索空间**

以上图表规划用于明确需要呈现的研究证据，而不是限制具体绘图形式。

在执行过程中，你可以自主决定：

- 哪些案例更适合展示某类真实现象。
- 使用三维建筑图还是二维楼层图。
- 使用爆炸图、剖切图还是透明建筑模型。
- 如何将工程知识与建筑几何建立清晰的视觉对应。
- 哪些统计结果适合配对图、森林图或热力图。
- 如何处理复杂多空间建筑的可视化。
- 如何减少知识图谱的视觉拥挤。
- 是否制作额外具有解释价值的分析图。
- 如何优化组合图的布局与配色。
- 是否为同一重要结论制作两种不同展示形式。

但是，必须遵守以下限制：

**允许优化研究结果的表达形式，不允许为了表达效果修改研究结果本身。**

对于额外发现的图表机会，应实际制作，并在最终报告中说明其研究价值。

如果某张计划图缺少必要数据，首先检查服务器原始结果、历史实验记录及冻结方法的可视化重放能力。

仍无法获得时，将其标记为 `blocked`，记录具体原因，并尽可能完成不依赖缺失数据的部分。

不得伪造结果，也不要因为个别图表存在阻碍而停止整个任务。

# **二十二、实际执行流程**

按照以下阶段完成任务。

| Stage    | 内容                       | 交付        |
| -------- | ------------------------ | --------- |
| Stage 1  | 阅读全部核心报告、核查当前分支和数据资源     | 证据索引与数据清单 |
| Stage 2  | 建立统一绘图规范及数据提取接口          | 绘图公共模块    |
| Stage 3  | 制作数据集、建筑几何及空间恢复定性图       | D、R 系列    |
| Stage 4  | 制作信息恢复与机制定量分析图           | Q 系列      |
| Stage 5  | 制作真实工程知识及 DM–BIM–BEM 转换图 | K 系列      |
| Stage 6  | 制作热需求仿真与工程任务充分性图         | E、S 系列    |
| Stage 7  | 制作结构歧义、适用边界及公开应用图        | L、A 系列    |
| Stage 8  | 制作补充实验图表                 | X 系列      |
| Stage 9  | 生成全部论文候选定量表格             | T 系列      |
| Stage 10 | 全面检查、生成索引和归档             | 完整第一版图表交付 |

每个阶段都应实际生成图片并进行视觉检查。

不要完成全部脚本后才第一次检查图片。

# **二十三、视觉质量检查**

图表生成后，必须进行系统的实际渲染检查。

重点检查：

- 是否存在文字截断。
- 是否存在图例遮挡。
- 是否存在坐标轴标签重叠。
- 是否存在不同方法视角不一致。
- 是否存在建筑模型比例失真。
- 是否存在错误的墙面与空间颜色。
- 是否存在知识图谱节点与实际几何无法对应。
- 是否存在图片中大量无意义空白。
- 是否存在关键局部结构被建筑外围护遮挡。
- 是否存在错误的统计单位或物理单位。
- 是否存在难以辨认的小尺寸字体。
- 是否存在数值与原始数据不一致。

建议生成各类别的图片总览及一个完整 contact sheet。

例如：

```
contact_sheet_datasets.png
contact_sheet_reconstruction.png
contact_sheet_knowledge.png
contact_sheet_energy.png
contact_sheet_task_sufficiency.png
contact_sheet_all.png
```

同时生成一个包含全部图表缩略图、标题、英文 caption 和数据来源的静态 HTML 图册，便于后续集中检查。

图册只是内部审阅工具，不代替正式论文图表文件。

# **二十四、最终实验图表报告**

完成全部工作后，生成：

```
reports/paper_figures_v1/FIGURE_GENERATION_REPORT.md
```

报告使用中文，至少包含以下内容。

## **24.1 完成情况**

统计：

- 实际完成图片数量。
- 实际完成独立子图数量。
- 实际完成定量表格数量。
- P0 完成情况。
- P1 完成情况。
- P2 完成情况。
- 无法完成的图表及原因。

## **24.2 每张图的具体说明**

每张图应记录：

- 图表编号。
- 英文名称。
- 展示内容。
- 数据来源。
- 对应实验。
- 案例选择规则。
- 实际展示结果。
- 可以支持的研究结论。
- 不可以支持的研究结论。
- 推荐的论文位置。
- 是否建议保留至最终主文。

## **24.3 图表制作中发现的新问题**

包括：

- 数据不一致。
- 统计口径差异。
- 原始数据缺失。
- 几何输出异常。
- 工程知识对应问题。
- 热需求结果异常。
- 现有结果无法充分支撑的研究主张。

只记录真实问题，不擅自修改核心算法解决这些问题。

## **24.4 图表组织建议**

结合实际生成效果，而不是仅根据预先设计，提出：

- 最适合作为论文核心结果的图。
- 最有价值的真实几何定性图。
- 最具有研究机制解释力的图。
- 最能体现 AEI 工程属性的图。
- 最能支撑当前论文研究主线的定量表。
- 应保留的适用边界及负面结果。
- 可以合并的图。
- 可以放入补充材料的图。
- 后续需要人工进一步优化的图。

# **二十五、最终验收标准**

本阶段的完成标准不是图片数量达到某个固定数值，而是建立一套完整的研究证据图表体系。

第一版规划共包含：

| 类别         | 候选图表数量 |
| ---------- | ------ |
| 数据集与实验条件   | 5      |
| 空间重建定性图    | 6      |
| 信息可恢复性分析   | 7      |
| 工程知识与模型转换  | 7      |
| 建筑性能仿真     | 7      |
| 工程任务充分性    | 5      |
| 可辨识性与适用边界  | 4      |
| 公开工程应用     | 5      |
| 补充研究分析     | 6      |
| **候选图组总计** | **52** |
| **候选定量表格** | **12** |

上述为候选图组数量，不是最终论文必须使用的图片数量。

允许根据实际情况增加具有明确价值的图表，也允许将存在数据重叠的设计合并生成，但必须完整保留相应研究证据。

最终验收必须满足：

1. 三个核心研究层次均具有充分的定性和定量证据。
2. 真实建筑几何、空间结构、知识图谱及工程模型之间形成连续的可视化关系。
3. 主要实验结果均可追溯至实际运行记录。
4. 工程任务充分性具有独立、完整的图表体系。
5. 成功、失败、零增益与适用边界均得到真实表达。
6. 重要图片均具备论文使用质量。
7. 全部图表能够通过独立脚本重新生成。
8. 原有冻结实验数据及方法不被覆盖。
9. 本机同步必要图片、紧凑绘图数据、表格、脚本及报告。
10. 服务器继续保留完整原始几何、图谱、IDF、SQL 及逐时输出，不必重新同步全部大体量实验文件。

# **二十六、开始执行**

现在开始实际完成以上科研图表制作任务。

请首先检查当前项目仓库、最终研究分支、历史实验结果与服务器原始数据，建立完整的研究证据和图表数据映射。

随后按照优先级完成全部核心图表，并尽可能完成机制分析、公开应用、适用边界及补充实验图表。

本阶段不要进行新的算法研发、重新训练、参数搜索或大规模补充实验。

不要仅输出图表规划，也不要仅编写未运行的绘图脚本。

必须实际运行绘图程序，生成全部能够完成的科研图片、定量表格、独立子图、绘图数据、英文 captions、图表索引和最终报告。

在不改变真实研究结果的前提下，充分发挥自主探索能力，尽可能提升图表的学术表达能力、工程属性、视觉质量和后续论文组织的灵活性。

**当前任务的核心目标是将已有的完整研究成果转化为一套能够支撑 AEI 论文撰写的、真实、完整、高质量、可复现的第一版科研图表体系。**

## **关于这一版 Prompt 的说明**

我这里有意将任务范围扩展到了 **52 组候选图和 12 张候选表**。这是我根据你提出的第一版尽可能充分、后续再删减的原则，以及最终仓库中的实际实验资源作出的数量安排，并不是最终论文的图表数量要求。

后续我认为尤其需要重视五类图：真实建筑的空间恢复对比图、跨楼层信息替代图、建筑几何与工程知识的对应图、完整 DM–BIM–BEM 实际转换图，以及建筑级与空间级任务充分性分析图。

这五类图能够把我们目前收敛的三个贡献贯穿起来，避免论文最终变成若干相互独立的算法指标和能耗实验的简单堆积。我们真正需要呈现的是一条完整的工程信息研究链条：

**信息能否恢复 → 恢复结果如何形成可执行工程知识 → 工程知识能否支撑具体任务 → 哪些条件下仍然不足。**