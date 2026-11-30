# 建筑工程信息可用性与知识联合推断研究：V4 实验报告

## 1. 实际完成范围与结论边界

本版在 `ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur` 执行，继承 V3 提交 `30075f71d9c5b98a56723bfaf7dfb8368bd036fe`，研究分支为 `research/v4`。V1—V3 推断实现与既有结果保持不变。冻结摘要为 `93a0f4d704fefbfd1b1eae91890cc413304b3f8d24489e44542890095f6842e4`，最终重新核验 71 个推断、协议与模型文件。

实际构建 1024 个信息条件，正式评价 664/664 个条件，得到 7922 条方法结果；状态为 `{"ok": 7903, "empty_or_boundary_failed": 19}`。评价专用 Oracle 1328 条，分类器条件结果 11952 条，特征对应空间重建 1692 条。实际能耗条件 445 条，状态为 `{"ok": 441, "failed": 4}`。方法条件数与独立 EnergyPlus 执行数不同，完全一致的输入允许以散列复用既有真实仿真。

本版聚焦信息可用性及独立增益。历史测试建筑在此前版本已经使用；这里是冻结后的历史版本对照，不能解释为全新盲测泛化。不存在真实建筑实测能耗验证。报告中的均值、失败数及配对样本数均来自保存的实际结果。

本轮核心现象：在 11 栋历史建筑的严重内部缺失配对条件中，H3 将冻结 GEKR-V3 空间 F1 从 H0 的 0.99246 降至 0.79160；适配分类器+相同原子单元恢复到 0.96972，再加原联合引擎为 0.97218。这一子集的主要改善来自证据适配，联合引擎的增量应单独按配对统计评价。

## 2. 数据、划分及观测信息干预

原始清单为 72 栋唯一建筑，开发/验证/历史分别为 44/13/15；核心 24 栋为 6/6/12。本版使用全部 57 栋开发与验证建筑和 12 栋核心历史建筑，共 69 栋；其余 3 栋历史建筑未加入本轮评价。建筑及其全部缺陷和信息条件始终位于同一划分，继承既有源案例去重分组。600 个训练/验证条件与正式条件有重叠，不能相加当作独立样本。

H0—H3 覆盖 clean、内部墙缺失 L1/L3、外部墙缺失 L3，并保留既有全部 23 个能耗输入的 H0。L1/L3 继承原有 eligible 墙面 5%/30% 删除协议与种子 31。H4/H5/I1—I4 覆盖完整及内部墙严重缺失条件；某建筑无相应缺陷时不伪造样本。H0 原样复用 V3 预处理及输入散列。

| 条件 | 实际观测干预及解释边界 |
| --- | --- |
| H0 | 原有观测水平面分片。 |
| H1/H2 | 分别对正/负水平法向组作同标高合并；这是法向分组代理，不声称无歧义识别物理楼板/顶板。共享标高可同时影响相邻楼层的证据。 |
| H3 | 合并同标高全部水平多边形，去掉共线内部细分顶点（容差 1e-8），保留并集范围与洞；垂直面不变。 |
| H4 | 在按序选定标高的水平并集内部裁去确定性矩形；实际面积损失和新边界写入审计。水平缺口可能被原流程解释为洞或围护缺陷。 |
| H5 | H3 + H4 + 20% 不透明垂直面删除，属于组合退化。 |
| I1 | 确定性删除 50% 玻璃面；原不透明墙洞仍保留，不能理解为完全消除开口信息。 |
| I2 | 奇数观测楼层删除 50% 不透明墙面；同时改变本层及邻层证据，并非纯粹遮蔽 cross-storey 特征。 |
| I3 | 25% 墙面的两端各缩短 20%，洞随面作仿射缩放。 |
| I4 | H3 + I1 + I2 + I3。 |

所有操作只输入相应观测几何，不读取 clean、reference、缺陷标签或原始被删墙。真值只进入训练标签与独立评价。输入逐标高面积、接缝长度、对称差及面数保存在 `data/v4/geometry_audits/`；汇总见 `information_cases.csv`。

| split | condition | inputs | buildings | formal | training |
| --- | --- | --- | --- | --- | --- |
| development | H0 | 100 | 44 | 24 | 88 |
| development | H1 | 100 | 44 | 24 | 88 |
| development | H2 | 100 | 44 | 24 | 88 |
| development | H3 | 100 | 44 | 24 | 88 |
| development | H4 | 12 | 6 | 12 | 12 |
| development | H5 | 12 | 6 | 12 | 12 |
| development | I1 | 12 | 6 | 12 | 12 |
| development | I2 | 12 | 6 | 12 | 12 |
| development | I3 | 12 | 6 | 12 | 12 |
| development | I4 | 12 | 6 | 12 | 12 |
| test | H0 | 52 | 12 | 52 | 0 |
| test | H1 | 46 | 12 | 46 | 0 |
| test | H2 | 46 | 12 | 46 | 0 |
| test | H3 | 46 | 12 | 46 | 0 |
| test | H4 | 23 | 12 | 23 | 0 |
| test | H5 | 23 | 12 | 23 | 0 |
| test | I1 | 23 | 12 | 23 | 0 |
| test | I2 | 23 | 12 | 23 | 0 |
| test | I3 | 23 | 12 | 23 | 0 |
| test | I4 | 23 | 12 | 23 | 0 |
| validation | H0 | 38 | 13 | 24 | 26 |
| validation | H1 | 38 | 13 | 24 | 26 |
| validation | H2 | 38 | 13 | 24 | 26 |
| validation | H3 | 38 | 13 | 24 | 26 |
| validation | H4 | 12 | 6 | 12 | 12 |
| validation | H5 | 12 | 6 | 12 | 12 |
| validation | I1 | 12 | 6 | 12 | 12 |
| validation | I2 | 12 | 6 | 12 | 12 |
| validation | I3 | 12 | 6 | 12 | 12 |
| validation | I4 | 12 | 6 | 12 | 12 |

H3 的 94 个核心配对输入未出现相对 H0 的归一化垂直坐标变化，见 `normalization_diagnostic.json`。该检查用于排除本轮 H3 的 M1 坐标混杂，不等价于证明所有干预都与归一化无关。

## 3. 方法继承、受控对照及冻结选择

沿用 V3 观测几何预处理、候选生成、14 维特征、原子空间单元、联合目标、工程知识与 EnergyPlus 转换。V4 新增信息干预、候选覆盖/Oracle、特征训练与规则、严格共享假设消融、备选空间诊断及外部恢复过滤。没有把机制适配宣称为新的官方上游推断。

| 方法 | 本轮定义 |
| --- | --- |
| GeometryEvidence | 冻结 V3 概率与阈值，候选墙加入后使用 CCR 重建。 |
| Classifier-Cell | 同一冻结概率、阈值和候选池，直接使用与 GEKR 完全相同的原子单元分区。 |
| GEKR-V3 | 原冻结分类器和联合目标/反馈。 |
| V4-Evidence / V4-Classifier-Cell | 仅换成选定适配分类器，分别用 CCR / 同一原子单元。 |
| GEKR-Adapted | 适配分类器 + 原 V3 联合推断。 |
| GEKR-V4 | 在共同原始候选池上使用验证集选出的额外惩罚；最终两个权重均为零，因此应与 GEKR-Adapted 相同。 |
| Full-V4 | 选定 EvidenceAware 外部恢复 + 适配分类器 + 上述选定联合推断，代表完整 GEKR-V4 流程。 |
| High-Confidence / Conservative | 适配概率阈值 0.8 / 0.95 + 相同原子单元；是保守选择对照，不是可信区间。 |
| CCR-Full / V2-C | 继承原路线，按规定 H0 及部分信息条件执行。 |

训练仅使用 development；验证集选 C、阈值、改进与外部策略。Logistic C∈{0.1,1,3}，阈值∈{0.35,0.5,0.65,0.8}；每栋建筑内面积加权、建筑间等权。选择指标为先按条件、再按建筑等权的候选面积 F1。Horizontal-Robust 仅用 H0—H3 拟合，其阈值/参数选择仍使用可用验证信息条件；Multi-Evidence 使用全部训练条件。All-Evidence 与 Multi-Evidence 的训练定义相同，作为特征表中的别名对照，不算独立方法收益。

| model | C | threshold | condition_building_macro_f1 | precision | recall | f1 | brier | accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Horizontal-Robust | 3.00000 | 0.50000 | 0.89933 | 0.95441 | 0.92570 | 0.93983 | 0.01927 | 0.97989 |
| Multi-Evidence | 3.00000 | 0.65000 | 0.89723 | 0.95914 | 0.91994 | 0.93913 | 0.01974 | 0.97977 |

最终采用 Horizontal-Robust（C=3、阈值 0.5）。对 96 个核心开发/验证条件，额外惩罚考察“被选墙未实现为分隔边界的长度”权重 0/0.3/1，以及“原可信空间的面积变化×选择不确定度”权重 0/0.5/2；固定原 top-six 反馈假设池，近似并列阈值 0.15。验证结果如下：

| method | space_f1 | wall_surface_f1 | false_added_wall_area_m2 |
| --- | --- | --- | --- |
| Adapted-Classifier-Cell | 0.90407 | 0.96958 | 626.48924 |
| Adapted-GEKR | 0.91588 | 0.96970 | 618.07520 |
| Frozen-GEKR | 0.85510 | 0.96270 | 596.88987 |
| V4-grid-0 | 0.91588 | 0.96970 | 618.07520 |
| V4-grid-1 | 0.91588 | 0.96970 | 618.07520 |
| V4-grid-2 | 0.91588 | 0.96970 | 618.07520 |
| V4-grid-3 | 0.91588 | 0.96964 | 615.62021 |
| V4-grid-4 | 0.91588 | 0.96964 | 615.62021 |
| V4-grid-5 | 0.91588 | 0.96964 | 615.62021 |
| V4-grid-6 | 0.91545 | 0.96943 | 615.76949 |
| V4-grid-7 | 0.91545 | 0.96943 | 615.76949 |
| V4-grid-8 | 0.91545 | 0.96943 | 615.76949 |

零额外权重获选，不能宣称新增两项约束改善了重建。外部策略验证表如下；EvidenceAware 与额外 StructurePreserving 策略指标相同，最终选 EvidenceAware。

| policy | space_f1 | wall_surface_f1 | false_added_wall_area_m2 |
| --- | --- | --- | --- |
| EvidenceAware | 0.98516 | 0.98795 | 295.36987 |
| Original | 0.98516 | 0.98674 | 329.99400 |
| StructurePreserving | 0.98516 | 0.98795 | 295.36987 |

## 4. E1/E2 水平及多源信息消融

下表统一限定历史建筑的内部墙严重缺失条件，逐建筑等权，避免把不同条件的 clean/缺陷组成差异当作信息效应。完整条件均值、建筑宏平均、clean 与其他缺陷分别见 `geometry_overall.csv`、`geometry_by_defect.csv` 和 `clean_preservation.csv`。

空间 F1（IoU≥0.5 的三维空间匹配）：

| condition | GeometryEvidence | Classifier-Cell | GEKR-V3 | V4-Classifier-Cell | GEKR-Adapted | Full-V4 |
| --- | --- | --- | --- | --- | --- | --- |
| H0 | 0.99001 | 0.99001 | 0.99246 | 0.99001 | 0.99246 | 0.99246 |
| H1 | 0.79176 | 0.80025 | 0.80025 | 0.96972 | 0.97218 | 0.97218 |
| H2 | 0.99001 | 0.99001 | 0.99246 | 0.99001 | 0.99246 | 0.99246 |
| H3 | 0.79160 | 0.79160 | 0.79160 | 0.96972 | 0.97218 | 0.97218 |
| H4 | 0.87646 | 0.95580 | 0.96820 | 0.92625 | 0.92916 | 0.95998 |
| H5 | 0.63342 | 0.69851 | 0.70084 | 0.86729 | 0.87467 | 0.89504 |
| I1 | 0.84210 | 0.84210 | 0.88306 | 0.83643 | 0.85537 | 0.85537 |
| I2 | 0.99276 | 0.99276 | 0.99521 | 0.99001 | 0.99246 | 0.99539 |
| I3 | 0.90669 | 0.90669 | 0.92571 | 0.93727 | 0.95066 | 0.95066 |
| I4 | 0.62285 | 0.62285 | 0.62285 | 0.67685 | 0.70088 | 0.70088 |

邻接 F1：

| condition | GeometryEvidence | Classifier-Cell | GEKR-V3 | Full-V4 |
| --- | --- | --- | --- | --- |
| H0 | 0.96952 | 0.96952 | 0.98251 | 0.98251 |
| H1 | 0.53832 | 0.56037 | 0.56037 | 0.93842 |
| H2 | 0.96952 | 0.96952 | 0.98251 | 0.98251 |
| H3 | 0.54917 | 0.54917 | 0.54917 | 0.93842 |
| H4 | 0.71539 | 0.92042 | 0.94396 | 0.92648 |
| H5 | 0.39098 | 0.45793 | 0.46006 | 0.78984 |
| I1 | 0.62515 | 0.62515 | 0.70582 | 0.64408 |
| I2 | 0.97672 | 0.97672 | 0.98970 | 0.98847 |
| I3 | 0.73712 | 0.73712 | 0.78584 | 0.86864 |
| I4 | 0.37344 | 0.37344 | 0.37344 | 0.46463 |

H1/H2 的变化必须结合有符号水平面和共享标高解释；H4/H5/I2/I4 含新增几何缺损，不能作为仅改变信息表达的 H3 同义对照。具体信息损失量可在逐案例信息审计表复核。

上述严重内部缺失子集的实际分母：

| condition | conditions | buildings |
| --- | --- | --- |
| H0 | 11 | 11 |
| H1 | 11 | 11 |
| H2 | 11 | 11 |
| H3 | 11 | 11 |
| H4 | 11 | 11 |
| H5 | 11 | 11 |
| I1 | 11 | 11 |
| I2 | 11 | 11 |
| I3 | 11 | 11 |
| I4 | 11 | 11 |

在这一相同缺陷子集，冻结 GEKR-V3 的空间 F1 从 H0 的 0.99246 变为 H3 的 0.79160（差 -0.20086）。H3 中，冻结 Classifier-Cell 为 0.79160，适配 Classifier-Cell 为 0.96972，适配联合推断为 0.97218，完整 V4 为 0.97218。这些数值分别约束对表达变化、分类器适配、联合引擎及外部恢复的解释。

## 5. E3 候选覆盖、独占来源与 Oracle

候选覆盖按当前 footprint 内部的真值缺失墙面积计算，排除 footprint 边界带（0.03 m）；它侧重内部候选，不代表全部外部围护恢复。来源可重叠，不能直接相加。`exclusive_coverage` 是仅该来源覆盖的部分，`source_overlap_cases.csv` 保存两两交集。无 eligible 缺失墙时 coverage 留空，分析候选瓶颈时使用严重内部缺失子集。

| condition | source | coverage | exclusive_coverage | false_candidate_area_m2 |
| --- | --- | --- | --- | --- |
| H0 | adjacent_storey | 0.88948 | 0.00000 | 442.69445 |
| H0 | all | 1.00000 | 1.00000 | 2768.14309 |
| H0 | collinear_gap | 0.06748 | 0.00000 | 193.09418 |
| H0 | initial_ccr | 0.00000 | 0.00000 | 0.00000 |
| H0 | opening_host | 0.24218 | 0.00000 | 0.00000 |
| H0 | v1_horizontal | 1.00000 | 0.08459 | 2459.00291 |
| H0 | wall_extension | 0.04433 | 0.00000 | 489.89291 |
| H1 | adjacent_storey | 0.88948 | 0.49090 | 442.69445 |
| H1 | all | 0.91545 | 0.91545 | 2178.93191 |
| H1 | collinear_gap | 0.06748 | 0.00000 | 193.09418 |
| H1 | initial_ccr | 0.00000 | 0.00000 | 0.00000 |
| H1 | opening_host | 0.24218 | 0.02593 | 0.00000 |
| H1 | v1_horizontal | 0.17371 | 0.00004 | 1597.33964 |
| H1 | wall_extension | 0.04433 | 0.00000 | 489.89291 |
| H2 | adjacent_storey | 0.88948 | 0.00000 | 442.69445 |
| H2 | all | 1.00000 | 1.00000 | 2652.21736 |
| H2 | collinear_gap | 0.06748 | 0.00000 | 193.09418 |
| H2 | initial_ccr | 0.00000 | 0.00000 | 0.00000 |
| H2 | opening_host | 0.24218 | 0.00000 | 0.00000 |
| H2 | v1_horizontal | 1.00000 | 0.08459 | 2336.71009 |
| H2 | wall_extension | 0.04433 | 0.00000 | 489.89291 |
| H3 | adjacent_storey | 0.88948 | 0.61104 | 442.69445 |
| H3 | all | 0.91541 | 0.91541 | 1023.04473 |
| H3 | collinear_gap | 0.06748 | 0.00000 | 193.09418 |
| H3 | initial_ccr | 0.00000 | 0.00000 | 0.00000 |
| H3 | opening_host | 0.24218 | 0.02593 | 0.00000 |
| H3 | v1_horizontal | 0.00000 | 0.00000 | 0.00000 |
| H3 | wall_extension | 0.04433 | 0.00000 | 489.89291 |
| H4 | adjacent_storey | 0.82435 | 0.00000 | 1102.81485 |
| H4 | all | 0.91453 | 0.91453 | 3280.20008 |
| H4 | collinear_gap | 0.05955 | 0.00000 | 150.58145 |
| H4 | initial_ccr | 0.00000 | 0.00000 | 0.00000 |
| H4 | opening_host | 0.22110 | 0.00000 | 0.00000 |
| H4 | v1_horizontal | 0.91453 | 0.06927 | 2352.90953 |
| H4 | wall_extension | 0.04439 | 0.00000 | 387.63119 |
| H5 | adjacent_storey | 0.69069 | 0.47638 | 1104.14849 |
| H5 | all | 0.74273 | 0.74273 | 1614.97867 |
| H5 | collinear_gap | 0.04502 | 0.00000 | 145.45145 |
| H5 | initial_ccr | 0.00000 | 0.00000 | 0.00000 |
| H5 | opening_host | 0.22153 | 0.05204 | 0.00000 |
| H5 | v1_horizontal | 0.00000 | 0.00000 | 0.00000 |
| H5 | wall_extension | 0.03565 | 0.00000 | 447.04882 |
| I1 | adjacent_storey | 0.88948 | 0.00000 | 442.69445 |
| I1 | all | 1.00000 | 1.00000 | 2768.14309 |
| I1 | collinear_gap | 0.06748 | 0.00000 | 193.09418 |
| I1 | initial_ccr | 0.00000 | 0.00000 | 0.00000 |
| I1 | opening_host | 0.13138 | 0.00000 | 0.00000 |
| I1 | v1_horizontal | 1.00000 | 0.09782 | 2459.00291 |
| I1 | wall_extension | 0.04433 | 0.00000 | 489.89291 |
| I2 | adjacent_storey | 0.75891 | 0.00000 | 426.53127 |
| I2 | all | 1.00000 | 1.00000 | 2743.89218 |
| I2 | collinear_gap | 0.05135 | 0.00000 | 163.05055 |
| I2 | initial_ccr | 0.00000 | 0.00000 | 0.00000 |
| I2 | opening_host | 0.25008 | 0.00000 | 0.00000 |
| I2 | v1_horizontal | 1.00000 | 0.17181 | 2459.00291 |
| I2 | wall_extension | 0.02870 | 0.00000 | 432.62836 |
| I3 | adjacent_storey | 0.82801 | 0.00000 | 442.69445 |
| I3 | all | 1.00000 | 1.00000 | 2821.00173 |
| I3 | collinear_gap | 0.12617 | 0.00000 | 193.09418 |
| I3 | initial_ccr | 0.00000 | 0.00000 | 0.00000 |
| I3 | opening_host | 0.25211 | 0.00000 | 0.00000 |
| I3 | v1_horizontal | 1.00000 | 0.09197 | 2459.00291 |
| I3 | wall_extension | 0.22879 | 0.00000 | 738.16527 |
| I4 | adjacent_storey | 0.69336 | 0.51877 | 426.53127 |
| I4 | all | 0.78399 | 0.78399 | 1085.05145 |
| I4 | collinear_gap | 0.08265 | 0.00193 | 163.05055 |
| I4 | initial_ccr | 0.00000 | 0.00000 | 0.00000 |
| I4 | opening_host | 0.13519 | 0.03002 | 0.00000 |
| I4 | v1_horizontal | 0.00000 | 0.00000 | 0.00000 |
| I4 | wall_extension | 0.12673 | 0.03241 | 598.43291 |

Oracle-Horizontal 仅使用 horizontal 来源中真值重合比例≥0.9 的候选；Oracle-All 使用所有来源的此类候选。两者都在实际原子单元中分区，外部预修复保持相同。它们是受既定候选、阈值、单元和预处理限制的评价参照，不是无限搜索的绝对理论上界，也不会传入实际推断。

| condition | Oracle-Horizontal | Oracle-All |
| --- | --- | --- |
| H0 | 0.99539 | 0.99539 |
| H1 | 0.82481 | 0.97218 |
| H2 | 0.99539 | 0.99539 |
| H3 | 0.79160 | 0.97218 |
| H4 | 0.97113 | 0.97113 |
| H5 | 0.70084 | 0.89183 |
| I1 | 0.99539 | 0.99539 |
| I2 | 0.99539 | 0.99539 |
| I3 | 0.99539 | 0.99539 |
| I4 | 0.62285 | 0.87889 |

比较 Oracle 与分类器空间结果时，需同时检查 fixed-exterior 指标：预修复外部误补不能通过内部候选真值选择撤销。覆盖不足说明当前候选生成缺失可用边界；Oracle 高而分类器低才支持证据判别瓶颈解释。若多个方法和 Oracle 同时退化，现有实验不能据此断言新分类器就能恢复不可辨识结构。

该历史严重内部缺失子集的 H3 Horizontal Oracle 为 0.79160，All Oracle 为 0.97218。结合上节适配结果，其他来源确实提供了可用候选，冻结分类器没有充分利用这些候选；与此同时，All Oracle 相对 H0 的变化仍表明不能把剩余损失全部归因于分类器。该判断局限于这里的固定候选/单元与建筑子集。

## 6. E4/E5 特征贡献、规则与适配分类器

候选真值重合比例≥0.9 为正、≤0.1 为负，中间部分排除并单独计数。特征模型在同一实际候选集上评价；七组为水平分片、墙体连接、跨层、开口、空间、局部几何及全特征，并移除水平/跨层/开口/空间组。全部模型的特征名、系数和验证试验保存于 `configs/v4/models/`。

历史内部严重缺失 H0/H3 候选指标（建筑宏平均）：

| condition | model | area_precision | area_recall | area_f1 | area_brier | area_ece |
| --- | --- | --- | --- | --- | --- | --- |
| H0 | All-Evidence | 0.97105 | 0.98781 | 0.97801 | 0.00816 | 0.01807 |
| H0 | Cross-storey-only | 0.60062 | 0.67272 | 0.62362 | 0.10879 | 0.08814 |
| H0 | Horizontal-Robust | 0.96387 | 0.99555 | 0.97781 | 0.00724 | 0.01318 |
| H0 | Horizontal-only | 1.00000 | 0.00000 | 0.00000 | 0.15990 | 0.11894 |
| H0 | Local-Geometry | 0.97102 | 0.99555 | 0.98233 | 0.01207 | 0.02600 |
| H0 | Multi-Evidence | 0.97105 | 0.98781 | 0.97801 | 0.00816 | 0.01807 |
| H0 | Opening-only | 1.00000 | 0.24138 | 0.38881 | 0.12687 | 0.05258 |
| H0 | Rule-Dual | 0.26428 | 1.00000 | 0.40909 | 0.55532 | 0.55592 |
| H0 | Rule-Horizontal-Cross | 0.78835 | 0.89060 | 0.83014 | 0.07117 | 0.06999 |
| H0 | Rule-Multi | 0.30082 | 0.91535 | 0.44647 | 0.20418 | 0.26270 |
| H0 | Rule-Wall-Split | 0.00375 | 0.01555 | 0.00591 | 0.49636 | 0.60423 |
| H0 | Spatial-only | 1.00000 | 0.00000 | 0.00000 | 0.14559 | 0.06149 |
| H0 | V3-Frozen | 0.97892 | 0.99555 | 0.98686 | 0.00661 | 0.01484 |
| H0 | Wall-only | 0.77765 | 0.98445 | 0.85737 | 0.04597 | 0.04426 |
| H0 | Without-Cross-storey | 0.96459 | 0.99555 | 0.97829 | 0.01123 | 0.02404 |
| H0 | Without-Horizontal | 0.96320 | 0.98781 | 0.97350 | 0.00926 | 0.02194 |
| H0 | Without-Opening | 0.97253 | 0.98781 | 0.97891 | 0.00815 | 0.01806 |
| H0 | Without-Spatial | 0.97253 | 0.98781 | 0.97891 | 0.00825 | 0.01820 |
| H3 | All-Evidence | 0.99563 | 0.99807 | 0.99678 | 0.00234 | 0.01791 |
| H3 | Cross-storey-only | 0.60062 | 0.73476 | 0.64991 | 0.19047 | 0.14829 |
| H3 | Horizontal-Robust | 0.99563 | 0.99807 | 0.99678 | 0.00185 | 0.00785 |
| H3 | Horizontal-only | 1.00000 | 0.00000 | 0.00000 | 0.25620 | 0.15557 |
| H3 | Local-Geometry | 0.99563 | 0.99807 | 0.99678 | 0.00346 | 0.02364 |
| H3 | Multi-Evidence | 0.99563 | 0.99807 | 0.99678 | 0.00234 | 0.01791 |
| H3 | Opening-only | 1.00000 | 0.26672 | 0.42011 | 0.22265 | 0.17508 |
| H3 | Rule-Dual | 1.00000 | 0.00202 | 0.00403 | 0.36488 | 0.36436 |
| H3 | Rule-Horizontal-Cross | 1.00000 | 0.00548 | 0.01089 | 0.36455 | 0.35552 |
| H3 | Rule-Multi | 0.36322 | 0.23726 | 0.26605 | 0.28733 | 0.27275 |
| H3 | Rule-Wall-Split | 0.00716 | 0.01251 | 0.00874 | 0.62069 | 0.71663 |
| H3 | Spatial-only | 1.00000 | 0.00000 | 0.00000 | 0.24442 | 0.18310 |
| H3 | V3-Frozen | 1.00000 | 0.28382 | 0.44117 | 0.26259 | 0.26412 |
| H3 | Wall-only | 0.94059 | 0.98749 | 0.96118 | 0.04221 | 0.08287 |
| H3 | Without-Cross-storey | 0.99563 | 0.99807 | 0.99678 | 0.00264 | 0.02070 |
| H3 | Without-Horizontal | 0.99563 | 1.00000 | 0.99776 | 0.00211 | 0.01554 |
| H3 | Without-Opening | 0.99563 | 0.99807 | 0.99678 | 0.00246 | 0.01862 |
| H3 | Without-Spatial | 0.99563 | 0.99807 | 0.99678 | 0.00240 | 0.01824 |

对应同一原子空间单元重建 F1：

| condition | model | space_f1 | adjacency_f1 |
| --- | --- | --- | --- |
| H0 | All-Evidence | 0.98712 | 0.97065 |
| H0 | Cross-storey-only | 0.86225 | 0.68755 |
| H0 | Horizontal-Robust | 0.99001 | 0.96952 |
| H0 | Horizontal-only | 0.79160 | 0.54917 |
| H0 | Local-Geometry | 0.99001 | 0.96952 |
| H0 | Multi-Evidence | 0.98712 | 0.97065 |
| H0 | Opening-only | 0.79160 | 0.54917 |
| H0 | Rule-Dual | 0.53262 | 0.36259 |
| H0 | Rule-Horizontal-Cross | 0.93361 | 0.85113 |
| H0 | Rule-Multi | 0.56754 | 0.38227 |
| H0 | Rule-Wall-Split | 0.36573 | 0.15449 |
| H0 | Spatial-only | 0.79160 | 0.54917 |
| H0 | V3-Frozen | 0.99001 | 0.96952 |
| H0 | Wall-only | 0.78551 | 0.53938 |
| H0 | Without-Cross-storey | 0.99001 | 0.96952 |
| H0 | Without-Horizontal | 0.98712 | 0.97065 |
| H0 | Without-Opening | 0.98712 | 0.97065 |
| H0 | Without-Spatial | 0.98712 | 0.97065 |
| H3 | All-Evidence | 0.96972 | 0.92544 |
| H3 | Cross-storey-only | 0.86225 | 0.68755 |
| H3 | Horizontal-Robust | 0.96972 | 0.92544 |
| H3 | Horizontal-only | 0.79160 | 0.54917 |
| H3 | Local-Geometry | 0.96972 | 0.92544 |
| H3 | Multi-Evidence | 0.96972 | 0.92544 |
| H3 | Opening-only | 0.79160 | 0.54917 |
| H3 | Rule-Dual | 0.79160 | 0.54917 |
| H3 | Rule-Horizontal-Cross | 0.79160 | 0.54917 |
| H3 | Rule-Multi | 0.68748 | 0.39695 |
| H3 | Rule-Wall-Split | 0.65084 | 0.37605 |
| H3 | Spatial-only | 0.79160 | 0.54917 |
| H3 | V3-Frozen | 0.79160 | 0.54917 |
| H3 | Wall-only | 0.79160 | 0.54917 |
| H3 | Without-Cross-storey | 0.96972 | 0.92544 |
| H3 | Without-Horizontal | 0.97218 | 0.93842 |
| H3 | Without-Opening | 0.96972 | 0.92544 |
| H3 | Without-Spatial | 0.96972 | 0.92544 |

Rule-Dual 使用 dual_seam；Rule-Wall-Split 为 endpoint_support 与 potential_split 均值；Rule-Horizontal-Cross 为 dual_seam×repetition 的平方根；Rule-Multi 为 dual、endpoint、repetition、opening、potential_split 均值。规则阈值由验证集选取，分数未经概率校准；规则的 Brier/ECE 仅为统一分数诊断，不能解释为概率可靠性证明。归一化常数特征在训练时曾出现浮点方差警告，最终保存的全部模型参数经有限值检查通过。

## 7. E6 工程知识独立增益与严格消融

GeometryEvidence 与 GEKR 的差别同时含空间单元构造，因此加入 Classifier-Cell 控制；两者与 GEKR 使用同一候选和概率。GeometryCell/GeometryRelations/NoFeedback/NoPreservation 的实际重跑结果在完整矩阵中。目标项反事实另用同一遍历假设集，移除各项后保持相同近似并列与最小修改规则。

反馈前/后严格对比只在完全相同的反馈候选假设池中进行；FirstStage-FixedPool 是全遍历池上的第一阶段对照。不同池之间的差别不能归因于反馈本身。

历史建筑配对差，按建筑聚类重采样 2,000 次、种子 41（正值表示新方法 F1 更高）：

| scope | method | baseline | metric | paired_conditions | buildings | mean_building_delta | ci_low | ci_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| historical all | GEKR-V3 | GeometryEvidence | space_f1 | 328 | 12 | 0.01856 | 0.01245 | 0.02548 |
| historical all | GEKR-V3 | Classifier-Cell | space_f1 | 328 | 12 | 0.00329 | 0.00146 | 0.00550 |
| historical all | GEKR-Adapted | V4-Classifier-Cell | space_f1 | 328 | 12 | 0.00364 | 0.00211 | 0.00513 |
| historical all | GEKR-V4 | GEKR-Adapted | space_f1 | 328 | 12 | 0.00000 | 0.00000 | 0.00000 |
| historical all | Full-V4 | GEKR-V3 | space_f1 | 328 | 12 | 0.03104 | 0.02294 | 0.03799 |
| historical all | Full-V4 | GEKR-V4 | space_f1 | 328 | 12 | 0.00475 | 0.00172 | 0.00852 |
| historical H0 | GEKR-V3 | GeometryEvidence | space_f1 | 52 | 12 | 0.00045 | 0.00000 | 0.00135 |
| historical H0 | GEKR-V3 | Classifier-Cell | space_f1 | 52 | 12 | 0.00045 | 0.00000 | 0.00135 |
| historical H0 | GEKR-Adapted | V4-Classifier-Cell | space_f1 | 52 | 12 | 0.00045 | 0.00000 | 0.00135 |
| historical H0 | GEKR-V4 | GEKR-Adapted | space_f1 | 52 | 12 | 0.00000 | 0.00000 | 0.00000 |
| historical H0 | Full-V4 | GEKR-V3 | space_f1 | 52 | 12 | 0.00000 | 0.00000 | 0.00000 |
| historical H0 | Full-V4 | GEKR-V4 | space_f1 | 52 | 12 | 0.00000 | 0.00000 | 0.00000 |
| historical H3 | GEKR-V3 | GeometryEvidence | space_f1 | 46 | 12 | 0.00113 | 0.00000 | 0.00338 |
| historical H3 | GEKR-V3 | Classifier-Cell | space_f1 | 46 | 12 | 0.00000 | 0.00000 | 0.00000 |
| historical H3 | GEKR-Adapted | V4-Classifier-Cell | space_f1 | 46 | 12 | 0.00056 | 0.00000 | 0.00169 |
| historical H3 | GEKR-V4 | GEKR-Adapted | space_f1 | 46 | 12 | 0.00000 | 0.00000 | 0.00000 |
| historical H3 | Full-V4 | GEKR-V3 | space_f1 | 46 | 12 | 0.05419 | 0.03872 | 0.07010 |
| historical H3 | Full-V4 | GEKR-V4 | space_f1 | 46 | 12 | 0.00000 | 0.00000 | 0.00000 |
| historical I4 | GEKR-V3 | GeometryEvidence | space_f1 | 23 | 12 | 0.00150 | 0.00000 | 0.00450 |
| historical I4 | GEKR-V3 | Classifier-Cell | space_f1 | 23 | 12 | 0.00000 | 0.00000 | 0.00000 |
| historical I4 | GEKR-Adapted | V4-Classifier-Cell | space_f1 | 23 | 12 | 0.02093 | 0.01326 | 0.02933 |
| historical I4 | GEKR-V4 | GEKR-Adapted | space_f1 | 23 | 12 | 0.00000 | 0.00000 | 0.00000 |
| historical I4 | Full-V4 | GEKR-V3 | space_f1 | 23 | 12 | 0.07336 | 0.04657 | 0.10158 |
| historical I4 | Full-V4 | GEKR-V4 | space_f1 | 23 | 12 | 0.00176 | 0.00000 | 0.00529 |

共享假设池反事实（历史样本）：

| condition | method | space_f1 | adjacency_f1 | changed_from_control |
| --- | --- | --- | --- | --- |
| H0 | Feedback-FixedPool | 0.99510 | 0.98807 | 0.06250 |
| H0 | FirstStage-FixedPool | 0.99209 | 0.97965 | 0.00000 |
| H0 | NoEngineering | 0.98941 | 0.97319 | 0.14583 |
| H0 | NoEvidence | 0.91824 | 0.82447 | 0.47917 |
| H0 | NoFeedback-FixedPool | 0.99209 | 0.97965 | 0.00000 |
| H0 | NoModification | 0.99454 | 0.98509 | 0.04167 |
| H0 | NoPartition | 0.99209 | 0.97965 | 0.00000 |
| H0 | NoPreservation | 0.99209 | 0.97965 | 0.00000 |
| H3 | Feedback-FixedPool | 0.90237 | 0.78809 | 0.00000 |
| H3 | FirstStage-FixedPool | 0.90237 | 0.78809 | 0.00000 |
| H3 | NoEngineering | 0.90237 | 0.78809 | 0.00000 |
| H3 | NoEvidence | 0.90237 | 0.78809 | 0.45833 |
| H3 | NoFeedback-FixedPool | 0.90237 | 0.78809 | 0.00000 |
| H3 | NoModification | 0.90237 | 0.78809 | 0.00000 |
| H3 | NoPartition | 0.90237 | 0.78809 | 0.00000 |
| H3 | NoPreservation | 0.90237 | 0.78809 | 0.00000 |
| H5 | Feedback-FixedPool | 0.79335 | 0.59473 | 0.16667 |
| H5 | FirstStage-FixedPool | 0.79335 | 0.59473 | 0.00000 |
| H5 | NoEngineering | 0.79335 | 0.59473 | 0.00000 |
| H5 | NoEvidence | 0.79335 | 0.59473 | 0.91667 |
| H5 | NoFeedback-FixedPool | 0.79335 | 0.59473 | 0.00000 |
| H5 | NoModification | 0.79335 | 0.59473 | 0.00000 |
| H5 | NoPartition | 0.79335 | 0.59473 | 0.00000 |
| H5 | NoPreservation | 0.79335 | 0.59473 | 0.00000 |
| I4 | Feedback-FixedPool | 0.71555 | 0.47193 | 0.00000 |
| I4 | FirstStage-FixedPool | 0.71555 | 0.47193 | 0.00000 |
| I4 | NoEngineering | 0.71555 | 0.47193 | 0.00000 |
| I4 | NoEvidence | 0.71555 | 0.47193 | 0.91667 |
| I4 | NoFeedback-FixedPool | 0.71555 | 0.47193 | 0.00000 |
| I4 | NoModification | 0.71555 | 0.47193 | 0.00000 |
| I4 | NoPartition | 0.71555 | 0.47193 | 0.00000 |
| I4 | NoPreservation | 0.71555 | 0.47193 | 0.00000 |

目标项的实际非零数与变化范围：

| term | storeys | hypotheses | minimum | maximum | nonzero | mean_within_storey_std |
| --- | --- | --- | --- | --- | --- | --- |
| auxiliary_cut_length | 738 | 57294 | 0.00000 | 0.00000 | 0 | 0.00000 |
| dangling_length | 738 | 57294 | 0.00000 | 84.32000 | 48514 | 4.36431 |
| engineering | 738 | 57294 | 0.00000 | 25.29600 | 48514 | 1.30929 |
| evidence | 738 | 57294 | -523.18402 | 1042.74108 | 56556 | 55.81661 |
| modification | 738 | 57294 | 0.00000 | 15.41088 | 56556 | 0.72962 |
| partition | 738 | 57294 | 0.00000 | 3.01003 | 487 | 0.00754 |
| preservation | 738 | 57294 | 0.00000 | 9.00000 | 23679 | 0.44841 |
| raw_preservation_splits | 738 | 57294 | 0.00000 | 18.00000 | 23679 | 0.89683 |

若某项恒为零或在候选之间恒定，则该项在这组实验没有选择能力；不能仅凭公式或名称宣称它发挥作用。尤其 auxiliary_cut_length 与原子单元实现有关，须按上表实际统计解释。目标项去除会引起相互作用，不是可直接相加的贡献分解。小样本建筑 bootstrap 区间不代替独立外部验证。

全部受控条件共记录 106331 个逐层已遍历假设，auxiliary_cut_length 始终为零。原因与当前单元分区实现一致：未被观测/已选候选阻断的边会合并两侧单元，辅助边无法独立形成切分。因此本轮不存在该项提供独立判别信号的证据。

知识联合引擎的作用有条件依赖：在历史 I4 的共同条件中，适配联合推断相对适配 Classifier-Cell 的建筑平均差为 +0.02093（建筑 bootstrap 95% 区间 0.01326 至 0.02933，12 栋、23 条配对条件）。这与 H3 子集的微小增量不同，不能把某一条件的结论推广到所有信息退化情形。

## 8. 反馈引起的真实工程关系变化

工程图比较对 Space、Boundary、Window/Opening、Observed/InferredWall、Slab 使用物理几何签名，避免重新编号造成假变化。记录 bounds、pairedWith、hostedBy、hostedByElement、correspondsTo、adjacentZone 的差异。

`graph_changes.csv` 区分：①同一反馈假设池中反馈前后变化；②Full-V4 与冻结 V3 的整体版本差异。第二项包含分类器及外部恢复，不能叫“知识反馈贡献”。发生受控变化时，服务器保存实际前后图、几何约束检查和新增/删除关系。

| split | conditions | changed | mean_space_delta | mean_adjacency_delta |
| --- | --- | --- | --- | --- |
| development | 48 | 4 | 0.00000 | 0.00000 |
| test | 104 | 6 | 0.00083 | 0.00263 |
| validation | 48 | 2 | 0.00044 | 0.00157 |

固定反馈池的 200 条控制条件中，12 条改变选墙；其中 3 条改善空间 F1，0 条恶化，其余变化不改变空间 F1。选墙/图变化与空间精度变化不是同一指标。

## 9. E7 置信度、结构不确定性及备选假设

概率可靠性保存 0.1 宽分箱的预测均值/真阳性比例、面积 Brier/ECE、precision–recall 阈值表和风险–覆盖表。ECE 是每条件内面积加权分箱误差，再按建筑宏平均；不是把全部候选混在一起的单个 ECE。风险表按 |p−0.5| 筛选可接受候选，实际分类采用各模型选定阈值；对阈值≠0.5 的模型，这不是距决策边界的对称拒绝规则。

| condition | model | area_brier | area_ece | high_confidence_error_count | high_confidence_positive_error_area_m2 | probability_08_09_negative_count | low_confidence_positive_count |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H0 | Horizontal-Robust | 0.00709 | 0.01093 | 0.95000 | 16.60500 | 0.25000 | 0.01667 |
| H0 | Multi-Evidence | 0.00781 | 0.01502 | 0.86667 | 15.01200 | 0.25000 | 0.01667 |
| H0 | V3-Frozen | 0.00365 | 0.00789 | 0.38333 | 6.93900 | 0.26667 | 0.03333 |
| H1 | Horizontal-Robust | 0.00634 | 0.01081 | 0.79167 | 15.40350 | 0.33333 | 0.02083 |
| H1 | Multi-Evidence | 0.00721 | 0.01597 | 0.68750 | 13.81050 | 0.33333 | 0.00000 |
| H1 | V3-Frozen | 0.05330 | 0.05525 | 8.04167 | 3.03750 | 0.02083 | 7.93750 |
| H2 | Horizontal-Robust | 0.00393 | 0.00674 | 0.43750 | 6.88500 | 0.00000 | 0.02083 |
| H2 | Multi-Evidence | 0.00456 | 0.00999 | 0.52083 | 7.56000 | 0.08333 | 0.02083 |
| H2 | V3-Frozen | 0.00273 | 0.00639 | 0.29167 | 3.96900 | 0.25000 | 0.04167 |
| H3 | Horizontal-Robust | 0.00227 | 0.00462 | 0.10417 | 2.02500 | 0.00000 | 0.02083 |
| H3 | Multi-Evidence | 0.00218 | 0.00928 | 0.08333 | 2.02500 | 0.08333 | 0.00000 |
| H3 | V3-Frozen | 0.09929 | 0.09981 | 8.93750 | 0.00000 | 0.00000 | 8.93750 |
| H4 | Horizontal-Robust | 0.12403 | 0.14337 | 9.66667 | 121.35130 | 1.20833 | 0.29167 |
| H4 | Multi-Evidence | 0.11730 | 0.14865 | 9.20833 | 115.34641 | 1.50000 | 0.08333 |
| H4 | V3-Frozen | 0.00624 | 0.01153 | 1.29167 | 10.86815 | 0.50000 | 0.08333 |
| H5 | Horizontal-Robust | 0.13530 | 0.16002 | 6.91667 | 78.73734 | 0.41667 | 0.62500 |
| H5 | Multi-Evidence | 0.12509 | 0.16489 | 6.37500 | 76.57850 | 0.75000 | 0.16667 |
| H5 | V3-Frozen | 0.15159 | 0.15303 | 24.91667 | 0.05321 | 0.16667 | 24.75000 |
| I1 | Horizontal-Robust | 0.04897 | 0.05358 | 4.29167 | 17.01000 | 0.25000 | 3.33333 |
| I1 | Multi-Evidence | 0.04228 | 0.04987 | 3.91667 | 15.41700 | 0.25000 | 3.04167 |
| I1 | V3-Frozen | 0.04160 | 0.04762 | 3.62500 | 7.34400 | 0.29167 | 3.25000 |
| I2 | Horizontal-Robust | 0.00718 | 0.01406 | 1.04167 | 17.68500 | 0.25000 | 0.04167 |
| I2 | Multi-Evidence | 0.00854 | 0.02011 | 0.95833 | 16.09200 | 0.25000 | 0.04167 |
| I2 | V3-Frozen | 0.00765 | 0.01746 | 0.66667 | 8.01900 | 0.33333 | 0.25000 |
| I3 | Horizontal-Robust | 0.03103 | 0.03721 | 5.91667 | 45.60840 | 0.41667 | 3.37500 |
| I3 | Multi-Evidence | 0.02398 | 0.03318 | 3.66667 | 46.69380 | 0.66667 | 1.00000 |
| I3 | V3-Frozen | 0.03768 | 0.04239 | 9.04167 | 27.46710 | 0.33333 | 7.70833 |
| I4 | Horizontal-Robust | 0.16148 | 0.17014 | 11.91667 | 23.53860 | 0.20833 | 10.62500 |
| I4 | Multi-Evidence | 0.14379 | 0.15975 | 9.08333 | 20.83320 | 0.20833 | 7.87500 |
| I4 | V3-Frozen | 0.34071 | 0.34194 | 36.91667 | 0.00000 | 0.00000 | 36.91667 |

保守阈值的空间效果（严重内部缺失）：

| condition | V4-Classifier-Cell | High-Confidence | Conservative | GEKR-Adapted |
| --- | --- | --- | --- | --- |
| H0 | 0.99001 | 0.98466 | 0.96972 | 0.99246 |
| H1 | 0.96972 | 0.96370 | 0.94553 | 0.97218 |
| H2 | 0.99001 | 0.98466 | 0.96972 | 0.99246 |
| H3 | 0.96972 | 0.96972 | 0.95732 | 0.97218 |
| H4 | 0.92625 | 0.92985 | 0.92369 | 0.92916 |
| H5 | 0.86729 | 0.87463 | 0.85774 | 0.87467 |
| I1 | 0.83643 | 0.83479 | 0.82939 | 0.85537 |
| I2 | 0.99001 | 0.96192 | 0.90837 | 0.99246 |
| I3 | 0.93727 | 0.90357 | 0.87769 | 0.95066 |
| I4 | 0.67685 | 0.67258 | 0.64786 | 0.70088 |

对预先限定的核心 clean/严重内部缺失 H0/H3，额外检查每层实际 top-six 反馈池中的不同单元分区。objective_gap 是目标函数分数差，单位不是 kWh；近似并列优先少改动，最终选择未必为数值最低分。以下 best_visited_space_f1 由评价真值选择每层最好分区，仅诊断候选假设是否包含更好解；不是可执行的全楼 Oracle，更不是新推断结果。

| condition | method | gap_bin | selected_space_f1 | best_visited_space_f1 | alternative_gain | missed_better_partition | best_partition_imperfect |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H0 | GEKR-Adapted | >1 | 0.99576 | 0.99576 | 0.00000 | 0.00000 | 0.02697 |
| H0 | GEKR-Adapted | single partition | 0.98889 | 0.98889 | 0.00000 | 0.00000 | 0.03333 |
| H0 | GEKR-V3 | >1 | 0.99576 | 0.99576 | 0.00000 | 0.00000 | 0.02697 |
| H0 | GEKR-V3 | single partition | 0.98413 | 0.98413 | 0.00000 | 0.00000 | 0.04762 |
| H3 | GEKR-Adapted | >1 | 0.98343 | 0.98488 | 0.00144 | 0.01010 | 0.07374 |
| H3 | GEKR-Adapted | single partition | 0.98294 | 0.98294 | 0.00000 | 0.00000 | 0.06759 |
| H3 | GEKR-V3 | >1 | 0.99286 | 0.99286 | 0.00000 | 0.00000 | 0.04091 |
| H3 | GEKR-V3 | single partition | 0.84793 | 0.84793 | 0.00000 | 0.00000 | 0.49408 |

原始分层假设、概率、候选及分数均留服务器，CSV 只保存紧凑诊断。备选结构的真实能耗差另见第 12 节。没有把小目标差直接当作有统计覆盖保证的可信区间。

## 10. E8 完整建筑与外部围护保持

三个策略固定 V3 分类器与联合推断，以隔离外部恢复模块。EvidenceAware 要求候选至少有一个观测墙端点，或开口支持≥0.5，或邻层墙覆盖≥0.5；StructurePreserving 再对原 CCR 覆盖≥0.98 且开口支持<0.1 的区域拒绝额外恢复。全部 24 核心建筑×clean/严重外部缺失×H0/H3，共 96 条条件，每条三策略。

各划分完整建筑的最终及仅外部预修复指标（保留开发/验证中的完整建筑误补）：

| split | condition | method | space_f1 | wall_surface_f1 | false_added_wall_area_m2 | fixed_false_added_wall_area_m2 | fixed_wall_surface_f1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| development | H0 | EvidenceAware | 1.00000 | 1.00000 | 0.00000 | 0.00000 | 1.00000 |
| development | H0 | Original | 1.00000 | 1.00000 | 0.00000 | 0.00000 | 1.00000 |
| development | H0 | StructurePreserving | 1.00000 | 1.00000 | 0.00000 | 0.00000 | 1.00000 |
| development | H3 | EvidenceAware | 1.00000 | 1.00000 | 0.00000 | 0.00000 | 1.00000 |
| development | H3 | Original | 1.00000 | 1.00000 | 0.00000 | 0.00000 | 1.00000 |
| development | H3 | StructurePreserving | 1.00000 | 1.00000 | 0.00000 | 0.00000 | 1.00000 |
| test | H0 | EvidenceAware | 0.99577 | 0.99725 | 51.50250 | 44.83350 | 0.99760 |
| test | H0 | Original | 0.99577 | 0.99725 | 51.50250 | 44.83350 | 0.99760 |
| test | H0 | StructurePreserving | 0.99577 | 0.99725 | 51.50250 | 44.83350 | 0.99760 |
| test | H3 | EvidenceAware | 0.99577 | 0.99760 | 44.83350 | 44.83350 | 0.99760 |
| test | H3 | Original | 0.99577 | 0.99760 | 44.83350 | 44.83350 | 0.99760 |
| test | H3 | StructurePreserving | 0.99577 | 0.99760 | 44.83350 | 44.83350 | 0.99760 |
| validation | H0 | EvidenceAware | 0.98211 | 0.98703 | 329.99400 | 329.99400 | 0.98703 |
| validation | H0 | Original | 0.98211 | 0.98703 | 329.99400 | 329.99400 | 0.98703 |
| validation | H0 | StructurePreserving | 0.98211 | 0.98703 | 329.99400 | 329.99400 | 0.98703 |
| validation | H3 | EvidenceAware | 0.98211 | 0.98703 | 329.99400 | 329.99400 | 0.98703 |
| validation | H3 | Original | 0.98211 | 0.98703 | 329.99400 | 329.99400 | 0.98703 |
| validation | H3 | StructurePreserving | 0.98211 | 0.98703 | 329.99400 | 329.99400 | 0.98703 |

完整流程 clean 对照：

| condition | method | space_f1 | false_added_wall_area_m2 | split_reference_spaces | merged_prediction_spaces |
| --- | --- | --- | --- | --- | --- |
| H0 | Full-V4 | 0.99577 | 59.13225 | 0.08333 | 0.00000 |
| H0 | GEKR-V3 | 0.99577 | 51.50250 | 0.08333 | 0.00000 |
| H0 | GEKR-V4 | 0.99577 | 59.13225 | 0.08333 | 0.00000 |
| H1 | Full-V4 | 0.99577 | 55.16325 | 0.08333 | 0.00000 |
| H1 | GEKR-V3 | 0.99577 | 47.53350 | 0.08333 | 0.00000 |
| H1 | GEKR-V4 | 0.99577 | 55.16325 | 0.08333 | 0.00000 |
| H2 | Full-V4 | 0.99577 | 52.38225 | 0.08333 | 0.00000 |
| H2 | GEKR-V3 | 0.99577 | 48.80250 | 0.08333 | 0.00000 |
| H2 | GEKR-V4 | 0.99577 | 52.38225 | 0.08333 | 0.00000 |
| H3 | Full-V4 | 0.99577 | 46.85850 | 0.08333 | 0.00000 |
| H3 | GEKR-V3 | 0.99577 | 44.83350 | 0.08333 | 0.00000 |
| H3 | GEKR-V4 | 0.99577 | 46.85850 | 0.08333 | 0.00000 |
| H4 | Full-V4 | 0.97353 | 295.31782 | 0.08333 | 0.00000 |
| H4 | GEKR-V3 | 0.97353 | 1042.81732 | 0.08333 | 0.00000 |
| H4 | GEKR-V4 | 0.93594 | 1174.77062 | 0.83333 | 0.00000 |
| H5 | Full-V4 | 0.95151 | 228.69765 | 0.25000 | 0.75000 |
| H5 | GEKR-V3 | 0.86093 | 1034.47665 | 0.16667 | 4.25000 |
| H5 | GEKR-V4 | 0.92277 | 1137.20852 | 0.91667 | 0.75000 |
| I1 | Full-V4 | 0.99577 | 59.13225 | 0.08333 | 0.00000 |
| I1 | GEKR-V3 | 0.99577 | 51.50250 | 0.08333 | 0.00000 |
| I1 | GEKR-V4 | 0.99577 | 59.13225 | 0.08333 | 0.00000 |
| I2 | Full-V4 | 0.99577 | 49.25025 | 0.08333 | 0.00000 |
| I2 | GEKR-V3 | 0.99830 | 51.50250 | 0.00000 | 0.00000 |
| I2 | GEKR-V4 | 0.99577 | 59.13225 | 0.08333 | 0.00000 |
| I3 | Full-V4 | 0.96515 | 88.33950 | 0.16667 | 1.41667 |
| I3 | GEKR-V3 | 0.90986 | 66.98970 | 0.08333 | 3.25000 |
| I3 | GEKR-V4 | 0.96515 | 88.33950 | 0.16667 | 1.41667 |
| I4 | Full-V4 | 0.85201 | 56.50155 | 0.00000 | 4.41667 |
| I4 | GEKR-V3 | 0.77683 | 44.83350 | 0.00000 | 5.16667 |
| I4 | GEKR-V4 | 0.84849 | 66.38355 | 0.00000 | 4.50000 |

selected policy 是开发/验证结果，历史表不用于再选规则。StructurePreserving 若与 EvidenceAware 相同，不能被描述为额外收益。所有方法允许保留观测错误；观测优先不等价于观测必然正确。

本轮 EvidenceAware 的验证收益主要来自部分外部缺失条件。完整建筑的固定外部误补没有因此消除：例如验证建筑 5497 和 1028 仍存在误加外墙；历史完整建筑的外部误补为零也不能代表全部 24 核心建筑没有该问题。定性图同时展示保留的 clean 失败和确实改善的外部缺失案例。

## 11. 工程模型转换与最终审计

Full-V4 输出最终几何、空间、共享边界、边界所属构件、开口宿主、工程知识 JSON/RDF 及信息来源记录。观测面前缀、所选候选、空间覆盖/重叠、输入散列和冻结文件均审计。原始推断中的工程知识保持物理内容，信息条件与选择来源另存 provenance，避免修改已用于仿真的几何源散列。

| check | passed | detail |
| --- | --- | --- |
| All frozen V1-V4 inference, data protocol and model hashes unchanged | True |  |
| Mechanism and information-isolation checks passed | True |  |
| Every planned geometry method and invariant audited | True | {"conditions": 664, "method_results": 7922} |
| All planned real energy conditions have recorded outcomes | True | {"planned": 445, "missing": [], "status": {"ok": 441, "failed": 4}} |
| Real EnergyPlus SQL, 8760-hour series and energy conservation | True | {"unique_successful_runs": 203} |
| Prediction crosswalk, programme weights and IDF/geometry provenance | True | {"comparisons": 432} |
| All predeclared exterior trials have recorded outcomes | True | {"conditions": 96} |

审计通过表示所有计划条件有可解释结果且成功模拟具有真实 SQL/全年序列；它不表示每个几何模型都能成功仿真，也不表示每个推断正确。未启动/失败模拟保存原模型、错误和状态，不进入正常能耗误差均值。

部分 H4 输入在 CCR 路线产生重叠空间，后续边界构建拒绝转换，状态为 `empty_or_boundary_failed`。仍可计算的空间 F1 保留，因此几何平均不等于端到端成功率；汇总另给 `space_f1_failure_as_zero`。没有边界时，边界覆盖及违规率等字段在紧凑表中置为空，避免原始空集约定形成虚假的满分/零违规。原始推断与原始指标不覆盖，工程失败原因写入 `failures.json`。

几何/工程转换非成功记录：

| id | method | status | predicted_spaces | space_f1 | failure_stage | error |
| --- | --- | --- | --- | --- | --- | --- |
| 4260_25_94_147_519__clean__H4 | GeometryEvidence | empty_or_boundary_failed | 33 | 0.86207 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0xb20001fg3080ca and 0xj201b6ki3007ck |
| 4260_25_94_147_519__clean__H4 | V2-C | empty_or_boundary_failed | 31 | 0.89286 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0xb20001fg3080ca and 0xj201b6ki3007ck |
| 4260_25_94_147_519__clean__H4 | V4-Evidence | empty_or_boundary_failed | 33 | 0.86207 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0xb20001fg3080ca and 0xj201b6ki3007ck |
| 4260_25_94_147_519__missing_interior_L3_S31__H4 | GeometryEvidence | empty_or_boundary_failed | 33 | 0.86207 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0xb20001fg3080ca and 0xj201b6ki3007ck |
| 4260_25_94_147_519__missing_interior_L3_S31__H4 | V2-C | empty_or_boundary_failed | 25 | 0.76000 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0xb20001fg3080ca and 0xj201b6ki3007ck |
| 4260_25_94_147_519__missing_interior_L3_S31__H4 | V4-Evidence | empty_or_boundary_failed | 33 | 0.86207 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0xb20001fg3080ca and 0xj201b6ki3007ck |
| 1072_18_27_468_184__clean__H4 | V4-Evidence | empty_or_boundary_failed | 27 | 0.82609 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0x0240034836601k and 0xf240e182369gf4 |
| 4205_4_24_34_118__missing_interior_L3_S31__I4 | CCR-Full | empty_or_boundary_failed | 0 | 0.00000 | space reconstruction or engineering boundary conversion | No closed spaces for BEM export |
| 2156_9_60_64_259__missing_interior_L3_S31__I4 | CCR-Full | empty_or_boundary_failed | 0 | 0.00000 | space reconstruction or engineering boundary conversion | No closed spaces for BEM export |
| 3178_25_49_127_383__clean__H4 | GeometryEvidence | empty_or_boundary_failed | 32 | 0.87719 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0xj26055hd39cbjc and 0x926003ji39807e |
| 3178_25_49_127_383__clean__H4 | V2-C | empty_or_boundary_failed | 32 | 0.87719 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0xj26055hd39cbjc and 0x926003ji39807e |
| 3178_25_49_127_383__clean__H4 | V4-Evidence | empty_or_boundary_failed | 32 | 0.87719 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0xj26055hd39cbjc and 0x926003ji39807e |
| 3178_25_49_127_383__missing_interior_L3_S31__H4 | GeometryEvidence | empty_or_boundary_failed | 31 | 0.82143 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0xj28055hd3ccbjc and 0x928003ji3c807e |
| 3178_25_49_127_383__missing_interior_L3_S31__H4 | V2-C | empty_or_boundary_failed | 23 | 0.66667 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0x8260c5hi39e04f and 0x926003ji39807e |
| 3178_25_49_127_383__missing_interior_L3_S31__H4 | V4-Evidence | empty_or_boundary_failed | 30 | 0.83636 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0xj26055hd39cbjc and 0x926003ji39807e |
| 3178_25_49_127_383__missing_interior_L3_S31__I4 | CCR-Full | empty_or_boundary_failed | 0 | 0.00000 | space reconstruction or engineering boundary conversion | No closed spaces for BEM export |
| 5308_25_75_115_349__missing_interior_L3_S31__I4 | CCR-Full | empty_or_boundary_failed | 0 | 0.00000 | space reconstruction or engineering boundary conversion | No closed spaces for BEM export |
| 1082_33_71_166_497__clean__H5 | GeometryEvidence | empty_or_boundary_failed | 32 | 0.70769 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0x726021ja397f1b and 0xi2607ci839f3kf |
| 1082_33_71_166_497__missing_interior_L3_S31__H4 | V2-C | empty_or_boundary_failed | 32 | 0.73846 | space reconstruction or engineering boundary conversion | Overlapping reconstructed spaces: 0x726021ja397f1b and 0xi2607ci839f3kf |

## 12. E9 实际全年建筑与空间性能

采用既有 EnergyPlus 23.1 和北京南苑 TMYx 气象，统一构造、运行模板与理想供暖/制冷负荷。沿用 V3 的 6 栋、23 条统一运行缺陷输入及 3 栋、6 条差异化运行输入，增加 Classifier-Cell/GeometryRelations/NoFeedback 等受控消融。信息条件实验在预设 3 栋建筑的 clean/严重内部缺失 H0/H3/H4/I4 中运行六种方法，两种运行制度。9 个参考条件及预测条件共享时去重，主计划共 435 个条件。

差异化运行按预先固定的参考区域模板通过几何相交分配到预测空间；这是评价工况定义，不是让重建算法读取参考空间。相同 IDF、气象与版本的既有真实结果可复用。成功运行均核对 SQL、8760 小时、总量与空间映射守恒。输出是理想热需求，不是 HVAC 电耗或现场测量。

实际完成/失败数与平均误差（数值为比例，0.01=1%；均值只用有相应指标的成功条件）：

| experiment | regime | condition | method | conditions | buildings | ok | failed | heating_building_relative_error | cooling_building_relative_error | heating_crosswalk_annual_zone_nmae | cooling_crosswalk_annual_zone_nmae |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V3 energy ablation | differential | H0 | Classifier-Cell | 6 | 3 | 6 | 0 | 0.01297 | 0.00966 | 0.02331 | 0.01371 |
| V3 energy ablation | differential | H0 | GEKR-V3 | 6 | 3 | 6 | 0 | 0.01297 | 0.00987 | 0.02170 | 0.01120 |
| V3 energy ablation | differential | H0 | GeometryEvidence | 6 | 3 | 6 | 0 | 0.00726 | 0.00226 | 0.01410 | 0.00901 |
| V3 energy ablation | differential | H0 | GeometryRelations | 6 | 3 | 6 | 0 | 0.01297 | 0.00966 | 0.02331 | 0.01371 |
| V3 energy ablation | differential | H0 | NoFeedback | 6 | 3 | 6 | 0 | 0.01297 | 0.00966 | 0.02331 | 0.01371 |
| V3 energy ablation | differential | H0 | V2-C | 6 | 3 | 6 | 0 | 0.00852 | 0.00712 | 0.03849 | 0.05798 |
| V3 energy ablation | uniform | H0 | Classifier-Cell | 161 | 6 | 161 | 0 | 0.00818 | 0.00592 | 0.01653 | 0.01073 |
| V3 energy ablation | uniform | H0 | GEKR-V3 | 161 | 6 | 161 | 0 | 0.00816 | 0.00597 | 0.01594 | 0.01016 |
| V3 energy ablation | uniform | H0 | GeometryEvidence | 161 | 6 | 161 | 0 | 0.00573 | 0.00195 | 0.01395 | 0.00864 |
| V3 energy ablation | uniform | H0 | GeometryRelations | 161 | 6 | 161 | 0 | 0.00818 | 0.00592 | 0.01653 | 0.01073 |
| V3 energy ablation | uniform | H0 | NoFeedback | 161 | 6 | 161 | 0 | 0.00818 | 0.00592 | 0.01653 | 0.01073 |
| V3 energy ablation | uniform | H0 | V2-C | 161 | 6 | 161 | 0 | 0.00586 | 0.00217 | 0.02342 | 0.02424 |
| hypotheses | differential | H3 | Hypothesis-0 | 2 | 2 | 2 | 0 | 0.00991 | 0.00942 | 0.02074 | 0.01636 |
| hypotheses | differential | H3 | Hypothesis-1 | 2 | 2 | 2 | 0 | 0.00915 | 0.01018 | 0.02667 | 0.03442 |
| hypotheses | differential | H3 | Hypothesis-2 | 1 | 1 | 1 | 0 | 0.00237 | 0.01037 | 0.03278 | 0.03932 |
| hypotheses | uniform | H3 | Hypothesis-0 | 2 | 2 | 2 | 0 | 0.00777 | 0.00809 | 0.01802 | 0.02518 |
| hypotheses | uniform | H3 | Hypothesis-1 | 2 | 2 | 2 | 0 | 0.00774 | 0.00732 | 0.02554 | 0.03698 |
| hypotheses | uniform | H3 | Hypothesis-2 | 1 | 1 | 1 | 0 | 0.00244 | 0.00464 | 0.03082 | 0.02111 |
| information availability | differential | H0 | CCR-Full | 6 | 3 | 6 | 0 | 0.01879 | 0.05704 | 0.11197 | 0.10156 |
| information availability | differential | H0 | Full-V4 | 6 | 3 | 6 | 0 | 0.01297 | 0.00987 | 0.02170 | 0.01120 |
| information availability | differential | H0 | GEKR-V3 | 6 | 3 | 6 | 0 | 0.01297 | 0.00987 | 0.02170 | 0.01120 |
| information availability | differential | H0 | GeometryEvidence | 6 | 3 | 6 | 0 | 0.00726 | 0.00226 | 0.01410 | 0.00901 |
| information availability | differential | H0 | V2-C | 6 | 3 | 6 | 0 | 0.00852 | 0.00712 | 0.03849 | 0.05798 |
| information availability | differential | H0 | V4-Evidence | 6 | 3 | 6 | 0 | 0.00726 | 0.00226 | 0.01410 | 0.00901 |
| information availability | differential | H3 | CCR-Full | 6 | 3 | 6 | 0 | 0.02139 | 0.09854 | 0.18063 | 0.14375 |
| information availability | differential | H3 | Full-V4 | 6 | 3 | 6 | 0 | 0.01185 | 0.01091 | 0.02760 | 0.02032 |
| information availability | differential | H3 | GEKR-V3 | 6 | 3 | 6 | 0 | 0.01524 | 0.01655 | 0.04863 | 0.06375 |
| information availability | differential | H3 | GeometryEvidence | 6 | 3 | 6 | 0 | 0.01111 | 0.04862 | 0.10715 | 0.10017 |
| information availability | differential | H3 | V2-C | 6 | 3 | 6 | 0 | 0.01111 | 0.04862 | 0.10715 | 0.10017 |
| information availability | differential | H3 | V4-Evidence | 6 | 3 | 6 | 0 | 0.01304 | 0.08587 | 0.15703 | 0.10148 |
| information availability | differential | H4 | CCR-Full | 6 | 3 | 6 | 0 | 0.03037 | 0.06552 | 0.13728 | 0.11221 |
| information availability | differential | H4 | Full-V4 | 6 | 3 | 6 | 0 | 0.03979 | 0.03367 | 0.05143 | 0.03653 |
| information availability | differential | H4 | GEKR-V3 | 6 | 3 | 4 | 2 | 0.04121 | 0.02933 | 0.05513 | 0.03007 |
| information availability | differential | H4 | GeometryEvidence | 6 | 3 | 6 | 0 | 0.00953 | 0.00478 | 0.02388 | 0.01432 |
| information availability | differential | H4 | V2-C | 6 | 3 | 6 | 0 | 0.02514 | 0.02248 | 0.07686 | 0.07154 |
| information availability | differential | H4 | V4-Evidence | 6 | 3 | 6 | 0 | 0.01095 | 0.00471 | 0.02540 | 0.01456 |
| information availability | differential | I4 | CCR-Full | 6 | 3 | 6 | 0 | 0.90133 | 0.96639 | 0.97966 | 0.96851 |
| information availability | differential | I4 | Full-V4 | 6 | 3 | 6 | 0 | 0.08168 | 0.27536 | 0.16197 | 0.31818 |
| information availability | differential | I4 | GEKR-V3 | 6 | 3 | 6 | 0 | 0.08553 | 0.28094 | 0.16869 | 0.33826 |
| information availability | differential | I4 | GeometryEvidence | 6 | 3 | 6 | 0 | 0.08260 | 0.30523 | 0.22404 | 0.36127 |
| information availability | differential | I4 | V2-C | 6 | 3 | 6 | 0 | 0.08132 | 0.33761 | 0.27853 | 0.39166 |
| information availability | differential | I4 | V4-Evidence | 6 | 3 | 6 | 0 | 0.08537 | 0.30182 | 0.21608 | 0.34928 |
| information availability | uniform | H0 | CCR-Full | 6 | 3 | 6 | 0 | 0.01836 | 0.04891 | 0.10047 | 0.08971 |
| information availability | uniform | H0 | Full-V4 | 6 | 3 | 6 | 0 | 0.01060 | 0.00864 | 0.01908 | 0.01034 |
| information availability | uniform | H0 | GEKR-V3 | 6 | 3 | 6 | 0 | 0.01060 | 0.00864 | 0.01908 | 0.01034 |
| information availability | uniform | H0 | GeometryEvidence | 6 | 3 | 6 | 0 | 0.00601 | 0.00213 | 0.01375 | 0.00973 |
| information availability | uniform | H0 | V2-C | 6 | 3 | 6 | 0 | 0.00672 | 0.00243 | 0.03318 | 0.04587 |
| information availability | uniform | H0 | V4-Evidence | 6 | 3 | 6 | 0 | 0.00601 | 0.00213 | 0.01375 | 0.00973 |
| information availability | uniform | H3 | CCR-Full | 6 | 3 | 6 | 0 | 0.02009 | 0.08588 | 0.16300 | 0.12733 |
| information availability | uniform | H3 | Full-V4 | 6 | 3 | 6 | 0 | 0.00996 | 0.00802 | 0.02322 | 0.02073 |
| information availability | uniform | H3 | GEKR-V3 | 6 | 3 | 6 | 0 | 0.01454 | 0.00694 | 0.04215 | 0.05005 |
| information availability | uniform | H3 | GeometryEvidence | 6 | 3 | 6 | 0 | 0.00846 | 0.03940 | 0.09571 | 0.08349 |
| information availability | uniform | H3 | V2-C | 6 | 3 | 6 | 0 | 0.00846 | 0.03940 | 0.09571 | 0.08349 |
| information availability | uniform | H3 | V4-Evidence | 6 | 3 | 6 | 0 | 0.00936 | 0.07504 | 0.14172 | 0.09453 |
| information availability | uniform | H4 | CCR-Full | 6 | 3 | 6 | 0 | 0.03075 | 0.05991 | 0.12361 | 0.10401 |
| information availability | uniform | H4 | Full-V4 | 6 | 3 | 6 | 0 | 0.03309 | 0.03287 | 0.04372 | 0.03703 |
| information availability | uniform | H4 | GEKR-V3 | 6 | 3 | 4 | 2 | 0.03513 | 0.03200 | 0.04738 | 0.03334 |
| information availability | uniform | H4 | GeometryEvidence | 6 | 3 | 6 | 0 | 0.00689 | 0.00543 | 0.02166 | 0.01504 |
| information availability | uniform | H4 | V2-C | 6 | 3 | 6 | 0 | 0.02266 | 0.02271 | 0.06772 | 0.06862 |
| information availability | uniform | H4 | V4-Evidence | 6 | 3 | 6 | 0 | 0.00801 | 0.00539 | 0.02280 | 0.01531 |
| information availability | uniform | I4 | CCR-Full | 6 | 3 | 6 | 0 | 0.90583 | 0.95963 | 0.98030 | 0.96447 |
| information availability | uniform | I4 | Full-V4 | 6 | 3 | 6 | 0 | 0.10772 | 0.24280 | 0.15744 | 0.27420 |
| information availability | uniform | I4 | GEKR-V3 | 6 | 3 | 6 | 0 | 0.11026 | 0.24249 | 0.15837 | 0.28290 |
| information availability | uniform | I4 | GeometryEvidence | 6 | 3 | 6 | 0 | 0.11042 | 0.26576 | 0.19816 | 0.30722 |
| information availability | uniform | I4 | V2-C | 6 | 3 | 6 | 0 | 0.11245 | 0.29539 | 0.23863 | 0.33640 |
| information availability | uniform | I4 | V4-Evidence | 6 | 3 | 6 | 0 | 0.11322 | 0.26648 | 0.19648 | 0.30212 |
| reference | differential | reference | Reference | 3 | 3 | 3 | 0 | — | — | — | — |
| reference | uniform | reference | Reference | 6 | 6 | 6 | 0 | — | — | — | — |

空间级同时保存一对一匹配及几何重叠 crosswalk，后者保留合并/分裂映射；未覆盖空间及未映射热量单独记录。不应从建筑总量误差较小推断空间划分更准确。不同方法失败数不同，公平比较使用同时成功的配对条件。

建筑聚类配对能耗误差差值（负数为新方法误差较低）：

| scope | method | baseline | metric | paired_conditions | buildings | mean_building_delta | ci_low | ci_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V3 energy ablation differential | GEKR-V3 | GeometryEvidence | heating_building_relative_error | 6 | 3 | 0.00571 | 0.00423 | 0.00735 |
| V3 energy ablation differential | GEKR-V3 | GeometryEvidence | cooling_building_relative_error | 6 | 3 | 0.00762 | 0.00539 | 0.01105 |
| V3 energy ablation differential | GEKR-V3 | GeometryEvidence | heating_crosswalk_annual_zone_nmae | 6 | 3 | 0.00759 | -0.00147 | 0.01516 |
| V3 energy ablation differential | GEKR-V3 | GeometryEvidence | cooling_crosswalk_annual_zone_nmae | 6 | 3 | 0.00219 | -0.00164 | 0.00765 |
| V3 energy ablation differential | GEKR-V3 | Classifier-Cell | heating_building_relative_error | 6 | 3 | 0.00000 | 0.00000 | 0.00001 |
| V3 energy ablation differential | GEKR-V3 | Classifier-Cell | cooling_building_relative_error | 6 | 3 | 0.00021 | 0.00000 | 0.00064 |
| V3 energy ablation differential | GEKR-V3 | Classifier-Cell | heating_crosswalk_annual_zone_nmae | 6 | 3 | -0.00161 | -0.00484 | 0.00000 |
| V3 energy ablation differential | GEKR-V3 | Classifier-Cell | cooling_crosswalk_annual_zone_nmae | 6 | 3 | -0.00251 | -0.00754 | 0.00000 |
| V3 energy ablation differential | GEKR-V3 | NoFeedback | heating_building_relative_error | 6 | 3 | 0.00000 | 0.00000 | 0.00001 |
| V3 energy ablation differential | GEKR-V3 | NoFeedback | cooling_building_relative_error | 6 | 3 | 0.00021 | 0.00000 | 0.00064 |
| V3 energy ablation differential | GEKR-V3 | NoFeedback | heating_crosswalk_annual_zone_nmae | 6 | 3 | -0.00161 | -0.00484 | 0.00000 |
| V3 energy ablation differential | GEKR-V3 | NoFeedback | cooling_crosswalk_annual_zone_nmae | 6 | 3 | -0.00251 | -0.00754 | 0.00000 |
| V3 energy ablation uniform | GEKR-V3 | GeometryEvidence | heating_building_relative_error | 1127 | 6 | 0.00233 | 0.00050 | 0.00439 |
| V3 energy ablation uniform | GEKR-V3 | GeometryEvidence | cooling_building_relative_error | 1127 | 6 | 0.00385 | 0.00129 | 0.00697 |
| V3 energy ablation uniform | GEKR-V3 | GeometryEvidence | heating_crosswalk_annual_zone_nmae | 1127 | 6 | 0.00191 | -0.00084 | 0.00516 |
| V3 energy ablation uniform | GEKR-V3 | GeometryEvidence | cooling_crosswalk_annual_zone_nmae | 1127 | 6 | 0.00145 | 0.00018 | 0.00280 |
| V3 energy ablation uniform | GEKR-V3 | Classifier-Cell | heating_building_relative_error | 1127 | 6 | -0.00002 | -0.00005 | 0.00000 |
| V3 energy ablation uniform | GEKR-V3 | Classifier-Cell | cooling_building_relative_error | 1127 | 6 | 0.00005 | 0.00000 | 0.00015 |
| V3 energy ablation uniform | GEKR-V3 | Classifier-Cell | heating_crosswalk_annual_zone_nmae | 1127 | 6 | -0.00056 | -0.00169 | 0.00000 |
| V3 energy ablation uniform | GEKR-V3 | Classifier-Cell | cooling_crosswalk_annual_zone_nmae | 1127 | 6 | -0.00055 | -0.00164 | 0.00000 |
| V3 energy ablation uniform | GEKR-V3 | NoFeedback | heating_building_relative_error | 1127 | 6 | -0.00002 | -0.00005 | 0.00000 |
| V3 energy ablation uniform | GEKR-V3 | NoFeedback | cooling_building_relative_error | 1127 | 6 | 0.00005 | 0.00000 | 0.00015 |
| V3 energy ablation uniform | GEKR-V3 | NoFeedback | heating_crosswalk_annual_zone_nmae | 1127 | 6 | -0.00056 | -0.00169 | 0.00000 |
| V3 energy ablation uniform | GEKR-V3 | NoFeedback | cooling_crosswalk_annual_zone_nmae | 1127 | 6 | -0.00055 | -0.00164 | 0.00000 |
| information availability differential | GEKR-V3 | GeometryEvidence | heating_building_relative_error | 22 | 3 | 0.00925 | 0.00340 | 0.01696 |
| information availability differential | GEKR-V3 | GeometryEvidence | cooling_building_relative_error | 22 | 3 | -0.00707 | -0.04579 | 0.01254 |
| information availability differential | GEKR-V3 | GeometryEvidence | heating_crosswalk_annual_zone_nmae | 22 | 3 | -0.02114 | -0.08806 | 0.02145 |
| information availability differential | GEKR-V3 | GeometryEvidence | cooling_crosswalk_annual_zone_nmae | 22 | 3 | -0.01076 | -0.04851 | 0.00967 |
| information availability differential | Full-V4 | GEKR-V3 | heating_building_relative_error | 22 | 3 | -0.00243 | -0.00846 | 0.00088 |
| information availability differential | Full-V4 | GEKR-V3 | cooling_building_relative_error | 22 | 3 | -0.00355 | -0.00532 | -0.00251 |
| information availability differential | Full-V4 | GEKR-V3 | heating_crosswalk_annual_zone_nmae | 22 | 3 | -0.00853 | -0.01181 | -0.00609 |
| information availability differential | Full-V4 | GEKR-V3 | cooling_crosswalk_annual_zone_nmae | 22 | 3 | -0.01790 | -0.02232 | -0.01501 |
| information availability differential | Full-V4 | V4-Evidence | heating_building_relative_error | 24 | 3 | 0.00742 | 0.00450 | 0.00974 |
| information availability differential | Full-V4 | V4-Evidence | cooling_building_relative_error | 24 | 3 | -0.01621 | -0.07791 | 0.01815 |
| information availability differential | Full-V4 | V4-Evidence | heating_crosswalk_annual_zone_nmae | 24 | 3 | -0.03748 | -0.14117 | 0.01964 |
| information availability differential | Full-V4 | V4-Evidence | cooling_crosswalk_annual_zone_nmae | 24 | 3 | -0.02202 | -0.08552 | 0.01319 |
| information availability uniform | GEKR-V3 | GeometryEvidence | heating_building_relative_error | 22 | 3 | 0.00786 | 0.00263 | 0.01663 |
| information availability uniform | GEKR-V3 | GeometryEvidence | cooling_building_relative_error | 22 | 3 | -0.00739 | -0.04068 | 0.00979 |
| information availability uniform | GEKR-V3 | GeometryEvidence | heating_crosswalk_annual_zone_nmae | 22 | 3 | -0.01736 | -0.07523 | 0.01911 |
| information availability uniform | GEKR-V3 | GeometryEvidence | cooling_crosswalk_annual_zone_nmae | 22 | 3 | -0.01049 | -0.04309 | 0.00590 |
| information availability uniform | Full-V4 | GEKR-V3 | heating_building_relative_error | 22 | 3 | -0.00227 | -0.00783 | 0.00079 |
| information availability uniform | Full-V4 | GEKR-V3 | cooling_building_relative_error | 22 | 3 | 0.00023 | -0.00032 | 0.00105 |
| information availability uniform | Full-V4 | GEKR-V3 | heating_crosswalk_annual_zone_nmae | 22 | 3 | -0.00608 | -0.00735 | -0.00460 |
| information availability uniform | Full-V4 | GEKR-V3 | cooling_crosswalk_annual_zone_nmae | 22 | 3 | -0.01078 | -0.01397 | -0.00672 |
| information availability uniform | Full-V4 | V4-Evidence | heating_building_relative_error | 24 | 3 | 0.00619 | 0.00273 | 0.00918 |
| information availability uniform | Full-V4 | V4-Evidence | cooling_building_relative_error | 24 | 3 | -0.01417 | -0.06843 | 0.01711 |
| information availability uniform | Full-V4 | V4-Evidence | heating_crosswalk_annual_zone_nmae | 24 | 3 | -0.03282 | -0.12331 | 0.01796 |
| information availability uniform | Full-V4 | V4-Evidence | cooling_crosswalk_annual_zone_nmae | 24 | 3 | -0.01985 | -0.07424 | 0.01032 |

失败条件：

| id | status | failure_stage | severe_errors | fatal_errors | error |
| --- | --- | --- | --- | --- | --- |
| differential__1196_26_63_131_358__clean__H4__GEKR-V3 | failed | EnergyPlus execution | 12 | 1 | ** Severe  ** CheckConvexity: Surface="SURFACE_394" is non-planar. \| ** Severe  ** CheckConvexity: Surface="SURFACE_628" is non-planar. \| ** Severe  ** CheckConvexity: Surface="SURFACE_723" is non-planar. \| ** Severe  ** CalcCoordinateTransformation: Invalid dot product, surface="SURFACE_723": \| **  Fatal  ** CalcCoordinateTransformation: Program terminates due to preceding condition. |
| differential__1196_26_63_131_358__missing_interior_L3_S31__H4__GEKR-V3 | failed | EnergyPlus execution | 12 | 1 | ** Severe  ** CheckConvexity: Surface="SURFACE_548" is non-planar. \| ** Severe  ** CheckConvexity: Surface="SURFACE_836" is non-planar. \| ** Severe  ** CheckConvexity: Surface="SURFACE_931" is non-planar. \| ** Severe  ** CalcCoordinateTransformation: Invalid dot product, surface="SURFACE_931": \| **  Fatal  ** CalcCoordinateTransformation: Program terminates due to preceding condition. |
| uniform__1196_26_63_131_358__clean__H4__GEKR-V3 | failed | EnergyPlus execution | 12 | 1 | ** Severe  ** CheckConvexity: Surface="SURFACE_394" is non-planar. \| ** Severe  ** CheckConvexity: Surface="SURFACE_628" is non-planar. \| ** Severe  ** CheckConvexity: Surface="SURFACE_723" is non-planar. \| ** Severe  ** CalcCoordinateTransformation: Invalid dot product, surface="SURFACE_723": \| **  Fatal  ** CalcCoordinateTransformation: Program terminates due to preceding condition. |
| uniform__1196_26_63_131_358__missing_interior_L3_S31__H4__GEKR-V3 | failed | EnergyPlus execution | 12 | 1 | ** Severe  ** CheckConvexity: Surface="SURFACE_548" is non-planar. \| ** Severe  ** CheckConvexity: Surface="SURFACE_836" is non-planar. \| ** Severe  ** CheckConvexity: Surface="SURFACE_931" is non-planar. \| ** Severe  ** CalcCoordinateTransformation: Invalid dot product, surface="SURFACE_931": \| **  Fatal  ** CalcCoordinateTransformation: Program terminates due to preceding condition. |

H4 的水平内部缺口会触发冻结流程产生退化小面片，EnergyPlus 可在几何初始化阶段拒绝该模型。这类结果是信息退化下的实际工作流失败，保留失败 IDF、错误日志及缓存来源；没有删除失败条件或给它们填入预测能耗。

备选空间：按预声明规则，从三栋既定差异化工况建筑中选首两栋具有至少两种不同反馈分区的建筑，取最小目标差的楼层、最多四个不同分区，其余楼层不变。选择不读取真值；随后评价各结构并运行两类全年工况。具体规则与数量：

```json
{
  "rule": "first two sorted pre-existing differential-cohort buildings with at least two distinct partitions among the same top-six feedback hypotheses; lowest-gap storey; up to four unique partitions",
  "buildings": 2,
  "simulation_conditions": 10,
  "scope": "post-inference diagnostic selection, never parameter tuning or a population-level performance estimate"
}
```

这组是结构歧义案例诊断，不能估计全体建筑的能耗不确定性分布。实际结果及空间指标分别在 `energy_cases.csv` 的 hypotheses 范围和 `hypothesis_diagnostics.json`，支持逐结构对照。

各竞争假设的实际空间与热需求结果：

| case_id | regime | method | status | score | energy_gap | space_f1 | heating_kwh | cooling_kwh | heating_crosswalk_annual_zone_nmae | cooling_crosswalk_annual_zone_nmae |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1196_26_63_131_358 | differential | Hypothesis-0 | ok | -67.76667 | 11.20045 | 0.96000 | 573655.01506 | 606233.73626 | 0.03847 | 0.02552 |
| 1196_26_63_131_358 | differential | Hypothesis-1 | ok | -56.56622 | 11.20045 | 0.93878 | 572805.54822 | 604400.12579 | 0.04070 | 0.04674 |
| 2193_19_54_128_409 | differential | Hypothesis-0 | ok | -174.14473 | 10.73371 | 1.00000 | 582108.53866 | 772517.71758 | 0.00302 | 0.00721 |
| 2193_19_54_128_409 | differential | Hypothesis-1 | ok | -163.41102 | 10.73371 | 0.97297 | 582100.92161 | 773661.19352 | 0.01264 | 0.02211 |
| 2193_19_54_128_409 | differential | Hypothesis-2 | ok | -129.27353 | 10.73371 | 0.94444 | 581940.94498 | 770059.02261 | 0.03278 | 0.03932 |
| 1196_26_63_131_358 | uniform | Hypothesis-0 | ok | -67.76667 | 11.20045 | 0.96000 | 801604.96764 | 897499.26190 | 0.03342 | 0.04489 |
| 1196_26_63_131_358 | uniform | Hypothesis-1 | ok | -56.56622 | 11.20045 | 0.93878 | 801275.39857 | 897783.93588 | 0.03524 | 0.05536 |
| 2193_19_54_128_409 | uniform | Hypothesis-0 | ok | -174.14473 | 10.73371 | 1.00000 | 878721.52719 | 1216667.05940 | 0.00262 | 0.00547 |
| 2193_19_54_128_409 | uniform | Hypothesis-1 | ok | -163.41102 | 10.73371 | 0.97297 | 879040.64874 | 1218152.42281 | 0.01584 | 0.01861 |
| 2193_19_54_128_409 | uniform | Hypothesis-2 | ok | -129.27353 | 10.73371 | 0.94444 | 878980.01114 | 1217677.25422 | 0.03082 | 0.02111 |

成功备选假设的最小/最大热需求和跨度（有限备选集范围，不是统计置信区间）：

| case_id | regime | hypotheses | ok | failed | heating_minimum_kwh | heating_maximum_kwh | heating_range_kwh | cooling_minimum_kwh | cooling_maximum_kwh | cooling_range_kwh |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1196_26_63_131_358 | differential | 2 | 2 | 0 | 572805.54822 | 573655.01506 | 849.46683 | 604400.12579 | 606233.73626 | 1833.61047 |
| 1196_26_63_131_358 | uniform | 2 | 2 | 0 | 801275.39857 | 801604.96764 | 329.56907 | 897499.26190 | 897783.93588 | 284.67398 |
| 2193_19_54_128_409 | differential | 3 | 3 | 0 | 581940.94498 | 582108.53866 | 167.59368 | 770059.02261 | 773661.19352 | 3602.17091 |
| 2193_19_54_128_409 | uniform | 3 | 3 | 0 | 878721.52719 | 879040.64874 | 319.12156 | 1216667.05940 | 1218152.42281 | 1485.36341 |

## 13. E10 完整 GEKR-V4 版本比较

完整方法为 EvidenceAware 外部恢复、Horizontal-Robust 证据分类、原有联合空间推断和工程转换。开发证据支持适配和外部策略，未支持新增惩罚，因此保留其零权重结果。所有版本比较保持相同原始建筑、缺陷与信息条件对应关系。

历史共同 clean/严重内部缺失范围的建筑宏平均：

| condition | method | space_f1 | wall_surface_f1 | adjacency_f1 | boundary_1lsb_area_f1 | shared_2lsb_area_f1 | aligned_graph_similarity |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H0 | Classifier-Cell | 0.99331 | 0.99703 | 0.98075 | 0.99163 | 0.98263 | 0.98598 |
| H0 | Full-V4 | 0.99443 | 0.99683 | 0.98670 | 0.99228 | 0.98426 | 0.98986 |
| H0 | GEKR-Adapted | 0.99443 | 0.99683 | 0.98670 | 0.99228 | 0.98426 | 0.98986 |
| H0 | GEKR-V3 | 0.99443 | 0.99718 | 0.98670 | 0.99228 | 0.98426 | 0.98986 |
| H0 | GEKR-V4 | 0.99443 | 0.99683 | 0.98670 | 0.99228 | 0.98426 | 0.98986 |
| H0 | GeometryEvidence | 0.99331 | 0.99703 | 0.98075 | 0.99163 | 0.98389 | 0.98598 |
| H0 | V4-Classifier-Cell | 0.99331 | 0.99650 | 0.98075 | 0.99163 | 0.98263 | 0.98598 |
| H1 | Classifier-Cell | 0.90633 | 0.98778 | 0.79322 | 0.91609 | 0.86163 | 0.83933 |
| H1 | Full-V4 | 0.98513 | 0.99588 | 0.96649 | 0.98416 | 0.97221 | 0.97415 |
| H1 | GEKR-Adapted | 0.98513 | 0.99588 | 0.96649 | 0.98416 | 0.97221 | 0.97415 |
| H1 | GEKR-V3 | 0.90633 | 0.98790 | 0.79322 | 0.91609 | 0.86163 | 0.83933 |
| H1 | GEKR-V4 | 0.98513 | 0.99588 | 0.96649 | 0.98416 | 0.97221 | 0.97415 |
| H1 | GeometryEvidence | 0.89722 | 0.98778 | 0.76911 | 0.89972 | 0.81995 | 0.82220 |
| H1 | V4-Classifier-Cell | 0.98401 | 0.99546 | 0.96054 | 0.98352 | 0.97057 | 0.97027 |
| H2 | Classifier-Cell | 0.99331 | 0.99722 | 0.98075 | 0.99163 | 0.98263 | 0.98598 |
| H2 | Full-V4 | 0.99443 | 0.99714 | 0.98670 | 0.99228 | 0.98426 | 0.98986 |
| H2 | GEKR-Adapted | 0.99443 | 0.99714 | 0.98670 | 0.99228 | 0.98426 | 0.98986 |
| H2 | GEKR-V3 | 0.99443 | 0.99732 | 0.98670 | 0.99228 | 0.98426 | 0.98986 |
| H2 | GEKR-V4 | 0.99443 | 0.99714 | 0.98670 | 0.99228 | 0.98426 | 0.98986 |
| H2 | GeometryEvidence | 0.99331 | 0.99722 | 0.98075 | 0.99163 | 0.98389 | 0.98598 |
| H2 | V4-Classifier-Cell | 0.99331 | 0.99712 | 0.98075 | 0.99163 | 0.98263 | 0.98598 |
| H3 | Classifier-Cell | 0.90237 | 0.98752 | 0.78809 | 0.91321 | 0.85841 | 0.83478 |
| H3 | Full-V4 | 0.98513 | 0.99626 | 0.96649 | 0.98416 | 0.97306 | 0.97415 |
| H3 | GEKR-Adapted | 0.98513 | 0.99626 | 0.96649 | 0.98416 | 0.97306 | 0.97415 |
| H3 | GEKR-V3 | 0.90237 | 0.98752 | 0.78809 | 0.91321 | 0.85841 | 0.83478 |
| H3 | GEKR-V4 | 0.98513 | 0.99626 | 0.96649 | 0.98416 | 0.97306 | 0.97415 |
| H3 | GeometryEvidence | 0.90125 | 0.98752 | 0.78240 | 0.90871 | 0.84828 | 0.83118 |
| H3 | V4-Classifier-Cell | 0.98401 | 0.99624 | 0.96054 | 0.98352 | 0.97143 | 0.97027 |
| H4 | Classifier-Cell | 0.96457 | 0.94865 | 0.93759 | 0.95574 | 0.94185 | 0.94875 |
| H4 | Full-V4 | 0.96842 | 0.98589 | 0.94335 | 0.95675 | 0.94460 | 0.95378 |
| H4 | GEKR-Adapted | 0.93087 | 0.94194 | 0.88989 | 0.95045 | 0.93356 | 0.90642 |
| H4 | GEKR-V3 | 0.97219 | 0.94956 | 0.95136 | 0.95957 | 0.94825 | 0.96006 |
| H4 | GEKR-V4 | 0.93087 | 0.94194 | 0.88989 | 0.95045 | 0.93356 | 0.90642 |
| H4 | GeometryEvidence | 0.86134 | 0.94865 | 0.70121 | 0.94025 | 0.82561 | 0.77994 |
| H4 | V4-Classifier-Cell | 0.93026 | 0.94164 | 0.88695 | 0.94987 | 0.93267 | 0.90428 |
| H5 | Classifier-Cell | 0.79104 | 0.92944 | 0.59122 | 0.81784 | 0.74524 | 0.67321 |
| H5 | Full-V4 | 0.92765 | 0.98260 | 0.85618 | 0.92674 | 0.90370 | 0.88547 |
| H5 | GEKR-Adapted | 0.89931 | 0.93823 | 0.82191 | 0.92258 | 0.89816 | 0.85336 |
| H5 | GEKR-V3 | 0.79335 | 0.92946 | 0.59352 | 0.81784 | 0.74531 | 0.67558 |
| H5 | GEKR-V4 | 0.89931 | 0.93823 | 0.82191 | 0.92258 | 0.89816 | 0.85336 |
| H5 | GeometryEvidence | 0.69998 | 0.92944 | 0.45162 | 0.79427 | 0.66446 | 0.55622 |
| H5 | V4-Classifier-Cell | 0.89304 | 0.93783 | 0.79892 | 0.91663 | 0.88609 | 0.83699 |
| I1 | Classifier-Cell | 0.92552 | 0.99165 | 0.82291 | 0.93371 | 0.88434 | 0.86473 |
| I1 | Full-V4 | 0.93160 | 0.99060 | 0.83159 | 0.93689 | 0.88885 | 0.87232 |
| I1 | GEKR-Adapted | 0.93160 | 0.99060 | 0.83159 | 0.93689 | 0.88885 | 0.87232 |
| I1 | GEKR-V3 | 0.94429 | 0.99180 | 0.85988 | 0.94886 | 0.90767 | 0.89419 |
| I1 | GEKR-V4 | 0.93160 | 0.99060 | 0.83159 | 0.93689 | 0.88885 | 0.87232 |
| I1 | GeometryEvidence | 0.92552 | 0.99165 | 0.82291 | 0.93371 | 0.88462 | 0.86473 |
| I1 | V4-Classifier-Cell | 0.92292 | 0.98989 | 0.81885 | 0.93137 | 0.88241 | 0.86128 |
| I2 | Classifier-Cell | 0.99583 | 0.99694 | 0.98752 | 0.99387 | 0.99014 | 0.99105 |
| I2 | Full-V4 | 0.99577 | 0.99723 | 0.98943 | 0.99335 | 0.98749 | 0.99203 |
| I2 | GEKR-Adapted | 0.99443 | 0.99680 | 0.98670 | 0.99228 | 0.98637 | 0.98986 |
| I2 | GEKR-V3 | 0.99696 | 0.99704 | 0.99347 | 0.99452 | 0.99177 | 0.99492 |
| I2 | GEKR-V4 | 0.99443 | 0.99680 | 0.98670 | 0.99228 | 0.98637 | 0.98986 |
| I2 | GeometryEvidence | 0.99583 | 0.99694 | 0.98752 | 0.99387 | 0.98505 | 0.99105 |
| I2 | V4-Classifier-Cell | 0.99331 | 0.99647 | 0.98075 | 0.99163 | 0.98474 | 0.98598 |
| I3 | Classifier-Cell | 0.90601 | 0.99238 | 0.75323 | 0.91858 | 0.85780 | 0.81548 |
| I3 | Full-V4 | 0.95996 | 0.99384 | 0.89609 | 0.96027 | 0.93152 | 0.92173 |
| I3 | GEKR-Adapted | 0.95996 | 0.99384 | 0.89609 | 0.96027 | 0.93152 | 0.92173 |
| I3 | GEKR-V3 | 0.92088 | 0.99265 | 0.78625 | 0.92796 | 0.87319 | 0.84083 |
| I3 | GEKR-V4 | 0.95996 | 0.99384 | 0.89609 | 0.96027 | 0.93152 | 0.92173 |
| I3 | GeometryEvidence | 0.90601 | 0.99238 | 0.75323 | 0.91858 | 0.85761 | 0.81548 |
| I3 | V4-Classifier-Cell | 0.95029 | 0.99315 | 0.87005 | 0.95322 | 0.91791 | 0.90236 |
| I4 | Classifier-Cell | 0.71555 | 0.96583 | 0.47193 | 0.75499 | 0.63170 | 0.57355 |
| I4 | Full-V4 | 0.78891 | 0.97862 | 0.57529 | 0.81584 | 0.71563 | 0.66359 |
| I4 | GEKR-Adapted | 0.78715 | 0.97820 | 0.57147 | 0.81473 | 0.71444 | 0.66064 |
| I4 | GEKR-V3 | 0.71555 | 0.96576 | 0.47193 | 0.75499 | 0.63170 | 0.57355 |
| I4 | GEKR-V4 | 0.78715 | 0.97820 | 0.57147 | 0.81473 | 0.71444 | 0.66064 |
| I4 | GeometryEvidence | 0.71405 | 0.96583 | 0.46416 | 0.75038 | 0.61546 | 0.56892 |
| I4 | V4-Classifier-Cell | 0.76622 | 0.97895 | 0.53781 | 0.79838 | 0.69764 | 0.63268 |

完整流程在改变外部预修复时会重新生成候选池，因此其整体收益不可全归因于知识推断。共同原始池下的 GEKR-V4、GEKR-Adapted、V4-Classifier-Cell 才用于分离分类器与联合引擎。GEKR-V4 与 GEKR-Adapted 的选择相同是选定零权重的预期结果，不应包装成新推理算法的提升。

## 14. 真实定性结果

仅生成实际几何、候选、空间假设和工程边界的定性图；未制作论文概念图或最终定量科研图。每张图的选例规则及数据来源见 `figures/v4/manifest.json`。

### 01_horizontal_information

fixed development building; elevation with most original internal seams

### 02_candidate_recoverability

fixed development case and H0 storey with most candidates; same storey in all conditions

### 03_high_confidence_error

first historical input with a V3 probability 0.8-0.9 negative candidate; candidate order breaks ties; diagnostic only

### 04_spatial_ambiguity

first predeclared ambiguity simulation case; actual alternatives from identical feedback pool

### 05_knowledge_feedback

first sorted actual fixed-pool selection change, plus first sorted positive space-F1 change when different; diagnostic illustrations, not population estimates

### 06_structure_preservation

all core H0: clean case with greatest Original fixed false area, and damaged case with greatest measured reduction; storey with most added exterior length; diagnostic selection, not tuning

### 07_engineering_boundaries

same actual hypotheses as ambiguity experiment; only ambiguous storey shown

### 08_information_failure

lowest historical H5 severe-internal Full-V4 building F1; then worst storey F1 and area error
![01_horizontal_information](../../figures/v4/01_horizontal_information.png)

![02_candidate_recoverability](../../figures/v4/02_candidate_recoverability.png)

![03_high_confidence_error](../../figures/v4/03_high_confidence_error.png)

![04_spatial_ambiguity](../../figures/v4/04_spatial_ambiguity.png)

![05_knowledge_feedback](../../figures/v4/05_knowledge_feedback.png)

![06_structure_preservation](../../figures/v4/06_structure_preservation.png)

![07_engineering_boundaries](../../figures/v4/07_engineering_boundaries.png)

![08_information_failure](../../figures/v4/08_information_failure.png)


## 15. 完成记录、复现与资源索引

最终记录时间（北京时间）：2026-11-30T21:33:32+08:00。

| 内容 | 路径 |
| --- | --- |
| 用户完整任务 | `references/v4/RESEARCH_BRIEF_V4.md` |
| 方法、精确命令与解释边界 | `reports/v4/METHODS_AND_REPRODUCIBILITY.md` |
| 配对输入、模型、选择与冻结 | `configs/v4/` |
| 逐条件、汇总及配对统计 | `results/v4/tables/` |
| 失败记录、机制检查及最终审计 | `results/v4/failures.json`, `mechanism_checks.json`, `final_audit.json` |
| 环境版本及服务器原始材料索引 | `results/v4/server_inventory.json` |
| 实际几何定性图及选例规则 | `figures/v4/` |
| 原始观测及信息审计（服务器） | `data/v4/observations/`, `data/v4/geometry_audits/` |
| 候选、训练样本、全部假设与图（服务器） | `experiments/v4/prepared/`, `training_samples.json`, `matrix/`, `hypotheses/` |
| 实际 IDF、SQL、逐时及失败日志（服务器） | `experiments/v4/energy/`, `energy_cache/` |

早期试运行发生过 GEOS 线交集维度异常和直接单元输出目录未创建错误，在历史评价冻结前修正并完整重跑，原失败日志保留。没有把这些初始失败或未完成选择作为最终结果。正式能耗失败如上单独保留。后期汇总/审计/图表只读取冻结后的结果；完整外部策略与原准备完全相同时按 faces/candidates/levels 逐对象相等复用同一推断，记录复用来源。

运行时间受缓存、真实结果复用及共享服务器负载影响，不能作为严格速度基准。`wall_seconds`、`inference_seconds` 与进程峰值内存逐条件保存；峰值内存为该进程累计高水位，不能当作方法的独立瞬时峰值。

Git/本机仅交付关键代码、配置、轻量模型、紧凑指标、图及报告；原始大体量几何、候选、图、假设和仿真数据持续留在服务器。全新克隆需先恢复固定 V1 数据及 V3 预处理/参考产物，不能仅凭 Git 内小文件重建完整输入。

## 16. 实验支持的解释与限制

1. H3 直接检验在保持水平并集范围的情况下去除内部接缝；其结果应同时读取候选覆盖、Oracle、冻结/适配分类器及 Classifier-Cell 控制，不能只比较两个最终方法均值。
2. 候选覆盖、候选标签、空间可分性和工程可计算性是不同问题。真值覆盖高仍可能有等价/歧义分区；空间 F1 高也可能出现 EnergyPlus 几何拒绝。
3. 目标项实际变化和同池反事实支持局部机制分析；没有变化的项无独立证据。反馈改动可能改善也可能恶化几何，逐案例和图差异均保存。
4. 更高概率阈值只代表更少候选，不保证更正确的空间。概率校准、错误高置信候选和备选结构热需求需分别检验。
5. 训练/验证/历史建筑数量有限，来源与此前版本相同；训练条件与缺陷不是独立建筑样本。适配收益只在当前数据与协议范围成立。
6. 新惩罚零权重、结构保持额外规则无增益，以及真实失败均属于本版结果；不预设创新贡献、不虚构成功或补齐缺失测量。下一轮科学问题由完整数据再讨论。
