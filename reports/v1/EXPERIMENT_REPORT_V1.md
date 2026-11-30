# 工程知识约束的 DM–BIM–BEM 自动转换研究：V1.0 实验报告

记录时间：2026-11-30 01:41 CST。远程工作目录：`/mnt/sda/ubuntu/lkx/papers/paper_fur`。本机交付镜像：`E:\0-paper_projects\paper_fur`。

本报告记录已执行的代码、数据、仿真与定量结果，供下一轮方法迭代使用。研究背景参考 [arXiv 论文 v2](https://arxiv.org/html/2601.16813v2)，数据使用 [Jun Xiao 的 TransformationTestingDataset v1](https://doi.org/10.6084/m9.figshare.30693461.v1)。所有表格和结果图均由本目录的实际运行文件生成。

## 1. 完成范围与结果口径

- 下载并校验公开资源 120 个文件，59,702,610 字节；其中 100 个参数化案例、15 个其他建筑案例及 5 个辅助文件。
- 参数化数据按几何去重后得到 72 个建筑，完整几何基线覆盖全部建筑；核心缺陷实验采用 24 个建筑，生成 423 个缺陷模型，共 495 个输入模型。
- 完成 2,922 次转换、对比和消融运行。状态分布：`{'ok': 2851, 'failed': 71}`。成功指标在本文特指“输出至少一个有效空间”，完整 BEM 与仿真成功率另行统计。
- EnergyPlus 评价涉及 6 个预先按空间数量选取的测试建筑、99 个模型条件。统一设置参考模型完成 6/6，预测模型完成 87/87，作者原始 IDF 完成 2/6。
- 严格相同 IDF 字节、天气校验值及 EnergyPlus 版本允许复用仿真。44 个模型条件使用明确记录的缓存；`source_simulation_dir` 指向实际计算的原始输出。缓存命中不被当作一次新执行的求解器运行。
- 形成 19 张科研图，每张含 PNG、PDF、SVG；7 组主表及补充表；逐案例 JSON/CSV、空间几何、图谱、修复审计、IDF、全年逐时输出和原始仿真日志。

**软件版本口径：** 实验运行官方 MOOSAS 提交 `a933c6f84d421d2efcfe32ec4be6995c33034ffe`。它是 2026 年 11 月的开发快照；论文数据随附的 `MoosasPy.zip` 原样保存作版本追溯。本报告数值属于本次固定版本实验，不能直接视为原论文表格的精确复现。

安装时 setuptools-scm 自动改写了 `MoosasPy/_version.py` 的版本标记；功能代码保持上述固定提交，构建元信息差异保存在 `references/moosas_build_metadata.patch`。

## 2. 实验环境

| 项目 | 实际配置 |
| --- | --- |
| CPU | Intel Xeon Platinum 8352V，144 逻辑 CPU |
| 内存 | 503.5 GiB |
| GPU | 4 × NVIDIA RTX A6000；本实验以 CPU 几何计算和 EnergyPlus 为主 |
| 操作系统 | Linux-5.15.0-119-generic-x86_64-with-glibc2.35 |
| Python | 3.10.12，项目独立 `.venv` |
| 几何与优化 | Shapely 2.1.2、NumPy 2.2.6、SciPy 1.15.3 / HiGHS MILP |
| 图与结果 | NetworkX 3.4.2、RDFLib 7.6.0、pandas 2.3.3、Matplotlib 3.10.9 |
| 模拟器 | EnergyPlus 23.1.0，官方构建 87ed9199d4；下载包通过官方 SHA-256 校验 |
| 执行限制 | 转换 12 个进程、仿真最多 6 个进程，BLAS/OMP 单线程，nice=10 |

服务器由多个任务共享。运行时间是本次实际墙钟时间，包含首次导入 MOOSAS 的开销；不据此宣称专用机器吞吐量或理论复杂度。峰值 RSS 来自每次独立转换子进程。完整环境见 [`environment.json`](../../references/environment.json) 与 [`environment-lock.txt`](../../references/environment-lock.txt)。

## 3. 数据、真值与划分

公开参数化包实际包含 `in.geo`、`in.idf`、`nodes.json`、`edges.json`。`.geo` 是单表面建筑 B-rep 数据，保留不透明/透明属性、法向与三维顶点。参考 IDF 声明版本均为 23.1。参考空间由 IDF 的独立区域和地板几何读取，拓扑由参考空间的共享边界计算；原始节点和边文件也保留用于核查。

同一几何的重复命名案例合并成一组，保留 `aliases`。全部变体继承原建筑划分。分组由固定盐值和几何摘要确定，再在各划分内按空间数量等距抽取核心建筑，选择过程不读取算法表现。

| split | unique_buildings | core_buildings | min_zones | max_zones | total_zones | total_input_faces |
| --- | --- | --- | --- | --- | --- | --- |
| development | 44 | 6 | 4 | 35 | 1000 | 24352 |
| test | 15 | 12 | 8 | 33 | 318 | 7885 |
| validation | 13 | 6 | 17 | 36 | 294 | 6550 |

原始 `.geo` 标识符在输入阶段统一改为匿名表面编号。重建模块的函数入口只有观测几何及固定参数；参考 IDF、原始完整几何、缺陷标签均不作为修复输入。原始几何用于缺陷生成和评价，进入评价模块的时间点在推断完成之后。

### 3.1 缺陷设置

| 类型 | 级别 1 / 2 / 3 | 作用比例与操作 |
| --- | --- | --- |
| Boundary gaps | 0.10 / 0.30 / 0.60 m | 选取 20% 合格墙面，沿墙面切向对称缩短两端；极短墙限制为自身长度的 20% |
| Surface missing | 5% / 15% / 30% | 随机移除合格墙面，保留其他可见表面的独立证据 |
| Displacement | 0.10 / 0.30 / 0.60 m | 选取 20% 合格墙面，沿水平法向平移 |

分别针对外部围护墙和内部隔墙生成，固定种子 31；同一条件跨严重程度使用嵌套的表面选择。缺陷记录包含改变前后顶点、楼层、受影响表面数量和来源编号。不存在内部隔墙的建筑，其对应条件记录为不适用；不人为补造受损构件。第一版缺陷集中在墙面，尚未覆盖整块楼板缺失、旋转噪声、曲面构件或厚墙双表面。

全部位移级别处于 0.65 m 的固定吸附搜索范围内。这是当前基准的明确范围限制；范围之外的误差尚未作实测。

![Fig. 2](../../figures/v1/fig02_dataset_examples.png)

*Fig. 2. Three actual public parametric buildings, selected by space count.*



![Fig. 3](../../figures/v1/fig03_controlled_defects.png)

*Fig. 3. Grey: original geometry. Red: observed geometry after deterministic corruption; zooms use logged affected surfaces.*



## 4. 方法实现

### 4.1 官方基线与统一接口

| 方法 | 本次执行定义 |
| --- | --- |
| CCR-Raw | 官方 CCR 空间生成；关闭可选去重、冗余合并、重叠清理、三角化及水平/竖向墙面分割；保留流水线必需的分类、装配与拓扑阶段 |
| CCR-Full | 固定提交的默认 TransformOptions 与官方 CCR |
| BTG | 同一提交的官方 BTG；实际异常和失败原样计入结果 |
| VFG | 官方 VFG，固定 NumPy / Python 随机种子 31，代码默认 12 条视因数采样射线 |
| Geometry | 观测楼板坐标吸附 + 长度 ≤1.30 m 的候选短缝修复，然后执行 CCR-Full |
| Knowledge-Static | 与 Ours 共用几何证据及候选池，依据独立支持阈值接受候选，无联合闭合选择 |
| Ours-NoHost | 完整联合选择，将窗户宿主奖励权重设为 0 |
| Ours-V1 | 工程证据筛选、候选图构建、二进制闭合优化，再经 CCR-Full 输出空间和拓扑 |

CCR-Raw 是当前软件流程中的消融口径，并非从论文抽离的独立历史实现。官方 BTG 在该快照中对“楼板边界没有对应墙面”的情况抛出 `GeometryError`；其结果表示该固定实现的运行兼容性，不应外推为 BTG 方法本身在其他实现上的性能。

### 4.2 工程知识约束模块

1. **几何证据。** 从观测几何提取水平面、竖向面、楼层、平面轮廓与窗面。墙顶点吸附到相邻观测水平面的近邻坐标，最大搜索距离 0.65 m。
2. **候选生成。** 以楼板/顶板边界的未覆盖线段形成候选墙。候选须得到至少一种附加证据：建筑外轮廓支持、窗面宿主支持、短距离共线延续，或其他楼层的重复墙线支持。一般楼板分片缝不直接等同于墙。
3. **知识表达。** 记录 Building、Storey、Space、共享 Interface，以及 Wall、Slab、Window、宿主和几何来源。空间图以 BOT 概念组织；候选、置信支持和派生来源保存在 JSON 审计与 RDF/Turtle 示例中。
4. **联合优化。** 每个候选墙设二进制变量 x，每个受上下水平面支持的闭合区域设二进制变量 y；区域成立需其所有缺失边界被选择，即 y≤x。共享边界使用同一候选变量。

目标是最小化“补墙长度成本 + 弱证据成本 − 窗面宿主奖励 − 区域闭合奖励”。具体线性系数：长度 0.12、弱双面支持 2.0、宿主 0.8、闭合 1.4×区域面积平方根×双面支持。HiGHS 相对 MIP gap 为 0.001，时间限制 15 s；保存求解状态、目标值、候选、选择与闭合比例。

这是一版有限候选集合上的离散选择方法。候选闭合比例反映所建候选约束的满足程度，不能替代空间正确率；推断出的封闭区域仍需与独立真值比较。修复后继续使用官方 CCR、1LSB/2LSB 装配，使比较共享后续流程。

开发阶段使用一个 4 空间案例发现并修正了把楼板分片缝补成墙的问题；开发尝试保存在 `experiments/development_archive/`。正式测试开始前冻结了重建代码及参数，校验文件为 [`reconstruction_frozen_sha256.txt`](../../references/reconstruction_frozen_sha256.txt)。

![Fig. 1](../../figures/v1/fig01_framework.png)

*Fig. 1. Inference reads observed geometry only; reference information is isolated in evaluation.*



![Fig. 4](../../figures/v1/fig04_evidence_and_initial_spaces.png)

*Fig. 4. Observed geometry, candidate support audit, and the initial full-CCR reconstruction at the lowest storey.*



![Fig. 5](../../figures/v1/fig05_engineering_knowledge_graph.png)

*Fig. 5. BOT-aligned spatial subgraph; geometric element and aperture information is also retained in MOOSAS RDF and repair evidence.*



![Fig. 6](../../figures/v1/fig06_constraint_optimization.png)

*Fig. 6. Candidate support and binary optimization audit for the fixed representative test case.*



![Fig. 7](../../figures/v1/fig07_dm_bim_bem_example.png)

*Fig. 7. Recorded DM input, inferred spaces, and the shared-boundary network used by the EnergyPlus exporter.*



## 5. BEM 与 EnergyPlus 设置

统一模型由空间多边形挤出构建围护面，按邻接空间的水平/垂直交叠切分边界，并成对填写 `Outside Boundary Condition = Surface`。外部最低楼板为 Ground，其余外边界为 Outdoors。窗面由当前观测几何与重建墙面投影求交后挂接，裁剪边距为 5 mm；未挂接的窗面在审计中计数。重叠的空间体被明确拒绝导出。

参考与预测共用此导出器，参考空间几何来自作者 IDF。另一方面，作者 IDF 只添加输出请求后单独运行，保留其原有热工、系统与几何设置。两类参考结果分别命名 Ground-Truth 与 Native-Reference，年度误差主表采用前者进行统一条件比较。

统一参考的空间轮廓与楼层来自独立 IDF，窗面使用完整 DM 中的透明表面。本次缺陷仅改变不透明墙面，透明面在所有条件下保持不变；本版因此不评价窗尺寸或窗位置扰动造成的性能误差。

| 设置 | 数值 |
| --- | --- |
| 气象 | MOOSAS 随附北京南苑 TMYx，文件 SHA-256 固定；统一日历 2006 年 |
| 时间步长 | 每小时 6 步，输出完整 8,760 小时序列 |
| 墙 / 屋面 / 地板 / 内隔墙材料热阻 | 2.0 / 3.3 / 2.0 / 0.5 m²K/W，不含表面换热热阻 |
| 蓄热层 | 两层各 0.10 m 混凝土，导热率 1.4 W/mK，密度 2200 kg/m³，比热 900 J/kgK |
| 窗 U / SHGC | 2.7 W/m²K / 0.4 |
| 地温 | 全年固定 18°C，作为统一控制条件 |
| 供暖 / 制冷设定 | 20 / 26°C，HVACTemplate IdealLoads，容量不限，全天可用 |
| 渗透 | 0.3 次/h；机械新风关闭 |
| 照明 / 设备 / 人员 | 8 W/m² / 10 W/m² / 0.05 人/m²，人员活动 120 W/人 |
| 使用时刻 | 工作日 08:00–18:00，其余时段内部得热关闭 |

这些热工设置是统一的受控实验假设，不能视为实际建筑经校准的运行参数。供暖、制冷输出是**热需求**，不是实际 HVAC 购电或燃料消耗。电耗报告只包括本模型的照明和设备等实际电表输出，不将热需求直接加成实际设备能耗。

逐时模型误差和年度 EUI 均除以同一建筑的**参考面积**，避免以错误预测面积归一化掩盖空间丢失。完整设置见 [`thermal_v1.json`](../../configs/thermal_v1.json)。

## 6. 指标定义

| 指标 | 实际计算定义 |
| --- | --- |
| Space precision / recall / F1 | 空间三维挤出体 IoU，Hungarian 一对一最大 IoU 匹配，IoU≥0.5 判定匹配 |
| Adjacency F1 | 对齐后的无向空间邻接边，区分墙面与楼板共享关系 |
| 1LSB area F1 | 匹配空间的公共墙面及上下边界面积，2×公共面积/(预测边界面积+参考边界面积) |
| Shared 2LSB area F1 | 对齐空间对的共享边界面积加权 F1，限定为共享边界子集 |
| Aligned graph similarity | 1−固定几何匹配下节点和边的增删数/(两图节点数+边数)；不是精确最小 GED 求解 |
| 面积 / 体积 / 外围护误差 | 绝对总量差除以参考总量；外围护面积由空间完整表面积减去两倍共享面积得到 |
| 非空转换率 | 运行输出至少一个有效闭合空间的比例；不代表恢复全部建筑或仿真已成功 |
| 仿真成功 | EnergyPlus 返回 0、完成标记存在，且 SQL 提取到完整 8,760 小时输出 |
| 性能误差 | 年度及逐时 MAE、RMSE、R²；失败模型保留状态，不伪设为零能耗 |
| 时间 / 内存 | 每个独立转换子进程的实际流水线墙钟秒数与 peak RSS MiB |

方法间比较先对每栋建筑的缺陷条件求平均，再对建筑求平均；95% 区间采用 2,000 次建筑级 bootstrap。各缺陷版本和方法结果之间存在重复测量关系。能耗误差相关图仅作描述性展示，没有把同一建筑的多行结果当独立样本进行显著性检验。

完整 Entity F1、门构件识别、完整本体等价性、精确 GED、标准 IFC 边界合规性，以及真实 HVAC 系统能耗未在本版作为已验证指标。

## 7. Experiment 1：完整几何基础转换

全部 72 个去重建筑运行 CCR-Raw、CCR-Full、BTG、VFG。下面是完整输入下的实际结果。

| method | runs | successful_runs | space_f1 | adjacency_f1 | area_relative_error | pipeline_seconds |
| --- | --- | --- | --- | --- | --- | --- |
| BTG | 72 | 1 | 0.0139 | 0.0139 | 0.9861 | 3.3512 |
| CCR-Full | 72 | 72 | 0.9968 | 0.9915 | 0.0065 | 10.3043 |
| CCR-Raw | 72 | 72 | 0.9631 | 0.9263 | 0.0819 | 8.9485 |
| VFG | 72 | 72 | 0.9181 | 0.8311 | 0.0645 | 33.1432 |

所有官方 BTG 异常保留在失败记录中，不用其他算法结果填补。空间图、匹配、中间几何及成功清洁案例的 MOOSAS Turtle 文件位于逐案例实验目录。

## 8. Experiment 2：几何缺陷鲁棒性

核心 24 个建筑包含开发 6、验证 6、测试 12 个，正式方法比较使用测试划分。图中同时涵盖内外墙位置和三个严重程度；完整分组数值见 [`table04_robustness.csv`](../../results/v1/tables/table04_robustness.csv)。

![Fig. 12](../../figures/v1/fig12_defect_types.png)

*Fig. 12. Building-macro comparison for each defect family, averaging severity and location within buildings.*



![Fig. 13](../../figures/v1/fig13_robustness_curves.png)

*Fig. 13. Gaps/displacements: 0.10, 0.30, 0.60 m on 20% of eligible walls. Missing surfaces: 5%, 15%, 30% of eligible walls.*



## 9. Experiment 3：总体方法对比

| method | buildings | runs | space_f1 | adjacency_f1 | boundary_1lsb_area_f1 | shared_2lsb_area_f1 | area_relative_error | conversion_success |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CCR-Full | 12 | 207 | 0.7594 | 0.5224 | 0.7023 | 0.5371 | 0.3395 | 1.0000 |
| CCR-Raw | 12 | 207 | 0.7000 | 0.4401 | 0.6504 | 0.4680 | 0.3995 | 1.0000 |
| Geometry | 12 | 207 | 0.9129 | 0.8397 | 0.8955 | 0.8435 | 0.1201 | 1.0000 |
| Knowledge-Static | 12 | 207 | 0.8657 | 0.7424 | 0.8306 | 0.7736 | 0.0101 | 1.0000 |
| Ours-NoHost | 12 | 207 | 0.8658 | 0.7427 | 0.8307 | 0.7737 | 0.0102 | 1.0000 |
| Ours-V1 | 12 | 207 | 0.8658 | 0.7427 | 0.8307 | 0.7737 | 0.0102 | 1.0000 |

测试缺陷条件下，CCR-Full 的建筑宏平均空间 F1 为 0.7594，Geometry 为 0.9129，Ours-V1 为 0.8658。这些是本次固定方法的实际结果；不同缺陷家族和建筑上的差异可由逐案例表追溯。

![Fig. 8](../../figures/v1/fig08_space_reconstruction_comparison.png)

*Fig. 8. Fixed representative case. Unmatched predicted spaces are grey; scores are computed over all storeys.*



![Fig. 9](../../figures/v1/fig09_topology_reconstruction.png)

*Fig. 9. Spatial adjacency graphs from actual reference and reconstructed spaces; positions are geometric centroids with an elevation offset.*



![Fig. 10](../../figures/v1/fig10_spatial_knowledge_recovery.png)

*Fig. 10. Each dot is one held-out building averaged across its defect conditions; graph matching uses geometry, not source IDs.*



![Fig. 11](../../figures/v1/fig11_overall_performance.png)

*Fig. 11. Held-out defect experiments; 95% intervals from 2,000 building-level bootstrap draws. Failures remain in conversion and reconstruction denominators.*



## 10. Experiment 4：模块消融

| method | runs | space_f1 | adjacency_f1 | aligned_graph_similarity | area_relative_error | pipeline_seconds |
| --- | --- | --- | --- | --- | --- | --- |
| CCR-Full | 207 | 0.7594 | 0.5224 | 0.6307 | 0.3395 | 5.1883 |
| Geometry | 207 | 0.9129 | 0.8397 | 0.8727 | 0.1201 | 6.2850 |
| Knowledge-Static | 207 | 0.8657 | 0.7424 | 0.7903 | 0.0101 | 7.0915 |
| Ours-NoHost | 207 | 0.8658 | 0.7427 | 0.7905 | 0.0102 | 7.1802 |
| Ours-V1 | 207 | 0.8658 | 0.7427 | 0.7905 | 0.0102 | 7.1900 |

在 207 个测试建筑–缺陷配对条件中，Ours-V1 与 Knowledge-Static 的空间 F1 有 205 个一致，与 Ours-NoHost 有 207 个一致。相同结果也按原值报告。该计数仅表示当前基准中的指标一致程度，不能据此声称联合优化或宿主奖励获得了独立增益。

![Fig. 14](../../figures/v1/fig14_module_ablation.png)

*Fig. 14. Geometry: snapping and short-gap repair. Static: independently accepted supported candidates. NoHost: zero window-host reward in the joint objective.*



## 11. Experiment 5：年度建筑性能计算

仿真子集按测试建筑空间数量排序后等距选取 6 个建筑，不按重建准确率挑选。预测条件为完整几何、三级外墙缝隙、三级外墙缺失、三级外墙偏移，以及存在内隔墙时的三级内墙缺失；方法为 CCR-Full、Geometry、Ours-V1。

### 11.1 参考模型状态

| case_id | method | status | warnings | severe_errors | hours |
| --- | --- | --- | --- | --- | --- |
| 1196_26_63_131_358 | Ground-Truth | ok | 3 | 0 | 8760.0000 |
| 1196_26_63_131_358 | Native-Reference | failed | 4 | 12 | — |
| 2193_19_54_128_409 | Ground-Truth | ok | 3 | 0 | 8760.0000 |
| 2193_19_54_128_409 | Native-Reference | failed | 6 | 1 | — |
| 4260_25_94_147_519 | Ground-Truth | ok | 3 | 0 | 8760.0000 |
| 4260_25_94_147_519 | Native-Reference | failed | 4 | 8 | — |
| 5273_26_87_753_219 | Ground-Truth | ok | 3 | 0 | 8760.0000 |
| 5273_26_87_753_219 | Native-Reference | failed | 6 | 5 | — |
| 5914_33_53_142_380 | Ground-Truth | ok | 3 | 0 | 8760.0000 |
| 5914_33_53_142_380 | Native-Reference | ok | 29 | 0 | 8760.0000 |
| 7067_8_9_32_96 | Ground-Truth | ok | 2 | 0 | 8760.0000 |
| 7067_8_9_32_96 | Native-Reference | ok | 13 | 0 | 8760.0000 |

### 11.2 预测模型误差

| method | defect | location | planned | successful | heating_kwh_relative_error | cooling_kwh_relative_error |
| --- | --- | --- | --- | --- | --- | --- |
| CCR-Full | clean | none | 6 | 6 | 0.0071 | 0.0073 |
| CCR-Full | displacement | exterior | 6 | 6 | 0.3955 | 0.5782 |
| CCR-Full | gaps | exterior | 6 | 6 | 0.4722 | 0.6520 |
| CCR-Full | missing | exterior | 6 | 6 | 0.7898 | 0.8732 |
| CCR-Full | missing | interior | 5 | 5 | 0.0546 | 0.0879 |
| Geometry | clean | none | 6 | 6 | 0.0071 | 0.0073 |
| Geometry | displacement | exterior | 6 | 6 | 0.0071 | 0.0073 |
| Geometry | gaps | exterior | 6 | 6 | 0.0071 | 0.0073 |
| Geometry | missing | exterior | 6 | 6 | 0.7898 | 0.8732 |
| Geometry | missing | interior | 5 | 5 | 0.0546 | 0.0879 |
| Ours-V1 | clean | none | 6 | 6 | 0.0101 | 0.0048 |
| Ours-V1 | displacement | exterior | 6 | 6 | 0.0101 | 0.0048 |
| Ours-V1 | gaps | exterior | 6 | 6 | 0.0101 | 0.0048 |
| Ours-V1 | missing | exterior | 6 | 6 | 0.0067 | 0.0067 |
| Ours-V1 | missing | interior | 5 | 5 | 0.0121 | 0.0058 |

上表相对误差只统计可配对的成功全年结果，planned/successful 同时显示所有计划及成功数量。年度归一化数值的跨案例描述性 MAE、RMSE、R² 如下。

| method | quantity | paired_runs | mae_kwh_m2 | rmse_kwh_m2 | r2 |
| --- | --- | --- | --- | --- | --- |
| CCR-Full | heating_kwh | 29 | 14.3913 | 19.3831 | -7.6541 |
| CCR-Full | cooling_kwh | 29 | 26.3773 | 34.1293 | -6.0291 |
| Geometry | heating_kwh | 29 | 7.3035 | 15.2325 | -4.3446 |
| Geometry | cooling_kwh | 29 | 11.7757 | 24.5623 | -2.6407 |
| Ours-V1 | heating_kwh | 29 | 0.3910 | 0.5486 | 0.9931 |
| Ours-V1 | cooling_kwh | 29 | 0.2911 | 0.4770 | 0.9986 |

![Fig. 15](../../figures/v1/fig15_heating_fidelity.png)

*Fig. 15. Annual EnergyPlus ideal-load demand, normalized by the same reference floor area. Each point is one completed case/condition/method pair; failed simulations are reported separately.*



![Fig. 16](../../figures/v1/fig16_cooling_fidelity.png)

*Fig. 16. Annual EnergyPlus ideal-load demand, normalized by the same reference floor area. Each point is one completed case/condition/method pair; failed simulations are reported separately.*



![Fig. 17](../../figures/v1/fig17_energy_time_series.png)

*Fig. 17. Fixed lexicographically first simulated test building; severe exterior missing-surface condition. Curves are read from EnergyPlus SQL-derived hourly CSVs.*



## 12. Experiment 6：工程误差与性能误差关联

每个成功预测条目均保存空间 F1、邻接 F1、面积/体积/外边界误差，以及供暖、制冷逐时与年度误差。合并热需求误差定义为 (|预测供暖−参考供暖|+|预测制冷−参考制冷|)/(参考供暖+参考制冷)。

![Fig. 18](../../figures/v1/fig18_geometry_energy_association.png)

*Fig. 18. Descriptive association on successful paired runs. Repeated conditions from the same building are not independent; no significance claim is made.*



原始配对结果见 [`energy_case_metrics.csv`](../../results/v1/energy_case_metrics.csv)；月度数据见 [`energy_monthly.csv`](../../results/v1/energy_monthly.csv)。此图不对因果关系或跨数据分布泛化能力作结论。

## 13. Experiment 7：计算效率与规模

| method | runs | successful_runs | pipeline_seconds | peak_rss_mb |
| --- | --- | --- | --- | --- |
| BTG | 72 | 1 | 3.3512 | 98.1338 |
| CCR-Full | 72 | 72 | 10.3043 | 129.6064 |
| CCR-Raw | 72 | 72 | 8.9485 | 127.4265 |
| Geometry | 24 | 24 | 10.8313 | 129.6815 |
| Knowledge-Static | 24 | 24 | 11.3499 | 131.0947 |
| Ours-NoHost | 24 | 24 | 12.1090 | 134.4806 |
| Ours-V1 | 24 | 24 | 11.4946 | 134.4574 |
| VFG | 72 | 72 | 33.1432 | 126.5618 |

![Fig. 19](../../figures/v1/fig19_runtime_scalability.png)

*Fig. 19. Observed single-process wall times and peak resident memory on the shared server; this is an empirical scaling plot, not an asymptotic complexity claim.*



数据包含各方法几何修复、约束选择和 MOOSAS 转换时间。共同数据集覆盖 4–36 个参考空间；内存是每个独立子进程的峰值。能耗缓存命中记录 runtime_seconds=0，并给出原始求解耗时，不用于计算几何算法加速比。

## 14. 失败、警告与质量核查

### 14.1 转换失败

| method | status | runs |
| --- | --- | --- |
| BTG | failed | 71 |

### 14.2 仿真失败

| case_id | variant | method | status | first_cause |
| --- | --- | --- | --- | --- |
| 1196_26_63_131_358 | clean | Native-Reference | failed | FenestrationSurface:Detailed="APERTURE_B527191F 1", invalid blank Outside Boundary Condition Object |
| 2193_19_54_128_409 | clean | Native-Reference | failed | checkSubSurfAzTiltNorm: Outward facing angle of subsurface differs more than 90.0 degrees from base surface. |
| 4260_25_94_147_519 | clean | Native-Reference | failed | FenestrationSurface:Detailed="APERTURE_0221753B 1", invalid blank Outside Boundary Condition Object |
| 5273_26_87_753_219 | clean | Native-Reference | failed | checkSubSurfAzTiltNorm: Outward facing angle of subsurface differs more than 90.0 degrees from base surface. |

作者原始 IDF 的表面方向、窗面法向和楼板类别问题按原日志归档。统一导出器生成的参考模型与这些原始失败结果保持独立记录，不将修正后的模型标为作者原文件成功。

EnergyPlus 的湿空气函数出现过温度迭代范围警告。附加诊断运行保持同一热工模型，只增加温湿度输出：4 空间开发案例的逐时平均室温约 20–26°C，湿度约 2.25–82.30%，全年序列完整。诊断文件为 [`thermal_sanity_pilot.json`](../../results/v1/thermal_sanity_pilot.json)，覆盖范围仅为该开发案例；低湿度和原始警告仍保留为后续物理审查信息。

表中的 warnings 是 ERR 文件显式 Warning 消息块数，不包含汇总段中的重复发生次数；完整次数保留在原始 ERR 中。最终审计发现两条早期缓存记录指向中间缓存条目，已在逐跳验证 IDF 与逐时 CSV 的 SHA-256 一致后，直接关联到实际运行目录；修正未改变任何仿真数值，记录见 [`cache_provenance_normalization.json`](../../results/v1/cache_provenance_normalization.json)。

测试覆盖楼板分片缝不被误补为墙、长距离共线分片保护、缺失外墙的证据补全、独立编号的空间匹配、失败计入分母、共享边界双向配对和重叠空间导出拒绝。最终完整性核查见 [`audit.json`](../../results/v1/audit.json)。

## 15. 模块完成状态与当前边界

| 模块 | 交付与范围 |
| --- | --- |
| A 数据 | 公开资源校验、72 个唯一参数化模型、分组、真值、划分和逐案例统计 |
| B 基线 | 固定官方 CCR/VFG/BTG 接口；BTG 失败公开记录；空间与边界输出 |
| C 缺陷 | 三类墙面缺陷、三个级别、内外墙位置、固定种子与逐表面日志 |
| D 知识方法 | 可执行几何证据、候选支持、BOT 空间图、MILP 选择、修复与约束审计 |
| E 仿真 | EnergyPlus 23.1、统一设置参考、预测 BEM、作者原始 IDF 尝试、逐时/逐月/年度结果 |
| F 评价 | 七组实验，统一匹配与指标，按建筑统计、失败保留、独立测试划分 |
| G 图表 | 19 张图 × 3 格式、7 组主表、补充表与原始绘图数据 |
| H 归档 | 本报告、可执行脚本、环境版本、输入/代码校验、实验索引与原始日志 |

当前数据主要是正交、楼层清晰的参数化单表面模型。吸附借助保持完整的水平面坐标，缺陷集中在墙面。模型无需从任意扫描噪声或全缺失楼板中恢复建筑。候选中的跨层重复假设可能造成过度分割；独立规则、联合选择和宿主奖励在部分条件下得到相同结果。本版将这些情况记录为方法的实测边界，留待后续研究分析。

## 16. 资源索引与复现

| 内容 | 位置 |
| --- | --- |
| 用户研究任务 | `references/RESEARCH_BRIEF_V1.md` |
| 文献、数据元信息与来源许可 | `references/SOURCES.md`、`references/figshare_metadata.json` |
| 原始文件与校验清单 | `data/raw/figshare/`、`data/raw/download_manifest.json` |
| 数据划分、独立真值 | `data/processed/manifest.json`、`data/ground_truth/` |
| 缺陷几何与操作日志 | `data/corrupted/` |
| 模块代码 | `src/fur/` |
| 实验与热工配置 | `configs/experiment_v1.json`、`configs/thermal_v1.json` |
| 全部转换任务与逐案例结果 | `experiments/jobs_v1.json`、`experiments/v1/` |
| 元素级图谱示例 | `results/v1/graph_examples/`，JSON + RDF/Turtle |
| IDF、SQL、ERR、ESO、逐时结果 | `experiments/energy_v1/`；缓存结果通过 source_simulation_dir 追溯 |
| 定量结果与失败清单 | `results/v1/case_metrics.csv`、`results/v1/tables/` |
| 图片与原始绘图数据 | `figures/v1/`、`figures/v1/plot_data/` |
| 图表生成 | `scripts/summarize.py`、`scripts/figures.py` |
| 运行入口 | `scripts/bootstrap.sh`、`scripts/reproduce.sh` |

在已建立 SSH 代理转发的服务器上进入项目目录，运行 `bash scripts/bootstrap.sh` 安装依赖/恢复源数据，再运行 `bash scripts/reproduce.sh`。已有逐案例结果可续跑；另开独立版本目录可重算完整矩阵，避免覆盖已归档版本。

本机通过 `scripts/remote.ps1` 向约定远程目录执行命令。完整大体量原始输出保留在远程项目及交付归档中；本机报告、图表、表格和源代码可直接查看。
