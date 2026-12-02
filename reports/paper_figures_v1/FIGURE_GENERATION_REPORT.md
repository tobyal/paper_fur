# AEI 第一版科研图表制作报告

完成日期：2026-12-02（Asia/Shanghai）。来源提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`；交付分支 `research/paper-figures-v1`。

## 实际完成情况

已实际运行绘图脚本，完成 **52 组图、373 张独立子图、12 类/17 份定量表**。52 组各有 PNG、PDF、SVG；373 张子图各有 300 dpi PNG，共 529 个正式图像文件。表格各提供 CSV、Markdown 和 booktabs/longtable TeX，共 51 个表格文件。另有 9 类联系表、1 张总联系表、52 张缩略图、静态 HTML 图册和逐图英文 caption。

P0 **33/33**、P1 **13/13**、P2 **6/6** 已生成。所有 52 组都有实际输出。X05 的内存及受控可扩展性子主题没有可比测量，已明确标为不可用，未补造图线。未新增重建、训练、调参或 EnergyPlus 运行；只重新组织、聚合和展示既有证据。

| 类别 | 图组 | 独立子图 |
| --- | --- | --- |
| 数据与实验条件 | 5 | 40 |
| 恢复结果与真实几何 | 6 | 64 |
| 信息可恢复性定量验证 | 7 | 45 |
| 可执行工程知识与转换 | 7 | 49 |
| 建筑性能验证 | 7 | 43 |
| 工程任务充分性 | 5 | 22 |
| 可辨识性和适用边界 | 4 | 28 |
| 公开工程应用 | 5 | 44 |
| 条件扩展与补充讨论 | 6 | 38 |

入口：[HTML 图册](../../figures/paper_v1/index.html)；[全部英文图注](FIGURE_CAPTIONS.md)；[表格目录](TABLE_CATALOG.md)；[主文组织建议](FIGURE_RECOMMENDATIONS.md)。大幅完整审阅板用于保留证据；期刊排版使用独立子图重新组装，不能将 40 子图的 R01 整板缩至一栏。

## 数据真实性与检查

统计单位首先是楼栋。历史 C1 为 12 栋/46 个条件；X2 为 11 栋、其中 9 栋有有效目标缺墙分母；新 Paper 为 12 栋；C3 能耗主要为 3 栋；歧义试验 2 栋；公开应用 4 个模型 ID。多腐蚀、多工况、多通道、多区域和重复 IDF 均不是新增独立样本。

冷热数据为 EnergyPlus 23.1.0、北京南苑 TMYx、Ideal Loads 热需求，不是实际 HVAC 用电。继承父级对 72 个唯一 SQL 的逐时检查，本轮图形提取读取已有全年输出。对于没有独立真值的公开模型，只报告转换及仿真可运行性。

最终自动检查 `passed`：349 次逐图来源哈希核验；V4 冻结 71、Paper 冻结 30、父级资产 273 和父级交付 151 项均未改变。PNG 分辨率、矢量容器签名、52 组完整性、来源文件、分母、IDF 等价相关指标和图册相对链接均已核对。完整记录见 [validation.json](../../results/paper_figures_v1/validation.json)。图件字节哈希见 [figure_file_checksums.json](../../results/paper_figures_v1/figure_file_checksums.json)。

视觉检查覆盖九类联系表，并对概率极值、局部误加墙、知识身份/依赖、窗口修复和失败表等重点独立子图放大检查。已修正三角面显示杂线、图谱边线重叠、A/B 标签误标、概率轴截断、长标题及部分类别标签重叠。检查范围与剩余排版工作如实记录于 [VISUAL_QA.md](VISUAL_QA.md)，并不声称逐像素人工审查全部 373 张子图。

## 制图发现的问题及处理

1. **窗口计数口径**：旧 public_10 审计的 52 是修复调用数，包含 26 临时模板窗口和 26 最终规范窗口；A03/T12 子表用实际 ID 对应澄清，原日志和报告保持不变。
2. **相同观测的核验对象**：旧 C4 摘要比较多个不同腐蚀文件；本次 L01 根据实际任务 provenance 核验三种假设均使用同一 observed_0。没有改写原实验摘要。
3. **证据来源不足**：原始 A 特征的逐对象精确来源未持久化，后来的 B 对应不能冒充原决策证据；K03明确分层。
4. **迁移及知识增益边界**：历史 Integrated 与 Full-V4 结构完全相同；新 actual R3 候选覆盖充分却零恢复。图形不得将图谱存在写成额外预测提升。
5. **执行缺失**：公开上游失败的任务没有能耗数值，不填零；缺失内存、无真值及未完成的几何阶段均如实标记。A05 没有无依据的空间错误定位。
6. **实验功效限制**：能耗和歧义样本很小；5%/10% 是研究假设；单墙附近误差并非单墙因果归因；同预算、同路径和记录时间不能自动支持最优性或加速。

完整文件级说明见 [DATA_ISSUES.md](DATA_ISSUES.md)。修复均限于绘图、审计说明和新交付文件，未改变冻结推断、指标、模型和原始实验数据。

## 逐图说明

以下逐图列出实际展示结果、选择、来源、贡献和推荐位置。详细数据源路径及 SHA256 位于链接的绘图规格；服务器专有原始文件只保留路径，不为使 Git 链接可点击而导出原始数据。推荐“主文候选”意味着抽取子图合并，非建议将全部候选整板放入正文。

### D01 — Datasets and research roles

- 实际图件：[11 个子图的完整板](../../figures/paper_v1/01_datasets/D01.png)；P0；complete。
- 展示及实得结果：展示历史、新生成、歧义及公开模型的实际几何；公开建筑名称未经独立核实，保留 public ID。
- 对应实验：C1-C5 / Paper；统计单位：building。
- 选例规则：First case within each recorded family; all ambiguity and public cases.
- 可支持：Four evidence cohorts are distinct.
- 不可支持/限制：Representatives show geometry and provenance, not performance rank.
- 来源：[13 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/D01.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：数据与实验条件；建议作为主文组图候选，抽取关键子图。

### D02 — Dataset characteristics

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/01_datasets/D02.png)；P1；complete。
- 展示及实得结果：逐栋点与组均值同时显示；公开模型参考空间、面积、体积等缺失项为 NA，存储面数不等于独立证据数。
- 对应实验：Inventory；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Building complexity and missing inventory fields are visible.
- 不可支持/限制：Geometry representations differ; no pooled complexity ranking.
- 来源：[3 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/D02.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：数据与实验条件；建议完整保留在补充材料，正文按需引用。

### D03 — Actual geometry interventions

- 实际图件：[8 个子图的完整板](../../figures/paper_v1/01_datasets/D03.png)；P0；complete。
- 展示及实得结果：同楼正投影和固定楼层平面对照保留真实缺墙与远层删墙；真值只用于评价叠加。
- 对应实验：C1 / X2；统计单位：building。
- 选例规则：First predeclared C3 building; middle observed storey.
- 可支持：Information interventions alter distinct observed structures.
- 不可支持/限制：Reference geometry is an evaluation overlay and never enters inference.
- 来源：[6 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/D03.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：数据与实验条件；建议作为主文组图候选，抽取关键子图。

### D04 — Equal coverage, different horizontal evidence

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/01_datasets/D04.png)；P0；complete。
- 展示及实得结果：等覆盖的 Room、Merged、Arbitrary 保存表达在平面和三维中并列；细分边界不能被当成独立物理证据。
- 对应实验：X1 / V4；统计单位：building。
- 选例规则：First predeclared C3 building and middle storey.
- 可支持：Representation changes do not automatically add physical information.
- 不可支持/限制：X1 uses a classifier–Cell adapter, not a new Full-V4 joint inference.
- 来源：[6 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/D04.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：数据与实验条件；建议作为主文组图候选，抽取关键子图。

### D05 — Observed information conditions

- 实际图件：[9 个子图的完整板](../../figures/paper_v1/01_datasets/D05.png)；P0；complete。
- 展示及实得结果：分别展示历史 X2 与新 Paper 的实际 R1–R4 输入；actual、access、FixedPool 的处理不可混称同一干预。
- 对应实验：X2 / Paper E1；统计单位：building。
- 选例规则：First C3 historical building and paper_test_00.
- 可支持：Historical and new information interventions can be inspected directly.
- 不可支持/限制：The two protocols cannot be treated as one paired experiment.
- 来源：[10 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/D05.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：数据与实验条件；建议完整保留在补充材料，正文按需引用。

### R01 — Reconstruction across four historical buildings

- 实际图件：[40 个子图的完整板](../../figures/paper_v1/02_reconstruction/R01.png)；P0；complete。
- 展示及实得结果：四栋建筑、五个角色均有相同视角的三维和平面，共 40 个子图。Integrated 保留 Full-V4 的冻结结构。
- 对应实验：C1；统计单位：building。
- 选例规则：Three fixed C3 buildings plus lowest-storey historical building, fixed H mix.
- 可支持：Real reconstructed geometry supports the measured historical comparison.
- 不可支持/限制：Large review board: use independent panels at journal size. No new-distribution generalization.
- 来源：[21 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/R01.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：恢复结果与真实几何；建议作为主文组图候选，抽取关键子图。

### R02 — Local recovery and failure details

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/02_reconstruction/R02.png)；P0；complete。
- 展示及实得结果：按预先写出的诊断条件从存储候选选取局部案例，并单列 X1 Arbitrary 的实际误加墙；这是结果条件选例，不是随机样本。
- 对应实验：C1 / X1 diagnostic；统计单位：building。
- 选例规则：First sorted qualifying C1 candidate; first saved X1 Arbitrary selected candidate with <=10% reference coverage in the first C3 building.
- 可支持：Local success and failure coexist in stored outputs.
- 不可支持/限制：Outcome-conditioned illustrations; the X1 mechanism adapter is explicitly separate from C1.
- 来源：[11 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/R02.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：恢复结果与真实几何；建议作为主文组图候选，抽取关键子图。

### R03 — Cross-storey observations and target recovery

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/02_reconstruction/R03.png)；P0；complete。
- 展示及实得结果：真实 R3/R4 远层观测与目标层候选、重建并列；后验 B 对应关系不作为原始 A 特征来源。
- 对应实验：X2 / C1；统计单位：building。
- 选例规则：First predeclared C3 building and middle storey.
- 可支持：Remote observed structure provides inspectable contextual information.
- 不可支持/限制：Cross-storey correspondence is conditional; geometry removal changes context.
- 来源：[9 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/R03.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：恢复结果与真实几何；建议作为主文组图候选，抽取关键子图。

### R04 — From candidate generation to accepted geometry

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/02_reconstruction/R04.png)；P0；complete。
- 展示及实得结果：历史案例与 paper_test_00 并列：候选、分数、接受及生成来源分开展示，新案例有候选而仍漏恢复。
- 对应实验：C1 / Paper actual R3；统计单位：building。
- 选例规则：First C3 building and paper_test_00; fixed middle/target storeys.
- 可支持：Candidate existence, score and acceptance are separate observable steps.
- 不可支持/限制：Historical success does not establish transfer; exact original A-layer source associations remain unknown.
- 来源：[9 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/R04.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：恢复结果与真实几何；建议作为主文组图候选，抽取关键子图。

### R05 — Spatial adjacency correspondence

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/02_reconstruction/R05.png)；P0；complete。
- 展示及实得结果：在实际空间质心绘制邻接，使用已保存 IoU 匹配区别正确、漏失和误加边；仅展示固定楼层。
- 对应实验：C1；统计单位：building。
- 选例规则：First C3 building and middle storey.
- 可支持：Topology losses are spatially localized.
- 不可支持/限制：This is a storey view; cross-storey slab edges are omitted and unmatched nodes remain unmatched.
- 来源：[5 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/R05.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：恢复结果与真实几何；建议完整保留在补充材料，正文按需引用。

### R06 — Architectural and thermal space mapping

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/02_reconstruction/R06.png)；P1；complete。
- 展示及实得结果：真实建筑空间与规范热区的重叠矩阵；此例全楼均为 24 个，图中未人为制造拆分。
- 对应实验：C2；统计单位：building。
- 选例规则：First C3 building; stored middle storey.
- 可支持：Engineering normalization retains explicit space correspondence.
- 不可支持/限制：Thermal-zone count is not independent structural ground truth.
- 来源：[3 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/R06.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：恢复结果与真实几何；建议完整保留在补充材料，正文按需引用。

### Q01 — Recoverability under missing information

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/03_recoverability_analysis/Q01.png)；P0；complete。
- 展示及实得结果：46 个 C1 输入、12 栋历史建筑；clean 24、缺失 22。Full-V4 与 Integrated 的结构指标完全相同，clean 缺墙召回未定义。
- 对应实验：C1；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Frozen structural performance is preserved during engineering integration.
- 不可支持/限制：Historical cases were previously inspected; no RDF-specific accuracy gain or new-distribution generalization.
- 来源：[3 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/Q01.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：信息可恢复性定量验证；建议作为主文组图候选，抽取关键子图。

### Q02 — Building-paired structural differences

- 实际图件：[10 个子图的完整板](../../figures/paper_v1/03_recoverability_analysis/Q02.png)；P0；complete。
- 展示及实得结果：固定楼栋和 H 条件的配对差保留零差和负差；置信区间复用已有按楼栋 bootstrap，未将多个腐蚀条件当独立建筑。
- 对应实验：C1；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Improvement varies across buildings and comparison methods.
- 不可支持/限制：Unadjusted historical descriptive comparisons, not fresh-population significance.
- 来源：[4 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/Q02.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：信息可恢复性定量验证；建议作为主文组图候选，抽取关键子图。

### Q03 — Horizontal representation and recovery

- 实际图件：[5 个子图的完整板](../../figures/paper_v1/03_recoverability_analysis/Q03.png)；P0；complete。
- 展示及实得结果：历史 H0/H3 的覆盖和结构结果与新 Paper 的实际 R1–R4 覆盖分列；不把不同打分配置的差异全归因于知识约束。
- 对应实验：C1 / Paper E1；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Horizontal representation affects evidence use and final reconstruction.
- 不可支持/限制：Paper R conditions are not V4 H conditions; candidate coverage is not recovered-wall recall.
- 来源：[4 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/Q03.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：信息可恢复性定量验证；建议完整保留在补充材料，正文按需引用。

### Q04 — Cross-storey information substitution

- 实际图件：[8 个子图的完整板](../../figures/paper_v1/03_recoverability_analysis/Q04.png)；P0；complete。
- 展示及实得结果：X2 共 11 栋，覆盖/召回有效分母为 9；R3−R4 召回均差约 0.531，Space F1 均差约 0.142。
- 对应实验：X2；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Actual remote-storey information can support recovery in this historical set.
- 不可支持/限制：Remote removal also changes context; not a pure feature intervention or proof of transfer.
- 来源：[5 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/Q04.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：信息可恢复性定量验证；建议作为主文组图候选，抽取关键子图。

### Q05 — Candidate availability and actual recovery

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/03_recoverability_analysis/Q05.png)；P0；complete。
- 展示及实得结果：新 actual R3 的真墙候选覆盖达到 100%，真实缺墙恢复仍为 0；候选可得性不是恢复充分条件。
- 对应实验：X2 / Paper E1；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Candidate availability and successful inference are different stages.
- 不可支持/限制：No pooled regression, causal fit or inflated independent sample count.
- 来源：[4 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/Q05.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：信息可恢复性定量验证；建议作为主文组图候选，抽取关键子图。

### Q06 — Results by predeclared building family

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/03_recoverability_analysis/Q06.png)；P1；complete。
- 展示及实得结果：四类事前生成类型与全部已保存方法分开呈现；CCR 候选覆盖为 NA，不补造数值。
- 对应实验：Paper E1 actual R3；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Transfer limitations differ from candidate generation alone.
- 不可支持/限制：Families were not created by clustering performance outcomes.
- 来源：[4 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/Q06.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：信息可恢复性定量验证；建议完整保留在补充材料，正文按需引用。

### Q07 — Why available candidates are not recovered

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/03_recoverability_analysis/Q07.png)；P1；complete。
- 展示及实得结果：保存的分数、阈值、适用性/冲突与选择诊断共同解释零恢复；最大概率可高于阈值，不能仅用均值断言所有候选均低分。
- 对应实验：Paper frozen-score diagnostic；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Available true candidates can be rejected by frozen scoring and constraints.
- 不可支持/限制：No refitting, threshold tuning or feature causal attribution.
- 来源：[5 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/Q07.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：信息可恢复性定量验证；建议作为主文组图候选，抽取关键子图。

### K01 — A real executable engineering knowledge graph

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/04_engineering_knowledge/K01.png)；P0；complete。
- 展示及实得结果：真实 RDF 类型、关系清单和依赖、层级片段；显示的每条关系均核对权威 Turtle。
- 对应实验：C2；统计单位：building。
- 选例规则：First C3 building; deterministic stored-order graph neighborhoods.
- 可支持：Typed engineering relations and task dependencies are persisted and queryable.
- 不可支持/限制：A bounded view is not the full graph; no invented ontology nodes or accuracy advantage.
- 来源：[7 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/K01.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：可执行工程知识与转换；建议完整保留在补充材料，正文按需引用。

### K02 — Geometry and RDF identity correspondence

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/04_engineering_knowledge/K02.png)；P0；complete。
- 展示及实得结果：实际 window、host、zone、paired boundary 与几何注册表对应；图内短标签和完整 ID 的关系保留于绘图数据。
- 对应实验：C2；统计单位：building。
- 选例规则：Actual C2 relation-intervention objects for the first C3 building.
- 可支持：Geometric objects can be resolved from persistent knowledge identities.
- 不可支持/限制：Display indices are labels, not new scientific identifiers.
- 来源：[6 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/K02.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：可执行工程知识与转换；建议作为主文组图候选，抽取关键子图。

### K03 — Three distinct evidence and dependency roles

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/04_engineering_knowledge/K03.png)；P0；complete。
- 展示及实得结果：A 为保存的实际特征与概率，B 为后来几何验证，C 为工程任务依赖；B 证据不再误标成 A。
- 对应实验：C2；统计单位：building。
- 选例规则：first selected candidate on predeclared middle observed storey; no error-based selection
- 可支持：The graph preserves decision provenance without retroactively attributing B to A.
- 不可支持/限制：Acceptance is not truth, and a dependency is not a causal thermal sensitivity.
- 来源：[6 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/K03.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：可执行工程知识与转换；建议作为主文组图候选，抽取关键子图。

### K04 — Executable queries over real model objects

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/04_engineering_knowledge/K04.png)；P1；complete。
- 展示及实得结果：呈现四类已执行 SPARQL 查询的返回数量和真实返回路径；依赖查询不是局部热效应因果验证。
- 对应实验：C2 Q1-Q4；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Knowledge relations support executable trace queries.
- 不可支持/限制：Q4 is a dependency path, not a measured wall-level causal effect.
- 来源：[6 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/K04.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：可执行工程知识与转换；建议作为主文组图候选，抽取关键子图。

### K05 — Engineering relations are operational constraints

- 实际图件：[7 个子图的完整板](../../figures/paper_v1/04_engineering_knowledge/K05.png)；P0；complete。
- 展示及实得结果：三栋建筑 × 三种真实删边检查共九次，均拒绝转换；恢复关系后 IDF 与原始输出一致。
- 对应实验：C2 deletion checks；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：These relations are used by conversion rather than decorative graph annotations.
- 不可支持/限制：This verifies conversion dependence, not superior structural prediction.
- 来源：[5 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/K05.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：可执行工程知识与转换；建议作为主文组图候选，抽取关键子图。

### K06 — Controlled revisions and restored consistency

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/04_engineering_knowledge/K06.png)；P1；complete。
- 展示及实得结果：三种已保存修订的实际观测及失效/重算状态；依赖模式仍保守重算全楼，未证明局部加速。
- 对应实验：X3；统计单位：building。
- 选例规则：All three events on the first C3 building.
- 可支持：Invalidation and recomputation restore consistent engineering outputs.
- 不可支持/限制：No local incremental speedup was demonstrated; unchanged geometry can coexist with knowledge-state change.
- 来源：[9 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/K06.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：可执行工程知识与转换；建议完整保留在补充材料，正文按需引用。

### K07 — Observed geometry to measured thermal output

- 实际图件：[16 个子图的完整板](../../figures/paper_v1/04_engineering_knowledge/K07.png)；P0；complete。
- 展示及实得结果：历史缺失案例和 public_02 各有八阶段真实链：观测、候选、结构、建筑空间、图谱、热区、IDF 和实测月热需求。
- 对应实验：C1-C3 / C5；统计单位：building。
- 选例规则：First C3 building H3 differential; public_02 original Integrated differential.
- 可支持：The complete DM–knowledge–BEM–performance chain is evidenced by real outputs.
- 不可支持/限制：A successful public conversion/simulation does not establish hidden-structure accuracy. 3D layers are rasterized in vector containers.
- 来源：[20 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/K07.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：可执行工程知识与转换；建议作为主文组图候选，抽取关键子图。

### E01 — Annual thermal-demand correspondence

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/05_energy_performance/E01.png)；P0；complete。
- 展示及实得结果：三栋建筑的全年 Ideal Loads 冷热需求与完整受控参考对应；Full-V4/Integrated 重复 IDF 不算两份独立证据。
- 对应实验：C3；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Annual demand can be compared on the common BEM basis.
- 不可支持/限制：Thermal demand is not HVAC electricity; repeated H conditions are not new buildings.
- 来源：[2 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/E01.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：建筑性能验证；建议作为主文组图候选，抽取关键子图。

### E02 — Thermal demand from annual to hourly scales

- 实际图件：[8 个子图的完整板](../../figures/paper_v1/05_energy_performance/E02.png)；P0；complete。
- 展示及实得结果：既有逐时流按月、日和参考峰值周聚合；每条实际源流为 8760 小时，统一参考峰值选窗，不挑有利周。
- 对应实验：C3；统计单位：building。
- 选例规则：First predeclared C3 building, H3, differential; reference peak-day window.
- 可支持：Annual agreement can be checked against temporal demand patterns.
- 不可支持/限制：One fixed historical building; hourly peaks are hourly averages, not instantaneous design loads.
- 来源：[6 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/E02.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：建筑性能验证；建议完整保留在补充材料，正文按需引用。

### E03 — Whole-building and spatial energy error

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/05_energy_performance/E03.png)；P0；complete。
- 展示及实得结果：建筑级年相对误差与参考区域年 NMAE 并列；点为楼栋内 H 条件平均，空间误差不由建筑总量误差替代。
- 对应实验：C3；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Building totals can conceal distributional error.
- 不可支持/限制：The two error definitions are different; mapped regions are not newly simulated rooms.
- 来源：[2 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/E03.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：建筑性能验证；建议完整保留在补充材料，正文按需引用。

### E04 — Spatial distribution of actual thermal demand

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/05_energy_performance/E04.png)；P0；complete。
- 展示及实得结果：真实热区的年冷需求共用色标；参考区域误差通过守恒体积重叠映射，另列参考峰值小时负荷。
- 对应实验：C3；统计单位：building。
- 选例规则：First C3 building, H3 differential, middle storey; reference peak cooling hour.
- 可支持：Native model demand and evaluation crosswalk error are separately inspectable.
- 不可支持/限制：Crosswalk regions are evaluation accounting, not recovered physical rooms. One fixed case/regime.
- 来源：[8 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/E04.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：建筑性能验证；建议作为主文组图候选，抽取关键子图。

### E05 — Hourly and peak-demand deviations

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/05_energy_performance/E05.png)；P1；complete。
- 展示及实得结果：逐时与峰值指标复用保存的比较结果；峰值区域点为重复任务记录，不是新增独立建筑。
- 对应实验：C3；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Temporal deviations add information beyond annual totals.
- 不可支持/限制：Hourly-average peaks are not instantaneous design loads; zone records are not independent buildings.
- 来源：[5 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/E05.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：建筑性能验证；建议完整保留在补充材料，正文按需引用。

### E06 — Local reconstruction and neighboring task outputs

- 实际图件：[9 个子图的完整板](../../figures/paper_v1/05_energy_performance/E06.png)；P0；complete。
- 展示及实得结果：三栋固定楼栋的实际候选局部、知识记录和相邻区域冷需求误差；不能归因为只改变这一面墙的独立效应。
- 对应实验：C3 local traces；统计单位：building。
- 选例规则：Existing predeclared local trace: first selected middle-storey candidate per C3 building.
- 可支持：A real geometry–knowledge–performance trace can be followed.
- 不可支持/限制：Multiple structures change in the full model; this is not a single-wall causal energy experiment.
- 来源：[15 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/E06.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：建筑性能验证；建议完整保留在补充材料，正文按需引用。

### E07 — Common BEM basis and envelope controls

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/05_energy_performance/E07.png)；P1；complete。
- 展示及实得结果：共用导出器不保证所有基线外围护完全相同；八个既有固定外围护控制 IDF 与 Integrated 一致。
- 对应实验：C3 controls；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Engineering-basis equality and envelope differences are explicitly audited.
- 不可支持/限制：Equivalent IDFs are not independent simulation confirmations; control equality does not isolate one physical wall.
- 来源：[8 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/E07.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：建筑性能验证；建议完整保留在补充材料，正文按需引用。

### S01 — Task sufficiency depends on evaluation scale

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/06_task_sufficiency/S01.png)；P0；complete。
- 展示及实得结果：5% 建筑误差、10% 区域 NMAE 的既有研究容差划分四象限；三个独立楼栋的多条件任务记录完整保留。
- 对应实验：C3；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Building-scale success does not imply spatial sufficiency.
- 不可支持/限制：Repeated conditions are not independent buildings; mapped regions are accounting units.
- 来源：[1 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/S01.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：工程任务充分性；建议作为主文组图候选，抽取关键子图。

### S02 — Sufficiency transitions from both baselines

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/06_task_sufficiency/S02.png)；P0；complete。
- 展示及实得结果：每基线 48 条任务记录：CCR→Integrated 有 32 条 I→S，Observed→Integrated 有 4 条 I→S；其余 S→S 保留。
- 对应实验：C3；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Baseline choice changes the apparent transition rate.
- 不可支持/限制：48 records are not 48 independent buildings.
- 来源：[2 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/S02.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：工程任务充分性；建议作为主文组图候选，抽取关键子图。

### S03 — Operating-regime sensitivity

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/06_task_sufficiency/S03.png)；P0；complete。
- 展示及实得结果：同一物理模型的均匀/差异工况配对；保留恶化及改善，工况改变足以影响任务判断。
- 对应实验：C3；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Operating assumptions alter the task impact of geometric loss.
- 不可支持/限制：Differential operation does not necessarily increase every error.
- 来源：[1 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/S03.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：工程任务充分性；建议完整保留在补充材料，正文按需引用。

### S04 — Sensitivity to the existing task thresholds

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/06_task_sufficiency/S04.png)；P1；complete。
- 展示及实得结果：只使用原配置阈值，展示离散容差上的通过数；并未重新选择更有利的阈值。
- 对应实验：C3；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Task sufficiency is conditional on tolerance choice.
- 不可支持/限制：Descriptive counts, not independent-case confidence intervals.
- 来源：[1 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/S04.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：工程任务充分性；建议完整保留在补充材料，正文按需引用。

### S05 — Structural and task metrics are not interchangeable

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/06_task_sufficiency/S05.png)；P1；complete。
- 展示及实得结果：结构指标与实际任务误差逐条件关联，均匀/差异及冷热通道保留；不把相关图写成结构精度到能耗精度的确定规律。
- 对应实验：C1 / C3；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Structure and engineering errors measure different requirements.
- 不可支持/限制：Three buildings cannot support a general regression or statistical superiority claim.
- 来源：[2 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/S05.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：工程任务充分性；建议完整保留在补充材料，正文按需引用。

### L01 — Different hidden structures under the same observation

- 实际图件：[12 个子图的完整板](../../figures/paper_v1/07_identifiability/L01.png)；P0；complete。
- 展示及实得结果：两组歧义案例三种假设读取同一个 observed_0.geo，重新核验文件及 provenance 哈希；参考假设不是两个正确预测。
- 对应实验：C4；统计单位：building。
- 选例规则：Both predeclared ambiguity cases and both physical reference alternatives.
- 可支持：The observation does not uniquely determine hidden internal partitions.
- 不可支持/限制：Finite stipulated alternatives are not an exhaustive hypothesis set or confidence interval.
- 来源：[9 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/L01.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：可辨识性和适用边界；建议作为主文组图候选，抽取关键子图。

### L02 — Task consequences of structural ambiguity

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/07_identifiability/L02.png)；P0；complete。
- 展示及实得结果：相对 Partitioned 参考，均匀冷需求均差约 0.10% 建筑/1.02% 区域，差异工况约 16.11%/62.20%。
- 对应实验：C4；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Operational sensitivity can make hidden partitions consequential.
- 不可支持/限制：Opposite reference directions are not averaged; differences are not statistical uncertainty intervals.
- 来源：[9 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/L02.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：可辨识性和适用边界；建议作为主文组图候选，抽取关键子图。

### L03 — Historical mechanism evidence and transfer failure

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/07_identifiability/L03.png)；P0；complete。
- 展示及实得结果：历史跨层机制正结果与新分布零真实恢复并列；未将历史成功改写成跨分布泛化。
- 对应实验：X2 / Paper E1；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Historical positive mechanisms coexist with a new-distribution inference boundary.
- 不可支持/限制：Different models/protocols prohibit a cross-dataset paired causal comparison.
- 来源：[9 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/L03.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：可辨识性和适用边界；建议作为主文组图候选，抽取关键子图。

### L04 — Observed failure modes and scope limits

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/07_identifiability/L04.png)；P1；complete。
- 展示及实得结果：缺候选、候选有而未恢复、表达误加和多尺度任务不足分别示证；公开工程转换失败另见 A04/A05。
- 对应实验：C1-C5 / Paper / X1；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：No single success metric covers all stages of the chain.
- 不可支持/限制：Panels describe different protocols; counts and metrics must not be pooled.
- 来源：[10 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/L04.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：可辨识性和适用边界；建议完整保留在补充材料，正文按需引用。

### A01 — The complete public-application subset

- 实际图件：[12 个子图的完整板](../../figures/paper_v1/08_public_applications/A01.png)；P0；complete。
- 展示及实得结果：全部四个预声明公开 ID，成功与失败均有真实三维和平面；不声称存在独立隐藏结构真值。
- 对应实验：C5；统计单位：building。
- 选例规则：All four fixed public cases, original condition.
- 可支持：Public geometry spans real conversion successes and failures.
- 不可支持/限制：No hidden-structure accuracy or calibrated real-energy claim.
- 来源：[7 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/A01.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：公开工程应用；建议作为主文组图候选，抽取关键子图。

### A02 — Public 02 through both engineering pipelines

- 实际图件：[17 个子图的完整板](../../figures/paper_v1/08_public_applications/A02.png)；P0；complete。
- 展示及实得结果：public_02 的原始/受控缺失输入、两条实际转换链和八个冷热任务输出；成功可运行不等于结构正确。
- 对应实验：C5；统计单位：building。
- 选例规则：All public_02 conditions and pipelines.
- 可支持：Both pipelines complete real engineering chains for this public case.
- 不可支持/限制：Compatibility success is not validation of hidden room structure or real operating energy.
- 来源：[27 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/A02.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：公开工程应用；建议完整保留在补充材料，正文按需引用。

### A03 — Complex public geometry and a scoped window fix

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/08_public_applications/A03.png)；P1；complete。
- 展示及实得结果：成功导出保留 1691 个规范窗口；52 次 setter 修复包含 26 临时模板和 26 最终规范窗口，真实最终窗口示例由六顶点简化为四顶点。
- 对应实验：C5 public_10；统计单位：building。
- 选例规则：public_10 original Paper-compatible; first recorded repair whose ID is a final canonical window.
- 可支持：A scoped export repair preserves window geometry and enables real simulation.
- 不可支持/限制：The older report counted repair calls; this figure clarifies object identity without rewriting frozen results.
- 来源：[10 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/A03.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：公开工程应用；建议作为主文组图候选，抽取关键子图。

### A04 — Full public-application success and failure accounting

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/08_public_applications/A04.png)；P0；complete。
- 展示及实得结果：全部 16 个模型条件成功 6 个；32 个计划能耗任务实际成功 12 个，其余 20 个由上游失败未运行，不能叫求解器失败。
- 对应实验：C5；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Application reliability is reported with all planned denominators.
- 不可支持/限制：The 1,800-second limit followed diagnosis; unavailable downstream results are not zero demand.
- 来源：[3 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/A04.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：公开工程应用；建议作为主文组图候选，抽取关键子图。

### A05 — Preserved public conversion failure evidence

- 实际图件：[5 个子图的完整板](../../figures/paper_v1/08_public_applications/A05.png)；P1；complete。
- 展示及实得结果：保留五类实际失败：时限、GEOS、规范拓扑、重复标识和 MultiPolygon；未将 traceback 强行映射到未经对应的几何位置。
- 对应实验：C5；统计单位：building。
- 选例规则：First original-condition record of every distinct failure class.
- 可支持：Known compatibility and computability limits remain auditable.
- 不可支持/限制：Failure logs do not uniquely identify a physical polygon; local causal geometry diagnosis is unavailable.
- 来源：[3 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/A05.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：公开工程应用；建议完整保留在补充材料，正文按需引用。

### X01 — Evidence guards and representation sensitivity

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/09_extensions/X01.png)；P2；complete。
- 展示及实得结果：11 栋 × 4 表达 × 4 guard 的 176 条记录；部分误加减少伴随真恢复损失，且是 Classifier–Cell 机制适配。
- 对应实验：X1；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Some false additions decrease at the cost of true recovery.
- 不可支持/限制：Classifier–Cell mechanism adapter, not Full-V4; no universal fragmentation robustness.
- 来源：[4 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/X01.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：条件扩展与补充讨论；建议完整保留在补充材料，正文按需引用。

### X02 — Revision consistency without an incremental advantage

- 实际图件：[4 个子图的完整板](../../figures/paper_v1/09_extensions/X02.png)；P2；complete。
- 展示及实得结果：九次修订的 full/dependency 结构及 IDF 相同、无 stale edges；依赖重算仍覆盖全楼，不能据此声称加速。
- 对应实验：X3；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Consistency is supported while incremental efficiency remains unproven.
- 不可支持/限制：All-floor recomputation and shared-server timing limit performance claims.
- 来源：[1 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/X02.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：条件扩展与补充讨论；建议完整保留在补充材料，正文按需引用。

### X03 — Fixed-budget candidate commitment

- 实际图件：[6 个子图的完整板](../../figures/paper_v1/09_extensions/X03.png)；P2；complete。
- 展示及实得结果：两栋建筑、缓存候选、零新增证据查询；64 个区域误差比较为 24 改善、32 相同、8 变差，预算上限相同而实际支出不同。
- 对应实验：X4；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Task-aware allocation has mixed measured effects under finite budgets.
- 不可支持/限制：Two buildings and cached candidates; no online information-acquisition efficiency claim.
- 来源：[3 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/X03.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：条件扩展与补充讨论；建议完整保留在补充材料，正文按需引用。

### X04 — Task sufficiency along the frozen recovery path

- 实际图件：[10 个子图的完整板](../../figures/paper_v1/09_extensions/X04.png)；P2；complete。
- 展示及实得结果：24 条路径中 22 条 K0 已充分，仅 2 条首次 K3 充分，K1/K2 无首次充分，4 条误差非单调。
- 对应实验：X5；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Knowledge amount and task sufficiency need not change monotonically.
- 不可支持/限制：First sufficient state is specific to this path; no useful minimal intermediate knowledge set or global minimum was demonstrated.
- 来源：[7 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/X04.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：条件扩展与补充讨论；建议完整保留在补充材料，正文按需引用。

### X05 — Measured runtime scope and missing cost evidence

- 实际图件：[3 个子图的完整板](../../figures/paper_v1/09_extensions/X05.png)；P2；complete_with_documented_unavailable_memory_benchmark。
- 展示及实得结果：仅显示同事件成对实测重算时间和候选数；没有可比内存测量或受控可扩展性试验，不绘制这两类曲线。
- 对应实验：X3 runtime audit；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：Actual runtime observations can be audited within their execution scope.
- 不可支持/限制：A controlled scalability/memory benchmark is unavailable; no speedup or asymptotic claim.
- 来源：[1 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/X05.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：条件扩展与补充讨论；建议完整保留在补充材料，正文按需引用。

### X06 — Protocol evolution and evidence boundaries

- 实际图件：[9 个子图的完整板](../../figures/paper_v1/09_extensions/X06.png)；P2；complete。
- 展示及实得结果：V1 至 Integrated 的协议演进矩阵依据归档报告；不同数据、协议和审计不能连接成统一准确率进步曲线。
- 对应实验：V1–V6 / Paper / Final；统计单位：building。
- 选例规则：All planned cases; repeated measurements retained within building.
- 可支持：The final study inherits distinct mechanisms and audits from earlier versions.
- 不可支持/限制：This is not a longitudinal accuracy-improvement experiment.
- 来源：[9 个来源及 SHA256、精确绘图值和场景](../../results/paper_figures_v1/plot_data/X06.json)；来源父提交 `38ad39323fa75721ab5f61a4780fe66c16a12220`。
- 推荐位置：条件扩展与补充讨论；建议完整保留在补充材料，正文按需引用。

## 表格与论文组织

T01 数据集；T02/T03 结构汇总和配对差；T04 信息条件和对比；T05 知识查询、干预及等价性；T06 年/逐时热需求；T07 任务充分性；T08 歧义；T09 公开成功失败；T10 新楼栋族群；T11 条件扩展；T12 可复现性和窗口对象计数。12 类拆成 17 份是为了保持审计口径独立，未增加独立实验数量。

推荐正文以 K07 建立完整工程链，R01/R03 与 Q04/Q05 解释信息恢复，K02/K03/K05 解释可执行知识，E04/S01/S02/L01/L02 解释任务与适用边界；L03/Q07 的迁移负结果和 A04 全失败分母必须保留。具体合并、主文/补充分配和人工排版建议见 [FIGURE_RECOMMENDATIONS.md](FIGURE_RECOMMENDATIONS.md) 及 [三种组织方案](CONTRIBUTION_FIGURE_MAPPING.md)。

## 再生成与交付边界

[REPRODUCIBILITY.md](REPRODUCIBILITY.md) 给出完整及单图命令。所有依赖原始几何、图谱和逐时数据的提取继续在服务器执行。本机/Git 只交付本轮六个目录中的关键脚本、配置、需求、紧凑绘图规格、图件、表格和报告；完整几何、RDF、候选、IDF/SQL、全年逐时输出和运行日志继续留在服务器。

最终交付清单：[delivery_manifest.json](../../results/paper_figures_v1/delivery_manifest.json)。其记录实际字节与 SHA256，不宣称绘图方案在实验前冻结。
