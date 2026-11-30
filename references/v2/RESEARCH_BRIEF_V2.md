# **Codex Prompt：DM-BIM-BEM 多模块探索性研究与组合实验 V2.0**

## **1. 项目背景与当前研究任务**

当前项目仓库：

[https://github.com/tobyal/paper_fur](https://github.com/tobyal/paper_fur?utm_source=chatgpt.com)

本项目已经完成第一版研究 V1.0，建立了从非结构化三维建筑几何到建筑空间重建、工程拓扑计算、知识图谱表达及建筑能耗仿真的完整实验流程。

当前研究参考的主要论文为：

**A Fully Automated DM-BIM-BEM Pipeline Enabling Graph-Based Intelligence, Interoperability, and Performance-Driven Early Design**

相关资源：

- 论文：[https://arxiv.org/html/2601.16813v2](https://arxiv.org/html/2601.16813v2?utm_source=chatgpt.com)
- 官方代码：[https://github.com/KLEGB/moosas](https://github.com/KLEGB/moosas?utm_source=chatgpt.com)
- 实验数据：[https://figshare.com/articles/dataset/TransformationTestingDataset/30693461](https://figshare.com/articles/dataset/TransformationTestingDataset/30693461?utm_source=chatgpt.com)
- 复现资源：[https://doi.org/10.24433/CO.2302305.v2](https://doi.org/10.24433/CO.2302305.v2?utm_source=chatgpt.com)

当前开展 V2.0 研究。

V2 的核心任务是基于已经完成的 V1 实验平台，将整个研究按照不同计算目的划分为相对独立的模块，针对每个模块引入不同研究方法，开展模块级实验、方法替换实验、跨模块联合实验及完整流程组合实验。

总体研究方向保持为：

**从非结构化或不完整的三维建筑几何中恢复可靠的工程信息，将其转换为结构化工程知识及建筑能耗模型，并通过实际工程计算验证整个信息处理过程。**

当前处于探索性实验阶段。

研究重点是方法实现、计算能力验证、实验数据获取，以及不同方法之间的兼容性和组合能力。最终研究问题、原创贡献和论文组织将在后续研究迭代中逐步确定。

## **2. V2 研究的核心思路**

### **2.1 固定计算目的，开放计算方法**

本项目将整个研究流程划分为七个核心计算模块。

| 编号 | 模块                                                 | 核心计算目的          |
| -- | -------------------------------------------------- | --------------- |
| M1 | Geometry Processing                                | 获取可靠、规范的建筑几何信息  |
| M2 | Missing Structural Information Recovery            | 恢复缺失建筑结构        |
| M3 | Spatial Entity Reconstruction                      | 恢复建筑空间实体        |
| M4 | Engineering Boundary and Topology Reconstruction   | 恢复工程边界及空间关系     |
| M5 | Engineering Knowledge Representation and Reasoning | 工程知识形式化、验证及推断   |
| M6 | Engineering Information Model Transformation       | 将工程信息转换为可执行工程模型 |
| M7 | Engineering Performance Computation                | 完成建筑性能计算        |

各模块具有相对明确的计算目的、输入和输出。

每个模块内部可以存在多种不同的实现方法，包括传统计算几何方法、优化方法、深度学习方法、知识推理方法及已有开源工程工具。

### **2.2 方法探索的四种形式**

对于候选研究方法，考虑以下四种使用方式。

| 类型          | 含义                      |
| ----------- | ----------------------- |
| Replacement | 替换当前已有模块的方法             |
| Enhancement | 增强已有模块的部分计算能力           |
| Joint       | 联合解决多个模块的计算任务           |
| Extension   | 在完成原有目的的基础上提供额外的信息或计算能力 |

例如，某种空间重建方法能够同时恢复墙体及房间多边形，那么可以将其作为 M2 和 M3 的联合方法。

某种知识推理方法能够同时提供缺失关系及其置信度，那么可以保留这部分额外输出，供后续研究使用。

模块划分主要服务于方法搜索、实验组织和独立评价，具体计算顺序及模块之间的关联方式可以灵活调整。

### **2.3 实验驱动的研究方式**

V2 按照以下方式开展研究：

1. 建立统一的模块输入输出接口。
2. 实现各模块的候选方法。
3. 使用统一数据开展模块级独立实验。
4. 进行相邻模块之间的方法组合。
5. 构建多条完整计算流程。
6. 获取各模块及完整流程的实验结果。
7. 保存具有后续探索价值的中间信息及实验资源。

整个研究以真实计算结果为基础逐步推进。

## **3. Part A：现有项目继承与实验平台调整**

### **3.1 当前项目基础**

首先完整检查现有仓库及实际运行环境，重点阅读：

```
AGENTS.md
README.md

reports/v1/EXPERIMENT_REPORT_V1.md

configs/experiment_v1.json
configs/thermal_v1.json

src/fur/io.py
src/fur/dataset.py
src/fur/corrupt.py
src/fur/baseline.py
src/fur/knowledge.py
src/fur/topology.py
src/fur/knowledge_export.py
src/fur/simulation.py
src/fur/evaluate.py

scripts/worker.py
scripts/run_experiments.py
scripts/run_energy.py
scripts/summarize.py

results/v1/
```

当前 V1 已经具备：

| 研究资源           | 当前情况  |
| -------------- | ----- |
| 原始参数化建筑        | 100个  |
| 去重建筑           | 72个   |
| 核心实验建筑         | 24个   |
| 几何缺陷模型         | 423个  |
| 完整及缺陷输入        | 495个  |
| 转换实验           | 2922次 |
| EnergyPlus模型条件 | 99个   |

当前实际计算环境及本机镜像位置以 `AGENTS.md` 和 `README.md` 为准。

充分利用服务器现有的数据、第三方代码、Python环境、EnergyPlus环境及实验缓存。

### **3.2 继承 V1 中已有的方法**

V1 中以下方法继续作为 V2 的候选方法及参考基线：

| 方法                | 对应计算能力            |
| ----------------- | ----------------- |
| CCR-Raw           | 原始空间生成            |
| CCR-Full          | 官方完整几何处理及空间生成     |
| BTG               | 官方建筑拓扑图空间生成       |
| VFG               | 官方视因数图空间生成        |
| Geometry          | 几何吸附与短缝修复         |
| Knowledge-Static  | 基于几何证据的独立候选选择     |
| Ours-V1           | 基于候选墙及闭合关系的MILP优化 |
| Direct IDF Export | 空间几何到能耗模型转换       |
| EnergyPlus        | 建筑性能仿真            |

这些方法均作为 V2 的实际参考对象。

V1 中的 `Geometry` 实际包含几何吸附和短缝修复两个过程，V2 可以将其拆分到 M1 和 M2，同时保留原始完整实现作为复现基线。

### **3.3 V2 项目组织**

在现有仓库基础上建立相对独立的 V2 代码及实验目录。

建议组织为：

```
paper_fur/
├── src/
│   ├── fur/                     # V1实现
│   └── fur_v2/
│       ├── common/
│       ├── data/
│       ├── m1_geometry/
│       ├── m2_recovery/
│       ├── m3_space/
│       ├── m4_topology/
│       ├── m5_knowledge/
│       ├── m6_transformation/
│       ├── m7_simulation/
│       ├── pipelines/
│       └── evaluation/
│
├── third_party/
├── data/
├── configs/
│   └── v2/
├── scripts/
│   └── v2/
├── experiments/
│   ├── v1/
│   └── v2/
├── results/
│   ├── v1/
│   └── v2/
├── figures/
│   ├── v1/
│   └── v2/
├── reports/
│   ├── v1/
│   └── v2/
├── references/
│   └── v2/
└── tests/
```

具体目录结构可以根据实际开发情况调整。

重点保证：

- V1 代码及结果完整保留；
- V2 方法具有独立实现；
- 各模块可以单独运行；
- 各模块可以通过统一接口进行组合；
- 方法、参数和实验配置能够实际传递至执行程序；
- 不同版本的实验结果及缓存具有独立标识。

### **3.4 统一计算接口**

建立能够贯穿整个研究过程的公共工程数据结构。

初步包括：

| 数据结构                 | 主要内容                    |
| -------------------- | ----------------------- |
| BuildingGeometry     | 表面、顶点、法向量、类别、孔洞、坐标及楼层信息 |
| GeometryEvidence     | 几何支持、局部连接关系、观测来源        |
| StructuralCandidates | 候选墙体、候选边界、候选结构及相关证据     |
| SpaceEntities        | 空间多边形、三维空间、面积、体积及楼层归属   |
| EngineeringRelations | 空间边界、共享边界、构件归属及工程拓扑     |
| EngineeringKnowledge | 工程实体、属性、关系、规则、证据及推断信息   |
| BuildingEnergyModel  | 热工空间、围护结构、材料、开口及运行参数    |
| PerformanceResults   | 建筑级及空间级仿真输出             |

以上是逻辑层面的数据接口，可以采用 JSON、DataClass、图结构、RDF、IFC 或其他适合实际方法的数据表示。

各候选方法可以使用自身原始数据格式，通过适配器连接到公共接口。

## **4. Part B：统一数据体系与模块实验数据构建**

### **4.1 数据使用原则**

V2 继续使用 V1 已经获取的原论文公开建筑数据作为主要实验数据。

重点复用：

```
data/raw/
data/processed/
data/ground_truth/
data/corrupted/
```

所有新增实验数据尽量从已有建筑数据派生，以保证各模块之间的数据连续性。

### **4.2 构建模块级实验数据**

根据不同模块的计算目的，建立对应的数据输入及评价真值。

| 模块 | 实验输入             | 参考真值        |
| -- | ---------------- | ----------- |
| M1 | 存在几何偏移或缝隙的建筑表面   | 完整原始几何      |
| M2 | 存在墙面缺失的建筑几何      | 缺失构件及原始完整几何 |
| M3 | 原始、修复或补全后的建筑几何   | 参考建筑空间      |
| M4 | 建筑空间及工程构件        | 参考空间边界与工程关系 |
| M5 | 完整、不完整或存在错误的工程知识 | 参考工程知识关系    |
| M6 | 工程实体、拓扑及知识模型     | 参考工程模型及IDF  |
| M7 | 可执行建筑能耗模型        | 参考模型仿真结果    |

当前已有的参考空间、参考 IDF、`nodes.json`、`edges.json` 及缺陷生成记录，可作为建立模块级评价数据的基础。

进一步整理墙体、窗面、空间边界、宿主关系和工程实体之间的对应关系。

根据原始 IDF、节点边文件及完整几何相互核查参考信息，记录不同真值的来源及覆盖范围。

### **4.3 数据格式适配**

部分候选研究方法需要不同的数据表达形式，因此需要建立公共数据转换模块。

| 数据形式          | 获取方式           |
| ------------- | -------------- |
| B-rep         | 直接使用原始建筑表面     |
| 二维墙线          | 按楼层提取及投影竖向表面   |
| 二维矢量平面图       | 根据建筑墙线、开口及轮廓构建 |
| 三维点云          | 对已有观测几何进行表面采样  |
| 二维点云密度图       | 对逐楼层点云进行投影     |
| Occupancy Map | 根据观测几何进行栅格化    |
| 空间单元图         | 根据墙线及几何划分构建    |
| 工程知识图谱        | 根据工程实体、属性及关系构建 |
| IFC           | 根据重建的工程实体及几何生成 |

重点保证不同格式之间的坐标、单位、楼层高度及几何对应关系。

点云密度图及栅格输入的生成，需要记录采样方式、分辨率、坐标变换及有效空间范围。原方法如果需要真实扫描轨迹、可见性或额外语义信息，则单独评估该输入条件能否满足。

### **4.4 实验数据规模**

采用逐步扩展的方式：

- 少量代表性建筑用于方法接入和接口测试；
- 开发集用于方法实现和参数探索；
- 验证集用于候选方法筛选和组合选择；
- V1 测试集用于固定配置下的历史结果比较。

保持已有建筑划分及缺陷版本归属关系。

由于 V1 的测试结果已经用于研究诊断，V2 中继续使用这些数据主要服务于探索性比较，后续正式研究可以再建立独立的最终验证数据。

# **5. Part C：M1——Geometry Processing**

## **5.1 模块目的**

获取可靠、规范并适用于后续结构重建及空间计算的建筑几何信息。

**输入：** 原始建筑表面、墙体、楼板、顶板、窗面、顶点及法向量。

**输出：** 修正后的建筑几何，以及必要的几何关系和修正记录。

主要解决：

- 几何位置偏移；
- 墙体边界不连接；
- 表面方向不一致；
- 局部几何缝隙；
- 重复及冗余几何；
- 建筑几何正则化。

## **5.2 候选参考论文**

| 编号    | 参考论文                                                                                                     | 重点使用内容       |
| ----- | -------------------------------------------------------------------------------------------------------- | ------------ |
| M1-P1 | Floor Plan Reconstruction from Indoor 3D Point Clouds Using Iterative RANSAC Line Segmentation（2024）     | 墙线提取后的线段拓扑恢复 |
| M1-P2 | Lightweight Geometry-Guided Automated 3D Indoor Reconstruction from Point Clouds（2026）                   | 线段正则化及连接恢复   |
| M1-P3 | Extraction of Line Segments from Indoor Point Clouds under Building Geometric Regularization Constraints | 建筑线段多约束优化    |
| M1-P4 | SimpliCity: Reconstructing Buildings with Simple Regularized 3D Models（2024）                             | 全局几何划分正则化    |
| M1-P5 | BIM Geometric Error Detection for Building Energy Model Generation（2026）                                 | 建筑几何错误识别     |

相关资源：

- [https://doi.org/10.1016/j.jobe.2024.109238](https://doi.org/10.1016/j.jobe.2024.109238?utm_source=chatgpt.com)
- [https://doi.org/10.1080/17538947.2026.2741454](https://doi.org/10.1080/17538947.2026.2741454?utm_source=chatgpt.com)
- [https://doi.org/10.13203/j.whugis20240384](https://doi.org/10.13203/j.whugis20240384?utm_source=chatgpt.com)
- [https://arxiv.org/abs/2404.08104](https://arxiv.org/abs/2404.08104?utm_source=chatgpt.com)
- [https://doi.org/10.1016/j.jobe.2026.115667](https://doi.org/10.1016/j.jobe.2026.115667?utm_source=chatgpt.com)

这些论文主要作为具体几何处理子模块的参考。

结合当前 B-rep 数据特点，重点使用其墙线恢复、几何正则化和全局结构优化机制。

## **5.3 其他实现思路**

| 方法编号  | 候选方法                           | 核心思路              |
| ----- | ------------------------------ | ----------------- |
| M1-A0 | MOOSAS Cleansing               | 原论文几何处理           |
| M1-A1 | V1 Geometry Snapping           | 利用水平面坐标修正墙体       |
| M1-A2 | Local Geometric Matching       | 基于完整几何距离及相邻结构进行对齐 |
| M1-A3 | Global Geometry Regularization | 联合优化墙线方向、位置和连接    |
| M1-A4 | Adaptive Geometric Tolerance   | 根据局部结构确定几何处理容差    |
| M1-A5 | CGAL Shape Regularization      | 使用成熟计算几何库进行几何正则化  |

CGAL 参考资源：

[https://doc.cgal.org/latest/Shape_regularization/index.html](https://doc.cgal.org/latest/Shape_regularization/index.html?utm_source=chatgpt.com)

## **5.4 V2 优先实验**

优先实现和比较：

| 优先级 | 方法                        |
| --- | ------------------------- |
| P0  | 官方 MOOSAS Cleansing       |
| P0  | V1 Geometry Snapping      |
| P0  | 基于墙线及相邻结构的全局几何正则化         |
| P1  | CGAL Shape Regularization |
| P1  | 自适应几何容差方法                 |

结合相关论文中的线段拓扑恢复机制，选择合适的方法进行实现。

## **5.5 模块评价**

重点获得：

- 墙体位置误差；
- 墙线方向误差；
- 边界连接恢复程度；
- 原有几何保持程度；
- 错误几何修改数量；
- 计算时间。

同时固定 M3 为当前 CCR 方法，评价不同几何处理结果对后续空间重建的影响。

## **5.6 阶段输出**

修正前后建筑几何、几何修改记录、模块级定量结果及必要的局部几何对比图。

# **6. Part D：M2——Missing Structural Information Recovery**

这是 V2 的重点研究模块之一。

## **6.1 模块目的**

利用已有建筑几何及结构信息，恢复没有被完整观测或表达的建筑结构。

**输入：** 已观测墙体、楼板、顶板、窗面、开口及几何关系。

**输出：** 恢复后的建筑结构，或者具有明确几何位置及证据的候选结构。

M2 与 M1 分别关注结构缺失恢复与已有几何修正。

结合 V1 的实验结果，重点考虑外部围护结构恢复、内部隔墙恢复及已有空间结构保持。

## **6.2 候选参考论文**

### **M2-P1：Automatic 3D Reconstruction of Indoor Building Point Clouds under Occlusion Based on Gestalt Rules**

2025，International Journal of Digital Earth。

[https://doi.org/10.1080/17538947.2025.2545582](https://doi.org/10.1080/17538947.2025.2545582?utm_source=chatgpt.com)

重点研究其中的：

- Indoor Wall Reconstruction；
- Gestalt Closure；
- Proximity and Similarity；
- 基于空间单元的多层次结构恢复。

尝试利用已有墙线、楼板、顶板及占用图恢复缺失墙体。

### **M2-P2：Kinetic Expansion of Linear Structural Elements**

2025，IEEE JSTARS。

[https://doi.org/10.1109/JSTARS.2025.3615609](https://doi.org/10.1109/JSTARS.2025.3615609?utm_source=chatgpt.com)

重点研究基于已有线性结构的动态扩展、相交关系及图优化机制。

将当前建筑墙线作为输入，获得扩展后的墙线及结构关系。

该方法也可以作为 M2 与 M3 的联合候选方法。

### **M2-P3：A New Framework for Generating Indoor 3D Digital Models from Point Clouds**

2024，Remote Sensing。

[https://doi.org/10.3390/rs16183462](https://doi.org/10.3390/rs16183462?utm_source=chatgpt.com)

重点研究：

- 墙线延伸；
- 候选交点生成；
- 候选线段选择；
- 基于整数规划的空间结构恢复。

结合当前已有矢量墙线直接开展实验。

### **M2-P4：FP-MAE: A Self-Supervised Model for Floorplan Generation with Incomplete Inputs**

2026，Buildings。

[https://doi.org/10.3390/buildings16030558](https://doi.org/10.3390/buildings16030558?utm_source=chatgpt.com)

探索基于学习的建筑平面图补全能力，并将输出转换为矢量墙线及候选建筑结构。

该方法作为学习式结构补全的研究储备。

### **M2-P5：CAGE: Continuity-Aware edGE Network Unlocks Robust Floorplan Reconstruction**

NeurIPS 2025。

[https://github.com/ee-Liu/CAGE](https://github.com/ee-Liu/CAGE?utm_source=chatgpt.com)

通过直接恢复房间边界，获得可能缺失的墙线。

与 M3 的空间重建实验联合进行。

## **6.3 其他实现思路**

| 方法编号  | 候选方法                             | 核心思路               |
| ----- | -------------------------------- | ------------------ |
| M2-A0 | V1 Short-gap Recovery            | 保留短距离几何补全          |
| M2-A1 | V1 Knowledge-Static              | 保留基于独立证据的候选选择      |
| M2-A2 | V1 MILP Recovery                 | 保留联合闭合优化基线         |
| M2-A3 | Exterior Boundary Recovery       | 利用建筑外轮廓恢复缺失外墙      |
| M2-A4 | Conservative Interior Recovery   | 利用局部墙线及结构关系恢复隔墙    |
| M2-A5 | Planar Arrangement and Graph Cut | 通过空间单元图推断缺失边界      |
| M2-A6 | Candidate Classification         | 基于几何及工程证据学习候选墙体有效性 |

### **Exterior Boundary Recovery**

根据已有水平面构建楼层外轮廓，计算外轮廓中缺少墙体支持的区域，并结合当前观测证据恢复缺失围护结构。

### **Conservative Interior Recovery**

利用已有墙线延伸、局部结构连接、开口及宿主关系，形成具有较强证据的内部隔墙候选。

重点保持已有空间结构的合理性。

### **Planar Arrangement and Graph Cut**

通过已有墙线及候选延伸线构建平面划分，将建筑划分为局部空间单元，再利用边界证据、区域关系和空间连通性进行结构选择。

### **Candidate Classification**

利用已有完整建筑及缺陷生成记录建立候选墙体标签。

通过候选墙体的几何属性、外轮廓支持、共线支持、窗面支持、局部拓扑及跨层关系，探索传统机器学习或图学习方法对候选结构进行分类的能力。

## **6.4 V2 优先实验**

| 优先级 | 方法                                        |
| --- | ----------------------------------------- |
| P0  | V1 Geometry短缝恢复                           |
| P0  | V1 Knowledge-Static及MILP                  |
| P0  | Exterior Boundary Recovery                |
| P0  | Exterior + Conservative Interior Recovery |
| P0  | Gestalt Rules墙体恢复                         |
| P0  | KELSE线段扩展                                 |
| P1  | Planar Arrangement + Graph Cut            |
| P1  | Candidate Classification                  |
| P2  | FP-MAE                                    |

优先建立不同类型结构恢复方法的实际计算结果。

尤其比较以下三类技术路线：

- 基于建筑轮廓及水平面证据的结构恢复；
- 基于已有墙体线段及局部结构扩展的恢复；
- 基于空间划分或学习方法的结构推断。

## **6.5 模块评价**

重点获得：

| 指标                          | 评价内容          |
| --------------------------- | ------------- |
| Wall Recovery Precision     | 恢复墙体的正确程度     |
| Wall Recovery Recall        | 真实缺失墙体的恢复程度   |
| Wall Area F1                | 基于几何面积的墙体恢复评价 |
| False Wall Area             | 错误新增墙体面积      |
| Exterior Recovery           | 外部围护结构恢复能力    |
| Interior Recovery           | 内部隔墙恢复能力      |
| Clean Geometry Preservation | 完整输入下的正常结构保持  |
| Runtime                     | 计算时间          |

使用几何覆盖及空间匹配方式评价新增墙面，适当处理同一真实墙体被表示为多个分段表面的情况。

固定 M3 为 CCR，进一步获得恢复结果对空间生成及拓扑计算的影响。

## **6.6 阶段输出**

各方法生成的候选墙体、候选证据、恢复后的建筑几何、逐案例墙体恢复结果，以及必要的正确补全、错误补全及缺失结构对比图。

# **7. Part E：M3——Spatial Entity Reconstruction**

这是 V2 中另一个重点研究模块，也是本次主要引入计算机领域先进研究方法的模块。

## **7.1 模块目的**

从已有或不完整的建筑几何中恢复独立建筑空间。

**输入：** 原始、修正或补全后的建筑几何，也可以是由当前几何生成的点云、矢量墙线、密度图或占用图。

**输出：** 独立空间多边形、三维空间范围、楼层归属、面积、体积及边界。

## **7.2 候选参考论文**

### **M3-P1：CAGE: Continuity-Aware edGE Network Unlocks Robust Floorplan Reconstruction**

NeurIPS 2025。

- 项目：[https://ee-liu.github.io/CAGE_page/](https://ee-liu.github.io/CAGE_page/?utm_source=chatgpt.com)
- 代码：[https://github.com/ee-Liu/CAGE](https://github.com/ee-Liu/CAGE?utm_source=chatgpt.com)
- 论文：[https://proceedings.neurips.cc/paper_files/paper/2025/hash/bfab6c120092a9bf530b6aff18e1436c-Abstract-Conference.html](https://proceedings.neurips.cc/paper_files/paper/2025/hash/bfab6c120092a9bf530b6aff18e1436c-Abstract-Conference.html?utm_source=chatgpt.com)

这是本模块优先研究的深度学习方法。

基本实施思路：

由当前 B-rep 建筑几何生成逐楼层点云及密度图，使用 CAGE 恢复房间多边形，再结合已有楼层高度形成三维空间实体。

优先使用官方代码及预训练权重开展实验。

检查模型对输入分辨率、建筑尺度、房间数量和空间布局的要求，探索适合当前建筑数据的输入适配方式。

同时保留模型预测的边界及其他有价值的中间信息。

### **M3-P2：PolyRoom: Room-aware Transformer for Floorplan Reconstruction**

ECCV 2024。

- 论文：[https://arxiv.org/abs/2407.10439](https://arxiv.org/abs/2407.10439?utm_source=chatgpt.com)
- 代码：[https://github.com/3dv-casia/PolyRoom](https://github.com/3dv-casia/PolyRoom?utm_source=chatgpt.com)

重点使用其房间多边形重建与逐步优化机制。

除了直接使用官方推理流程，还可以探索利用现有几何空间结果作为初始空间假设的适配方式。

### **M3-P3：Semantic-Aware Room-Level Indoor Modeling from Point Clouds**

2024，International Journal of Applied Earth Observation and Geoinformation。

[https://doi.org/10.1016/j.jag.2024.103685](https://doi.org/10.1016/j.jag.2024.103685?utm_source=chatgpt.com)

重点研究：

- 墙线延伸；
- 平面单元划分；
- 室内外空间标记；
- 基于楼板及顶板证据的房间划分。

充分利用我们已有的结构化建筑几何，建立基于计算几何及能量优化的空间重建方法。

### **M3-P4：VectorFloorSeg**

CVPR 2023。

[https://openaccess.thecvf.com/content/CVPR2023/html/Yang_VectorFloorSeg_Two-Stream_Graph_Attention_Network_for_Vectorized_Roughcast_Floorplan_Segmentation_CVPR_2023_paper.html](https://openaccess.thecvf.com/content/CVPR2023/html/Yang_VectorFloorSeg_Two-Stream_Graph_Attention_Network_for_Vectorized_Roughcast_Floorplan_Segmentation_CVPR_2023_paper.html?utm_source=chatgpt.com)

探索直接使用矢量墙线及区域图进行空间划分的方法。

重点关注其线段图与空间区域图之间的联合计算关系。

### **M3-P5：From Point Clouds to Coherent Rooms: A Topology-Driven Approach for Indoor Space Subdivision**

2026，ISPRS International Journal of Geo-Information。

[https://doi.org/10.3390/ijgi15070300](https://doi.org/10.3390/ijgi15070300?utm_source=chatgpt.com)

重点研究基于占用空间、连通关系及区域生长的空间划分方法。

可以将当前建筑几何转换为二维或三维占用表达进行实验。

## **7.3 其他实现思路**

| 方法编号  | 方法                 | 核心思路            |
| ----- | ------------------ | --------------- |
| M3-A0 | CCR                | 官方闭合轮廓识别        |
| M3-A1 | BTG                | 官方建筑拓扑图         |
| M3-A2 | VFG                | 官方视因数图          |
| M3-A3 | Polygonization     | 基于矢量墙线直接生成闭合空间  |
| M3-A4 | Cell Decomposition | 基于平面单元及连通关系划分空间 |
| M3-A5 | Watershed          | 基于距离变换及占用图划分空间  |

## **7.4 V2 优先实验**

优先探索三条具有明显差异的技术路线。

| 路线       | 候选方法                                             |
| -------- | ------------------------------------------------ |
| 原始几何方法   | CCR、BTG、VFG                                      |
| 新型计算几何方法 | Semantic-aware Cell Decomposition、Polygonization |
| 深度学习方法   | CAGE、PolyRoom                                    |

其中 CCR 继续作为主要基线。

针对 V1 中 BTG 的运行兼容性问题，结合原论文数据包中的历史 MOOSAS 实现进行一次独立核查，并记录实际可运行的版本。

CAGE 和 PolyRoom 首先开展官方预训练模型推理及小规模输入适配实验。根据实际表现判断是否有必要使用现有开发数据进行进一步微调。

## **7.5 模块输入实验**

每个空间重建方法尽量在以下几种输入条件下进行实验。

| 输入条件   | 实验目的             |
| ------ | ---------------- |
| 完整建筑几何 | 评价方法基础空间重建能力     |
| 原始缺陷几何 | 评价直接处理不完整结构的能力   |
| M1修正几何 | 评价几何处理的影响        |
| M2补全几何 | 评价结构恢复与空间生成的组合效果 |

此外，对于 CAGE、PolyRoom 等能够从不完整输入直接生成空间的方法，建立跳过独立 M2 补全步骤的联合实验路线。

## **7.6 模块评价**

重点获得：

- Space Precision；
- Space Recall；
- Space F1；
- 空间 IoU；
- 面积和体积误差；
- 空间数量误差；
- Space Split Rate；
- Space Merge Rate；
- 空间遗漏率；
- 推理及计算时间。

## **7.7 阶段输出**

各方法的原始预测结果、统一空间实体、房间多边形、三维空间模型、独立空间匹配结果及典型空间划分对比图。

# **8. Part F：M4——Engineering Boundary and Topology Reconstruction**

## **8.1 模块目的**

恢复建筑空间、工程构件及外部环境之间具有工程意义的关系。

**输入：** 建筑空间实体、墙体、楼板、顶板、窗面及几何属性。

**输出：** 工程边界、空间拓扑、共享边界、构件归属及内外部边界关系。

重点包括：

- 一级空间边界（1LSB）；
- 二级空间边界（2LSB）；
- 空间邻接关系；
- 空间与构件的关联；
- 开口与宿主关系；
- 建筑外部边界；
- 楼层之间的空间连接关系。

## **8.2 候选参考论文**

| 编号    | 论文                                                                                                                        | 重点研究内容             |
| ----- | ------------------------------------------------------------------------------------------------------------------------- | ------------------ |
| M4-P1 | Automated Generation of Building Energy Model Geometry from BIM-Derived Space and Opening Volumes（2026）                   | 空间体积与开口体积驱动的2LSB生成 |
| M4-P2 | BIM-Based Semantic Enrichment and Knowledge Graph Generation via Geometric Relation Checking（2025）                        | 工程实体几何关系与语义关系推断    |
| M4-P3 | Generating Second-Level Space Boundaries from Large-Scale IFC-Compliant BIM Using Multiple Geometry Representations（2021） | 多几何表示下的空间边界计算      |
| M4-P4 | A Semantic Scan-to-IFC Pipeline for Automated Generation of BEM-Ready Building Models（2026）                               | CBIP及二级空间边界生成      |

资源：

- [https://doi.org/10.1016/j.autcon.2026.106840](https://doi.org/10.1016/j.autcon.2026.106840?utm_source=chatgpt.com)
- [https://doi.org/10.1016/j.autcon.2025.106081](https://doi.org/10.1016/j.autcon.2025.106081?utm_source=chatgpt.com)
- [https://www.sciencedirect.com/science/article/abs/pii/S0926580521001102](https://www.sciencedirect.com/science/article/abs/pii/S0926580521001102?utm_source=chatgpt.com)
- [https://doi.org/10.3390/buildings16153036](https://doi.org/10.3390/buildings16153036?utm_source=chatgpt.com)

## **8.3 其他实现思路**

| 方法编号  | 方法                                  | 核心思路             |
| ----- | ----------------------------------- | ---------------- |
| M4-A0 | V1 Geometry-based Relations         | 基于空间多边形交集计算关系    |
| M4-A1 | MOOSAS Native Boundaries            | 直接提取官方模型中的原生边界对象 |
| M4-A2 | Surface Projection and Intersection | 表面投影、交集及边界切分     |
| M4-A3 | Half-edge Topology                  | 基于共享边界的数据结构计算拓扑  |
| M4-A4 | Spatial-index Relation Checking     | 利用空间索引计算构件关系     |

## **8.4 V2 优先实验**

重点比较：

- 当前 V1 几何拓扑计算方法；
- MOOSAS 原生工程边界计算；
- Space-and-Opening Volume 2LSB；
- Geometric Relation Checking；
- 基于表面投影和交集的工程边界计算。

首先直接使用参考空间及完整几何开展独立实验，获得各方法自身的工程关系计算能力。

随后使用 M3 的实际预测空间进行联合实验。

工程关系输出应同时包含关系类型、对应工程实体及必要的边界几何范围。

例如，两个空间之间的共享边界不仅是一条邻接边，还需要具备可用于工程模型转换的具体表面几何及相关属性。

## **8.5 模块评价**

重点获得：

- Space Adjacency F1；
- 1LSB准确率及面积F1；
- Shared 2LSB准确率及面积F1；
- 外部边界恢复误差；
- 门窗宿主关系准确率；
- 共享边界双向配对一致性；
- 工程关系完整性；
- 计算效率。

## **8.6 阶段输出**

空间边界几何、工程实体关系、共享边界配对结果、内外部边界分类，以及结构化拓扑模型。

# **9. Part G：M5——Engineering Knowledge Representation and Reasoning**

这是 V2 中工程信息计算的主要探索模块。

## **9.1 模块目的**

将建筑工程实体、属性和关系形式化表达，并利用工程知识完成一致性验证、缺失信息推断及工程结构修正。

**输入：** 建筑几何、空间实体、工程构件、空间拓扑、几何证据及相关工程约束。

**输出：** 结构化工程知识模型、知识验证结果、推断关系、修正候选及相关证据。

将该模块划分为三个计算子任务。

| 子任务                           | 计算目的          |
| ----------------------------- | ------------- |
| M5.1 Knowledge Representation | 工程信息统一表达      |
| M5.2 Knowledge Validation     | 工程知识一致性与完整性验证 |
| M5.3 Knowledge Reasoning      | 缺失工程关系及结构信息推断 |

## **9.2 M5.1：工程知识表达**

充分利用原论文已有的工程本体、MOOSAS 原生知识图谱及 V1 的 BOT/RDF 表示。

建立能够支持后续计算的工程知识模型。

主要表达：

| 信息类型                   | 主要内容              |
| ---------------------- | ----------------- |
| Engineering Entities   | 建筑、楼层、空间、墙体、楼板、窗面 |
| Geometric Properties   | 位置、方向、尺寸、表面几何     |
| Spatial Relations      | 空间包含、邻接及归属        |
| Engineering Boundaries | 空间边界、共享边界及内外部关系   |
| Hosting Relations      | 开口与宿主构件           |
| Evidence               | 工程信息的来源及几何支持      |
| Inferred Information   | 推断得到的关系或结构        |
| Thermal Information    | 下游工程模型所需的信息       |

具体表示方式根据不同推理方法的实际要求确定。

同时建立 RDF/OWL、结构化图及内部工程数据模型之间的转换能力。

## **9.3 M5.2：工程知识验证**

优先参考：

**Enhancement and Validation of ifcOWL Ontology Based on Shapes Constraint Language (SHACL)**

2024，Automation in Construction。

[https://doi.org/10.1016/j.autcon.2024.105293](https://doi.org/10.1016/j.autcon.2024.105293?utm_source=chatgpt.com)

利用 SHACL 或与工程信息表示兼容的规则机制，对工程知识进行一致性及完整性验证。

初步考虑：

- 空间楼层归属；
- 共享边界两侧空间关系；
- 空间边界完整性；
- 门窗宿主关系；
- 工程实体关联；
- 内外部边界关系；
- 空间几何与拓扑之间的一致性。

建立对应的验证结果及违反约束的信息记录。

进一步探索如何将这些验证结果反馈给 M2、M3 和 M4。

## **9.4 M5.3：工程知识推理**

重点研究以下候选论文和方法。

### **M5-P1：ULTRA**

**Towards Foundation Models for Knowledge Graph Reasoning**

ICLR 2024。

[https://github.com/DeepGraphLearning/ULTRA](https://github.com/DeepGraphLearning/ULTRA?utm_source=chatgpt.com)

将当前建筑工程实体及关系转换为多关系图，探索其对缺失工程关系的预测能力。

重点任务包括：

- 空间邻接关系预测；
- 工程实体归属关系预测；
- 空间与构件关联预测；
- 开口宿主候选预测。

保存候选关系及对应预测分数，并进一步通过已有几何进行关系验证。

### **M5-P2：RulE**

**Knowledge Graph Reasoning with Rule Embedding**

Findings of ACL 2024。

- [https://aclanthology.org/2024.findings-acl.256/](https://aclanthology.org/2024.findings-acl.256/?utm_source=chatgpt.com)
- [https://github.com/XiaojuanTang/RuLE](https://github.com/XiaojuanTang/RuLE?utm_source=chatgpt.com)

探索显式逻辑规则与学习式关系推理的结合方式。

根据当前工程知识关系，建立可以实际计算的规则表达，并评价其对工程关系预测的作用。

### **M5-P3：Constrained Layout Generation with Factor Graphs**

CVPR 2024。

[https://openaccess.thecvf.com/content/CVPR2024/html/Dupty_Constrained_Layout_Generation_with_Factor_Graphs_CVPR_2024_paper.html](https://openaccess.thecvf.com/content/CVPR2024/html/Dupty_Constrained_Layout_Generation_with_Factor_Graphs_CVPR_2024_paper.html?utm_source=chatgpt.com)

重点研究因子图中的多变量、多关系及高阶约束表达。

结合当前建筑数据，将候选墙体、空间假设、边界关系及工程约束建立关联，探索联合结构推断。

这里可以作为 M2、M3、M4 与 M5 的联合候选研究方法。

### **M5-P4：Space-Driven Knowledge: A Topological Framework for Semantic Inference in Buildings**

EC3 2026。

[https://doi.org/10.35490/EC3.2026.407](https://doi.org/10.35490/EC3.2026.407?utm_source=chatgpt.com)

重点研究空间拓扑信息、BOT知识表达及工程语义推理之间的计算关联。

## **9.5 V2 优先实验**

| 方法路线    | 候选方法                | 计算能力          |
| ------- | ------------------- | ------------- |
| 基础知识表示  | MOOSAS、BOT/RDF      | 工程知识形式化       |
| 符号知识验证  | SHACL               | 知识一致性验证       |
| 静态知识推断  | V1 Knowledge-Static | 基于独立证据的推断     |
| 学习式知识推理 | ULTRA               | 缺失工程关系预测      |
| 规则与学习结合 | RulE                | 逻辑规则辅助推断      |
| 联合结构计算  | Factor Graph        | 多工程实体及约束联合推断  |
| 原有联合优化  | V1 MILP             | 基于空间闭合关系的候选选择 |

优先实施 SHACL、ULTRA 及 Factor Graph 对应的基础实验。

根据官方方法的实际输入要求、训练机制及现有数据规模，确定预训练推理、微调或子模块迁移的具体方式。

## **9.6 独立知识图谱实验**

首先使用现有建筑参考信息建立工程知识图谱，并生成对应的关系缺失及关系错误实验数据。

重点考虑：

| 实验数据类型   | 研究任务     |
| -------- | -------- |
| 完整工程知识   | 基础验证     |
| 部分邻接关系缺失 | 关系补全     |
| 部分构件归属缺失 | 工程实体关联推断 |
| 部分宿主关系缺失 | 宿主预测     |
| 错误工程关系   | 知识错误识别   |
| 空间与几何不一致 | 联合信息验证   |

不同方法可以首先在这些标准化知识数据上进行独立实验，再使用 M4 的实际预测关系进行全流程实验。

对于学习式方法，按照建筑划分训练、验证及测试知识图谱，明确目标关系、候选实体范围和预测评价方式。

## **9.7 知识反馈实验**

进一步探索工程知识的实际计算利用方式。

候选路线包括：

| 反馈目标    | 计算目的          |
| ------- | ------------- |
| M5 → M2 | 指导缺失结构候选生成和选择 |
| M5 → M3 | 指导空间实体修正      |
| M5 → M4 | 修正工程边界和拓扑关系   |
| M5 → M6 | 提高工程模型的信息完整性  |

对于涉及几何或空间修改的知识推断，将关系预测与实际候选几何进行对应，并重新计算相关空间及工程边界。

根据实际方法能力选择合适的反馈路线。

## **9.8 模块评价**

重点获得：

- 工程实体及关系准确率；
- 知识关系补全 Precision、Recall、F1；
- 链接预测相关指标；
- 工程知识约束验证结果；
- 错误关系识别准确率；
- 修正前后的工程关系准确性；
- 知识推理对前端重建和后续模型转换的影响。

## **9.9 阶段输出**

各建筑对应的工程知识模型、知识验证报告、预测关系、候选置信度、知识修正记录，以及必要的工程知识推断案例。

# **10. Part H：M6——Engineering Information Model Transformation**

## **10.1 模块目的**

将已经恢复和验证的工程信息转换为可执行的建筑信息模型及建筑能耗模型。

**输入：** 工程实体、空间边界、几何属性、工程拓扑、宿主关系及热工信息。

**输出：** BIM、结构化工程模型及 EnergyPlus IDF。

## **10.2 候选参考论文**

| 编号    | 论文                                                                                                                                                             | 重点研究内容            |
| ----- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------- |
| M6-P1 | Open-Source Framework for Automated Generation of Building Energy Performance Simulation Models and Beyond from BIM Data（2025）                                 | bim2sim及IFC到BEM转换 |
| M6-P2 | Automated BIM-to-BEM Reconstruction for EnergyPlus Thermal Load Simulation Using BIM-Derived Room Boundary Data（2026）                                          | 基于空间边界的热工模型生成     |
| M6-P3 | A Stable Geometry Transformation Module from 3D Geometry Data to Building Energy Model（2025）                                                                   | MOOSAS原始工程模型转换    |
| M6-P4 | A Knowledge Graph-Based Framework to Automate the Generation of Building Energy Models Using Geometric Relation Checking and HVAC Topology Establishment（2024） | 知识图谱与工程仿真信息转换     |

资源：

- [https://doi.org/10.1016/j.autcon.2025.106427](https://doi.org/10.1016/j.autcon.2025.106427?utm_source=chatgpt.com)
- [https://github.com/BIM2SIM/bim2sim](https://github.com/BIM2SIM/bim2sim?utm_source=chatgpt.com)
- [https://doi.org/10.1016/j.enbuild.2026.118264](https://doi.org/10.1016/j.enbuild.2026.118264?utm_source=chatgpt.com)
- [https://doi.org/10.26868/25222708.2025.1299](https://doi.org/10.26868/25222708.2025.1299?utm_source=chatgpt.com)
- [https://doi.org/10.1016/j.enbuild.2024.115035](https://doi.org/10.1016/j.enbuild.2024.115035?utm_source=chatgpt.com)

## **10.3 候选实现路线**

| 方法编号  | 方法                             | 计算路线                                          |
| ----- | ------------------------------ | --------------------------------------------- |
| M6-A0 | V1 Direct IDF Export           | Space Geometry → IDF                          |
| M6-A1 | MOOSAS Native Transformation   | KG → IDF                                      |
| M6-A2 | Unified Knowledge-based Export | Engineering Knowledge → IDF                   |
| M6-A3 | bim2sim                        | Engineering Knowledge → IFC → BEM             |
| M6-A4 | Honeybee                       | Engineering Knowledge → Honeybee → EnergyPlus |

优先实现前三条路线，并探索 bim2sim 的实际数据兼容性。

其中，统一工程知识模型驱动的转换是本模块的重要研究任务。

需要使 M4 和 M5 输出的空间边界、工程拓扑、宿主关系及相关属性直接参与建筑能耗模型的生成。

例如，从工程知识模型中读取共享边界关系，并根据该关系生成对应的 EnergyPlus 双向热工边界。

## **10.4 独立模型转换实验**

首先使用参考空间及参考工程信息作为输入，比较不同转换方法的实际能力。

重点获得：

- 空间实体保留情况；
- 工程构件及开口保留情况；
- 空间边界转换情况；
- 共享热工边界一致性；
- 工程信息转换完整性；
- IDF有效性；
- EnergyPlus运行状态。

随后将 M4 和 M5 的实际输出接入模型转换方法。

## **10.5 原论文转换流程复现**

进一步检查原论文提供的历史 MOOSAS 代码、公开数据包及相关示例。

尝试恢复原生知识图谱到 IDF 的完整转换过程，作为独立的参考方法。

当前 V1 的直接 IDF 导出器继续作为稳定基础，形成原生转换、知识驱动转换及外部工具转换之间的比较。

## **10.6 阶段输出**

各方法生成的工程信息模型、IFC或其他中间表示、IDF文件、工程信息转换记录及模型有效性检查结果。

# **11. Part I：M7——Engineering Performance Computation**

## **11.1 模块目的**

利用生成的建筑能耗模型完成实际工程性能计算。

**输入：** 建筑能耗模型、天气文件、热工参数及空间运行配置。

**输出：** 建筑级、空间级及不同时间尺度的工程性能结果。

## **11.2 候选参考论文**

| 论文                                                                                                            | 主要参考内容            |
| ------------------------------------------------------------------------------------------------------------- | ----------------- |
| Implications of Geometry Simplification in Dynamic Building Energy Modeling（2026）                             | 几何与空间简化对建筑性能计算的影响 |
| Evaluating Simplified Building Models' Sensitivity to Climate Data for Energy Retrofit Optimization（2026）     | 热工分区及气候条件实验       |
| Percentage-Based Thermal Zoning Approach for Enhanced Stock-Level Building Energy Performance Modelling（2025） | 差异化空间功能与热工分区      |
| Measuring Impact: Evaluating Thermal Zoning Simplification on Energy Efficiency Measures Analysis（2024）       | 空间划分与工程任务计算       |

资源：

- [https://doi.org/10.1016/j.enbuild.2026.117839](https://doi.org/10.1016/j.enbuild.2026.117839?utm_source=chatgpt.com)
- [https://doi.org/10.1016/j.buildenv.2025.113885](https://doi.org/10.1016/j.buildenv.2025.113885?utm_source=chatgpt.com)
- [https://doi.org/10.1016/j.enbuild.2024.115231](https://doi.org/10.1016/j.enbuild.2024.115231?utm_source=chatgpt.com)
- [https://www.pnnl.gov/publications/measuring-impact-evaluating-thermal-zoning-simplification-energy-efficiency-measures](https://www.pnnl.gov/publications/measuring-impact-evaluating-thermal-zoning-simplification-energy-efficiency-measures?utm_source=chatgpt.com)

## **11.3 V2 仿真设置**

继续使用现有 EnergyPlus 23.1 环境。

优先保留 V1 的统一气候、热工材料、温度设定及 Ideal Loads 仿真配置，使 V2 与 V1 具有直接比较基础。

在此基础上开展以下实验。

| 编号    | 实验        | 主要输出         |
| ----- | --------- | ------------ |
| M7-E1 | V1统一条件仿真  | 建筑级供暖与制冷需求   |
| M7-E2 | 空间级性能计算   | 各空间逐时及年度热需求  |
| M7-E3 | 热工空间划分实验  | 不同空间结构下的性能结果 |
| M7-E4 | 差异化热工运行条件 | 不同空间参数下的仿真结果 |

其中，M7-E1 和 M7-E2 为本版优先实验。

差异化运行参数可以作为程序化受控实验设置，并保存相应属性分配记录。

### **空间级结果评价**

利用现有空间几何匹配机制，建立预测空间与参考空间之间的对应关系。

对于出现空间分裂、合并或部分遗漏的模型，探索基于空间交叠及分组对应的工程性能比较方式。

同时保存：

- 一对一匹配空间的仿真结果；
- 分裂及合并空间的对应结果；
- 未匹配空间及其性能数据；
- 建筑整体性能结果。

## **11.4 模块评价**

重点获得：

- Simulation Success Rate；
- Annual Heating Demand；
- Annual Cooling Demand；
- Hourly Heating/Cooling；
- Building-level MAE、RMSE、R²；
- Space-level MAE、RMSE；
- Peak Load Error；
- 工程仿真计算时间。

优先在具有代表性的统一建筑案例及方法组合上开展真实 EnergyPlus 仿真。

适当覆盖 V1 的 Geometry、Knowledge-Static、Ours-V1，以及 V2 中表现具有代表性的结构恢复和空间生成方法。

## **11.5 阶段输出**

EnergyPlus原始文件、逐时计算数据、逐空间计算数据、年度及月度结果、仿真配置及运行日志。

# **12. Part J：候选论文与方法的具体实施机制**

## **12.1 建立统一候选方法库**

将前述所有候选论文和直接实现方法整理为统一的 Method Registry。

每个方法至少记录：

| 信息                    | 内容                    |
| --------------------- | --------------------- |
| Method ID             | 方法唯一编号                |
| Module                | 对应模块                  |
| Source                | 论文、官方代码或直接实现思路        |
| Input                 | 实际输入要求                |
| Output                | 实际输出内容                |
| Implementation Type   | 官方实现、子模块迁移、独立重实施或直接实现 |
| Data Requirements     | 所需数据及当前兼容情况           |
| Dependencies          | 软件、模型及依赖环境            |
| Implementation Status | 实际实现状态                |
| Experimental Status   | 实验完成情况                |
| Result Location       | 实验结果位置                |

建议保存为：

```
references/v2/method_registry.json
```

并保存各论文的链接、对应方法章节、官方代码版本及实际适配过程。

### **12.2 候选方法的实现方式**

优先按照以下顺序选择实现路线。

| 类型                           | 实施方式             |
| ---------------------------- | ---------------- |
| Official Implementation      | 使用论文官方代码及权重      |
| Module Adaptation            | 使用论文中与当前任务对应的子模块 |
| Independent Reimplementation | 根据论文算法进行独立实现     |
| Direct Implementation        | 基于成熟计算方法自主实现     |

在执行前检查各候选论文的实际方法内容、输入条件和输出形式，并确定具体可实现的部分。

例如，CAGE 使用官方推理代码；KELSE 可以重点迁移墙线扩展与图优化机制；Factor Graph 可以参考其约束计算结构建立适合当前建筑数据的推断方法。

所有方法使用清楚的独立名称记录其实现来源及适配程度。

## **12.3 实施优先级**

| 优先级 | 实施范围                     |
| --- | ------------------------ |
| P0  | 具备明确计算任务和较好数据兼容性的首批方法    |
| P1  | 具有研究潜力、需要进一步实现或适配的方法     |
| P2  | 需要较复杂训练、额外数据表达或较大研究投入的方法 |

本版首先推进 P0 方法的实际实现和实验，结合计算资源及方法接入情况逐步推进 P1 和 P2。

每个模块尽量具备至少一种现有可运行基线和一种新的候选方法。

M2、M3 和 M5 优先形成多种具有明显计算机制差异的候选方法。

# **13. Part K：统一实验评价体系**

V2 建立模块级评价与完整流程评价两种评价机制。

## **13.1 模块级评价**

分别评价每个模块自身完成对应计算任务的能力。

| 模块 | 主要评价内容         |
| -- | -------------- |
| M1 | 几何修正精度及正常结构保持  |
| M2 | 缺失墙体恢复精度及错误补全  |
| M3 | 空间实体准确性及分裂合并情况 |
| M4 | 工程边界及拓扑关系准确性   |
| M5 | 工程知识验证、推断及修正能力 |
| M6 | 工程信息保持及模型转换有效性 |
| M7 | 工程性能计算准确性及运行状态 |

模块独立实验可以使用对应的参考上游结果，建立相对纯粹的模块能力评价。

例如：

- M4 使用参考空间；
- M5 使用参考工程关系生成的知识图谱；
- M6 使用参考工程知识；
- M7 使用参考模型或受控工程模型。

这些实验与使用预测上游结果的实际流程实验分别记录。

## **13.2 完整流程评价**

继承 V1 的主要评价体系，并增加必要的细粒度指标。

| 评价层次                    | 主要指标                                                     |
| ----------------------- | -------------------------------------------------------- |
| Geometry                | 几何误差、面积误差、体积误差                                           |
| Structural Recovery     | Wall Precision、Recall、F1                                 |
| Spatial Entities        | Space F1、IoU、Split/Merge Rate                            |
| Engineering Topology    | Adjacency F1、1LSB、2LSB                                   |
| Knowledge               | Relationship F1、Graph Similarity、Constraint Satisfaction |
| Model Transformation    | Conversion Success、Information Preservation              |
| Engineering Performance | MAE、RMSE、R²                                              |
| Efficiency              | Runtime、Memory、GPU Usage                                 |

优先复用 V1 已有的评价程序及计算定义，使相同指标能够进行历史比较。

新增指标明确其计算对象、匹配方式和真值来源。

空间与拓扑相关结果按建筑及实验条件进行统计，同时保存完整案例级结果。

# **14. Part L：探索性实验设计**

整个 V2 的核心实验分为六个层次。

## **Experiment 1：V1 基础方法重新接入**

将已有 V1 方法接入 V2 的统一实验体系。

重点获得：

- V1 原始方法在新接口中的运行状态；
- 相同案例及相同配置下的输出一致性；
- V1 与 V2 公共数据结构的对应关系；
- 各基础模块的独立输入输出。

保留 V1 已有结果，并选择代表性案例验证新接口与原始实现的兼容性。

## **Experiment 2：模块级独立方法比较**

对于 M1 至 M7，分别运行当前已经接入的候选方法。

每个模块使用统一输入、统一参考数据和相应评价指标。

例如：

| 实验编号  | 模块   | 候选方法                                     |
| ----- | ---- | ---------------------------------------- |
| V2-M1 | 几何处理 | Snapping、Regularization、MOOSAS           |
| V2-M2 | 缺失恢复 | Exterior、Gestalt、KELSE、V1 MILP           |
| V2-M3 | 空间生成 | CCR、Cell Decomposition、CAGE、PolyRoom     |
| V2-M4 | 工程拓扑 | Native Boundary、GRC、Surface Intersection |
| V2-M5 | 知识计算 | SHACL、ULTRA、Factor Graph、Static          |
| V2-M6 | 模型转换 | Direct IDF、KG-IDF、bim2sim                |
| V2-M7 | 工程仿真 | 建筑级及空间级EnergyPlus                        |

分别获得各模块候选方法的真实计算能力。

## **Experiment 3：逐模块替换实验**

建立一套完整的基础计算流程，依次替换某一个计算模块。

例如：

| 实验    | 替换内容          |
| ----- | ------------- |
| E3-M1 | 不同几何处理方法      |
| E3-M2 | 不同缺失结构恢复方法    |
| E3-M3 | 不同空间实体重建方法    |
| E3-M4 | 不同工程拓扑计算方法    |
| E3-M5 | 不同工程知识验证及推理方法 |
| E3-M6 | 不同工程模型转换方法    |

其他模块保持固定。

重点记录被替换模块的直接结果，以及其对后续模块计算结果的影响。

## **Experiment 4：相邻模块联合实验**

根据候选方法的计算特点，重点探索以下组合。

| 联合模块    | 候选计算方式         |
| ------- | -------------- |
| M1 + M2 | 几何正则化与缺失墙线恢复   |
| M2 + M3 | 墙体补全与空间生成      |
| M2 + M3 | CAGE等直接空间及边界重建 |
| M3 + M4 | 空间实体与空间边界计算    |
| M4 + M5 | 工程关系获取与知识验证    |
| M5 + M6 | 知识验证后的工程模型转换   |

其中 M2 与 M3 的联合实验优先开展。

初步考虑以下组合：

| 组合编号 | M2                           | M3                 |
| ---- | ---------------------------- | ------------------ |
| C01  | V1 Short-gap                 | CCR                |
| C02  | V1 MILP                      | CCR                |
| C03  | Exterior Recovery            | CCR                |
| C04  | Exterior + Interior Recovery | CCR                |
| C05  | Gestalt Rules                | CCR                |
| C06  | KELSE                        | CCR                |
| C07  | Exterior Recovery            | Cell Decomposition |
| C08  | KELSE                        | Cell Decomposition |
| C09  | 联合计算                         | CAGE               |
| C10  | 联合计算                         | PolyRoom           |

根据实际接入方法及输入输出兼容性调整组合。

## **Experiment 5：完整计算流程组合**

基于各模块独立实验结果，构建若干具有代表性的完整计算路线。

### **Pipeline A：Original Reference Pipeline**

主要采用原论文官方方法：

MOOSAS Geometry Processing → ASG → Engineering Boundaries → Knowledge Graph → KG-IDF → EnergyPlus。

用于建立完整参考路线。

### **Pipeline B：V1 Geometry Pipeline**

Geometry Snapping → Short-gap Recovery → CCR → Geometry-based Topology → Direct IDF → EnergyPlus。

作为 V1 中表现较强的基础几何路线。

### **Pipeline C：Geometry-Driven Pipeline**

Geometry Regularization → Exterior Recovery / Gestalt / KELSE → CCR / Cell Decomposition → Engineering Boundary Reconstruction → Engineering Knowledge → BEM → EnergyPlus。

主要探索计算几何驱动的完整工程信息恢复能力。

### **Pipeline D：Learning-Driven Pipeline**

Observed Geometry → Point Cloud / Density Map → CAGE / PolyRoom → Space Entities → Engineering Boundaries → Engineering Knowledge → BEM → EnergyPlus。

主要探索先进空间重建模型的完整工程应用能力。

### **Pipeline E：Knowledge-Enhanced Pipeline**

Geometry Reconstruction → Space Reconstruction → Engineering Relations → Knowledge Validation / Reasoning → Updated Engineering Information → BEM → EnergyPlus。

主要探索知识验证及知识推断对工程信息恢复的作用。

### **Pipeline F：Joint Reconstruction Pipeline**

Geometry Evidence → Structural and Spatial Candidates → Joint Constraint Reasoning → Engineering Entities and Relations → Engineering Knowledge → BEM → EnergyPlus。

主要探索结构、空间和工程关系之间的联合计算。

以上为初步候选路线。

根据实际模块实验结果，选择具有研究价值且计算兼容的方法组合，建立最终可执行的 V2 流程集合。

## **Experiment 6：工程性能与完整信息链路实验**

对于选定的完整计算流程，使用统一建筑案例和工程仿真设置开展完整实验。

同时记录：

- 几何处理结果；
- 缺失结构恢复结果；
- 空间重建结果；
- 工程拓扑结果；
- 工程知识验证及推断结果；
- 工程模型转换结果；
- 建筑级及空间级仿真结果。

所有结果通过统一案例及 Pipeline ID 进行关联。

由此建立能够完整追踪不同计算路线表现的实验数据。

# **15. Part M：实验规模与执行策略**

## **15.1 Pilot Experiment**

首先为各个新方法选择少量具有代表性的建筑案例进行实际测试。

重点覆盖：

- 完整建筑；
- 边界缝隙；
- 几何偏移；
- 外墙缺失；
- 内墙缺失；
- 简单空间布局；
- 多空间复杂布局。

Pilot 实验主要完成数据适配、方法运行、输出转换及评价接口验证。

## **15.2 Module Benchmark**

对于已经稳定接入的方法，在统一开发集及验证集上开展批量模块实验。

记录每个方法在不同建筑、不同缺陷类型及程度下的真实结果。

## **15.3 Combination Benchmark**

基于模块运行结果及接口兼容性选择组合。

优先开展逐模块替换和相邻模块联合实验，再选择具有代表性的完整流程进行比较。

通过这种方式逐步扩大实验规模。

## **15.4 Full Pipeline Benchmark**

对已经稳定运行的完整流程开展较大规模的统一实验，并选择代表性建筑进行 EnergyPlus 实际计算。

方法配置及组合选择以开发和验证实验为依据。

最终统一保存固定配置在现有测试建筑上的比较结果。

## **15.5 实验运行管理**

利用服务器现有 CPU 和 GPU 资源，根据方法特点进行任务安排。

传统几何方法及 EnergyPlus 主要使用 CPU；CAGE、PolyRoom、ULTRA 等学习式方法根据实际需要使用 GPU。

实验支持：

- 单模块执行；
- 单方法执行；
- 单案例执行；
- 批量执行；
- 模块组合执行；
- 完整流程执行；
- 结果缓存；
- 中断续跑；
- 独立版本运行。

每次运行记录实际使用的方法、输入、代码版本、模型权重、参数配置及依赖环境。

# **16. Part N：实验结果保存**

V2 的重要成果是能够支持后续研究分析的完整原始数据。

建议按照以下结构保存：

```
results/v2/
├── module_m1/
├── module_m2/
├── module_m3/
├── module_m4/
├── module_m5/
├── module_m6/
├── module_m7/
├── module_replacement/
├── joint_experiments/
├── pipeline_comparisons/
├── energy_simulation/
└── experiment_registry.csv
```

每个独立实验尽量保存：

```
config.json
input_manifest.json
method_information.json
intermediate_results/
predictions/
case_metrics.csv
summary_metrics.csv
runtime.csv
execution_status.csv
logs/
```

对于不同模块，同时保存其特有的中间信息。

| 模块 | 需要保留的重要中间结果         |
| -- | ------------------- |
| M1 | 墙线修正、几何对齐及修改记录      |
| M2 | 候选墙体、支持证据及新增几何      |
| M3 | 初始及最终房间多边形          |
| M4 | 边界几何、邻接关系及宿主关系      |
| M5 | 知识图谱、验证结果、推断关系及候选评分 |
| M6 | 工程模型、中间格式及IDF       |
| M7 | SQL、ERR、逐时及逐空间结果    |

统一记录不同方法实际完成的任务范围及运行状态。

所有结果能够追溯至对应建筑、输入条件、候选方法及完整实验流程。

# **17. Part O：必要的定性实验展示**

当前处于探索性研究阶段，图像输出主要用于检查方法真实表现及理解具体计算结果。

定性展示根据实际需要生成。

建议重点考虑：

| 模块   | 定性展示内容               |
| ---- | -------------------- |
| M1   | 修正前后墙线及建筑几何          |
| M2   | 缺失墙体、正确补全与错误补全       |
| M3   | 不同方法的房间多边形及三维空间划分    |
| M4   | 共享边界、空间邻接及窗户宿主关系     |
| M5   | 具有代表性的知识关系推断与修正案例    |
| M6   | 不同转换方法生成的工程模型        |
| 完整流程 | 同一建筑在不同计算路线下的几何及空间结果 |

例如，对于一个存在严重外墙缺失的建筑，可以保存：

- 原始缺陷几何；
- 不同方法恢复的墙体；
- 不同方法恢复的空间；
- 参考空间；
- 对应的工程边界结果。

这类图像主要服务于后续算法研究。

定量实验结果统一保存为 CSV、JSON 和实验结果表格。

本版绘图任务集中于有助于理解算法行为的定性结果。论文框架图、方法概念图、最终定量科研图及正式论文图表留在后续研究阶段统一处理。

# **18. Part P：V2 实验报告**

完成本次研究后，形成一份完整的中文实验报告。

建议路径：

```
reports/v2/EXPERIMENT_REPORT_V2.md
```

报告以实际实现过程、实验条件及真实运行结果为核心。

建议包含以下内容。

## **18.1 实验环境与数据**

记录当前计算环境、实际使用的数据、数据转换及数据划分。

## **18.2 候选方法及实际实现**

按照 M1 至 M7 的顺序，记录：

- 候选方法；
- 方法来源；
- 实际使用的计算机制；
- 输入输出；
- 代码及模型版本；
- 实际适配方式；
- 主要实验配置；
- 运行完成情况。

## **18.3 模块级实验结果**

依次汇总：

```
M1 Geometry Processing Results
M2 Structural Recovery Results
M3 Spatial Reconstruction Results
M4 Engineering Topology Results
M5 Knowledge Representation and Reasoning Results
M6 Information Transformation Results
M7 Engineering Performance Results
```

每个模块包含相应的实验结果表格、案例级数据索引及必要定性展示。

## **18.4 逐模块替换实验结果**

记录完整基础流程、各替换方法、对应输入和输出，以及模块替换后的实际实验数据。

## **18.5 联合模块实验结果**

记录各个跨模块方法及组合的计算方式、实验条件和运行结果。

## **18.6 完整流程实验结果**

记录各个 Pipeline 的实际方法组合，以及几何、空间、拓扑、工程知识、模型转换和能耗计算结果。

## **18.7 实验完成状态**

记录：

- 已实现方法；
- 已完成实验；
- 部分完成的实验；
- 方法实际适用条件；
- 数据或环境兼容情况；
- 失败运行及对应日志。

## **18.8 实验资源索引**

提供代码、配置、数据、权重、实验结果、定性图像和原始仿真文件的保存位置。

本报告采用客观实验记录形式，以实际方法、运行结果、定量数据和实验事实为主要内容。

后续的学术结果分析、科学问题提炼、创新点确定及下一轮研究方向，由我们结合完整实验报告通过 GPT 统一开展。

# **19. 本版研究的优先执行顺序**

考虑到当前研究内容较多，建议采用以下阶段逐步推进。

| 阶段       | 核心任务               |
| -------- | ------------------ |
| Stage 1  | 检查V1代码、数据和运行环境     |
| Stage 2  | 建立V2模块接口及候选方法注册体系  |
| Stage 3  | 接入V1已有方法和评价程序      |
| Stage 4  | 实施M2、M3的优先候选方法     |
| Stage 5  | 实施M4、M5的优先候选方法     |
| Stage 6  | 实施M1的新增几何处理方法      |
| Stage 7  | 完善M6工程信息转换及M7空间级计算 |
| Stage 8  | 开展各模块独立实验          |
| Stage 9  | 开展逐模块替换和相邻模块联合实验   |
| Stage 10 | 构建代表性完整计算流程        |
| Stage 11 | 完成工程性能仿真           |
| Stage 12 | 保存实验结果、必要定性图及实验报告  |

各阶段可以根据方法接入和资源情况灵活并行推进。

当前优先关注三个核心研究模块：

| 优先级 | 模块 | 研究重点          |
| --- | -- | ------------- |
| P0  | M2 | 不同缺失结构恢复机制    |
| P0  | M3 | 不同空间生成及联合重建机制 |
| P0  | M5 | 不同工程知识验证与推断机制 |
| P1  | M4 | 完整工程边界及关系计算   |
| P1  | M6 | 工程知识驱动的模型转换   |
| P2  | M1 | 几何处理方法增强      |
| P2  | M7 | 工程仿真能力扩展      |

# **20. V2 最终交付要求**

本次研究最终交付以下内容。

| 交付内容      | 具体要求                  |
| --------- | --------------------- |
| 1. V2实验平台 | 支持各模块独立执行、替换及组合       |
| 2. 候选方法库  | 论文方法、直接实现方法及实际实现状态    |
| 3. 模块代码   | 可运行的各模块候选方法           |
| 4. 模块实验结果 | 各方法的实际独立实验结果          |
| 5. 方法组合结果 | 逐模块替换、跨模块及完整流程实验      |
| 6. 中间计算结果 | 几何、空间、边界、知识及工程模型      |
| 7. 工程仿真结果 | 建筑级及空间级EnergyPlus计算结果 |
| 8. 必要定性图像 | 用于检查真实算法输出            |
| 9. 实验报告   | 完整客观记录V2实验事实及结果       |

本次 V2 的研究目标，是在现有数据和工程任务基础上，建立一个具有充分方法选择空间的实验体系，并通过真实实验获得不同计算机制的模块级及组合级结果。

根据实际数据、论文方法及计算环境，自主完成具体算法设计、数据适配、方法选择、参数配置及实验执行。

当前开始实际实施 V2 研究，优先完成模块化实验平台及 M2、M3、M5 的候选方法探索，并逐步推进其他模块和完整计算流程实验。

最终形成完整、可追溯、能够支持后续多轮研究迭代的 V2 实验成果。
