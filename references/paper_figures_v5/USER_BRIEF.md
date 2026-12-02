# Paper Figures V5：实验图件最终定向精修

## 1. 任务要求

基于当前 `research/paper-figures-v4` 分支，结合 `paper_fur_SCI_narrative_framework_v4.md` 中的实验设计及Results章节，对Fig. 7–30进行最后一轮定向修改。

新建分支：

`research/paper-figures-v5`

本轮要求：

- Fig. 1–6完全不修改，继续保留原版。
- Fig. 7–30保持现有编号，完整交付。
- 已经成熟的图件仅进行必要的局部精修。
- 对存在明确科学表达问题的图件进行针对性修改。
- 保留已经确定的实验总体、研究结论及真实案例。
- 不新增训练、推断实验、参数搜索或EnergyPlus仿真。
- 不覆盖V1–V4图件及冻结科学资产。

允许自主优化子图组织和版式，但不需要再次全面重构全部图件。

主要输入：

```text
figures/paper_v4/
scripts/paper_figures_v4/
results/paper_figures_v4/
reports/paper_figures_v4/

results/final_consolidation/
reports/final_consolidation/
results/v4/
reports/v4/
```

---

## 2. 全局修改要求

### 2.1 科学表达

统一检查所有实验图中的：

- 实际建筑、楼层、案例及实验条件；
- 方法名称、颜色及数据标记；
- 建筑空间、热区及参考评价区域身份；
- 实际工程对象与知识节点编号；
- 统计建筑数、重复条件数及有效分母；
- 几何状态图例；
- 物理单位、坐标及色标；
- 原始实验结果与事后评价关系。

特别注意，不同图件使用同一个实际工程对象时，应尽可能保持相同显示身份。

### 2.2 图件设计

本轮重点提高实际论文版面的阅读效率：

- 减少大面积空白；
- 减少重复表格、重复图例及重复工程几何；
- 重要工程对象和主要结果应清楚可见；
- 优先使用共享图例、共享色条；
- 避免文字表格占据过多图片面积；
- 使用合理的不等宽、不等高子图布局；
- 关键数值适当直接标注，不要求所有数据均标注。

按照约175–180 mm双栏宽度检查实际可读性。

必要的完整数据及案例细节继续保留在辅助板和补充材料中。

---

# 3. Experimental Design

## Fig. 7 — Representative building models and experimental datasets

**处理方式：局部优化。**

当前数据类别和数量已经正确。

需要修改：

1. 重点检查Weak grid两个楼层的真实结构差异。目前两个平面几乎相同，未充分体现弱重复特征。
2. 优先采用同坐标墙线叠加、局部偏移标注或真实差异高亮。如果现有楼层无法清楚表达类别特征，可以从同一建筑类别中选择更合适的实际楼层。
3. Repeated grid、Weak grid、Repeated corridor和Varying corridor使用一致的对照逻辑。
4. 两个歧义案例明确标注为预设参考结构，避免与Fig. 28中的共同观测混淆。
5. 保留四个公开建筑及现有数据集数量。

不重新设计整张图。

## Fig. 8 — Controlled structural incompleteness and geometric information interventions

**处理方式：基本保留。**

V4的R1–R4平面对照已经有效表达真实信息干预。

需要修改：

1. 增加统一几何状态图例，区分观测墙、缺失参考墙、远端移除墙及水平面接缝。
2. 在H0/H3对照旁简洁标注已有核验结果：

```text
Horizontal polygons: 14 → 1
Union area: 4137.407424 m²
Symmetric difference: 0 m²
```

3. 突出R1/R2及R3/R4中目标层观测保持不变。
4. 适当减少各平面之间的空白。

保留当前二维2×2信息干预设计，不恢复为重复三维建筑。

---

# 4. Results 5.1：Engineering information availability and substitutability

## Fig. 9 — Availability and complementarity of multi-source engineering information

**处理方式：保留科学设计，强化关键结果。**

现有五个统计子图均保留。

需要修改：

1. 在对应均值旁直接标注关键结果：

   - Horizontal coverage：100% → 0%；
   - Cross-storey coverage：88.95%；
   - H3 cross-storey exclusive coverage：61.10%；
   - H3 all-source coverage：91.54%。

2. 统一说明小点为个体建筑、大点为建筑平均值。
3. 保留两个来源重叠矩阵的共同色标。
4. 保留全部11栋建筑及实际错误候选面积数据。
5. 如版面允许，改善较小错误候选面积的可读性，但不隐藏大值。

本图不需要改变统计形式。

## Fig. 10 — Cross-storey evidence and its realized structural recovery

**处理方式：局部精修。**

当前真实R3/R4局部对照已经非常有效，继续保留1196案例。

需要修改：

1. 明确标注Remote storey z=9 m、Target storey z=13.5 m。
2. 区分候选面板中的Selected candidate与最终结果中的Recovered wall。
3. 保留实际跨层支持重叠高亮。
4. 保留目标层真实评价：

```text
R3: Space F1 = 1.000; Adjacency F1 = 1.000
R4: Space F1 = 0.857; Adjacency F1 = 0.667
```

5. 在图注中说明远端支持高亮来自实际观测几何重叠核验。

不重新加入大量整体建筑渲染，不更换案例。

## Fig. 11 — Quantitative assessment of cross-source information substitution

**处理方式：压缩版面。**

保留R1–R4及全部四组计划配对。

需要修改：

1. 压缩上方重复度较高的条件分布。
2. 保持四项指标和配对结果的对应关系。
3. 强调R3−R4的实际平均增量：

| Metric | Difference |
|---|---:|
| Candidate coverage | +0.5370 |
| Missing-wall recall | +0.5310 |
| Space F1 | +0.1416 |
| Adjacency F1 | +0.3879 |

4. 保留实际95% bootstrap区间。
5. 区分有效建筑数n=9与n=11。
6. 统一说明个体建筑点、均值和置信区间。

尽量降低组合图高度，但不删减完整科学对照。

---

# 5. Results 5.2：Evidence-grounded structural and spatial reconstruction

## Fig. 12 — Qualitative comparison of structural and spatial reconstruction

**处理方式：几何表达及版面优化。**

保留1196/H3、2193/H3和5914/H0三个已有案例。

需要修改：

1. 缩小每行整体建筑定位图，使主要平面对照获得更多空间。
2. 明确标出整体建筑中的实际展示楼层。
3. 统一Reference、Observed、CCR-Full、GeometryEvidence和EGKR的列标题。
4. 对重要恢复区域增加少量局部放大，优先选择实际空间由合并变为分隔的位置。
5. 增加灰色网纹表示合并空间的图例。
6. 确保Reference中的真实墙体不会被误标为Recovered wall。
7. 保留实际缺失、恢复及错误新增结构。

不增加新的建筑案例。

## Fig. 13 — Spatial partition and topological correspondence

**处理方式：基本定稿。**

保留当前真实空间及邻接结构。

仅修改：

1. 补充建筑及实际楼层信息。
2. 明确网纹表示合并空间。
3. 将Missing edge准确说明为缺失参考邻接的评价叠加。
4. 保留孤立节点和全部实际邻接关系。
5. 如果显示整体Adjacency F1，明确其为Whole-building评价。

无需重新设计。

## Fig. 14 — Quantitative evaluation of structural and spatial reconstruction

**处理方式：保留当前设计。**

V4新增的Recovery–false-addition trade-off具有很高科学价值。

需要修改：

1. 在Fig. 14(b)中适当标注三个方法的实际均值。

| Method | Missing-wall recall | False-added area |
|---|---:|---:|
| CCR-Full | 0% | 0 m² |
| GeometryEvidence | 28.32% | 48.91 m² |
| EGKR | 91.79% | 51.12 m² |

2. 明确小点和大标记的统计含义。
3. 保留全部实际建筑点，包括错误新增面积较大的建筑。
4. 保留Wall surface F1的局部放大范围。
5. 明确Clean条件为12栋建筑，Severe missing为11栋建筑。
6. Clean条件下Missing-wall recall继续保持NA。

不改变现有六子图的主要科学内容。

## Fig. 15 — Effects of representation-aware engineering evidence interpretation

**处理方式：轻量精修。**

保留当前受控机制对照和建筑级配对结果。

需要修改：

1. 修正`FrozenClassifier-Cell`缺少空格的问题。
2. 统一机制对照名称，并在图注中建立实际代码配置对应。
3. 标注历史严重缺失H3中的关键Space F1：

```text
Frozen Classifier-Cell: 0.79160
Adapted Classifier-Cell: 0.96972
Adapted-GEKR: 0.97218
```

4. 明确11栋建筑及H0/H3重复条件。
5. 说明重合散点旁的数字含义。
6. 保持冻结与适配证据模型的共同候选池及原子空间内核控制。

不要重新设计该图。

## Fig. 16 — Effects of structural–spatial coupling and joint hypothesis evaluation

**处理方式：保留当前机制案例，加强标注。**

继续使用：

```text
1072 / clean / H5
Target storey: z = 13.5 m
Candidate: c50
Length: 3.386 m
Saved probability: 0.0101205
```

需要修改：

1. 在共同原子单元图中明确标出c50及Cell 2、Cell 7的共享边。
2. 增加几何状态图例，区分实际候选、恢复墙、缺失墙和错误新增墙。
3. 统一突出c50在直接选择中未选、联合计算中选中的实际变化。
4. 保留全楼实际指标：

```text
Space F1: 0.97297 → 1.000
Adjacency F1: 0.87273 → 1.000
Missing-wall recall: 0.96203 → 0.97161
False-added area: 747.884 → 747.884 m²
```

5. H5准确标注为组合退化条件。
6. 下方森林图将`n=328`等改为明确的paired conditions数量，并报告实际独立建筑数。
7. 保留已有建筑级平均差值及95%区间。

核心是突出相同候选评分下，联合空间计算如何改变实际空间分隔。

---

# 6. Results 5.3：Executable engineering knowledge and model transformation

本节为本轮重点。

## Fig. 17 — Geometry-linked engineering knowledge entities and spatial relationships

**处理方式：保留c44真实案例，优化对象关系及版面。**

当前同坐标平面、立面和真实RDF网络已经有效。

必须修改：

1. 继续使用1196/H3的c44、A1/A2、T1/T2、B1/B2、I1及W1真实对象。
2. 明确平面中B1/B2箭头是成对边界的显示标识，并非实际法向。
3. 如增加法向，必须根据实际多边形朝向计算。
4. 保留±0.35 m显示偏移说明。
5. 压缩下方重复文字表格，仅保留必要对象身份及建筑空间—热区对应。
6. 适当扩大实际平面及立面工程图。

### 必须修复的数据问题

`Fig_17_common_geometry.json`中的`geometries.F1`和实际映射已经使用c44，但旧`display_faces`仍然保留c42。

清理或明确归档旧字段，保证所有当前绘图入口均使用同一个真实c44对象。

检查其他继承字段是否存在过时身份。

## Fig. 18 — Evidence roles and engineering dependencies of reconstructed structural assertions

**处理方式：重点优化知识角色之间的连接。**

继续使用1196/H3的c44，不再更换案例。

保留实际记录：

```text
Candidate length: 2.924 m
Probability: 0.99926546
Source: Adjacent storey
Repetition: 1.0
Layout similarity: 0.873569

B verification:
Outside-target similarity: 0.853974
Required similarity: 0.5
Minimum context: 0.5 m
Target exclusion: 0.1 m
```

当前A/B/C分别展示了真实内容，但整体连接仍然不足。

建议重新组织为：

- 中心：实际Wall existence assertion；
- A：原始决策记录及支持评分；
- B：真实邻层观测、验证条件和验证结果；
- C：实际物理面、建筑空间、热区及任务依赖。

### 核心改进

在主图中明确展示真实关系：

- `usedByDecision`连接断言与A类证据；
- `validatedBy`连接断言与B类验证组；
- 实际C类工程依赖连接恢复断言、物理构件及空间。

这些关系必须来自实际RDF，不能省略必要中间对象后伪造直接关系。

扩大B层实际观测几何，减少两个较大文字表格的面积。

保持EvidenceOrigin与Observation类型区别。

14维完整特征、两条完整跨层验证记录及详细B层知识图继续保留于`Candidate_c44_Full_Evidence`辅助板。

本图最终应成为一张具有中心断言及明确A/B/C语义关系的完整知识结果图。

## Fig. 19 — Executable engineering knowledge queries and relation-based consistency verification

**处理方式：修复身份错误，并优化工程操作表达。**

### 必须修复的问题

当前`Relation_hostedBy`辅助板中的知识节点编号与实际几何编号相反：

- 知识图中1为Boundary、2为Window；
- 几何图中1为Window、2为Boundary。

应建立统一的真实对象身份映射，建议直接使用：

```text
W1 = Window_00bd4d705d7b5c6907ae
B1 = Boundary_e01a6fe768ee5c6f7dbc
```

所有几何、知识关系及干预过程使用相同编号。

同时检查`bounds`、`pairedWith`及其他查询辅助板，修复同类身份问题。

### 主图优化

1. 保留完整Q1–Q4实际查询路径。
2. 保证Q4 Task节点不被遮挡。
3. 压缩四个查询解析几何的占用空间，必要时将部分几何移至辅助板。
4. 强化实际窗口—宿主关系干预过程。
5. 在工程操作示例中显示实际程序拒绝原因的简洁表达：

```text
Window requires one boundary host
```

6. 说明删除后的虚线是被移除关系的提示，而非当前仍存在的关系。
7. 展示关系恢复后的IDF一致性。

继续保留：

- 46/46模型一致性检查；
- 9/9关系删除触发拒绝；
- 9/9恢复后IDF一致；
- 12/12共同IDF等价。

完整数据主要由Table 9承担。

主图重点突出知识操作本身，不再让大面积核验文字占据主要版面。

## Fig. 20 — End-to-end engineering model transformation from incomplete design observations

**处理方式：优化完整工程转换表达。**

保留当前1196真实案例及正确的(a)–(h)计算顺序。

重点修改：

1. 在整体观测中明确目标楼层位置。
2. 压缩A/B决策与验证文字表格。
3. 保持建筑空间、规范热区及C层工程依赖的真实生成顺序。
4. 在规范热区阶段清楚标出实际共享界面。
5. 在最终BEM阶段同时展示：

   - 实际完整导出BEM或具有代表性的完整热工楼层；
   - 当前真实IDF边界B1与窗口W1局部；
   - 局部工程对象在完整模型中的位置。

6. 尽量建立Fig. 17、18、20之间的c44、F1、A1/A2、T1/T2及B1/W1身份对应。
7. 保留实际月度性能输出。
8. 明确最终曲线对应整栋建筑，而局部边界仅用于展示实际IDF装配对象。

不要将本图重新制作成抽象方法流程图。

---

# 7. Results 5.4：Multi-scale building performance fidelity

## Fig. 21 — Annual thermal-demand correspondence with reference building models

**处理方式：基本保留。**

仅优化：

1. 残差嵌图与主体坐标标签之间的间距。
2. 重合记录数量标注的可读性。
3. 方法颜色、建筑点形及图例。
4. 保留全部四组年度性能对应和实际较大残差。

若现有嵌图无法体现小误差差异，可以增加紧凑的局部残差表达，但完整误差范围必须保留。

不需要与Fig. 22正式合并。

## Fig. 22 — Monthly and hourly thermal-demand fidelity

**处理方式：基本定稿。**

保持现有六个子图。

检查并补充：

- 1196/H3/Differential案例信息；
- Reference peak week选择依据；
- 真实时间索引；
- 月度及逐时单位；
- Prediction − Reference残差方向。

保持实际较大制冷残差，不重新选择有利时间片段。

无明显问题则直接沿用。

## Fig. 23 — Building-level and zone-level thermal-demand errors

**处理方式：强化核心定量结果。**

现有建筑级和空间级分行设计正确。

重点标注Differential cooling的实际均值：

| Method | Building error | Zone NMAE |
|---|---:|---:|
| Observed-Partial | 1.13% | 10.85% |
| CCR-Full | 11.25% | 19.59% |
| EGKR | 0.33% | 1.55% |

继续保持：

- Observed-Partial灰色叉号真实可见；
- 建筑级5%容差；
- 空间级10%容差；
- 各尺度内部共同坐标范围；
- 三栋独立建筑及H0/H3实际汇总方式。

避免为八个子图添加过多数值。

## Fig. 24 — Spatial thermal-demand distributions and common reference-region errors

**处理方式：重点修复空间误差色标。**

这是本轮必须修改的图。

### 问题一：当前色标范围不适合展示楼层

V4的`spatial_board()`根据整栋建筑最大误差设定色标。

当前1196主图只展示z=13.5 m楼层，但误差色标为：

```text
−33.92485 to +33.92485 MWh
```

实际展示区域的最大绝对误差约为：

```text
1.691777 MWh
```

导致当前误差图几乎全部为白色。

### 修改要求

1. 根据实际显示楼层及全部显示方法，重新计算共同负荷色标。
2. 根据全部实际显示区域，建立共同对称误差色标。
3. 当前案例可采用约±1.7 MWh，或按真实极值生成适当范围。
4. 图注明确色标基于所展示楼层。
5. 保留整栋建筑完整数据及其他楼层较大误差，不进行数据截断。

### 问题二：Reference零误差图重复

删除或压缩第三行Reference零误差面板。

可用于：

- 空间评价映射说明；
- 共享图例；
- 色标；
- 或扩大三个实际预测方法的误差图。

### 问题三：覆盖语义

当前网纹实际表示零空间覆盖。

统一图注和图例，避免将零覆盖与全部不完整覆盖混称。

如果需要展示部分覆盖，应建立独立状态及实际覆盖率。

### 其他要求

保留三行明确标题、真实区域编号和MWh数值。

保留R16中EGKR实际较大的局部误差。

避免出现`-0.0`等不自然数值标签。

`Spatial_2193_Complete`辅助板同步采用与自身显示范围一致的色标及覆盖说明。

## Fig. 25 — Local correspondence between reconstructed engineering knowledge and thermal performance

**处理方式：保留c79案例，完善完整身份对应。**

V4的新2193/c79案例具有独立研究价值，继续保留为正文候选。

### 必须修复的对应关系

在图中直接明确：

```text
A1 → T1 → R13
A2 → T2 → R14
```

真实对象为：

```text
A1: v3_3_11_0
A2: v3_3_2_0
```

前一段为实际工程对象对应，后一段为共同参考区域的几何评价对应。

不能将两类关系都画成RDF依赖。

### 其他优化

1. 将`c79 / probability`改为`Fragment length / evidence score`。
2. 保留5.3 m实际恢复片段及0.97208165评分。
3. 压缩中间文字表格，优先采用清楚的对象对应链。
4. 保持恢复空间与参考区域相同颜色及明确身份。
5. 保留全部四种模型的真实局部制冷结果。
6. 明确CCR两个区域的零值来自无空间重叠。
7. 保证Observed-Partial两个实际数据点继续可见。
8. 原三个完整局部案例继续保留，包括1196中的混合结果。

本图用于表达工程知识与整模型性能的实际对应，不将单个恢复片段解释为独立性能因果来源。

---

# 8. Results 5.5：Task-dependent engineering value

## Fig. 26 — Engineering task sufficiency across building and zone scales

**处理方式：局部优化。**

保留四象限、共同坐标和全部实际数据。

当前局部放大主要包含EGKR数据点。

建议适当扩大放大范围，使Observed-Partial和EGKR之间的部分实际差异能够同时显示。

保持实际坐标，不人为移动数据点，不隐藏超过阈值的结果。

如果扩大后可读性反而下降，可以保留现有放大范围。

## Fig. 27 — Changes in engineering task sufficiency after structural knowledge reconstruction

**处理方式：压缩重复分层。**

保留上方两个完整状态迁移图：

```text
CCR-Full → EGKR:
32 I→S; 16 S→S

Observed-Partial → EGKR:
4 I→S; 44 S→S
```

两个基线各48条任务记录。

下方重点保留：

- Building / Zone；
- Heating / Cooling。

Uniform / Differential两个分层结果当前信息重复较多，建议转入辅助板或完整统计表。

明确I、S及颜色含义。

重点突出Observed-Partial的四条改善全部来自空间级制冷任务。

完整四种迁移状态及全部16个分层条件继续保存。

## Fig. 28 — Structural information requirements under different building operating regimes

**处理方式：保持科学设计，优化工况及空间结果表达。**

保留：

- 同一观测；
- Open / Partitioned两个预设物理结构；
- 实际运行制度；
- 建筑级及空间级性能差异。

主要修改：

1. 适当压缩运行工况文字表格。
2. 如实际数据支持，可通过两个空间的实际温控、运行时段或内部负荷差异说明Differential工况。
3. 保留直接标注的关键结果：

```text
Uniform:
Building error = 0.102%
Zone NMAE = 1.023%

Differential:
Building error = 16.114%
Zone NMAE = 62.203%
```

4. 下方两个空间误差图使用共同色条。
5. 明确其实际工况、误差定义及参考方向：

```text
Differential cooling
Reconstructed vs. Partitioned reference
```

6. 保留两个真实建筑的实际结果。

不要改变本图的研究问题或增加新的运行实验。

---

# 9. Results 5.6：Public building applications

## Fig. 29 — Engineering knowledge reconstruction and BEM generation for a public building model

**处理方式：补齐实际工程转换结果并压缩版面。**

保留public_02的原始及受控缺失输入、两条实际转换管线。

需要修改：

1. 保留实际删除墙体高亮。
2. 保留四种建筑空间输出及真实空间数量。
3. 保留匹配窗口、宿主边界及真实知识关系。
4. 压缩两条管线中高度重复的窗口立面和知识图。
5. 补充至少一个实际成功导出的EGKR完整BEM结果。
6. 将实际局部窗口及宿主与完整工程模型建立定位对应。
7. 保留八条实际仿真任务的年度性能结果。
8. 单条记录仅绘制一次。
9. 如果版面允许，直接表达同输入、同工况下两管线的性能差值。

不恢复为包含大量重复建筑模型的案例图册。

本图重点体现实际公开建筑中的工程模型生成及计算能力。

## Fig. 30 — Engineering transformation outcomes and interoperability assessment

**处理方式：原图保留，同时完善正式表格候选。**

现有状态矩阵已经成熟，不进行重新绘制。

继续保留完整统计：

| Pipeline | Models | Simulation tasks |
|---|---:|---:|
| Paper-compatible | 4/8 | 8/16 |
| EGKR | 2/8 | 4/16 |
| Total | 6/16 | 12/32 |

基于已有`Fig_30_application_status.csv`完善Table 12候选，包含：

- Building；
- Input condition；
- Pipeline；
- Model status；
- Geometry；
- Semantic；
- IDF；
- Uniform simulation；
- Differential simulation；
- Actual failure reason。

明确区分转换失败、运行限制及下游未执行状态。

建议正式论文采用Table 12，但本轮仍交付完整Fig. 30，暂时不重新编号。

---

# 10. 补充材料维护

本轮不全面重绘补充材料，只进行必要同步修正。

必须检查：

1. `Relation_hostedBy`、`Relation_bounds`、`Relation_pairedWith`的真实对象编号一致性。
2. `Candidate_c44_Full_Evidence`与Fig. 18实际断言及验证组身份一致。
3. `Spatial_2193_Complete`的色标、区域身份及零覆盖表达。
4. `Selected_2193_Complete`与Fig. 25中c79及A/T/R对应一致。
5. R04历史0.5及Paper 0.6阈值继续保持正确。
6. S08经验累计分布继续延伸至共同阈值范围。
7. S12实际修复窗口及宿主身份保持不变。
8. 所有原始正向、负向结果及未采用案例完整保存。

---

# 11. 执行优先级

## P0：必须修复

- Fig. 17过时c42数据字段；
- Fig. 19及相关辅助板的对象编号不一致；
- Fig. 24错误使用全楼极值的局部误差色标；
- Fig. 24零覆盖及部分覆盖表述；
- Fig. 25明确A1/T1/R13、A2/T2/R14对应。

## P1：重点表达优化

- Fig. 18：建立中心断言与A/B/C实际关系；
- Fig. 20：补齐完整BEM及局部IDF对象定位；
- Fig. 29：补齐实际公开建筑BEM；
- Fig. 12：提高实际结构恢复平面的可读性；
- Fig. 7：突出Weak grid真实结构差异；
- Fig. 28：紧凑表达工况及空间误差。

## P2：正常版式精修

其他图件只按照对应要求进行必要标注、图例、尺寸及版面调整。

对于已成熟的Fig. 9、13–15、21–23、26，不要为了生成新版本而进行无意义的重新设计。

---

# 12. 输出要求

输出至：

```text
figures/paper_v5/
scripts/paper_figures_v5/
results/paper_figures_v5/
reports/paper_figures_v5/
```

交付：

- Fig. 7–30完整24组PNG/PDF/SVG；
- Fig. 1–6原样引用；
- 必要独立子图；
- 修正后的辅助板；
- 完整绘图数据及来源映射；
- Table 12候选；
- 静态图册及contact sheets；
- 更新后的英文图注。

对于无需修改的成熟图件，可以直接沿用V4文件，并记录其来源及哈希，不强制重新渲染。

报告保持简洁：

```text
FIGURE_REFINEMENT_REPORT.md
FIGURE_CAPTIONS.md
SCIENTIFIC_VALIDATION.md
VISUAL_QA.md
FINAL_FIGURE_RECOMMENDATIONS.md
```

逐图记录：

- 实际修改内容；
- 科学核验结果；
- 是否达到正文候选要求；
- 剩余排版建议。

---

# 13. 最终验收

实际打开全部24组实验图，重点检查：

1. Fig. 17–20的真实工程对象及知识关系是否连续、准确；
2. Fig. 19的几何与知识身份是否完全一致；
3. Fig. 24的局部空间误差颜色是否能够正确区分；
4. Fig. 25的A/T/R映射及四种模型性能是否正确；
5. Fig. 29是否具有完整实际工程转换及BEM展示；
6. 关键统计数据、分母、负向结果及原始资产是否完整保留。

不得仅根据文件存在及程序执行成功判断图件合格。

本轮不重新开展全面实验图探索。

核心是解决V4剩余问题，使现有实验图成为能够直接用于正式Results撰写和论文组版的稳定版本。