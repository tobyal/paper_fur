# 工程知识约束的 DM–BIM–BEM 自动转换研究：V2 实验报告

生成时间：2026-11-30T13:02:17+08:00（Asia/Shanghai）。状态：计划内实验已执行完毕；失败与部分实现保留。

本轮建立 M1–M7 模块接口，在 V1 的 24 个核心建筑上执行多种计算机制的替换、联合与完整流程实验。正式几何矩阵实际记录 **3610** 个条件，状态分布为 **{'ok': 3537, 'failed': 73}**。统一热工完整流程计划 161 个条件，当前记录 161 个，其中实际全年仿真成功 **121** 个，完成建筑与分区误差比较 **121** 个。所有数字由保存结果生成；模型条件、建筑数量、唯一底层计算和成功仿真数量不混用。

V2 是机制探索平台，没有定义或宣称一个统一优胜的 “Ours V2”。本报告记录实际方法及结果，不把论文启发的适配代码写成完整论文复现，也不把未运行的候选方法列为成功实验。V1 的代码、数据、结果与完整归档独立保留。

## 1. 实验环境、数据及评价协议

工作目录为 `ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur`，本机镜像为 `E:\0-paper_projects\paper_fur`。服务器 Ubuntu 22.04.5、GLIBC 2.35、144 个逻辑 CPU、约 503 GB 内存、4 张 RTX A6000。几何与模拟使用独立 `.venv_v2`，学习推理使用 `.venv_dl_v2`，GPU 推理限定 GPU 1；CPU 数值库每进程单线程。共享服务器负载、启动和缓存等待都会影响运行时间。

Python 3.10；几何环境 NumPy 2.2.6 / SciPy 1.15.3 / Shapely 2.1.2 / pySHACL 0.30.1；学习环境 PyTorch 2.1.0+cu121 / NumPy 1.26.4 / MMDetection 3.3.0 / MMCV 2.1.0。ULTRA 使用原始 RSPMM 扩展，CUDA 12.4 本地编译；CAGE/PolyRoom 使用上游 PyTorch 可变形注意力参考前向在 CUDA 上执行。完整版本以 `references/v2/` 的环境锁文件、来源版本和执行审计为准。

V1 保留 72 个唯一建筑、495 个输入（72 clean、423 缺陷），V2 采用其中 24 个核心建筑：development 6、validation 6、test 12。划分按建筑隔离，同一建筑的全部缺陷条件保留在同一划分。V1 test 曾被检查，因此本文的 test 表均指**历史测试集上的探索性对照**，不能解释为新的未见测试集泛化估计。原作者 IDF 提供空间和邻接参考；缺陷模型由固定随机种子生成。推理模块只读取观测模型；参考数据在独立评价层加载。

M1 对 clean、gap、displacement 的选定严重度进行替换；M2 对 clean 和全部 missing 严重度进行替换；M3/联合方法使用 clean 与内外墙 missing L3。学习模型与额外原始输入对照均使用相同的 71 个条件（24 clean，47 个缺墙条件；一个内墙缺失条件不适用）。参数与代码在开发/验证后冻结，历史矩阵及学习矩阵对应 `configs/v2/frozen_protocol.json`。保留开发阶段的代码版本记录，不将早期试运行算入正式矩阵。

几何指标先在同一建筑内平均条件，再跨建筑平均；表中 `effective_space_f1`、`effective_adjacency_f1` 对执行失败记 0，其余几何误差在有输出的条件上计算。空间采用体积 IoU≥0.5 的一对一匹配；墙体覆盖按 3 cm 容差计算。missing-wall recall、new-wall precision 与误补面积同时报告，不能只看空间 F1。时间是实际运行记录，受缓存和共享负载影响，不作算法速度排名。

能耗为 EnergyPlus 23.1 真实全年理想供暖/制冷热需求，8760 个小时；不等于 HVAC 用电或燃料。预测分区与参考分区同时采用 Hungarian 一对一匹配和重叠体积权重 crosswalk。后者守恒分配预测能量，并保留未映射能量；不是拆分房间后的物理重仿真。峰值是小时平均热负荷。

统一热工配置：

```json
{
  "version": "23.1",
  "weather": "third_party/moosas/MoosasPy/db/CHN_BJ_Beijing-Nanyuan.AP.545120_TMYx.epw",
  "timestep_per_hour": 6,
  "wall_resistance_m2K_W": 2.0,
  "roof_resistance_m2K_W": 3.3,
  "floor_resistance_m2K_W": 2.0,
  "interior_resistance_m2K_W": 0.5,
  "window_U_W_m2K": 2.7,
  "window_SHGC": 0.4,
  "heating_setpoint_C": 20,
  "cooling_setpoint_C": 26,
  "infiltration_ach": 0.3,
  "lights_W_m2": 8,
  "equipment_W_m2": 10,
  "people_per_m2": 0.05,
  "activity_W_person": 120,
  "occupancy": "Weekdays 08:00-18:00, weekends off",
  "hvac": "Always available, unlimited ideal loads, no mechanical outdoor-air flow",
  "solar_distribution": "FullExterior",
  "year": 2006,
  "opaque_mass": "two 0.10 m concrete layers, k=1.4 W/mK, rho=2200 kg/m3, cp=900 J/kgK",
  "ground_temperature_C": 18.0,
  "window_clip_margin_m": 0.005,
  "interpretation": "Heating/cooling are thermal demands, not HVAC electricity or fuel use."
}
```

### 1.1 实际矩阵

| experiment_id | planned | completed | status_counts |
| --- | --- | --- | --- |
| development | 1656 | 1656 | {'ok': 1618, 'failed': 38} |
| historical | 1599 | 1599 | {'ok': 1564, 'failed': 35} |
| learning_benchmark | 142 | 142 | {'ok': 142} |
| raw_m3_benchmark | 213 | 213 | {'ok': 213} |

以上包含共享阶段缓存的逻辑实验条件，不能全部理解为独立重新运行底层算法。原始阶段输出、首次计算耗时与 cache_hit 均保留。能耗执行在已有子作业完成后从 4 路恢复为 12 路并发，未修改算法和参数；恢复前后日志分别保留，恢复后的批次计时不是整个实验的总墙钟时间。

## 2. 候选方法与实际实现

各模块可独立调用，也可由 `configs/v2/pipelines.json` 组合。接口、参数、软件修补和复现命令见 [方法与复现说明](METHODS_AND_REPRODUCIBILITY.md)。下表概括实际计算机制，完整登记见 [method_registry.json](../../references/v2/method_registry.json)。

| method_id | implementation_type | mechanism | limitations | implementation_status |
| --- | --- | --- | --- | --- |
| m1.identity | Direct implementation | No coordinate modification |  | implemented |
| m1.snap | V1 adapter | V1 observed slab-coordinate snapping |  | implemented |
| m1.adaptive | Direct implementation | Median wall-length-dependent tolerance |  | implemented |
| m1.regularize | Direct implementation | Global length-weighted parallel-plane consensus followed by endpoint constraints | Axis-aligned/near-Manhattan constraints; not a reproduction of a full point-cloud paper | implemented |
| m1.moosas_cleanse | Official module adapter | Official transform interrupted at space-generation callback after cleansing |  | implemented |
| m2.none | V1 adapter | V1 recovery with coordinate snapping disabled; M1 handles it separately |  | implemented |
| m2.short_gap | V1 adapter | V1 recovery with coordinate snapping disabled; M1 handles it separately |  | implemented |
| m2.v1_static | V1 adapter | V1 recovery with coordinate snapping disabled; M1 handles it separately |  | implemented |
| m2.v1_milp | V1 adapter | V1 recovery with coordinate snapping disabled; M1 handles it separately |  | implemented |
| m2.exterior | Direct implementation | Recover unsupported footprint-outline segments | Cannot infer an entirely unsupported interior wall | implemented |
| m2.conservative | Direct implementation | Exterior recovery plus short collinear gaps | Interior prior limited to facing existing endpoints | implemented |
| m2.gestalt | Mechanism-inspired adaptation | Closure/proximity: outline completion and orphan endpoint extension | Abstract/metadata verified; full publisher text inaccessible. Not full paper reproduction. | implemented |
| m2.kinetic | Mechanism adaptation | Ordered wall extension events plus support/degree graph pruning | KELSE full text checked. Uses B-rep evidence, not scanner semantic segmentation, original point support or the original full optimization. | implemented |
| m2.factor_graph | Direct constraint adaptation | Damped min-sum inference on binary wall variables and high-order closure factors | Joint M2/M5 mechanism; not the paper learned FGNN or its trained layout generator | implemented |
| m3.ccr | Official module adapter | Official space generation and assembly; topology evaluated separately | Current upstream snapshot differs from historical paper archive | implemented |
| m3.ccr_raw | Official module adapter | Official space generation and assembly; topology evaluated separately | Current upstream snapshot differs from historical paper archive | implemented |
| m3.btg | Official module adapter | Official space generation and assembly; topology evaluated separately | Current upstream snapshot differs from historical paper archive | implemented |
| m3.vfg | Official module adapter | Official space generation and assembly; topology evaluated separately | Current upstream snapshot differs from historical paper archive | implemented |
| m3.polygonize | Direct implementation | Closed cycles of noded observed walls | B-rep adaptation; not a complete reproduction of any cited scan/semantic segmentation pipeline | implemented |
| m3.cell | Direct implementation | Planar arrangement and graph merging across unsupported boundaries | B-rep adaptation; not a complete reproduction of any cited scan/semantic segmentation pipeline | implemented |
| m3.watershed | Direct implementation | Occupancy distance-transform markers and watershed regions | B-rep adaptation; not a complete reproduction of any cited scan/semantic segmentation pipeline | implemented |
| m3.cage | Official pretrained inference adapter | Official ResNet50 weights, edge decoder and published polygon postprocessing | Synthetic surface density domain shift. Complete active model tensors loaded; unused checkpoint linesegs_embed head recorded. Upstream PyTorch attention reference used on CUDA. | implemented |
| m3.polyroom | Official pretrained inference adapter | Supplied Mask2Former initialization, uniform query sampling and PolyRoom pretrained refinement | Official input helper CPU/CUDA mismatch fixed in isolated copy. This uses the supplied Mask2Former weights, while README also describes a Mask R-CNN option. | implemented |
| m4.v1 | V1 adapter | Exact polygon intersection and height overlap |  | implemented |
| m4.projection | Direct implementation | Split explicit patches at adjacent space intersections and pair matching sides |  | implemented |
| m4.grc | Direct implementation | STRtree screening and tolerant plan/height relation classification | Conceptual inspiration only; not the original IFC/CAD GRC implementation. Explicit patch geometry is shared with projection builder. | implemented |
| m4.native | Official output adapter | Extract shared native elements, owning spaces and geometry from official TTL | Native relations retained; explicit BEM patches use common geometric builder and are separately labeled | implemented |
| m5.shacl | Standard engine / direct shapes | pySHACL type/cardinality constraints, paired geometry and retained-assignment consistency | Retained M4 assignment consistency is not independent missing-link inference. Geometry-only relation checking is reported separately. | implemented |
| m5.shacl_repair | Direct implementation | Rebuild constraints and missing relations from retained geometric evidence | No learned feedback; cannot invent lost walls or rooms without evidence | implemented |
| m5.ultra | Official pretrained inference | ultra_3g zero-shot typed-tail ranking; original message passing | No fine-tuning, numeric geometry or hidden/inverse target edges. Building-disjoint evaluation; domain transfer may be poor. | implemented |
| m5.geometric_relations | Direct implementation | Host plane/overlap/orientation, storey elevation and adjacent polygon geometry | Reference-space conditional upper bound in isolated KG experiment; not graph-only inference | implemented |
| m6.direct | V1 adapter | Uniform thermal export from spaces and observed glazing |  | implemented |
| m6.kg | Direct implementation | Final IDF consumes KG boundary vertices, bounds, pairedWith and hostedBy | V1 thermal template reused; all its geometric surfaces are discarded before authoritative KG geometry is inserted | implemented |
| m6.native | Official implementation | Official TTL roundtrip and native IDF export in isolated process | Current snapshot exports EnergyPlus 26.1; raw native operating assumptions differ from uniform 23.1 comparison | implemented |
| m6.legacy_native | Archived official implementation | Paper-package CCR/BTG, native TTL reload and native 23.1 IDF | Only Linux path and local engine path compatibility adapted; original archived source preserved | implemented |
| m6.ifc_bim2sim | Interchange / prerequisite probe | IFC4 spaces and corresponding second-level boundary surfaces validated with IfcOpenShell | PythonOCC unavailable; materials, operational data and window opening IFC objects not completed. No bim2sim energy result claimed. | partial |
| m7.energyplus | Official engine / V2 output adapter | Actual annual 8760-hour simulations; exact IDF/weather/engine cache; building and zone SQL outputs | Hourly peaks are hourly mean thermal loads. Overlap crosswalk is accounting, not re-simulation of divided zones. | implemented |

CAGE、PolyRoom、ULTRA 均执行官方预训练权重，未用本研究数据训练。CAGE 检查全部活跃权重均成功加载，另有 6 个上游未使用 `linesegs_embed` 键；不能称为严格全键加载。PolyRoom 使用发布的 Mask2Former 初始化权重与后续 PolyRoom 权重；输入辅助函数的 CPU/CUDA 混用在隔离副本中修复。逐文件适配补丁与权重 SHA-256 留存。

学习模型输入为观测 B-rep 面按面积抽样得到的每层点密度图，每层预算 250,000 点、256×256 像素、每轴边界扩展 10%，没有真实扫描可见性过程。官方发布的归一化与后处理阈值保留；世界坐标回投不使用参考空间补房、裁剪或吸附。这一输入分布与模型训练数据不同。每层最多 20 个房间查询也限制其适用范围。

Gestalt 方法仅借鉴可获取摘要中的闭合/邻近机制；KELSE 阅读全文后适配线段事件传播与图剪枝，没有复现完整扫描语义分割和原始点支持优化；factor_graph 是二元墙变量的阻尼 min-sum 与闭合高阶因子，不是原论文训练的 FGNN。GRC 是自主空间关系检查实现，不能称为原论文工具的源码复现。

## 3. 模块级实验结果

### 3.1 M1 Geometry Processing Results

下表为历史 test 的 gap/displacement 条件。空间生成保持 CCR，M2 保持 none；coordinate snapping、尺度自适应容差、全局平行面规整与上游 cleansing 分别执行。近 Manhattan 先验不适用于任意倾斜建筑。

| m1 | jobs | successes | buildings | effective_space_f1 | effective_adjacency_f1 | boundary_1lsb_area_f1 | shared_2lsb_area_f1 | wall_surface_f1 | wall_distance_mean_m | wall_direction_error_deg | connected_endpoint_fraction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| adaptive | 92 | 92 | 12 | 0.9824 | 0.9629 | 0.9741 | 0.9605 | 0.9940 | 0.0030 | 0.2169 | 0.9918 |
| identity | 92 | 92 | 12 | 0.7669 | 0.5176 | 0.7039 | 0.5306 | 0.9429 | 0.0151 | 0.2169 | 0.8450 |
| moosas_cleanse | 92 | 92 | 12 | 0.7659 | 0.5166 | 0.7036 | 0.5301 | 0.9307 | 0.0142 | 0.3322 | 0.7291 |
| regularize | 92 | 92 | 12 | 0.9960 | 0.9907 | 0.9921 | 0.9870 | 0.9998 | 0.0001 | 0.2169 | 0.9990 |
| snap | 92 | 92 | 12 | 0.9962 | 0.9913 | 0.9932 | 0.9890 | 1.0000 | 0.0000 | 0.2169 | 0.9992 |

### 3.2 M2 Structural Recovery Results

M1 固定 snap，M3 固定 CCR。下表区分外墙与内墙缺失；exterior 从仍可观测的水平面轮廓恢复外包络，不能据此声称可恢复完全没有证据的内部隔墙。

| m2 | location | jobs | successes | buildings | effective_space_f1 | effective_adjacency_f1 | boundary_1lsb_area_f1 | shared_2lsb_area_f1 | missing_wall_recall | new_wall_precision | false_added_wall_area_m2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| conservative | exterior | 36 | 36 | 12 | 0.9914 | 0.9730 | 0.9886 | 0.9784 | 0.9949 | 0.9603 | 44.8335 |
| conservative | interior | 33 | 33 | 11 | 0.8710 | 0.6891 | 0.8869 | 0.8100 | 0.0677 | 0.6095 | 48.9093 |
| exterior | exterior | 36 | 36 | 12 | 0.9914 | 0.9730 | 0.9886 | 0.9784 | 0.9949 | 0.9603 | 44.8335 |
| exterior | interior | 33 | 33 | 11 | 0.8710 | 0.6891 | 0.8869 | 0.8100 | 0.0677 | 0.6095 | 48.9093 |
| factor_graph | exterior | 36 | 36 | 12 | 0.8760 | 0.7567 | 0.8337 | 0.7765 | 0.9824 | 0.7002 | 496.2825 |
| factor_graph | interior | 33 | 33 | 11 | 0.8589 | 0.7270 | 0.8159 | 0.7542 | 1.0000 | 0.4068 | 552.3832 |
| gestalt | exterior | 36 | 36 | 12 | 0.9906 | 0.9710 | 0.9875 | 0.9758 | 0.9949 | 0.9599 | 45.7260 |
| gestalt | interior | 33 | 33 | 11 | 0.8697 | 0.6864 | 0.8829 | 0.8038 | 0.0697 | 0.6087 | 54.7511 |
| kinetic | exterior | 36 | 36 | 12 | 0.6505 | 0.4024 | 0.5406 | 0.3291 | 0.0054 | 0.8347 | 4.8775 |
| kinetic | interior | 33 | 33 | 11 | 0.8663 | 0.6885 | 0.8817 | 0.8012 | 0.0020 | 0.5021 | 5.8418 |
| none | exterior | 36 | 36 | 12 | 0.6477 | 0.4015 | 0.5384 | 0.3284 | 0.0000 | — | 0.0000 |
| none | interior | 33 | 33 | 11 | 0.8677 | 0.6918 | 0.8859 | 0.8080 | 0.0000 | — | 0.0000 |
| short_gap | exterior | 36 | 36 | 12 | 0.6477 | 0.4015 | 0.5384 | 0.3284 | 0.0000 | — | 0.0000 |
| short_gap | interior | 33 | 33 | 11 | 0.8677 | 0.6918 | 0.8859 | 0.8080 | 0.0000 | — | 0.0000 |
| v1_milp | exterior | 36 | 36 | 12 | 0.8699 | 0.7484 | 0.8344 | 0.7785 | 0.9994 | 0.7049 | 492.6900 |
| v1_milp | interior | 33 | 33 | 11 | 0.8515 | 0.7155 | 0.8142 | 0.7514 | 1.0000 | 0.4002 | 560.9700 |
| v1_static | exterior | 36 | 36 | 12 | 0.8690 | 0.7470 | 0.8341 | 0.7778 | 1.0000 | 0.6967 | 530.1990 |
| v1_static | interior | 33 | 33 | 11 | 0.8515 | 0.7155 | 0.8142 | 0.7514 | 1.0000 | 0.3898 | 614.6321 |

验证集的选择依据另列如下，后续保留多种机制而非按 test 结果只留下最优项。

| m2 | location | jobs | effective_space_f1 | missing_wall_recall | false_added_wall_area_m2 |
| --- | --- | --- | --- | --- | --- |
| conservative | exterior | 18 | 0.9887 | 0.9929 | 329.9940 |
| conservative | interior | 18 | 0.8893 | 0.0514 | 329.9940 |
| exterior | exterior | 18 | 0.9887 | 0.9929 | 329.9940 |
| exterior | interior | 18 | 0.8893 | 0.0514 | 329.9940 |
| factor_graph | exterior | 18 | 0.8558 | 0.9327 | 627.6270 |
| factor_graph | interior | 18 | 0.8395 | 1.0000 | 713.1960 |
| gestalt | exterior | 18 | 0.9806 | 0.9929 | 346.0590 |
| gestalt | interior | 18 | 0.8926 | 0.0585 | 337.1340 |
| kinetic | exterior | 18 | 0.7083 | 0.0044 | 22.0425 |
| kinetic | interior | 18 | 0.8996 | 0.0070 | 7.1400 |
| none | exterior | 18 | 0.7004 | 0.0000 | 0.0000 |
| none | interior | 18 | 0.8960 | 0.0000 | 0.0000 |
| short_gap | exterior | 18 | 0.7004 | 0.0000 | 0.0000 |
| short_gap | interior | 18 | 0.8960 | 0.0000 | 0.0000 |
| v1_milp | exterior | 18 | 0.8559 | 1.0000 | 797.2455 |
| v1_milp | interior | 18 | 0.8396 | 1.0000 | 844.6545 |
| v1_static | exterior | 18 | 0.8589 | 1.0000 | 823.2870 |
| v1_static | interior | 18 | 0.8432 | 1.0000 | 859.0185 |

![外墙恢复与学习方法真实输出](../../figures/v2/exterior_recovery.png)

图 1：固定开发案例 4205 的外墙 L3 缺失，一层切片；标题 F1 为整栋建筑。该例用于检查机制，不代表总体平均。

![内部隔墙恢复失败诊断](../../figures/v2/interior_failure.png)

图 2：开发/验证池中 factor_graph 在内墙 L3 条件下最低空间 F1 的诊断案例（事后选择规则已记录）。同一建筑的空间数增加不保证拓扑正确；各楼层并非都在切片中显示。

### 3.3 M3 Spatial Reconstruction Results

先报告统一 snap+short_gap 前处理后的几何替换结果。CCR baseline 的数据也可在 M2 short_gap 中定位；下表列出直接 CCR raw（只运行空间生成）、当前 BTG/VFG、polygonize、cell、watershed。

| m3 | jobs | successes | buildings | effective_space_f1 | effective_adjacency_f1 | boundary_1lsb_area_f1 | shared_2lsb_area_f1 | area_relative_error | volume_relative_error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| btg | 35 | 1 | 12 | 0.0417 | 0.0417 | 1.0000 | 1.0000 | 0.0000 | 0.0000 |
| ccr_raw | 35 | 35 | 12 | 0.6941 | 0.5077 | 0.6655 | 0.5594 | 0.3489 | 0.3489 |
| cell | 35 | 35 | 12 | 0.9357 | 0.8566 | 0.9391 | 0.9032 | 0.0078 | 0.0078 |
| polygonize | 35 | 35 | 12 | 0.7195 | 0.5468 | 0.6860 | 0.5872 | 0.3147 | 0.3147 |
| vfg | 35 | 34 | 12 | 0.6249 | 0.4299 | 0.6310 | 0.5161 | 0.3261 | 0.3261 |
| watershed | 35 | 35 | 12 | 0.0559 | 0.0341 | 0.0882 | 0.1164 | 0.1034 | 0.1034 |

再报告**相同原始输入**、identity+none 条件下的 CCR、polygonize、cell、CAGE、PolyRoom，避免将修复后几何方法直接当作学习模型的同输入对照。`none` location 对应 clean。

| m3 | location | jobs | successes | buildings | effective_space_f1 | effective_adjacency_f1 | boundary_1lsb_area_f1 | shared_2lsb_area_f1 | area_relative_error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cage | exterior | 12 | 12 | 12 | 0.6404 | 0.1549 | 0.4643 | 0.1857 | 0.1851 |
| cage | interior | 11 | 11 | 11 | 0.5772 | 0.0632 | 0.4319 | 0.0925 | 0.2097 |
| cage | none | 12 | 12 | 12 | 0.7043 | 0.1149 | 0.4919 | 0.1275 | 0.1340 |
| ccr | exterior | 12 | 12 | 12 | 0.3920 | 0.0999 | 0.2666 | 0.0850 | 0.8478 |
| ccr | interior | 11 | 11 | 11 | 0.7836 | 0.5506 | 0.8140 | 0.6986 | 0.0540 |
| ccr | none | 12 | 12 | 12 | 0.9973 | 0.9939 | 0.9944 | 0.9892 | 0.0104 |
| cell | exterior | 12 | 12 | 12 | 0.9902 | 0.9707 | 0.9879 | 0.9728 | 0.0078 |
| cell | interior | 11 | 11 | 11 | 0.8047 | 0.5743 | 0.8211 | 0.7178 | 0.0086 |
| cell | none | 12 | 12 | 12 | 0.9958 | 0.9894 | 0.9933 | 0.9850 | 0.0078 |
| polygonize | exterior | 12 | 12 | 12 | 0.3920 | 0.0999 | 0.2666 | 0.0850 | 0.8478 |
| polygonize | interior | 11 | 11 | 11 | 0.7836 | 0.5506 | 0.8140 | 0.7014 | 0.0540 |
| polygonize | none | 12 | 12 | 12 | 0.9973 | 0.9939 | 0.9944 | 0.9901 | 0.0104 |
| polyroom | exterior | 12 | 12 | 12 | 0.6215 | 0.1386 | 0.4912 | 0.1931 | 0.2181 |
| polyroom | interior | 11 | 11 | 11 | 0.5042 | 0.0509 | 0.4281 | 0.1021 | 0.2527 |
| polyroom | none | 12 | 12 | 12 | 0.6270 | 0.1398 | 0.5019 | 0.1926 | 0.2077 |

![学习输入与预测](../../figures/v2/density_and_learning.png)

图 3：真实密度图与官方预训练模型的像素预测。房间合并、相邻多边形不共边或重叠可能继续导致边界构建失败；模型推理成功并不保证可模拟。

### 3.4 M4 Engineering Topology Results

v1/projection/grc 使用独立参考空间作条件输入，用于隔离关系模块；native 读取官方 CCR 输出的 TTL 和共享 element，输入范围不同。所有 BEM 明确边界 patch 使用共同的投影分割与配对构造，因此不能把这些 patch 的指标差异归功于一个独立 native/GRC patch 算法。

| method | input_scope | cases | adjacency_f1 | boundary_1lsb_area_f1 | shared_2lsb_area_f1 | hosted_glazing_faces | unhosted_glazing_faces |
| --- | --- | --- | --- | --- | --- | --- | --- |
| grc | reference spaces | 24 | 1.0000 | 1.0000 | 1.0000 | 350.7083 | 1.1250 |
| native | official CCR-predicted spaces | 24 | 0.9964 | 0.9965 | 0.9886 | 351.5000 | 0.3333 |
| projection | reference spaces | 24 | 1.0000 | 1.0000 | 0.9981 | 350.7083 | 1.1250 |
| v1 | reference spaces | 24 | 1.0000 | 1.0000 | 1.0000 | 350.7083 | 1.1250 |

![边界与窗口宿主](../../figures/v2/boundary_and_hosts.png)

图 4：保存的三维边界 patch 与窗口宿主关系。一层切片中橙色是成对内部边界、蓝色是外/地面边界、绿色是窗口。

### 3.5 M5 Knowledge Representation and Reasoning Results

模块隔离实验在 24 栋建筑中遮蔽 adjacentZone、inStorey、hostedBy 的约 20% 关系，每类最多 24 条。邻接的反向边和确定性 paired-boundary 别名同时移除。ULTRA 只使用类型及可见图边，参考目标仅用于评价；全部候选原始分数留存。MRR/Hits 使用 filtered 排名，同分取平均名次；top-1 精确预测采用确定性字典序打破同分。下表为建筑宏平均，查询数另列。

geometric_conditional 基线使用保留的参考空间几何，是模块条件上界；它与 graph-only ULTRA 的信息条件不同，不能解释为同信息量模型优劣。墙面/窗口宿主真值由 clean B-rep 与参考空间构造，并非独立人工标注。

| method | relation | buildings | queries | mrr | hits1 | hits10 | f1_top1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| geometry_conditional | adjacentZone | 12 | 72 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| geometry_conditional | hostedBy | 12 | 283 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| geometry_conditional | inStorey | 12 | 53 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| observed_relation_degree | adjacentZone | 12 | 72 | 0.1498 | 0.0452 | 0.4359 | 0.0452 |
| observed_relation_degree | hostedBy | 12 | 283 | 0.0312 | 0.0000 | 0.0556 | 0.0035 |
| observed_relation_degree | inStorey | 12 | 53 | 0.2412 | 0.0208 | 1.0000 | 0.0375 |
| ultra | adjacentZone | 12 | 72 | 0.2935 | 0.1109 | 0.8182 | 0.1109 |
| ultra | hostedBy | 12 | 283 | 0.0341 | 0.0035 | 0.0556 | 0.0035 |
| ultra | inStorey | 12 | 53 | 0.5243 | 0.2964 | 1.0000 | 0.2964 |

共建立 826 条遮蔽查询，另注入 677 条类型正确但目标错误的宿主/楼层关系。仅类型/基数 SHACL 检出 0 条；基于保留 M4 赋值的一致性检查检出 677 条。另行执行、不读取存储 host/zone 目标 ID 的几何检查得到 TP=677、FP=0、FN=0，clean graph 误报 0 条。

这些错误是随机选择的类型相容目标，并非近邻歧义或对抗性错误；几何检查的高分只说明该条件测试通过，不证明一般知识推理能力。`shacl_repair` 的作用是从保留几何重建关系；集成测试删除宿主边后，导出会阻塞，反馈恢复边后 IDF 与原始一致，证明 KG 被实际消费。

![ULTRA宿主关系错误](../../figures/v2/ultra_host_example.png)

图 5：固定案例的首条错误宿主查询，展示实际模型分数和参考目标排名。分数不是概率。

### 3.6 M6 Information Transformation Results

direct 使用空间与观测窗生成统一模型；kg 的最终几何明确读取 KG `Boundary.vertices`、`bounds`、`pairedWith`、`hostedBy`，热工模板中的原几何会被移除。缺失宿主或非互反配对被拒绝。两者的字节一致性和关系删除/修复检查保存在 integration_checks.json。

当前官方 MOOSAS 的 native TTL→IDF 最初在共用进程触发 eppy IDDAlreadySetError，错误记录保留；随后使用隔离进程执行，已记录 24 个独立结果。当前输出为 **EnergyPlus 26.1 IDF**，本轮统一引擎为 23.1，未把它们当作 23.1 仿真，也未声称已执行 26.1 能耗。

历史论文包另外选取每个划分参考分区数最小/最大的 6 栋 clean 建筑，运行原始 CCR/BTG。只适配 Linux 路径及本地 23.1 引擎位置，原始归档不改动。历史 BTG 能执行，与当前快照 BTG 的失败必须分开记录。历史重建、KG roundtrip 与 native IDF 的实际结果如下。

| case_id | method | reconstruction | space_f1 | predicted_spaces | native_export |
| --- | --- | --- | --- | --- | --- |
| 1082_33_71_166_497 | CCR | ok | 1.0000 | 33 | exported_after_KG_roundtrip |
| 4205_4_24_34_118 | CCR | ok | 1.0000 | 4 | exported_after_KG_roundtrip |
| 5497_36_52_169_472 | CCR | ok | 1.0000 | 36 | exported_after_KG_roundtrip |
| 6096_25_22_849_339 | CCR | ok | 1.0000 | 35 | "['wall_surface_298" |
| 6208_17_27_76_250 | CCR | ok | 1.0000 | 17 | exported_after_KG_roundtrip |
| 7067_8_9_32_96 | CCR | ok | 1.0000 | 8 | exported_after_KG_roundtrip |
| 1082_33_71_166_497 | BTG | ok | 0.6667 | 60 | list index out of range |
| 4205_4_24_34_118 | BTG | ok | 0.2000 | 16 | exported_after_KG_roundtrip |
| 5497_36_52_169_472 | BTG | ok | 0.8780 | 46 | list index out of range |
| 6096_25_22_849_339 | BTG | ok | 0.3444 | 116 | list index out of range |
| 6208_17_27_76_250 | BTG | ok | 0.9189 | 20 | list index out of range |
| 7067_8_9_32_96 | BTG | ok | 1.0000 | 8 | exported_after_KG_roundtrip |

当前隔离 native 导出状态：{'ok': 24}。

| case_id | method | status | hours | severe_errors | fatal_errors | heating_kwh | cooling_kwh |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1082_33_71_166_497 | CCR | failed | — | 2 | 1 | — | — |
| 4205_4_24_34_118 | BTG | failed | — | 38 | 1 | — | — |
| 4205_4_24_34_118 | CCR | ok | 8760.0000 | 0 | 0 | 265615.2965 | 393047.8465 |
| 5497_36_52_169_472 | CCR | ok | 8760.0000 | 0 | 0 | 1360879.7049 | 1709247.6759 |
| 6208_17_27_76_250 | CCR | failed | — | 2 | 1 | — | — |
| 7067_8_9_32_96 | BTG | ok | 8760.0000 | 0 | 0 | 244420.6357 | 192970.2833 |
| 7067_8_9_32_96 | CCR | ok | 8760.0000 | 0 | 0 | 245294.8042 | 194248.7055 |

参考空间条件下的 M6 直接/KG 转换：

| method | attempts | successes |
| --- | --- | --- |
| direct | 24 | 24 |
| kg | 24 | 24 |

历史 native 模拟保留上游运行参数，与统一热工结果单独存放；不能直接比较数值差异并全部归因于几何。具体 EnergyPlus 严重错误及对应 ERR 文件见 [失败证据索引](../../results/v2/failure_index.json)。

SHACL 的类型/基数约束作用于已经存在的节点，整类边界节点缺失时不一定违反这些规则；M6 另外执行“必须有热工边界”的导出检查。不能把 SHACL conforms 单独当作完整建筑模型可模拟的证明。

IFC4 兼容试验导出 19 个 IfcSpace、326 个二级空间边界面，其中 184 个面具有对应边界，IfcOpenShell 语法验证错误为 0。材料层厚、热物性、HVAC/运行信息和窗口 opening 实体尚未完整表达，PythonOCC 不可用。因此这是互操作与前置依赖检查，**没有完成 bim2sim 模拟，不报告其能耗结果**。

### 3.7 M7 Engineering Performance Results

6 个参考建筑按历史 test 参考分区数的固定等间距排名选择，未查看模型或能耗误差再挑样本。每栋使用 clean、内/外墙缺失 L3、外墙位移 L3，保留原有不适用项。7 条流程共 161 条条件。完整 SQL、ERR、输入 IDF、逐时建筑和分区数据保存在各自仿真缓存内；相同 IDF+天气+引擎可复用真实计算。

| pipeline_id | jobs | successes | buildings | compared_buildings | heating_building_relative_error | cooling_building_relative_error | heating_crosswalk_annual_zone_nmae | cooling_crosswalk_annual_zone_nmae | unmatched_reference_count | unmatched_prediction_count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_common_thermal | 23 | 23 | 6 | 6 | 0.3240 | 0.4018 | 0.4878 | 0.4267 | 7.6806 | 0.0000 |
| B_v1_geometry | 23 | 23 | 6 | 6 | 0.2241 | 0.2527 | 0.3035 | 0.2742 | 5.6806 | 0.0000 |
| C_exterior_geometry | 23 | 23 | 6 | 6 | 0.0056 | 0.0021 | 0.0224 | 0.0232 | 1.3333 | 0.1667 |
| D_cage | 23 | 3 | 6 | 1 | 0.3272 | 0.6445 | 0.3280 | 0.6449 | 0.0000 | 0.0000 |
| D_polyroom | 23 | 3 | 6 | 1 | 0.3166 | 0.6551 | 0.3167 | 0.6552 | 0.0000 | 0.0000 |
| E_knowledge_feedback | 23 | 23 | 6 | 6 | 0.0056 | 0.0021 | 0.0224 | 0.0232 | 1.3333 | 0.1667 |
| F_joint_factor | 23 | 23 | 6 | 6 | 0.0122 | 0.0037 | 0.0279 | 0.0120 | 0.6250 | 5.8750 |

`D_cage` 的能耗误差实际来自 3 个成功条件、1 栋建筑；这些条件误差不能与覆盖全部建筑的路线直接当作总体优劣排名。

`D_polyroom` 的能耗误差实际来自 3 个成功条件、1 栋建筑；这些条件误差不能与覆盖全部建筑的路线直接当作总体优劣排名。

误差列只对成功并有参考比较的条件计算，必须与 successes/jobs 一起阅读。建筑误差可能较小但分区误差较大；未匹配房间不从 crosswalk 总体统计中删除。完整逐时 MAE/RMSE、小时峰值、未映射能量和拆分/合并统计见 energy_cases.csv/json，每个 energy_comparison.json 保留权重矩阵与逐参考分区记录。

`severe_errors`/`warnings` 记录 ERR 中显式标记行的数量；EnergyPlus 可把多个退化面合并成一条消息，因此它们可能与引擎末尾的累计错误数量不同。原始 ERR 是错误细节的依据。

![分区能耗诊断](../../figures/v2/zone_energy_example.png)

图 6：成功的学习流程中供暖分区 NMAE 最大的条件，属于明确事后选择的失败诊断，不代表平均性能。

## 4. 逐模块替换实验

M1：固定 M2=none、M3=CCR、M4=v1；M2：固定 M1=snap、M3=CCR、M4=v1；M3 repaired：固定 M1=snap、M2=short_gap；M3 raw：固定 M1=identity、M2=none、M4=projection。每个条件的实际输入与参数均在 `configs/v2/*manifest.json` 及逐案例 `job.json`。

M4 使用参考空间/原生空间分别标注输入；M5 使用独立遮蔽图与可见几何条件；M6 验证同一几何下 direct、KG 与原生路径，避免混合热工假设。这些条件输入实验是模块功能与误差定位工具，不等于端到端生成的最终性能。

## 5. 联合模块实验

regularize+exterior/kinetic/gestalt/factor_graph 与 cell/polygonize 的实际联合配置如下，历史 test 汇总与开发/验证结果一并保存在 joint 表。

| m1 | m2 | m3 | jobs | successes | buildings | effective_space_f1 | effective_adjacency_f1 | boundary_1lsb_area_f1 | shared_2lsb_area_f1 | area_relative_error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| regularize | exterior | cell | 35 | 35 | 12 | 0.9357 | 0.8566 | 0.9391 | 0.9032 | 0.0078 |
| regularize | factor_graph | cell | 35 | 35 | 12 | 0.8718 | 0.7507 | 0.8334 | 0.7768 | 0.0078 |
| regularize | gestalt | polygonize | 35 | 35 | 12 | 0.9310 | 0.8474 | 0.9365 | 0.8973 | 0.0078 |
| regularize | kinetic | cell | 35 | 35 | 12 | 0.9350 | 0.8551 | 0.9375 | 0.8995 | 0.0078 |

CAGE/PolyRoom 在缺墙情况下直接生成空间，可视为 M2+M3 联合重建机制，结果列于原始输入 M3 表；factor_graph 同时使用 M2 候选结构与 M5 风格的闭合约束，但它没有训练工程知识图谱模型。SHACL feedback 是 M4→M5→M6 关系修复链。上述联合模块的称谓指实际数据与约束流，不增加未执行的算法步骤。

## 6. 完整流程实验

| pipeline_id | m1 | m2 | m3 | m4 | m5 | m6 | m7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A_common_thermal | identity | none | ccr | native | shacl | kg | energyplus |
| B_v1_geometry | snap | short_gap | ccr | v1 | shacl | direct | energyplus |
| C_exterior_geometry | regularize | exterior | ccr | projection | shacl | kg | energyplus |
| D_cage | identity | none | cage | projection | shacl | kg | energyplus |
| D_polyroom | identity | none | polyroom | projection | shacl | kg | energyplus |
| E_knowledge_feedback | regularize | exterior | ccr | grc | shacl_repair | kg | energyplus |
| F_joint_factor | snap | factor_graph | cell | projection | shacl | kg | energyplus |

| pipeline_id | jobs | successes | geometry_space_f1 | geometry_adjacency_f1 | geometry_boundary_1lsb_area_f1 | geometry_shared_2lsb_area_f1 |
| --- | --- | --- | --- | --- | --- | --- |
| A_common_thermal | 23 | 23 | 0.7237 | 0.5276 | 0.6616 | 0.5295 |
| B_v1_geometry | 23 | 23 | 0.7863 | 0.6645 | 0.7649 | 0.6935 |
| C_exterior_geometry | 23 | 23 | 0.9615 | 0.9099 | 0.9654 | 0.9442 |
| D_cage | 23 | 3 | 0.7042 | 0.2269 | 0.4944 | 0.2380 |
| D_polyroom | 23 | 3 | 0.6657 | 0.1667 | 0.5098 | 0.1645 |
| E_knowledge_feedback | 23 | 23 | 0.9615 | 0.9099 | 0.9654 | 0.9465 |
| F_joint_factor | 23 | 23 | 0.8737 | 0.7371 | 0.8184 | 0.7434 |

A_common_thermal 保留官方 CCR 与 native 拓扑来源，但转换使用统一 KG 热工模板；它不是上游原生热工模型。B_v1_geometry 采用 V1 几何链和 direct 导出。C/E 的几何相同，E 增加 GRC/SHACL 反馈；如果最终 IDF 相同，会命中同一真实模拟缓存。F 联合二元因子图与 cell 空间生成。完整链中的学习方法没有在输出后额外加入以参考数据为依据的修复。

逐条条件状态、几何分数、失败阶段、墙面宿主审计与能耗对应关系见 [full_pipeline_results.json](../../results/v2/full_pipeline_results.json)。

实际 C/E 配对中，23/23 个条件的 IDF 字节哈希一致。该完整流程对照没有显示额外能耗改善；知识反馈修复能力由独立删除宿主边的干预测试验证，不能据此声称它在所有原始缺陷条件下改善性能。

| pipeline | conditions | status_counts | failure_summary |
| --- | --- | --- | --- |
| A_common_thermal | 23 | {'ok': 23} | {} |
| B_v1_geometry | 23 | {'ok': 23} | {} |
| C_exterior_geometry | 23 | {'ok': 23} | {} |
| D_cage | 23 | {'failed': 17, 'ok': 3, 'simulation_failed': 3} | {'Overlapping reconstructed spaces: space_0 and space_1': 5, 'Overlapping reconstructed spaces: space_15 and space_16': 1, 'Overlapping reconstructed spaces: space_1 and space_3': 1, 'Overlapping reconstructed spaces: space_4 and space_5': 1, 'Overlapping reconstructed spaces: space_8 and space_9': 3, 'Overlapping reconstructed spaces: space_3 and space_4': 1, 'Overlapping reconstructed spaces: space_1 and space_2': 4, 'Overlapping reconstructed spaces: space_6 and space_8': 1, 'failed': 3} |
| D_polyroom | 23 | {'failed': 20, 'ok': 3} | {'Overlapping reconstructed spaces: space_3 and space_4': 7, 'Overlapping reconstructed spaces: space_6 and space_7': 2, 'Overlapping reconstructed spaces: space_0 and space_1': 4, 'Overlapping reconstructed spaces: space_1 and space_2': 1, 'Overlapping reconstructed spaces: space_1 and space_3': 2, 'Overlapping reconstructed spaces: space_2 and space_3': 1, 'Overlapping reconstructed spaces: space_4 and space_5': 3} |
| E_knowledge_feedback | 23 | {'ok': 23} | {} |
| F_joint_factor | 23 | {'ok': 23} | {} |

## 7. 完成状态、失败与适用范围

已完成实际运行的部分包括：模块接口；V1 适配；新几何/结构/空间机制；CAGE、PolyRoom 和 ULTRA 官方预训练推理；明确边界和 KG；SHACL 与条件几何关系检验；direct/KG 导出；当前 native 导出；历史 CCR/BTG 与 native 路径；建筑及分区全年模拟。运行成功不等于科学假设成立，算法失败也属于本轮结果。

部分完成：IFC/bim2sim 为互操作与依赖检查；当前原生 26.1 输出只完成导出；论文级 Gestalt、KELSE、FGNN、GRC 的完整原始任务未复现。暂缓方法包括 CGAL 专项实现、RulE 联合训练、VectorFloorSeg/FP-MAE 等语义或专用训练路线，以及异质运行场景扩展。完整候选登记和原因如下。

| title | doi | url | v2_usage | status |
| --- | --- | --- | --- | --- |
| Enhancement and validation of ifcOWL ontology based on Shapes Constraint Language (SHACL) | 10.1016/j.autcon.2024.105293 | https://doi.org/10.1016/j.autcon.2024.105293 | SHACL concept / own shapes | adapted / probed |
| BIM-based semantic enrichment and knowledge graph generation via geometric relation checking | 10.1016/j.autcon.2025.106081 | https://www.sciencedirect.com/science/article/pii/S0926580525001219 | independent spatial relation checking | adapted / probed |
| Open-source framework for automated generation of building energy performance simulation models and beyond from BIM Data | 10.1016/j.autcon.2025.106427 | https://www.sciencedirect.com/science/article/pii/S0926580525004674 | bim2sim compatibility probe | adapted / probed |
| Automated generation of building energy model geometry from BIM-derived space and opening volumes | 10.1016/j.autcon.2026.106840 | https://doi.org/10.1016/j.autcon.2026.106840 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| Evaluating simplified building models' sensitivity to climate data for energy retrofit optimization | 10.1016/j.buildenv.2025.113885 | https://doi.org/10.1016/j.buildenv.2025.113885 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| A knowledge graph-based framework to automate the generation of building energy models using geometric relation checking and HVAC topology establishment | 10.1016/j.enbuild.2024.115035 | https://doi.org/10.1016/j.enbuild.2024.115035 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| Percentage-based thermal zoning approach for enhanced stock-level building energy performance modelling | 10.1016/j.enbuild.2024.115231 | https://doi.org/10.1016/j.enbuild.2024.115231 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| Implications of geometry simplification in dynamic building energy modeling: Comparative analysis of detailed and simplified geometries | 10.1016/j.enbuild.2026.117839 | https://doi.org/10.1016/j.enbuild.2026.117839 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| Automated BIM-to-BEM reconstruction for EnergyPlus thermal load simulation using BIM-derived room boundary data | 10.1016/j.enbuild.2026.118264 | https://doi.org/10.1016/j.enbuild.2026.118264 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| Semantic-aware room-level indoor modeling from point clouds | 10.1016/j.jag.2024.103685 | https://doi.org/10.1016/j.jag.2024.103685 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| Floor plan reconstruction from indoor 3D point clouds using iterative RANSAC line segmentation | 10.1016/j.jobe.2024.109238 | https://doi.org/10.1016/j.jobe.2024.109238 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| BIM geometric error detection for building energy model generation | 10.1016/j.jobe.2026.115667 | https://doi.org/10.1016/j.jobe.2026.115667 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| Automatic 3D reconstruction of indoor building point clouds under occlusion based on gestalt rules | 10.1080/17538947.2025.2545582 | https://doi.org/10.1080/17538947.2025.2545582 | Gestalt-inspired adaptation | adapted / probed |
| Lightweight geometry-guided automated 3D indoor reconstruction from point clouds | 10.1080/17538947.2026.2741454 | https://doi.org/10.1080/17538947.2026.2741454 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| Kinetic Expansion of Linear Structural Elements: A Hybrid Method for Floorplan Reconstruction From Indoor Scene Point Cloud | 10.1109/JSTARS.2025.3615609 | https://doi.org/10.1109/JSTARS.2025.3615609 | kinetic adaptation | adapted / probed |
| Extraction of Line Segments from Indoor Point Clouds under Building Geometric Regularization Constraints | 10.13203/j.whugis20240384 | https://ch.whu.edu.cn/article/doi/10.13203/j.whugis20240384 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
|  | 10.24433/CO.2302305.v2 | https://doi.org/10.24433/CO.2302305.v2 | archived code execution | adapted / probed |
| A stable geometry transformation module from 3D geometry data to building energy model | 10.26868/25222708.2025.1299 | https://doi.org/10.26868/25222708.2025.1299 | MOOSAS existing framework | adapted / probed |
| FP-MAE: A Self-Supervised Model for Floorplan Generation with Incomplete Inputs | 10.3390/buildings16030558 | https://doi.org/10.3390/buildings16030558 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| A Semantic Scan-to-IFC Pipeline for Automated Generation of BEM-Ready Building Models from Mobile Indoor Scanning Data | 10.3390/buildings16153036 | https://doi.org/10.3390/buildings16153036 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| From Point Clouds to Coherent Rooms: A Topology-Driven Approach for Indoor Space Subdivision | 10.3390/ijgi15070300 | https://doi.org/10.3390/ijgi15070300 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| A New Framework for Generating Indoor 3D Digital Models from Point Clouds | 10.3390/rs16183462 | https://doi.org/10.3390/rs16183462 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| Space-Driven Knowledge: A Topological Framework for Semantic Inference in Buildings | 10.35490/EC3.2026.407 | https://doi.org/10.35490/EC3.2026.407 | literature candidate; no dedicated reproduction in this release | deferred or background reference |
| CAGE | — | https://github.com/ee-Liu/CAGE | official pretrained inference | implemented/adapted |
| PolyRoom | — | https://github.com/3dv-casia/PolyRoom | official pretrained inference | implemented/adapted |
| ULTRA | — | https://github.com/DeepGraphLearning/ULTRA | official pretrained inference | implemented/adapted |
| Constrained Layout Generation with Factor Graphs | — | https://arxiv.org/abs/2404.00385 | binary constraint mechanism adapted; not learned FGNN | implemented/adapted |
| RulE | — | https://github.com/XiaojuanTang/RuLE | deferred: rule mining / joint rule embedding training not implemented | deferred/background |
| VectorFloorSeg | — | https://openaccess.thecvf.com/content/CVPR2023/html/Yang_VectorFloorSeg_Two-Stream_Graph_Attention_Network_for_Vectorized_Roughcast_Floorplan_Segmentation_CVPR_2023_paper.html | deferred: dedicated two-stream training and semantic inputs | deferred/background |
| SimpliCity | — | https://arxiv.org/abs/2404.08104 | deferred: building exterior partition model differs from interior B-rep experiment | deferred/background |
| CGAL Shape Regularization | — | https://doc.cgal.org/latest/Shape_regularization/index.html | deferred: own weighted plane consensus used; no CGAL claim | deferred/background |
| Measuring Impact: Evaluating Thermal Zoning Simplification | — | https://www.pnnl.gov/publications/measuring-impact-evaluating-thermal-zoning-simplification-energy-efficiency-measures | background for zone-level evaluation; no reproduction of its efficiency-measure study | deferred/background |

正式几何矩阵失败汇总：

| m3 | status | jobs |
| --- | --- | --- |
| btg | failed | 70 |
| vfg | failed | 3 |

主要限制：数据是合成 B-rep 缺陷而非真实扫描；空间和图谱参考并非全部独立人工标注；M2 内墙恢复存在不可辨识性；学习模型未做领域微调；原生软件版本与引擎版本不同；历史 test 已被观察；能源 crosswalk 是核算对应关系；统一运行假设未覆盖真实多用途、HVAC 和运行误差。因此这些结果可支持下一轮问题定位，尚不足以直接形成跨数据集或实测建筑泛化结论。

## 8. 资源与复现索引

| 内容 | 位置 |
| --- | --- |
| 模块代码与数据契约 | `src/fur_v2/`、`src/fur_v2/common/schema.py` |
| 一键顺序运行 | `scripts/v2/reproduce.sh`，环境安装 `scripts/v2/bootstrap.sh` |
| 参数、矩阵、冻结哈希 | `configs/v2/` |
| 全部条件指标与汇总表 | `results/v2/tables/`，同时提供 CSV 和 JSON |
| 执行数量与完成登记 | `results/v2/summary.json`、`experiment_registry.json` |
| 几何与学习逐案例文件 | `experiments/v2/{development,historical,learning_benchmark,raw_m3_benchmark}/` |
| 模块缓存/学习点云与权重加载审计 | `experiments/v2/cache/` |
| 知识图谱遮蔽输入、真值和错误注入 | `data/v2/knowledge/` |
| ULTRA 候选分数 | `experiments/v2/ultra/` |
| 当前/历史原生输出 | `experiments/v2/boundary_transform/`、`experiments/v2/legacy/` |
| 统一全流程与参考模拟 | `experiments/v2/full_pipeline/`、`reference_energy/`、`energy_cache/` |
| 全部执行日志与失败 traceback | `logs/v2/`、每个实验的 `process.log`/`result.json` |
| 定性图、SVG 和实际绘图数据 | `figures/v2/` |
| 来源、依赖、权重摘要与适配补丁 | `references/v2/`，第三方原件 `third_party/v2/` |
| 最终审计 | `results/v2/final_audit.json` |

Git 保存代码、配置、来源元信息、汇总/案例指标、报告和图像；大体量原始模拟、输入、第三方权重与虚拟环境不提交。完整实验输出交付归档及校验值见 `artifacts/` 与 `results/v2/delivery_manifest.json`；环境和公开权重通过固定版本脚本恢复。原始文件中的服务器绝对路径作为溯源保留，本机访问时将服务器项目根替换为本机项目根。

所有科学结果以逐案例原始记录为准。表格生成脚本为 `scripts/v2/summarize.py`，报告生成脚本为 `scripts/v2/report.py`，诊断图生成脚本为 `scripts/v2/figures.py`。
