# GEKR-V3 实验报告

本报告记录服务器上实际执行的 V3 增量实验。基于 `research/v2` 的 `f28ec47edc1e5716d10722c612808aebdef9f798`，新分支为 `research/v3`。推断冻结 SHA256：`c2f4f3e33b707511e98281d2a643ec8dfc0b099502c82efcc965d0026b0cb793`。冻结时间（UTC）：2026-11-30T05:53:50.523758+00:00。

## 1. 结果概览与结论范围

完成 447 个核心输入条件、3484 条几何／空间方法结果；状态为 {'ok': 3484}。候选选择实验与上述几何结果单独计数。完成 212 个仿真／参考条件，状态为 {'ok': 212}；底层对应 100 个经 SQL 核查的独立成功运行目录。主几何矩阵的 ok 表示重建与显式边界流程完成，不表示每个输入都做了 IDF 导出或全年仿真；后两者的成功率只在固定能耗子集上报告。

历史核心测试集 GEKR 的平均空间 F1 为 **0.9955**；相同输入下 Ours-V1 为 0.8603，V2-C 为 0.9754，V2-F 为 0.8648。GEKR 的平均墙体面积 F1 为 0.9971，平均面积相对误差为 0.8167%。

仅使用候选证据分类器后接 CCR 的 GeometryEvidence 已达到 0.9951，GEKR 相对它的平均空间 F1 差为 0.000364。完整流程相对旧版本的差异不能全部归因为工程约束或反馈。

这些数值是既有数据上的探索性历史比较。V1/V2 已经分析过同一测试建筑，本报告不宣称新的盲测泛化结论。水平面分片在墙体破坏后仍保留，是本数据集的重要几何证据；不能把当前结果直接外推到水平面也缺损或没有房间分片的扫描数据。表中 n 指任务数；存在 NA 的指标只对其有效条件求均值，精确有效分母另见汇总 CSV 的 `_n` 字段。

工程反馈在 7 个条件、9 个楼层实际改变了选择。其余条件未改变时按无增益报告。历史 clean 输入中，有 4/12 个条件出现超过 0.03 m² 的误增墙体；结构保持并未消除全部退化。

![GEKR pipeline](../../figures/v3/01_pipeline.png)

## 2. 数据、训练及可复现性

72 个去重建筑的原始划分保持为 44 个开发、13 个验证、15 个历史测试。主实验使用 24 个核心建筑（6/6/12），共 447 个已存在输入：24 个 clean、423 个可用缺陷条件。不存在的内墙破坏情形保留为不适用，未伪造样本。分类器使用全部 57 个开发／验证建筑的六类条件，共 342 个训练／验证输入；与核心输入去重后，服务器共保存 717 个 V3 准备产物。三个非核心历史测试建筑只保留原始库存，不纳入本次正式候选与主几何矩阵。

逻辑回归使用 17673 条开发候选和 4157 条验证候选，排除部分覆盖标签 0 条。模型选择 C=3.0、分类阈值=0.35。验证集按建筑等权、候选墙面积加权的 precision/recall/F1 分别为 0.9667/0.9923/0.9793，Brier 为 0.003963。这组数值属于候选分类，不是建筑重建精度。

推断代码只接受观测几何衍生的候选与初始空间。完整几何、原始 IDF 房间和缺陷标签仅用于数据生成、训练标签、评价及参考模型。模型均值、标准差、系数、全部验证试验和建筑划分保存在 `configs/v3/evidence_model.json`。原 V1/V2 源码校验保持 `e83415df70c40a085089bc49b140446c5c0285308021b3dc68a7ae87b9f2744d`。

## 3. 确定的方法实现

GEKR 将候选可信度、候选墙选择与原子单元归属连接起来。固定几何包括吸附后的观测墙及由观测水平面轮廓恢复的外部围护。内部候选先保持高覆盖，再由逻辑回归证据、空间闭合／细长区域惩罚、非分隔墙惩罚、原有空间保持及后续几何宿主检查共同评分。

原子单元由有限墙线及辅助延长线形成。选中墙体阻断邻接，其余单元合并；辅助线不会自动变成推断墙。小问题穷举，较大问题按冻结的束宽、轮次和每楼层预算搜索。记录了访问过的竞争假设、所有目标项、第一次选择、反馈后选择和不确定性。该方法采用有界离散搜索，并不保证全局最优。

工程图谱显式保存 CandidateWall、ObservedWall、InferredWall、AtomicCell、Space、Boundary、Opening、Evidence、SpatialHypothesis，以及证据、归属、分隔、宿主、构件对应和假设冲突关系。共享边界由 bounds/pairedWith 与空间邻接共同表示。最后的空间边界同时用于拓扑评价和 KG→IDF 导出。模型、目标函数、标签口径和运行程序的完整定义见 [方法与复现说明](METHODS_AND_REPRODUCIBILITY.md)。

![Candidates and atomic cells](../../figures/v3/02_candidate_cells.png)

![Actual hypothesis scores](../../figures/v3/03_hypothesis_scores.png)

## 4. Experiment 1：候选池覆盖与错误候选

V1_horizontal 是 V1 水平面机制产生的内部候选在共同节点化后的集合；V3_all 加入延伸、邻层、开口和 CCR 来源。来源可重叠，不能把来源行相加。候选覆盖分母为完整墙线减去归一化观测支持，并剔除观测占地轮廓附近的部分；没有剩余缺失墙时记为 NA。false_candidate_area 包括池中所有不受完整几何支持的候选，不等于最终输出的误增墙。

| pool | conditions | buildings | candidates | candidate_coverage | candidate_coverage_n | false_candidate_area_m2 |
| --- | --- | --- | --- | --- | --- | --- |
| V1_horizontal | 219 | 12 | 45.2192 | 1.0000 | 42 | 2346.7197 |
| V3_all | 219 | 12 | 47.8584 | 1.0000 | 42 | 2514.9450 |

历史测试集按候选来源分解：

| pool | conditions | candidates | candidate_coverage | false_candidate_area_m2 |
| --- | --- | --- | --- | --- |
| adjacent_storey | 209 | 14.5263 | 0.9532 | 442.6945 |
| collinear_gap | 174 | 6.4253 | 0.3701 | 261.9391 |
| opening_host | 41 | 18.6341 | 0.2539 | 0.0000 |
| v1_horizontal | 209 | 47.3828 | 1.0000 | 2459.0029 |
| wall_extension | 34 | 7.8824 | 0.1415 | 324.4288 |

评价专用 Oracle 只按完整墙几何选择共同池中的候选。它不补造池外墙，也不是空间全局最优解；Oracle 的空间指标在下一表保留，以分离候选覆盖与选择算法的限制。

## 5. Experiment 2：相同候选池上的选择方法

以下 Static、MILP、FactorGraph、Classifier、GEKR 和 Oracle 使用同一候选池。MILP 和因子图是原项目机制在共同池／闭合组上的适配，不能标成文献完整官方复现。墙精度含固定围护；误增面积与新墙精度单列，防止大量原有墙掩盖选择错误。

| method | n | buildings | wall_precision | wall_recall | wall_surface_f1 | new_wall_precision | false_added_wall_area_m2 | space_f1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Static | 219 | 12 | 0.8702 | 0.9996 | 0.9287 | 0.2588 | 1610.0704 | 0.6044 |
| MILP | 219 | 12 | 0.8308 | 1.0000 | 0.9056 | 0.2177 | 2246.6313 | 0.4954 |
| FactorGraph | 219 | 12 | 0.8535 | 0.9958 | 0.9171 | 0.2215 | 1867.0059 | 0.5404 |
| Classifier | 219 | 12 | 0.9941 | 1.0000 | 0.9970 | 0.8318 | 56.3423 | 0.9951 |
| GEKR | 219 | 12 | 0.9943 | 1.0000 | 0.9971 | 0.8374 | 53.7658 | 0.9955 |
| Oracle | 219 | 12 | 0.9951 | 1.0000 | 0.9975 | 0.8987 | 46.6760 | 0.9956 |

不确定性及可靠度结果基于核心矩阵，建筑与条件范围不同于前述 13 个验证建筑的选参数据；两组 Brier 不应直接混为同一个估计：

| split | candidates | uncertain_count | uncertain_area_fraction | brier_area_weighted | confident_error_area_fraction |
| --- | --- | --- | --- | --- | --- |
| development | 5347 | 48 | 0.0011 | 0.0003 | 0.0000 |
| test | 10481 | 55 | 0.0023 | 0.0033 | 0.0028 |
| validation | 3256 | 29 | 0.0031 | 0.0041 | 0.0065 |

![Reliability](../../figures/v3/09_calibration.png)

标准化逻辑回归系数如下。特征间存在相关性，系数的正负不是独立工程规律或因果贡献。CCR 可靠度与轴向性在本数据上的系数接近零，说明增加特征名称本身不等于获得新的有效证据。

| feature | coefficient_standardized |
| --- | --- |
| potential_split | 4.9782 |
| endpoint_support | -4.1447 |
| log_length | -3.4971 |
| dual_seam | 2.2128 |
| floor_seam | 2.0066 |
| repetition | 1.6004 |
| continuation | -1.5906 |
| relative_length | 1.5327 |
| opening_support | 1.2317 |
| ceiling_seam | 0.6556 |
| layout_similarity | 0.1183 |
| ccr_boundary | -0.0243 |
| ccr_reliability | -0.0000 |
| axis_alignment | 0.0000 |

## 6. Experiment 3：空间生成与联合推断

以下只比较历史核心建筑的严重内部缺失条件，各方法使用相同输入。ExteriorCell 使用外部修复后的几何与原 V2 cell 机制。GeometryEvidence 为分类器选墙后运行 CCR；GEKR 同时决定墙体与单元归属。拆分和合并按三维交体积阈值统计，与能耗核算映射中的非零重叠计数口径分开。

| method | n | buildings | ok | space_f1 | mean_matched_iou | split_reference_spaces | merged_prediction_spaces | omitted_reference_spaces | area_relative_error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CCR-Full | 11 | 11 | 11 | 0.7836 | 0.9132 | 0.0000 | 4.8182 | 1.0909 | 0.0540 |
| V2-C | 11 | 11 | 11 | 0.7916 | 0.9061 | 0.0909 | 5.2727 | 0.0000 | 0.0086 |
| ExteriorCell | 11 | 11 | 11 | 0.8047 | 0.8997 | 0.5455 | 5.3636 | 0.0000 | 0.0086 |
| V2-F | 11 | 11 | 11 | 0.8566 | 0.9495 | 3.8182 | 0.0000 | 0.0000 | 0.0086 |
| GeometryEvidence | 11 | 11 | 11 | 0.9900 | 0.9908 | 0.0909 | 0.1818 | 0.0000 | 0.0086 |
| GEKR | 11 | 11 | 11 | 0.9925 | 0.9921 | 0.0909 | 0.0909 | 0.0000 | 0.0086 |

## 7. Experiment 4：完整缺陷矩阵

历史核心集总体结果如下。F1 类指标越大越好，面积与体积相对误差越小越好。成功数与指标分母保留在 CSV；空模型或失败不当作正常重建。

| method | n | buildings | ok | space_f1 | wall_surface_f1 | area_relative_error | volume_relative_error |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CCR-Full | 219 | 12 | 219 | 0.7766 | 0.9494 | 0.3154 | 0.3154 |
| Geometry | 219 | 12 | 219 | 0.9202 | 0.9840 | 0.1110 | 0.1110 |
| Ours-V1 | 219 | 12 | 219 | 0.8603 | 0.9756 | 0.0106 | 0.0106 |
| V2-C | 219 | 12 | 219 | 0.9754 | 0.9948 | 0.0082 | 0.0082 |
| V2-F | 219 | 12 | 219 | 0.8648 | 0.9755 | 0.0082 | 0.0082 |
| GeometryEvidence | 219 | 12 | 219 | 0.9951 | 0.9970 | 0.0082 | 0.0082 |
| GEKR | 219 | 12 | 219 | 0.9955 | 0.9971 | 0.0082 | 0.0082 |

各缺陷、位置、严重度的空间 F1：

| defect | location | severity | CCR-Full | Geometry | Ours-V1 | V2-C | V2-F | GeometryEvidence | GEKR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clean | none | 0 | 0.9973 | 0.9973 | 0.8653 | 0.9958 | 0.8696 | 0.9958 | 0.9958 |
| displacement | exterior | 1 | 0.7457 | 0.9973 | 0.8653 | 0.9958 | 0.8696 | 0.9958 | 0.9958 |
| displacement | exterior | 2 | 0.7457 | 0.9973 | 0.8653 | 0.9958 | 0.8696 | 0.9958 | 0.9958 |
| displacement | exterior | 3 | 0.7421 | 0.9973 | 0.8653 | 0.9958 | 0.8696 | 0.9958 | 0.9958 |
| displacement | interior | 1 | 0.8875 | 0.9971 | 0.8531 | 0.9954 | 0.8578 | 0.9954 | 0.9954 |
| displacement | interior | 2 | 0.8875 | 0.9971 | 0.8531 | 0.9954 | 0.8578 | 0.9954 | 0.9954 |
| displacement | interior | 3 | 0.8875 | 0.9971 | 0.8531 | 0.9954 | 0.8578 | 0.9954 | 0.9954 |
| gaps | exterior | 1 | 0.6159 | 0.9973 | 0.8653 | 0.9958 | 0.8696 | 0.9958 | 0.9958 |
| gaps | exterior | 2 | 0.6159 | 0.9973 | 0.8653 | 0.9958 | 0.8696 | 0.9958 | 0.9958 |
| gaps | exterior | 3 | 0.6159 | 0.9973 | 0.8653 | 0.9958 | 0.8696 | 0.9958 | 0.9958 |
| gaps | interior | 1 | 0.8450 | 0.9971 | 0.8531 | 0.9906 | 0.8578 | 0.9906 | 0.9954 |
| gaps | interior | 2 | 0.8450 | 0.9971 | 0.8531 | 0.9906 | 0.8578 | 0.9954 | 0.9954 |
| gaps | interior | 3 | 0.8450 | 0.9971 | 0.8531 | 0.9906 | 0.8578 | 0.9954 | 0.9954 |
| missing | exterior | 1 | 0.8852 | 0.8852 | 0.8653 | 0.9919 | 0.8696 | 0.9958 | 0.9958 |
| missing | exterior | 2 | 0.6660 | 0.6660 | 0.8701 | 0.9919 | 0.8731 | 0.9958 | 0.9958 |
| missing | exterior | 3 | 0.3920 | 0.3920 | 0.8742 | 0.9902 | 0.8772 | 0.9958 | 0.9958 |
| missing | interior | 1 | 0.9425 | 0.9425 | 0.8531 | 0.9456 | 0.8578 | 0.9954 | 0.9954 |
| missing | interior | 2 | 0.8769 | 0.8769 | 0.8531 | 0.8758 | 0.8578 | 0.9954 | 0.9954 |
| missing | interior | 3 | 0.7836 | 0.7836 | 0.8483 | 0.7916 | 0.8566 | 0.9900 | 0.9925 |

![Historical geometry](../../figures/v3/07_historical_geometry_summary.png)

配对建筑 bootstrap：Δ=GEKR−对照。F1 的正值有利于 GEKR；面积误差的负值有利。区间描述本组历史建筑的离散性，不补充新的独立测试证据。

| baseline | metric | paired_conditions | buildings | mean_building_delta | ci_low | ci_high |
| --- | --- | --- | --- | --- | --- | --- |
| Ours-V1 | space_f1 | 219 | 12 | 0.1298 | 0.0769 | 0.1894 |
| Ours-V1 | area_relative_error | 219 | 12 | -0.0024 | -0.0071 | 0.0000 |
| V2-C | space_f1 | 219 | 12 | 0.0193 | 0.0138 | 0.0247 |
| V2-C | area_relative_error | 219 | 12 | 0.0000 | 0.0000 | 0.0000 |
| V2-F | space_f1 | 219 | 12 | 0.1255 | 0.0761 | 0.1813 |
| V2-F | area_relative_error | 219 | 12 | 0.0000 | -0.0000 | 0.0000 |
| GeometryEvidence | space_f1 | 219 | 12 | 0.0003 | 0.0000 | 0.0009 |
| GeometryEvidence | area_relative_error | 219 | 12 | 0.0000 | 0.0000 | 0.0000 |

## 8. Experiment 5：工程知识约束消融

本表限制在 clean 与 missing L3 内／外的共同历史输入集合。GeometryCell、GeometryRelations、NoPreservation、NoFeedback 和 GEKR 共用候选、单元和搜索预算；GeometryEvidence 使用阈值选择加 CCR，另列用于区分分类器贡献。

| method | n | buildings | ok | space_f1 | wall_surface_f1 | false_added_wall_area_m2 | adjacency_f1 | geometry_constraint_violation_rate | area_relative_error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GeometryEvidence | 35 | 12 | 35 | 0.9940 | 0.9970 | 56.5951 | 0.9832 | 0.0019 | 0.0081 |
| GeometryCell | 35 | 12 | 35 | 0.9897 | 0.9969 | 54.9751 | 0.9735 | 0.0013 | 0.0081 |
| GeometryRelations | 35 | 12 | 35 | 0.9923 | 0.9970 | 53.4330 | 0.9794 | 0.0013 | 0.0081 |
| NoPreservation | 35 | 12 | 35 | 0.9947 | 0.9971 | 53.4330 | 0.9873 | 0.0013 | 0.0081 |
| NoFeedback | 35 | 12 | 35 | 0.9923 | 0.9970 | 53.4330 | 0.9794 | 0.0013 | 0.0081 |
| GEKR | 35 | 12 | 35 | 0.9947 | 0.9971 | 53.4330 | 0.9873 | 0.0013 | 0.0081 |

本次共同历史消融集合中，NoPreservation 与 GEKR 的平均空间 F1、墙体面积 F1 和邻接 F1 相同；这些指标没有提供保持项带来增益的证据。

全体核心条件中，有 7 个条件发生反馈选择变化，共 9 个楼层。此计数以同一假设集合、同一保守近优规则的无反馈选择作为对照；消融条件还核对了实际 NoFeedback 输出，避免把单纯近优择简误归因为反馈。选择不变不代表验证没有运行，也不代表反馈增加了精度。完整前后图谱与假设记录保留在服务器。

## 9. Experiment 6：工程拓扑、构件对应与知识图谱

Adjacency、1LSB、2LSB 来自最终显式边界；Boundary–Element 与 Opening–Host 准确率使用独立完整几何派生支持，不只是检查关系字段是否自洽。它们并非人工 IFC 构件身份标签。本数据 Opening 为 category=1 的玻璃面，不代表门洞识别。SHACL 检查与几何约束检查分别统计，SHACL 通过不能替代几何正确性。

| method | n | buildings | ok | adjacency_f1 | boundary_1lsb_area_f1 | shared_2lsb_area_f1 | boundary_element_accuracy | opening_host_accuracy | aligned_graph_similarity | geometry_constraint_violation_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CCR-Full | 219 | 12 | 219 | 0.5558 | 0.7205 | 0.5689 | 0.9566 | 0.9361 | 0.6549 | 0.0484 |
| Geometry | 219 | 12 | 219 | 0.8508 | 0.9029 | 0.8523 | 0.9865 | 0.9707 | 0.8817 | 0.0242 |
| Ours-V1 | 219 | 12 | 219 | 0.7321 | 0.8237 | 0.7632 | 0.8179 | 1.0000 | 0.7819 | 0.0021 |
| V2-C | 219 | 12 | 219 | 0.9395 | 0.9756 | 0.9556 | 0.9792 | 0.9904 | 0.9541 | 0.0076 |
| V2-F | 219 | 12 | 219 | 0.7376 | 0.8233 | 0.7607 | 0.8168 | 0.9996 | 0.7870 | 0.0015 |
| GeometryEvidence | 219 | 12 | 219 | 0.9875 | 0.9926 | 0.9849 | 0.9942 | 1.0000 | 0.9906 | 0.0020 |
| GEKR | 219 | 12 | 219 | 0.9887 | 0.9930 | 0.9841 | 0.9945 | 1.0000 | 0.9915 | 0.0014 |

GEKR 的 SHACL 合规条件为 447/447。第一阶段最优假设到最终选择的几何违规累计数为 264 → 264；这一图谱前后统计包含保守近优选择，纯反馈选择变化另按第 8 节控制。违规是边界覆盖或可观测开口宿主检查结果，其分母在逐条件表中。

![Engineering graph](../../figures/v3/06_engineering_graph.png)

![Actual reconstructed model](../../figures/v3/10_engineering_model_3d.png)

工程实体／关系变化按几何、类型与边界所属空间规范化后比较，避免把重新编号误计为新增知识；只比较两阶段共有的物理工程关系，不把最后附加的候选或假设节点混入增益。下面列出发生变化的条件，完整清单在 `results/v3/graph_changes.csv`。

| id | graph_added_edges | graph_removed_edges | before_spaces | after_spaces | before_feedback_violations | after_feedback_violations |
| --- | --- | --- | --- | --- | --- | --- |
| 2193_19_54_128_409__missing_interior_L3_S31 | 339 | 235 | 18 | 19 | 3 | 3 |
| 7321_21_71_118_391__gaps_interior_L1_S31 | 172 | 112 | 20 | 21 | 0 | 0 |
| 2594_20_46_115_328__gaps_interior_L1_S31 | 480 | 354 | 18 | 20 | 2 | 2 |
| 2156_9_60_64_259__missing_interior_L3_S31 | 728 | 560 | 8 | 9 | 0 | 0 |
| 3178_25_49_127_383__missing_interior_L1_S31 | 296 | 210 | 24 | 26 | 0 | 0 |
| 3178_25_49_127_383__missing_interior_L2_S31 | 174 | 122 | 24 | 25 | 0 | 0 |
| 3178_25_49_127_383__missing_interior_L3_S31 | 174 | 122 | 24 | 25 | 0 | 0 |

## 10. Experiment 7：真实全年工程性能计算

统一工况沿用 V2 的六个建筑、23 个输入条件；差异工况取预先固定的三个建筑，各两个条件。每种工况比较 CCR-Full、Geometry、Ours-V1、V2-C、V2-E、V2-F 和 GEKR。九个参考条件单列。所有预测使用相同热工与天气规则；V2-E 执行既有图谱修复路线。只有输入 IDF、天气与引擎散列均相同才复用底层真实运行。

热负荷不是空调电耗；本报告的能耗误差相对于相同模板下的参考仿真，不是相对于实测计量数据。建筑年相对误差、空间全年 NMAE、逐时 MAE/RMSE、小时平均峰值及未映射能量均保存在表中。没有匹配到的参考空间仍进入重叠映射误差；这里的映射是会计分配，不是把预测模型按真实房间重新仿真。

### 10.1 统一工况

| method | n | buildings | ok | heating_building_relative_error | cooling_building_relative_error | heating_crosswalk_annual_zone_nmae | cooling_crosswalk_annual_zone_nmae |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Reference | 6 | 6 | 6 | NA | NA | NA | NA |
| CCR-Full | 23 | 6 | 23 | 0.3229 | 0.3996 | 0.4880 | 0.4256 |
| Geometry | 23 | 6 | 23 | 0.2216 | 0.2507 | 0.3034 | 0.2731 |
| Ours-V1 | 23 | 6 | 23 | 0.0097 | 0.0055 | 0.0324 | 0.0167 |
| V2-C | 23 | 6 | 23 | 0.0059 | 0.0022 | 0.0234 | 0.0242 |
| V2-E | 23 | 6 | 23 | 0.0059 | 0.0022 | 0.0234 | 0.0242 |
| V2-F | 23 | 6 | 23 | 0.0127 | 0.0039 | 0.0291 | 0.0126 |
| GEKR | 23 | 6 | 23 | 0.0082 | 0.0060 | 0.0159 | 0.0102 |

### 10.2 差异化工况

| method | n | buildings | ok | heating_building_relative_error | cooling_building_relative_error | heating_crosswalk_annual_zone_nmae | cooling_crosswalk_annual_zone_nmae |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Reference | 3 | 3 | 3 | NA | NA | NA | NA |
| CCR-Full | 6 | 3 | 6 | 0.0188 | 0.0570 | 0.1120 | 0.1016 |
| Geometry | 6 | 3 | 6 | 0.0188 | 0.0570 | 0.1120 | 0.1016 |
| Ours-V1 | 6 | 3 | 6 | 0.0127 | 0.0085 | 0.0388 | 0.0264 |
| V2-C | 6 | 3 | 6 | 0.0085 | 0.0071 | 0.0385 | 0.0580 |
| V2-E | 6 | 3 | 6 | 0.0085 | 0.0071 | 0.0385 | 0.0580 |
| V2-F | 6 | 3 | 6 | 0.0169 | 0.0033 | 0.0410 | 0.0247 |
| GEKR | 6 | 3 | 6 | 0.0130 | 0.0099 | 0.0217 | 0.0112 |

统一工况下，GEKR 的空间供暖 NMAE 为 1.5944%，V2-C 为 2.3421%；对应建筑供暖相对误差为 0.8160% 与 0.5860%。这组结果说明空间误差与建筑总量误差需要分别判断，不能概括为所有性能指标都改善。

差异工况下，GEKR 的空间供暖 NMAE 为 2.1698%，V2-C 为 3.8486%；对应建筑供暖相对误差为 1.2970% 与 0.8519%。这组结果说明空间误差与建筑总量误差需要分别判断，不能概括为所有性能指标都改善。

V2-C/E 的 29 组导出中，29 组 IDF 逐字节一致；相同导出不提供独立的能耗改善证据。

能耗误差的建筑级配对 bootstrap（Δ=GEKR−对照，负值表示误差降低）；统一与差异工况仅 6 与 3 个建筑，区间只作探索性描述：

| regime | baseline | metric | paired_conditions | buildings | mean_building_delta | ci_low | ci_high |
| --- | --- | --- | --- | --- | --- | --- | --- |
| uniform | V2-C | heating_building_relative_error | 23 | 6 | 0.0022 | 0.0002 | 0.0046 |
| uniform | V2-C | heating_crosswalk_annual_zone_nmae | 23 | 6 | -0.0072 | -0.0118 | -0.0028 |
| differential | V2-C | heating_building_relative_error | 6 | 3 | 0.0045 | 0.0010 | 0.0079 |
| differential | V2-C | heating_crosswalk_annual_zone_nmae | 6 | 3 | -0.0168 | -0.0186 | -0.0146 |

同三建筑、同两个输入条件的配对工况对照，避免将 23 条件统一工况均值直接与 6 条件差异工况均值混比：

| method | heating_building_relative_error_differential | heating_crosswalk_annual_zone_nmae_differential | heating_building_relative_error_uniform | heating_crosswalk_annual_zone_nmae_uniform |
| --- | --- | --- | --- | --- |
| CCR-Full | 0.0188 | 0.1120 | 0.0184 | 0.1005 |
| Geometry | 0.0188 | 0.1120 | 0.0184 | 0.1005 |
| Ours-V1 | 0.0127 | 0.0388 | 0.0097 | 0.0310 |
| V2-C | 0.0085 | 0.0385 | 0.0067 | 0.0332 |
| V2-E | 0.0085 | 0.0385 | 0.0067 | 0.0332 |
| V2-F | 0.0169 | 0.0410 | 0.0131 | 0.0333 |
| GEKR | 0.0130 | 0.0217 | 0.0106 | 0.0191 |

运行分区由观测水平面包围盒中心定义，与真实房间标签无关。跨区预测空间保持原几何，按面积分数混合设定点，按设计负荷混合逐时人员／照明／设备曲线。相同信息与面积负荷会计的一致性得到保留，但混合控制无法等价于多个独立控温区。这一限制是差异工况实验的解释边界。V3 各消融没有全部重复运行能耗，不能把完整 V3 相对外部路线的性能差异全部归因为反馈项。

![Uniform and differential energy](../../figures/v3/08_energy_comparison.png)

## 11. Experiment 8：效率、规模与版本比较

耗时包括实际读取／计算及共享服务器负载影响。V1 几何从不可变历史产物复用，其原始 pipeline 时间单列；V2 共享阶段缓存；V3 准备、单元和推断分别记录。因此下表不用于宣称严格的算法加速比，进程 RSS 为逐条件进程运行期间累计峰值。

| method | n | buildings | ok | inference_seconds | preparation_seconds | arrangement_seconds | candidate_count | cell_count | hypothesis_count | peak_rss_mb | original_v1_pipeline_seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CCR-Full | 447 | 24 | 447 | 4.690 | 7.328 | 0.524 | 42.694 | 103.850 | 0.000 | 174.992 | 5.534 |
| Geometry | 447 | 24 | 447 | 5.954 | 7.328 | 0.524 | 42.694 | 103.850 | 0.000 | 180.566 | 6.590 |
| Ours-V1 | 447 | 24 | 447 | 7.060 | 7.328 | 0.524 | 42.694 | 103.850 | 0.000 | 183.851 | 7.495 |
| V2-C | 447 | 24 | 447 | 10.557 | 7.328 | 0.524 | 42.694 | 103.850 | 0.000 | 189.624 | NA |
| V2-F | 447 | 24 | 447 | 12.004 | 7.328 | 0.524 | 42.694 | 103.850 | 0.000 | 193.415 | NA |
| GeometryEvidence | 447 | 24 | 447 | 11.555 | 7.328 | 0.524 | 42.694 | 103.850 | 0.000 | 201.828 | NA |
| GEKR | 447 | 24 | 447 | 10.639 | 7.328 | 0.524 | 42.694 | 103.850 | 355.188 | 210.977 | NA |

版本空间、墙体及工程关系的同输入比较已在第 7/9 节给出，同工况性能在第 10 节给出。V2 旧报告中不同任务子集的均值不混入本次同输入表；旧的大型学习模型复现和 native 26.1 兼容性检查仍留在 V2 报告，没有冒充本次新增实验。

## 12. 定性案例与失败边界

开发建筑示例固定为 4205_4_24_34_118 的内部严重缺失条件，用于展示机制。历史失败图按内部 missing L3 中 GEKR 空间 F1 最低、再按 ID 排序选择；在该建筑中展示楼层空间 F1 最低的楼层，并以面积误差最大、楼层高度最低依次打破并列。各面板仍标注整栋建筑 F1，图题另外标注所选楼层的 GEKR F1。候选／反馈图优先选择实际发生反馈变化的第一个历史条件。选择规则与每幅图的数据源保存在 `figures/v3/manifest.json`。

![Development mechanism example](../../figures/v3/04_development_mechanism.png)

![Historical failure case](../../figures/v3/05_historical_failure.png)

主要限制如下：

- 观测楼板／顶板分片可能已经携带较强的房间结构线索。缺少这些线索、相邻楼层布局不重复且没有端点或开口证据的内部墙不能唯一恢复。
- 保守上下水平面交集能保留庭院，但对上下轮廓不一致区域可能丢失空间面积；即使房间匹配 F1 很高，体积与围护面仍可能错误。
- 邻层重复不保证同层内部功能一致；高召回候选会引入虚假分隔。学习概率、软保持项和反馈都不能保证完全消除 clean 输入退化。
- 未修改的观测墙和吸附后观测墙必须通过 normalization 记录区分。结构保持是对固定几何及初始空间的软约束，不是原始坐标完全不变的声明。
- 几何派生参考关系与匈牙利匹配对分片方式敏感。工程图谱是研究原型，未完成完整 IFC 规则认证。
- 有界搜索可能遗漏更好的组合，能量间隔只是当前候选假设集合中的不确定性指标；候选概率也不是不存在几何证据时的真实性证明。
- 统一工况可能弱化房间划分错误的热负荷影响。差异化工况仅三个建筑、六个条件，不能据此推导普遍的工程节能收益。

## 13. 审计、交付与复现入口

| check | passed |
| --- | --- |
| V1/V2 inference digest unchanged | True |
| V3 frozen inference/model/config hashes unchanged | True |
| All core methods, candidates and geometry invariants | True |
| All planned energy conditions have measured status | True |
| C/E export identity comparison completed | True |
| Actual SQL annual outputs and conservation | True |
| Energy crosswalk conservation and programme weights | True |
| Building-disjoint training and historical evaluation | True |

关键代码在 `src/fur_v3/` 与 `scripts/v3/`，冻结配置与轻量模型在 `configs/v3/`，逐条件汇总与来源审计在 `results/v3/`，PNG/SVG 在 `figures/v3/`。原始输入、原子单元、全部假设、前后图谱、IDF、SQL 及逐时数据保留在服务器 `/mnt/sda/ubuntu/lkx/papers/paper_fur` 的 `data/v3/` 和 `experiments/v3/`。

按用户最新要求，本次不再把完整原始结果复制到本地。提交仓库的是关键代码、模型参数、必要统计、图表和报告。详细原始路径、输入散列、环境版本和数据保留政策见 `results/v3/server_inventory.json`。

复现命令、指标定义与缓存说明见 [METHODS_AND_REPRODUCIBILITY.md](METHODS_AND_REPRODUCIBILITY.md)；文献来源及“官方实现／机制适配”的边界见 [SOURCE_AUDIT.md](../../references/v3/SOURCE_AUDIT.md)。
