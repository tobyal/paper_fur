# RAEK-V5 R3 实验报告

本报告记录已执行的计算、实际失败与实现边界。依据原始 V5 任务和后续知识机制补充设计，在 `research/v5` 上实施 RDFLib 权威知识图、AND-OR 反向搜索、NetworkX 约束分隔割集、候选动态获取和依赖失效重算。原始数据与完整运行产物保留在服务器 `/mnt/sda/ubuntu/lkx/papers/paper_fur`。

## 1. 执行范围与完成口径

- 重建结果：9062 条，状态分布 `{'ok': 9038, 'empty_or_boundary_failed': 24}`。失败条件也保留在分母与逐案例表中。
- 建筑数量：`{'development': 6, 'historical': 12, 'independent': 12, 'validation': 6}`。历史建筑已参与前期研究，不是全新盲测。
- 新独立受控建筑：12 栋、144 个观测条件；非重复 BSP 楼层、邻接房间合并、L/U/庭院/开放矩形轮廓。它们是合成受控数据，不是公开真实建筑。数据在初始 R0 方法冻结后生成，但 R3 实现修订发生在检查部分独立结果之后，不能将 R3 称为完全未触碰的盲测。
- 能耗条件：582，状态分布 `{'failed': 406, 'ok': 176}`；成功运行中 122 组唯一 SQL 输出通过 8760 小时、引擎/天气/IDF 校验和能量守恒检查。
- 能耗执行阶段统计：`{'EnergyPlus': 406, 'completed': 176}`；分别记录导出、EnergyPlus 和成功仿真后的比较失败。条件数包含按完全相同 IDF/天气/引擎 SHA-256 复用的成功仿真或明确 Fatal 拒绝结果（不复用超时），不能解释为同样数量的独立引擎运行。
- R3 中 582 个条件明确复用已有测量，0 次调用启动了新的引擎计算。复用不改变其成功/失败状态，实际来源路径及标志保存在能耗逐条件表中。
- R3 方法冻结 SHA-256：`ea2494249921380ac814302601c0a5825bb053dc1575e040e357221c4793f4f2`，时间 `2026-11-30T18:09:45.005626+00:00`。初始冻结 SHA-256 为 `7bb171dc6c281bf26313875b72db50008680e2a1dead23de7a86b8b363375e77`，时间 `2026-11-30T15:51:41.036305+00:00`。模型、预算和目标权重沿用初始选择；R3 新增固定 1e-6 精度的整数容量表示，没有按独立结果重新调优。
- 初始 R0 验证集选择：`learned`；详见 `results/v5/model_selection.json`。证据分类器继承冻结的 V4 Horizontal-Robust，恢复操作收益估计仅用开发集；R3 保持这组选型。

### 主要实测结果

- 历史建筑：RAEK Space F1 建筑宏平均 0.91748，Full-V4 0.93269；配对差值 -0.01521，95% 区间 [-0.02813, -0.00432]（区间位于零下方，当前方法平均更差）。30/138 个输入增加了真实缺失墙的覆盖面积。
- 新受控建筑（R3 修订前已检查）：RAEK Space F1 建筑宏平均 0.60276，Full-V4 0.62693；配对差值 -0.02417，95% 区间 [-0.03207, -0.01636]（区间位于零下方，当前方法平均更差）。51/144 个输入增加了真实缺失墙的覆盖面积。
- 新受控建筑的 RAEK 实际反馈轮次中，1 次改善、9 次退化、597 次不变；这些轮次存在建筑内相关性，不能当作独立样本。候选获取确有发生，但不能以调用或新增候选次数代替最终任务收益。
- 新受控建筑的真实能耗成功条件数：Reference 24/24；Full-V4 0/72；Local-Routing 26/72；RAEK-V5 0/72。RAEK 没有成功条件时，无法估计其在新建筑上的能耗误差或相对改进；参考模型成功不代表预测模型已通过工程兼容性检验。
- 依赖干预改变执行序列 266 条，改变所选墙几何 16 条，改变空间划分 22 条。执行路径变化和精度改善分别报告。
- RAEK 自身的逐轮反馈结果：`{'validation': {'improved': 2, 'worsened': 6, 'unchanged': 232}, 'historical': {'improved': 1, 'worsened': 10, 'unchanged': 520}, 'development': {'improved': 0, 'worsened': 6, 'unchanged': 262}, 'independent': {'improved': 1, 'worsened': 9, 'unchanged': 597}}`。反馈可退化或无变化，不以调用次数代替效果。

![实测汇总](../../figures/v5/measured_outcomes.png)

## 2. 实际实现与来源边界

正式 R3 核心文件位于 `src/fur_v5_r3`：`knowledge_graph.py`、`knowledge_state.py`、`dependency_reasoner.py`、`operation_registry.py`、`topology_separator.py`、`adaptive_recovery.py`、`knowledge_refinement.py`、`pipeline.py`。原 `src/fur_v5` 和初始冻结文件保留，正式指标重新运行，未混用初始 V5 方法结果。未改动的基线和路由结果可按 SHA-256 复用。详见 `references/v5/IMPLEMENTATION_PROTOCOL.md` 与 `SOURCE_AUDIT.md`。

RDF 保存知识状态与可执行关系；坐标保存在实体 ID 和几何版本引用的注册表中。候选几何与墙体存在断言分离，操作成功只表示获得候选证据。依赖图通过 requires/produces 决定可执行操作和替代分支；dependsOn/invalidates 驱动实际局部重算。最终空间、边界、归属、配对和宿主从最终 RDF 提取用于 BEM。

操作优先级采用 A×R×T/(C+ε)。当前 R 是按操作类别从开发集估计的 Beta 平滑成功率，成功定义为产生至少一个真墙覆盖比例不低于 0.9 的新候选；C 来自实测耗时归一化。它是操作级先验，尚未实现以完整局部信息状态为输入的条件收益模型。当前观测状态通过 A、目标影响通过 T 进入排序；候选真实性仍由冻结的证据分类器及联合选择处理。

分隔算法在原子单元对偶图上运行有界 s-t 最小割。可靠观测墙固定阻断；无几何依据辅助边不可割；有共线锚点的缺口形成知识目标，经恢复操作验证后才能进入候选池。割集只提供组合搜索移动和获取优先级，不直接奖励墙体存在；开放空间假设始终保留。恒零 auxiliary-cut 惩罚移除。

Graph-of-Skills 与 CoG 均属于机制适配，不是原论文完整复现。官方代码固定提交、论文摘要/方法与实现差异见来源核查。尤其不能将 CoG 官方补答函数等同于本项目几何失效传播。RDF 表达本身不被声称具有相对等价规则实现的独立算法增益。

## 3. V4 独立修正

V4 原始能耗条件 445 个；重复仿真条件 0 个。重复实验标签将记录展开为 1309 行；唯一标签展开为 481 行。修正后的汇总与按建筑聚类配对 bootstrap 保存在 `results/v5/v4_revision`，不覆盖 V4。

候选覆盖拆分为空间域覆盖、域内缺失墙覆盖、全部缺失墙覆盖。全局分母包含当前域外缺失结构；无缺失墙的分母不填 1。正常建筑的新增墙误差、同墙 CCR/Cell 差异与拓扑关键候选均单独记录。

## 4. Experiment 1：信息状态诊断

直接证据标志与参考候选支持的对应是可观测线索代理检验，不是每条知识断言的绝对真值。知识缺口定位另按真实缺失墙区域与预测查询区域计算。候选/域不足与选择/划分不足由参考 Oracle 和实际 Space F1 区分；这些参考计算仅在评价模块使用。

| cohort | method | correct_storey_gap_flag | localized_recall |
| --- | --- | --- | --- |
| development | RAEK-V5 | 0.86789 | 0.10723 |
| historical | RAEK-V5 | 0.83128 | 0.10637 |
| independent | RAEK-V5 | 0.70437 | 0.13926 |
| validation | RAEK-V5 | 0.78125 | 0.06819 |

| cohort | information | agreement | observed_flag | reference_candidate_support |
| --- | --- | --- | --- | --- |
| historical | cross_storey | 0.40123 | 0.92387 | 0.41152 |
| historical | horizontal | 0.45988 | 0.70370 | 0.16358 |
| historical | opening | 0.91358 | 0.54115 | 0.45473 |
| historical | wall | 0.74897 | 0.36008 | 0.10905 |
| independent | cross_storey | 0.56151 | 0.37302 | 0.17659 |
| independent | horizontal | 0.81548 | 0.50000 | 0.31548 |
| independent | opening | 0.85317 | 0.14683 | 0.00000 |
| independent | wall | 0.89881 | 0.42262 | 0.32143 |

| cohort | rows | correct |
| --- | --- | --- |
| development | 72 | 0.72222 |
| historical | 138 | 0.73188 |
| independent | 144 | 1.00000 |
| validation | 72 | 0.56944 |

## 5. Experiment 2：依赖推理与受控干预

统一操作库和预算上限，记录实际用量，不假定各方法墙钟耗时相等。Scheduler 四组保持相同空间算法与无反馈条件，分别比较直接选择、正向搜索、无优先级反向搜索与完整优先级反向搜索。

| cohort | method | space_f1 | operation_count | seconds | failed |
| --- | --- | --- | --- | --- | --- |
| historical | Scheduler-Backward | 0.88096 | 85.95455 | 34.20753 | 0 |
| historical | Scheduler-Flat | 0.88189 | 85.00000 | 31.89827 | 0 |
| historical | Scheduler-Forward | 0.88096 | 120.63636 | 34.89354 | 0 |
| historical | Scheduler-Full | 0.88189 | 93.11364 | 35.02271 | 0 |
| independent | Scheduler-Backward | 0.40570 | 43.68750 | 22.59621 | 0 |
| independent | Scheduler-Flat | 0.41500 | 43.00000 | 19.38231 | 0 |
| independent | Scheduler-Forward | 0.40533 | 60.95833 | 24.43892 | 0 |
| independent | Scheduler-Full | 0.40461 | 47.66667 | 23.48364 | 0 |

依赖干预改变执行序列的记录 266 条，改变所选候选 ID 的记录 20 条。候选数量、Space F1 变化及未变化案例见表。ID 变化不是几何改善的充分条件。

| cohort | condition | method | operation_sequence_changed | selected_geometry_changed | space_partition_changed | new_candidate_delta | space_f1_delta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| historical | H0 | Intervention-Remove-Cross | 1.00000 | 0.00000 | 0.09091 | 0.00000 | 0.00000 |
| historical | H0 | Intervention-Replace-Cross | 1.00000 | 0.00000 | 0.09091 | 0.00000 | 0.00000 |
| historical | H3 | Intervention-Remove-Cross | 1.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |
| historical | H3 | Intervention-Replace-Cross | 1.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |
| historical | H5 | Intervention-Remove-Cross | 0.90909 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |
| historical | H5 | Intervention-Replace-Cross | 0.90909 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |
| historical | I4 | Intervention-Remove-Cross | 0.90909 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |
| historical | I4 | Intervention-Replace-Cross | 0.90909 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |
| independent | H0 | Intervention-Remove-Cross | 1.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |
| independent | H0 | Intervention-Replace-Cross | 1.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |
| independent | H3 | Intervention-Remove-Cross | 1.00000 | 0.08333 | 0.00000 | 0.08333 | 0.00000 |
| independent | H3 | Intervention-Replace-Cross | 1.00000 | 0.08333 | 0.00000 | 0.08333 | 0.00000 |
| independent | H5 | Intervention-Remove-Cross | 1.00000 | 0.50000 | 0.41667 | 6.33333 | 0.00307 |
| independent | H5 | Intervention-Replace-Cross | 1.00000 | 0.50000 | 0.41667 | 6.33333 | 0.00307 |
| independent | I4 | Intervention-Remove-Cross | 1.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |
| independent | I4 | Intervention-Replace-Cross | 1.00000 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |

## 6. Experiment 3：候选动态获取

初始候选与新增候选均有来源、执行记录和独立参考标签。正确新增面积采用相对初始覆盖的增量；不以候选条数作为恢复成功。表中 exclusive_new_correct_area 是每个输入的最终减初始覆盖面积，在不同 stage 行中重复记录；false_candidate_area 是整个候选池的错误支持面积，不等于最终选中墙体的错误面积。Topology-Driven-Recovery 在首次空间/工程验证之前执行一次受支持分隔缺口获取，不进入失败反馈循环，因而可以和完整 RAEK 的后续失败回溯分开比较。全部候选路线在 CSV 中。

| cohort | condition | stage | domain_coverage | within_domain_candidate_coverage | global_candidate_coverage | false_candidate_area | exclusive_new_correct_area | oracle_space_f1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| historical | H0 | final | 1.00000 | 0.96570 | 0.96570 | 3815.51396 | 0.00000 | 0.99559 |
| historical | H0 | initial | 1.00000 | 0.96570 | 0.96570 | 2575.79883 | 0.00000 | 0.99559 |
| historical | H3 | final | 1.00000 | 0.88364 | 0.88364 | 3108.69697 | 0.00000 | 0.98449 |
| historical | H3 | initial | 1.00000 | 0.88364 | 0.88364 | 783.64213 | 0.00000 | 0.98449 |
| historical | H4 | final | 0.99934 | 0.91150 | 0.90894 | 4442.47900 | 7.41308 | 0.98375 |
| historical | H4 | initial | 0.96237 | 0.96638 | 0.88358 | 3088.75180 | 7.41308 | 0.98375 |
| historical | H5 | final | 0.99934 | 0.18011 | 0.18011 | 2510.08245 | 13.89353 | 0.93137 |
| historical | H5 | initial | 0.96238 | 0.17945 | 0.17448 | 1517.17755 | 13.89353 | 0.93137 |
| historical | I1 | final | 1.00000 | 0.96570 | 0.96570 | 4169.28947 | 0.00000 | 0.99559 |
| historical | I1 | initial | 1.00000 | 0.96570 | 0.96570 | 2575.79883 | 0.00000 | 0.99559 |
| historical | I4 | final | 1.00000 | 0.18573 | 0.18573 | 2284.03405 | 5.85783 | 0.93409 |
| historical | I4 | initial | 1.00000 | 0.18409 | 0.18409 | 1049.19535 | 5.85783 | 0.93409 |
| independent | H0 | final | 1.00000 | 0.99929 | 0.99929 | 1862.97482 | 0.00000 | 0.38774 |
| independent | H0 | initial | 1.00000 | 0.99929 | 0.99929 | 1388.81137 | 0.00000 | 0.38774 |
| independent | H3 | final | 1.00000 | 0.30321 | 0.30321 | 1521.97960 | 33.37432 | 0.35189 |
| independent | H3 | initial | 1.00000 | 0.12059 | 0.12059 | 1115.14621 | 33.37432 | 0.35189 |
| independent | H4 | final | 1.00000 | 0.98069 | 0.98069 | 1701.76648 | 0.70400 | 0.38023 |
| independent | H4 | initial | 0.96555 | 0.99924 | 0.97380 | 1396.02305 | 0.70400 | 0.38023 |
| independent | H5 | final | 1.00000 | 0.12833 | 0.12833 | 1201.94410 | 35.70733 | 0.35714 |
| independent | H5 | initial | 0.96555 | 0.06788 | 0.06702 | 945.12085 | 35.70733 | 0.35714 |
| independent | I1 | final | 1.00000 | 0.99929 | 0.99929 | 1862.97482 | 0.00000 | 0.38774 |
| independent | I1 | initial | 1.00000 | 0.99929 | 0.99929 | 1388.81137 | 0.00000 | 0.38774 |
| independent | I4 | final | 1.00000 | 0.21600 | 0.21600 | 1167.24496 | 23.92413 | 0.41615 |
| independent | I4 | initial | 1.00000 | 0.17943 | 0.17943 | 915.91890 | 23.92413 | 0.41615 |

| cohort | method | space_f1 | new_candidates | missing_wall_recall | new_wall_precision | false_added_wall_area_m2 |
| --- | --- | --- | --- | --- | --- | --- |
| historical | Adaptive-Operations | 0.88189 | 6.18182 | 0.82103 | 0.97164 | 47.66750 |
| historical | Dependency-Reasoning | 0.88189 | 21.47727 | 0.82111 | 0.96748 | 54.10515 |
| historical | Independent-Selection | 0.87856 | 0.00000 | 0.82002 | 0.97147 | 45.73988 |
| historical | RAEK-V5 | 0.88041 | 28.47727 | 0.82116 | 0.96502 | 59.96375 |
| historical | Topology-Driven-Recovery | 0.88189 | 22.31818 | 0.82116 | 0.96704 | 55.39952 |
| independent | Adaptive-Operations | 0.41500 | 1.25000 | 0.16369 | 0.33324 | 140.23594 |
| independent | Dependency-Reasoning | 0.40461 | 35.35417 | 0.16990 | 0.30556 | 194.89418 |
| independent | Independent-Selection | 0.41436 | 0.00000 | 0.16737 | 0.33553 | 147.61097 |
| independent | RAEK-V5 | 0.40593 | 36.77083 | 0.16991 | 0.30284 | 197.86213 |
| independent | Topology-Driven-Recovery | 0.40428 | 36.18750 | 0.17006 | 0.30401 | 196.70138 |

## 7. Experiment 4：拓扑分隔与严格共同候选池

初始池独立分类/联合搜索/分隔集合对照，以及最终 RAEK 池的三路对照，分别隔离候选获取与选择机制。同墙 CCR 使用完全一致的最终物理墙面，仅替换空间生成途径。完整逐案例结果见 `shared_pool_cases.csv`。

| cohort | condition | method | space_f1 | adjacency_f1 | boundary_element_accuracy |
| --- | --- | --- | --- | --- | --- |
| historical | H0 | FinalPool-Independent | 0.99001 | 0.96952 | 0.99083 |
| historical | H0 | FinalPool-Joint | 0.99246 | 0.98251 | 0.99217 |
| historical | H0 | FinalPool-Separator | 0.99246 | 0.98251 | 0.99217 |
| historical | H0 | SameWalls-CCR | 0.99707 | 0.99366 | 0.99665 |
| historical | H3 | FinalPool-Independent | 0.96972 | 0.92544 | 0.97602 |
| historical | H3 | FinalPool-Joint | 0.96972 | 0.92544 | 0.97602 |
| historical | H3 | FinalPool-Separator | 0.96972 | 0.92544 | 0.97602 |
| historical | H3 | SameWalls-CCR | 0.97171 | 0.92128 | 0.98014 |
| historical | H5 | FinalPool-Independent | 0.86850 | 0.72032 | 0.90684 |
| historical | H5 | FinalPool-Joint | 0.86971 | 0.72135 | 0.90664 |
| historical | H5 | FinalPool-Separator | 0.86971 | 0.72135 | 0.90664 |
| historical | H5 | SameWalls-CCR | 0.85283 | 0.71389 | 0.92341 |
| historical | I4 | FinalPool-Independent | 0.67685 | 0.43697 | 0.71948 |
| historical | I4 | FinalPool-Joint | 0.68976 | 0.44926 | 0.72648 |
| historical | I4 | FinalPool-Separator | 0.68976 | 0.44926 | 0.72648 |
| historical | I4 | SameWalls-CCR | 0.44211 | 0.14540 | 0.80520 |
| independent | H0 | FinalPool-Independent | 0.46069 | 0.24035 | 0.44520 |
| independent | H0 | FinalPool-Joint | 0.47249 | 0.25094 | 0.44673 |
| independent | H0 | FinalPool-Separator | 0.47346 | 0.25148 | 0.44678 |
| independent | H0 | SameWalls-CCR | 0.52373 | 0.28199 | 0.46454 |
| independent | H3 | FinalPool-Independent | 0.51833 | 0.28486 | 0.45276 |
| independent | H3 | FinalPool-Joint | 0.52046 | 0.28571 | 0.45054 |
| independent | H3 | FinalPool-Separator | 0.52046 | 0.28571 | 0.45054 |
| independent | H3 | SameWalls-CCR | 0.53888 | 0.29566 | 0.45504 |
| independent | H5 | FinalPool-Independent | 0.32510 | 0.09845 | 0.28009 |
| independent | H5 | FinalPool-Joint | 0.33057 | 0.10493 | 0.28683 |
| independent | H5 | FinalPool-Separator | 0.33057 | 0.10480 | 0.28658 |
| independent | H5 | SameWalls-CCR | 0.33827 | 0.09988 | 0.39073 |
| independent | I4 | FinalPool-Independent | 0.30682 | 0.09067 | 0.27376 |
| independent | I4 | FinalPool-Joint | 0.30729 | 0.09310 | 0.26827 |
| independent | I4 | FinalPool-Separator | 0.30729 | 0.09310 | 0.26827 |
| independent | I4 | SameWalls-CCR | 0.29185 | 0.07314 | 0.41142 |

| cohort | condition | rows | selected_complete | critical_candidates |
| --- | --- | --- | --- | --- |
| historical | H0 | 74 | 1.00000 | 12.71622 |
| historical | H3 | 65 | 0.98462 | 12.78462 |
| historical | H4 | 64 | 1.00000 | 12.15625 |
| historical | H5 | 98 | 1.00000 | 11.94898 |
| historical | I1 | 20 | 0.85000 | 8.90000 |
| historical | I4 | 36 | 0.94444 | 8.25000 |
| independent | H0 | 2 | 0.00000 | 1.50000 |
| independent | H5 | 1 | 1.00000 | 2.00000 |
| independent | I1 | 2 | 0.00000 | 1.50000 |
| independent | I4 | 3 | 0.00000 | 1.00000 |

| cohort | baseline | building_mean_delta | ci_low | ci_high | buildings |
| --- | --- | --- | --- | --- | --- |
| independent | FinalPool-Independent | 0.00521 | -0.00129 | 0.01267 | 12 |
| independent | FinalPool-Joint | 0.00024 | 0.00000 | 0.00073 | 12 |
| independent | SameWalls-CCR | -0.01524 | -0.03091 | -0.00140 | 12 |
| historical | FinalPool-Independent | 0.00414 | 0.00060 | 0.00856 | 11 |
| historical | FinalPool-Joint | 0.00000 | 0.00000 | 0.00000 | 11 |
| historical | SameWalls-CCR | 0.06448 | 0.04773 | 0.08302 | 11 |

## 8. Experiment 5：失败回溯

实际触发、依赖路径、新操作、候选变更及反馈前后状态均保存在逐楼层 trace 中。汇总含所有方法与条件的实际反馈轮次；同一建筑可能贡献多条记录，不能当作独立建筑样本。

反馈结果：`{'improved': 22, 'worsened': 122, 'unchanged': 6676}`。改善、退化和无变化均保留。

| cohort | method | new_candidates | delta_space_f1 | changed_selection |
| --- | --- | --- | --- | --- |
| historical | Fixed-pool-Refinement | 0.00000 | 0.00000 | 0.00000 |
| historical | Intervention-Remove-Cross | 2.69231 | 0.00000 | 0.00000 |
| historical | Intervention-Replace-Cross | 2.69231 | 0.00000 | 0.00000 |
| historical | RAEK-V5 | 1.85000 | 0.00000 | 0.00000 |
| historical | Repeated-Recovery | 3.00000 | 0.00000 | 0.00000 |
| historical | Without-Dependency | 0.00000 | 0.00000 | 0.00000 |
| historical | Without-Topology | 2.04762 | 0.00000 | 0.00000 |
| historical | Fixed-pool-Refinement | 0.00000 | 0.00000 | 0.00000 |
| historical | Intervention-Remove-Cross | 2.91667 | 0.00000 | 0.08333 |
| historical | Intervention-Replace-Cross | 2.91667 | 0.00000 | 0.08333 |
| historical | RAEK-V5 | 2.60714 | 0.00000 | 0.07143 |
| historical | Repeated-Recovery | 3.43750 | 0.00000 | 0.09375 |
| historical | Without-Dependency | 0.00000 | 0.00000 | 0.00000 |
| historical | Without-Topology | 3.05556 | 0.00000 | 0.08333 |
| historical | RAEK-V5 | 1.42718 | -0.00455 | 0.22330 |
| historical | Without-Dependency | 0.00000 | 0.00000 | 0.00000 |
| historical | Without-Topology | 1.94845 | -0.00056 | 0.18557 |
| historical | Fixed-pool-Refinement | 0.00000 | 0.00000 | 0.00000 |
| historical | Intervention-Remove-Cross | 1.93902 | -0.00427 | 0.26829 |
| historical | Intervention-Replace-Cross | 1.93902 | -0.00427 | 0.26829 |
| historical | RAEK-V5 | 2.34043 | -0.00426 | 0.36879 |
| historical | Repeated-Recovery | 5.26415 | -0.00456 | 0.40566 |
| historical | Without-Dependency | 0.02439 | 0.00000 | 0.01220 |
| historical | Without-Topology | 4.29714 | 0.00086 | 0.39429 |

| cohort | method | rows | failed | space_f1_failure_as_zero | new_candidates | operation_count | feedback_rounds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| historical | Fixed-pool-Refinement | 44 | 0 | 0.88189 | 21.47727 | 106.20455 | 3.27273 |
| historical | RAEK-V5 | 44 | 0 | 0.88041 | 28.47727 | 116.70455 | 4.50000 |
| historical | Repeated-Recovery | 44 | 0 | 0.87989 | 41.86364 | 130.25000 | 5.86364 |
| historical | Without-Refinement | 44 | 0 | 0.88189 | 21.47727 | 93.11364 | 0.00000 |
| historical | Without-Topology | 44 | 0 | 0.88170 | 38.36364 | 119.18182 | 5.84091 |
| independent | Fixed-pool-Refinement | 48 | 0 | 0.40461 | 35.35417 | 61.16667 | 3.37500 |
| independent | RAEK-V5 | 48 | 0 | 0.40593 | 36.77083 | 65.52083 | 4.04167 |
| independent | Repeated-Recovery | 48 | 0 | 0.40063 | 50.33333 | 77.66667 | 5.10417 |
| independent | Without-Refinement | 48 | 0 | 0.40461 | 35.35417 | 47.66667 | 0.00000 |
| independent | Without-Topology | 48 | 0 | 0.40504 | 40.64583 | 58.04167 | 3.83333 |

## 9. Experiment 6：完整方法与消融

以下为建筑宏平均和失败按零计分的 Space F1；不可将历史版本均值当作新建筑泛化证据。Oracle Routing 仅供评价参照。

| cohort | method | rows | failed | space_f1_building_macro | space_f1_failure_as_zero | adjacency_f1_building_macro | wall_surface_f1_building_macro | false_added_wall_area_m2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| historical | Building-Routing | 138 | 1 | 0.92494 | 0.91543 | 0.84216 | 0.98622 | 181.60493 |
| historical | CCR-Full | 138 | 2 | 0.68194 | 0.67810 | 0.54173 | 0.93214 | 0.00000 |
| historical | Full-V4 | 138 | 0 | 0.93269 | 0.92976 | 0.85993 | 0.98847 | 125.81872 |
| historical | GEKR-V3 | 138 | 0 | 0.88703 | 0.88212 | 0.77525 | 0.97021 | 388.79586 |
| historical | GeometryEvidence | 138 | 3 | 0.84924 | 0.82902 | 0.70051 | 0.97002 | 393.34632 |
| historical | Local-Routing | 138 | 2 | 0.90573 | 0.89075 | 0.80273 | 0.97394 | 429.15856 |
| historical | Oracle-Routing | 138 | 0 | 0.93285 | 0.92993 | 0.85982 | 0.98097 | 313.62265 |
| historical | RAEK-V5 | 138 | 0 | 0.91748 | 0.91551 | 0.82460 | 0.97660 | 73.70283 |
| historical | V2-C | 138 | 3 | 0.83859 | 0.81425 | 0.66695 | 0.97319 | 153.14251 |
| historical | Without-Dependency | 138 | 0 | 0.92016 | 0.91830 | 0.82960 | 0.97705 | 62.13643 |
| historical | Without-Refinement | 138 | 0 | 0.91946 | 0.91756 | 0.82829 | 0.97681 | 68.66652 |
| historical | Without-Topology | 138 | 0 | 0.91926 | 0.91736 | 0.82766 | 0.97643 | 77.81909 |
| independent | Building-Routing | 144 | 0 | 0.64158 | 0.64158 | 0.48078 | 0.91113 | 152.82316 |
| independent | CCR-Full | 144 | 2 | 0.61723 | 0.61723 | 0.45736 | 0.92154 | 0.00000 |
| independent | Full-V4 | 144 | 0 | 0.62693 | 0.62693 | 0.47132 | 0.90848 | 165.30485 |
| independent | GEKR-V3 | 144 | 0 | 0.67004 | 0.67004 | 0.50949 | 0.92716 | 73.94089 |
| independent | GeometryEvidence | 144 | 0 | 0.66814 | 0.66814 | 0.50399 | 0.92740 | 82.20527 |
| independent | Local-Routing | 144 | 0 | 0.64588 | 0.64588 | 0.48438 | 0.90755 | 179.95145 |
| independent | Oracle-Routing | 144 | 0 | 0.67894 | 0.67894 | 0.51941 | 0.92301 | 101.82872 |
| independent | RAEK-V5 | 144 | 0 | 0.60276 | 0.60276 | 0.44717 | 0.89068 | 232.24550 |
| independent | V2-C | 144 | 0 | 0.66014 | 0.66014 | 0.48904 | 0.91498 | 64.59778 |
| independent | Without-Dependency | 144 | 0 | 0.61970 | 0.61970 | 0.46546 | 0.90536 | 158.94685 |
| independent | Without-Refinement | 144 | 0 | 0.60301 | 0.60301 | 0.44754 | 0.89162 | 227.40568 |
| independent | Without-Topology | 144 | 0 | 0.59900 | 0.59900 | 0.44334 | 0.88855 | 243.06456 |

按建筑聚类的配对差值及 95% bootstrap 区间：

| cohort | baseline | metric | building_mean_delta | ci_low | ci_high | buildings |
| --- | --- | --- | --- | --- | --- | --- |
| historical | Full-V4 | space_f1 | -0.01521 | -0.02813 | -0.00432 | 12 |
| historical | Local-Routing | space_f1 | 0.01175 | 0.00014 | 0.02398 | 12 |
| historical | Without-Dependency | space_f1 | -0.00268 | -0.00537 | -0.00057 | 12 |
| historical | Without-Topology | space_f1 | -0.00178 | -0.00348 | -0.00034 | 12 |
| historical | Without-Refinement | space_f1 | -0.00197 | -0.00381 | -0.00045 | 12 |
| historical | Adaptive-Operations | space_f1 | -0.00268 | -0.00537 | -0.00057 | 12 |
| historical | Dependency-Reasoning | space_f1 | -0.00197 | -0.00381 | -0.00045 | 12 |
| independent | Full-V4 | space_f1 | -0.02417 | -0.03207 | -0.01636 | 12 |
| independent | Local-Routing | space_f1 | -0.04312 | -0.05511 | -0.03127 | 12 |
| independent | Without-Dependency | space_f1 | -0.01694 | -0.02515 | -0.00962 | 12 |
| independent | Without-Topology | space_f1 | 0.00376 | 0.00110 | 0.00655 | 12 |
| independent | Without-Refinement | space_f1 | -0.00025 | -0.00121 | 0.00114 | 12 |
| independent | Adaptive-Operations | space_f1 | -0.01743 | -0.02559 | -0.01023 | 12 |
| independent | Dependency-Reasoning | space_f1 | -0.00025 | -0.00121 | 0.00114 | 12 |

## 10. Experiment 7：真实工程转换与性能

统一/差异化工况沿用 EnergyPlus 23.1、同一天气、材料和 HVAC 模板。运行成功须由真实 SQL 与结束日志确认。预测与参考空间通过体积重叠交叉映射，报告建筑与空间级全年误差、逐时 RMSE 和峰值误差。所有指标及 paired bootstrap 在能耗表中，以下仅摘录主要全年误差。

| cohort | regime | variant | condition | method | rows | failed | heating_building_relative_error | cooling_building_relative_error | heating_crosswalk_annual_zone_nmae | cooling_crosswalk_annual_zone_nmae |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| historical_energy | differential | clean | H0 | Full-V4 | 3 | 0 | 0.01378 | 0.01001 | 0.02246 | 0.01133 |
| historical_energy | differential | clean | H0 | Local-Routing | 3 | 0 | 0.00724 | 0.00205 | 0.01217 | 0.00611 |
| historical_energy | differential | clean | H0 | RAEK-V5 | 3 | 0 | 0.01380 | 0.00996 | 0.02250 | 0.01128 |
| historical_energy | differential | missing_interior_L3_S31 | H0 | Full-V4 | 3 | 0 | 0.01216 | 0.00973 | 0.02093 | 0.01106 |
| historical_energy | differential | missing_interior_L3_S31 | H0 | Local-Routing | 3 | 0 | 0.01187 | 0.00578 | 0.01723 | 0.00901 |
| historical_energy | differential | missing_interior_L3_S31 | H0 | RAEK-V5 | 3 | 0 | 0.01217 | 0.00968 | 0.02097 | 0.01102 |
| historical_energy | differential | missing_interior_L3_S31 | I4 | Full-V4 | 3 | 0 | 0.07829 | 0.28096 | 0.16865 | 0.31958 |
| historical_energy | differential | missing_interior_L3_S31 | I4 | Local-Routing | 3 | 0 | 0.07678 | 0.28035 | 0.16941 | 0.32386 |
| historical_energy | differential | missing_interior_L3_S31 | I4 | RAEK-V5 | 3 | 0 | 0.07941 | 0.28253 | 0.17462 | 0.32579 |
| historical_energy | uniform | clean | H0 | Full-V4 | 3 | 0 | 0.01136 | 0.00865 | 0.01982 | 0.01033 |
| historical_energy | uniform | clean | H0 | Local-Routing | 3 | 0 | 0.00606 | 0.00191 | 0.01119 | 0.00732 |
| historical_energy | uniform | clean | H0 | RAEK-V5 | 3 | 0 | 0.01137 | 0.00861 | 0.01985 | 0.01029 |
| historical_energy | uniform | missing_interior_L3_S31 | H0 | Full-V4 | 3 | 0 | 0.00984 | 0.00863 | 0.01834 | 0.01034 |
| historical_energy | uniform | missing_interior_L3_S31 | H0 | Local-Routing | 3 | 0 | 0.00982 | 0.00554 | 0.01528 | 0.00911 |
| historical_energy | uniform | missing_interior_L3_S31 | H0 | RAEK-V5 | 3 | 0 | 0.00985 | 0.00859 | 0.01836 | 0.01030 |
| historical_energy | uniform | missing_interior_L3_S31 | I4 | Full-V4 | 3 | 0 | 0.10473 | 0.24588 | 0.16354 | 0.27842 |
| historical_energy | uniform | missing_interior_L3_S31 | I4 | Local-Routing | 3 | 0 | 0.10308 | 0.24453 | 0.16365 | 0.27918 |
| historical_energy | uniform | missing_interior_L3_S31 | I4 | RAEK-V5 | 3 | 0 | 0.10556 | 0.24532 | 0.16650 | 0.28159 |
| independent | differential | clean | H0 | Full-V4 | 12 | 12 | — | — | — | — |
| independent | differential | clean | H0 | Local-Routing | 12 | 0 | 0.00766 | 0.00300 | 0.01624 | 0.00771 |
| independent | differential | clean | H0 | RAEK-V5 | 12 | 12 | — | — | — | — |
| independent | differential | missing_interior_L3_S51 | H0 | Full-V4 | 12 | 12 | — | — | — | — |
| independent | differential | missing_interior_L3_S51 | H0 | Local-Routing | 12 | 11 | 0.00443 | 0.03429 | 0.10452 | 0.12139 |
| independent | differential | missing_interior_L3_S51 | H0 | RAEK-V5 | 12 | 12 | — | — | — | — |
| independent | differential | missing_interior_L3_S51 | I4 | Full-V4 | 12 | 12 | — | — | — | — |
| independent | differential | missing_interior_L3_S51 | I4 | Local-Routing | 12 | 12 | — | — | — | — |
| independent | differential | missing_interior_L3_S51 | I4 | RAEK-V5 | 12 | 12 | — | — | — | — |
| independent | uniform | clean | H0 | Full-V4 | 12 | 12 | — | — | — | — |
| independent | uniform | clean | H0 | Local-Routing | 12 | 0 | 0.00682 | 0.00346 | 0.01297 | 0.00412 |
| independent | uniform | clean | H0 | RAEK-V5 | 12 | 12 | — | — | — | — |
| independent | uniform | missing_interior_L3_S51 | H0 | Full-V4 | 12 | 12 | — | — | — | — |
| independent | uniform | missing_interior_L3_S51 | H0 | Local-Routing | 12 | 11 | 0.00017 | 0.01273 | 0.10672 | 0.04149 |
| independent | uniform | missing_interior_L3_S51 | H0 | RAEK-V5 | 12 | 12 | — | — | — | — |
| independent | uniform | missing_interior_L3_S51 | I4 | Full-V4 | 12 | 12 | — | — | — | — |
| independent | uniform | missing_interior_L3_S51 | I4 | Local-Routing | 12 | 12 | — | — | — | — |
| independent | uniform | missing_interior_L3_S51 | I4 | RAEK-V5 | 12 | 12 | — | — | — | — |

| cohort | regime | baseline | metric | buildings | building_mean_delta | ci_low | ci_high |
| --- | --- | --- | --- | --- | --- | --- | --- |
| historical_energy | differential | Full-V4 | heating_building_relative_error | 3 | 0.00038 | -0.00001 | 0.00085 |
| historical_energy | differential | Full-V4 | cooling_building_relative_error | 3 | 0.00049 | 0.00026 | 0.00083 |
| historical_energy | differential | Full-V4 | heating_crosswalk_annual_zone_nmae | 3 | 0.00202 | 0.00110 | 0.00322 |
| historical_energy | differential | Full-V4 | cooling_crosswalk_annual_zone_nmae | 3 | 0.00204 | -0.00021 | 0.00609 |
| historical_energy | uniform | Full-V4 | heating_building_relative_error | 3 | 0.00028 | -0.00004 | 0.00067 |
| historical_energy | uniform | Full-V4 | cooling_building_relative_error | 3 | -0.00021 | -0.00035 | -0.00006 |
| historical_energy | uniform | Full-V4 | heating_crosswalk_annual_zone_nmae | 3 | 0.00101 | 0.00040 | 0.00206 |
| historical_energy | uniform | Full-V4 | cooling_crosswalk_annual_zone_nmae | 3 | 0.00103 | -0.00003 | 0.00296 |

能耗差值只使用双方均成功且具有有效指标的配对条件，不能代表全部失败条件。少于两个有效配对建筑时不估计 bootstrap 区间；建筑数很少时按描述性结果解释。

## 11. 实际定性图

按新增正确覆盖面积选择示例，并额外覆盖独立建筑与实际反馈退化。它们是用于解释机制的极值案例，不代表总体分布；总体结论来自完整表和建筑聚类比较。

案例 `9454_21_61_117_388__missing_interior_L3_S31__H5`，分组 `validation`，楼层 0。整栋建筑 Space F1 为 0.78049，新增正确缺失墙覆盖 188.6400 m²。黑色为观测/已接受围护，橙色为新增候选，绿色为所选结构，红色点线为待查询分隔缺口；参考面板只显示评价真值。

![实际几何过程](../../figures/v5/case_01_geometry.png)

案例 `independent_bsp_11__missing_interior_L3_S51__H3`，分组 `independent`，楼层 1。整栋建筑 Space F1 为 0.55172，新增正确缺失墙覆盖 151.0446 m²。黑色为观测/已接受围护，橙色为新增候选，绿色为所选结构，红色点线为待查询分隔缺口；参考面板只显示评价真值。

![实际几何过程](../../figures/v5/case_02_geometry.png)

案例 `1028_17_46_89_255__clean__H4`，分组 `validation`，楼层 2。整栋建筑 Space F1 为 0.94444，新增正确缺失墙覆盖 0.0000 m²。黑色为观测/已接受围护，橙色为新增候选，绿色为所选结构，红色点线为待查询分隔缺口；参考面板只显示评价真值。

![实际几何过程](../../figures/v5/case_03_geometry.png)

![实际执行依赖路径](../../figures/v5/executed_dependency_paths.png)

实际反馈退化示例：`independent_bsp_01__clean__H5`（independent），楼层 2、第 1 轮。新增 1 个候选后，楼层 Space F1 从 0.72727 变为 0.66667。该例按独立受控建筑中最负的单轮差值选取，是失败机制示例，不代表总体均值。图中反馈前后空间来自同一条实际 trace，参考几何仅用于评价。

![实际反馈前后](../../figures/v5/refinement_episode.png)

## 12. 失败、限制与审计

重建失败和空空间/边界失败见 `results/v5/tables/failures.csv`；能耗失败见 `energy_cases.csv` 和服务器对应 `process.log`、`eplusout.err`。失败不会被替换为估计能耗。局部恢复采用楼层范围，整体工程组装仍重新检查跨层边界，不能声称实现了任意多边形区域级增量 BEM。

程序异常的堆栈与保留下来的逐层预算、未解决目标见 `results/v5/failure_audit.json`。这类异常单列为执行失败，不解释为正确完成但几何精度较低。`unresolved_goals` 统计所有当前不可用目标，包括失效的历史目标，不等于只有 Unresolved 枚举状态。

本轮反馈由空间几何、宿主与分隔缺口触发，没有把 EnergyPlus 数值几何拒绝再回传到重建控制器。极小退化面及配对面顶点不一致等失败作为工程兼容性结果保留，不能把 RDF/几何验证通过等同于全年仿真必然成功。真实错误摘录见 `results/v5/energy_failure_diagnosis.json`。

RDF 和具体几何实现中的实体状态、操作前置条件、预算、受支持缺口、最终 RDF 几何一致性、原版本文件哈希均经审计。原 V4 冻结文件 71 项保持不变。本次审核全部 V5 方法的 4376 个完整几何视图；RAEK 主方法的实际失效更新统计为 `{'operations': 41872, 'new_candidate_operations': 2852, 'invalidations': 329111, 'refinements': 1646, 'final_snapshot_integer_cuts': 3635}`。

初始冻结版本暴露两个结构问题：各楼层执行记录的局部 ID 在全楼合并时碰撞；部分核心操作与输出知识使用同一节点。R1 只修正导出溯源。R2 从注册开始分开操作和知识节点，执行记录使用包含操作作用域的唯一 ID，按 logicalName 保持调度顺序；重复恢复对照补齐既定的下游重算预算预留，整体组装拒绝未绑定操作。初始 6113 条记录仍在 `experiments/v5`；完整 R2 的 9062 条重建、560 条共同池对照、582 个能耗条件均保留在 `experiments/v5_r2`，其统计快照在 `reporting_snapshot`，不能把 R2 审计失败隐藏为通过。

R2 全量审计发现浮点最小割的数值不一致：已知独立建筑干预案例返回割值 13.3182232557，却在分隔边集合中包含容量 1e9 的无支持辅助边。该记录违反既定禁止边约束。R3 继承 R2 的类型修正，将容量按固定 1e-6 数值精度转为整数，在每次最小割之后严格检查返回割值等于割边容量之和，再拒绝含禁止边的方案。该数值精度没有通过测试集指标选择。已知失败案例和三项回归检查在 `revision_checks_r3.json`；所有受影响方法重新执行，完整 R2–R3 指标对照在 `revision_r2_r3_comparison.csv`。4376 个最终图通过操作/输出分离、唯一执行、整数割集证书、受支持缺口及 BEM 几何往返检查。

R2 和 R3 均为检查独立数据后的实现纠错，不是事前注册的完全盲测。没有重选证据分类器、操作收益先验、空间目标权重或预算。不能以纠错后的表现掩盖初始失败；三个阶段的冻结文件、修订检查和结果快照分别保留。R3 能耗按完全相同 IDF/天气/引擎哈希复用已实测成功或明确 Fatal 拒绝结果，不复用超时；条件数不是新启动 EnergyPlus 的次数，失败复用也不改变失败状态。

48 的操作预算按楼层计算，192 的空间搜索预算也按楼层计算；表中的操作与假设数量是建筑总和。`peak_rss_mb` 是案例进程累计内存高水位，不是各方法隔离峰值。历史基线混有原测量复用和缓存加载后重评价，两者成本不直接作为 V5 的速度比较。能耗 crosswalk 是按体积重叠分摊的统计映射，不能解释为对分割热区重新进行物理仿真；峰值为逐小时平均负荷峰值。能耗表的 runtime_seconds 是来源仿真的实测耗时；逐条件 seconds 包括本次导出、缓存读取及比较，不可混作新的引擎运行时间。

开发修订记录见 `IMPLEMENTATION_PROTOCOL.md`，调试失败保留在服务器，不混入正式评价。V5 `cell_view.py` 对精度归整后塌缩为空的单元作数值过滤；新数据基线共用该兼容适配，V3/V4 原代码未变。全部运行的有限搜索不保证全局最优；拓扑可分隔不证明真实存在墙体；新建筑为受控合成，真实建筑外部泛化尚未建立。

## 13. 复现与资源索引

环境与初始选择见 `configs/v5/frozen_protocol.json`；正式纠错版本见 `configs/v5/frozen_protocol_r3.json`。初始数据与开发入口仍在 `scripts/v5`。正式 R3 重现入口为 `scripts/v5_r3/execute.py`，依次执行独立的 `run_matrix.py`、`shared_pool.py`、`run_energy.py`、汇总、审计、图和报告。不得重跑选择覆盖冻结文件。

服务器原始目录：`data/v5/independent`；初始开发、确认与运行在 `experiments/v5`，正式修订运行在 `experiments/v5_r3`。每个 R3 输入下的 `level_*/initial`、`level_*/final`、`level_*/trace.json` 和 `final_graph` 保存完整 RDF、几何引用、操作路径、候选、分隔方案和反馈；R3 不依赖事后 ID 修补。目录体积和文件数见 `results/v5/server_inventory.json`；七组实验与具体方法的映射见 `configs/v5/experiment_groups.json`。Git/本地仅保存关键代码、配置、紧凑表、必要图与本报告，不复制原始几何、全部图谱或逐时 SQL。体积较大的 `operations_cases.csv`、`separator_groups_cases.csv`、`diagnosis_cases.csv` 仅保留在服务器 `results/v5/tables`；相应汇总表随报告交付，排除清单记录在 `key_files_manifest.json`。
