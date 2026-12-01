# EKR-V6：正式实验报告

本轮完成 E1–E7 的实际实现与测量。独立建筑上 V6-Selective 相对 Frozen-V5.1 的三项结构非劣性检查：**通过**；两种工况下供暖/制冷空间年度 NMAE 非劣性检查：**通过**。这两项结论分别报告，不用求解成功替代结构正确性。

## 1. 实验边界与开发决定

在 `2026-12-01T08:26:50.204036+00:00` 冻结后生成 16 栋新独立建筑、128 个输入。正式主矩阵含 7 方法；另有历史/已知 BSP/R1 诊断、预选消融、可辨识性案例。原始数据留服务器，仓库提供逐案例紧凑结果和复现代码。

训练、验证和已接触诊断严格区分；原建筑一个验证来源的空间参考不合法，5 个条件的空间/邻接评价单列不可评分，仍保留推断及墙体指标。新独立数据没有读取这些旧结果作为真值。开发 A0 的条件模型不足、A1 的激进撤销、A2 的参考侧错误修订和有限撤销阈值回放均留档。

最终参数 `{'kg_threshold': 0.5, 'revision_margin': 0.1, 'removal_confidence_limit': 0.05, 'revision_min_piece': 0.15}`。完整再验证门槛 `通过` 后才生成独立数据。风险回放不是最终精度，也没有根据下面独立测试结果调整模型。

## 2. 主结果：所有计划条件

主矩阵推断完成 894/896。表内使用建筑宏平均；失败 F1=0；Oracle 只在评价侧按完整建筑的 Space F1、Wall F1 字典序选取，另保留 Pareto 候选，不能作为可部署方法。

| 方法 | 成功 | 计划 | Space F1 | Wall F1 | Adjacency F1 | 误增墙 m² | 总阶段推断秒 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CCR-Full | 126 | 128 | 0.50492 | 0.86543 | 0.33400 | 12.20925 | 1.51428 |
| Frozen-V5.1 | 128 | 128 | 0.73297 | 0.88910 | 0.54853 | 23.09058 | 12.32342 |
| Mixed-domain-V5.1 | 128 | 128 | 0.62147 | 0.87635 | 0.41418 | 12.26945 | 13.23483 |
| Oracle-evaluation-only | 128 | 128 | 0.74988 | 0.89128 | 0.56645 | 21.38118 | NA |
| Repaired-Full-V4 | 128 | 128 | 0.71935 | 0.88860 | 0.53433 | 23.40324 | 3.77302 |
| Repaired-RAEK-V5 | 128 | 128 | 0.70913 | 0.92252 | 0.52846 | 18.78026 | 11.28177 |
| V6-Direct | 128 | 128 | 0.66995 | 0.88071 | 0.46175 | 14.76901 | 27.02722 |
| V6-Selective | 128 | 128 | 0.74111 | 0.89015 | 0.55580 | 23.27075 | 60.87167 |


Selective 总阶段时间为 Frozen、Mixed、Direct 和选择阶段各自实际推断时间之和，避免缓存读取掩盖前置成本；不是一次并行运行的延迟。原始行同时保留端到端 elapsed、各阶段时间和进程 peak RSS，后者是进程高水位，不是单方法增量内存。没有据此宣称图谱带来效率优势。

**完整建筑保护不是绝对不修改保证。** 新 clean H0 中 Frozen-V5.1 的 16 栋均为 Space F1=1，Selective 仍错误修改了其中一栋；平均 Space F1=0.99898，平均误增墙面积约 0.94650 m²。它通过的是统计容忍界，不是零错误修改标准。

| clean H0 方法 | 输入数 | Space F1 | Adjacency F1 | 平均误增墙 m² | 平均过分割空间数 |
| --- | --- | --- | --- | --- | --- |
| Frozen-V5.1 | 16 | 1.00000 | 1.00000 | 0.00000 | 0.00000 |
| V6-Direct | 16 | 0.99604 | 0.98890 | 1.57914 | 0.18750 |
| V6-Selective | 16 | 0.99898 | 0.99798 | 0.94650 | 0.06250 |


| 指标 | V6−V5.1 | 双侧 95% CI | 单侧 95% 下界 | 容忍值 | 建筑数 | 非劣性 |
| --- | --- | --- | --- | --- | --- | --- |
| metrics.space_f1 | 0.00814 | [-0.00179, 0.02058] | -0.00078 | 0.01000 | 16 | 通过 |
| metrics.wall_surface_f1 | 0.00105 | [-0.00065, 0.00319] | -0.00045 | 0.01000 | 16 | 通过 |
| metrics.adjacency_f1 | 0.00727 | [-0.00439, 0.02145] | -0.00284 | 0.01000 | 16 | 通过 |


16 栋仍是小样本合成评价。即使某项非劣通过，也不构成真实项目中的性能保证。逐分布、逐条件、完整建筑及全部失败列在 [紧凑汇总](../../results/v6/compact/summary.json)。

总体 Space 增益主要来自走廊生成器。新 BSP 子集的 Space、Wall、Adjacency 平均值均小幅下降，仍处于冻结的 0.01 非劣界内；不能将总体正增益写成 BSP 上的全面改善。

| 新数据分布 | 指标 | V6−V5.1 | 双侧 95% CI | 单侧下界 | 0.01 非劣 |
| --- | --- | --- | --- | --- | --- |
| bsp | metrics.space_f1 | -0.00237 | [-0.00471, -0.00046] | -0.00433 | 通过 |
| bsp | metrics.wall_surface_f1 | -0.00075 | [-0.00146, -0.00023] | -0.00134 | 通过 |
| bsp | metrics.adjacency_f1 | -0.00446 | [-0.00950, -0.00009] | -0.00863 | 通过 |
| corridor | metrics.space_f1 | 0.03968 | [0.01158, 0.06778] | 0.01483 | 通过 |
| corridor | metrics.wall_surface_f1 | 0.00646 | [0.00232, 0.01060] | 0.00278 | 通过 |
| corridor | metrics.adjacency_f1 | 0.04246 | [0.01106, 0.07387] | 0.01530 | 通过 |


相对 Repaired-Full-V4 与 Repaired-RAEK-V5，V6 的 Space 和 Adjacency 在本组配对区间中改善；但 Repaired-RAEK-V5 的 Wall F1 明显更高，V6 并非所有指标最优。

| 强基线 | 指标 | V6−强基线 | 双侧 95% CI |
| --- | --- | --- | --- |
| Repaired-Full-V4 | metrics.space_f1 | 0.02176 | [0.00975, 0.03519] |
| Repaired-Full-V4 | metrics.wall_surface_f1 | 0.00156 | [-0.00027, 0.00347] |
| Repaired-Full-V4 | metrics.adjacency_f1 | 0.02147 | [0.00531, 0.03918] |
| Repaired-RAEK-V5 | metrics.space_f1 | 0.03198 | [0.02304, 0.04098] |
| Repaired-RAEK-V5 | metrics.wall_surface_f1 | -0.03237 | [-0.03783, -0.02702] |
| Repaired-RAEK-V5 | metrics.adjacency_f1 | 0.02734 | [0.01522, 0.03895] |


## 3. E1：跨分布学习与原因分离

详见 [跨分布报告](CROSS_DOMAIN_DIAGNOSTICS.md)。相同候选/空间内核下，分类器替换解释了原建筑退化的大部分差异；候选、初始空间、外围护和 CCR/Cell 的单独替换也逐项保留。普通混合学习改善原建筑，但不能被称为已经统一解决两个分布。V6 的最终收益需要进一步拆分为语义、假设和选择性保护，不能全部归于图谱。

已接触诊断集的结果如下。`historical` 为预选 3 栋原建筑，`independent` 为预选 3 栋旧 BSP，`new_test` 是旧 V5.1 R1 的 12 栋建筑，三者均不是本轮新独立测试。旧 R1 这里仅取 clean H0 与 missing H0/H3/H5/I4，不能直接与原 96 条全条件均值比较。102 条与旧正式记录重叠的 Frozen-V5.1 输入，其 Space、Wall、Adjacency 均精确复现（最大绝对差 0）。

| 已接触诊断来源 | 方法 | 建筑数 | Space F1 | Wall F1 | Adjacency F1 |
| --- | --- | --- | --- | --- | --- |
| historical | Frozen-V5.1 | 3 | 0.72516 | 0.91086 | 0.48036 |
| historical | Mixed-domain-V5.1 | 3 | 0.90343 | 0.94141 | 0.78675 |
| historical | V6-Direct | 3 | 0.84248 | 0.93218 | 0.66770 |
| historical | V6-Selective | 3 | 0.72964 | 0.91107 | 0.48384 |
| independent | Frozen-V5.1 | 3 | 0.77546 | 0.94015 | 0.65857 |
| independent | Mixed-domain-V5.1 | 3 | 0.56899 | 0.91155 | 0.37131 |
| independent | V6-Direct | 3 | 0.58542 | 0.91077 | 0.37782 |
| independent | V6-Selective | 3 | 0.77727 | 0.94038 | 0.65921 |
| new_test | Frozen-V5.1 | 12 | 0.66690 | 0.88336 | 0.46334 |
| new_test | Mixed-domain-V5.1 | 12 | 0.54145 | 0.86373 | 0.31041 |
| new_test | V6-Direct | 12 | 0.56625 | 0.86419 | 0.32072 |
| new_test | V6-Selective | 12 | 0.65823 | 0.88025 | 0.44752 |


旧 R1 诊断子集仍出现 Selective 退化，原建筑的简单 Mixed 改善也大于保守 Selective。因而“保持并修复所有既有分布”尚未达成，不能只报告新测试的总体均值。

## 4. E2：语义干预与真实观测变化

严格干预 18 项，全部通过率 18/18。包含真实观测 ID 复制、支持增加、有效冲突、条件失效、观测移除和候选切分。同一候选/其他上下文不变时，有效支持没有反向降低分数；冲突使分数下降；重复证据不提高支持；失效沿实际依赖传播。

这是机制语义验证，不等于准确率提升。三个可辨识性案例中，新增跨层证据改善评分方向，但仍存在低于接受阈值的未知状态。[实际阶段及干预 JSON](../../results/v6/evidence_interventions.json) 保存全部数值、受影响节点与实际几何。

## 5. E3：严格同池同信息比较

下面列获取后候选池、冻结阈值的比较，按域分别给出。Flat 和 KG 的逐候选概率严格相同（程序断言 1e-10），因此不能将图表达本身宣称为该静态批量任务的独立精度收益。其差异在依赖追踪、证据失效与增量管理，须用 E2/E4 评价。

| 分布 | 方法 | Space F1 | Wall F1 | Adjacency F1 | 建筑平均 Brier | 建筑平均 AP |
| --- | --- | --- | --- | --- | --- | --- |
| bsp | Flat-Fusion | 0.60904 | 0.88478 | 0.44302 | 0.06957 | 0.43765 |
| bsp | KG-conditioned | 0.60904 | 0.88478 | 0.44302 | 0.06957 | 0.43765 |
| bsp | Mixed-domain | 0.61945 | 0.88689 | 0.45240 | 0.09803 | 0.34085 |
| bsp | Monotonic | 0.61322 | 0.88542 | 0.44806 | 0.09548 | 0.32965 |
| bsp | Rule-based | 0.47715 | 0.83956 | 0.30627 | 0.15786 | 0.39570 |
| bsp | Source-conditioned | 0.65162 | 0.88838 | 0.48482 | 0.08667 | 0.47046 |
| bsp | Without-Applicability | 0.60904 | 0.88477 | 0.44302 | 0.07500 | 0.42066 |
| bsp | Without-Contradiction | 0.60904 | 0.88478 | 0.44302 | 0.06957 | 0.43765 |
| bsp | Without-Origin | 0.60818 | 0.88504 | 0.44119 | 0.06582 | 0.49248 |
| bsp | Without-Polarity | 0.63021 | 0.88512 | 0.46363 | 0.06574 | 0.48260 |
| original | Flat-Fusion | 0.85690 | 0.92857 | 0.67957 | 0.09795 | 0.97742 |
| original | KG-conditioned | 0.85690 | 0.92857 | 0.67957 | 0.09795 | 0.97742 |
| original | Mixed-domain | 0.84134 | 0.92622 | 0.65598 | 0.10243 | 0.97253 |
| original | Monotonic | 0.82221 | 0.92249 | 0.61590 | 0.12549 | 0.95966 |
| original | Rule-based | 0.68129 | 0.89500 | 0.41710 | 0.36838 | 0.89757 |
| original | Source-conditioned | 0.88420 | 0.93271 | 0.74033 | 0.06919 | 0.98725 |
| original | Without-Applicability | 0.86477 | 0.92931 | 0.69318 | 0.09463 | 0.97906 |
| original | Without-Contradiction | 0.85690 | 0.92857 | 0.67957 | 0.09795 | 0.97742 |
| original | Without-Origin | 0.85762 | 0.92846 | 0.68160 | 0.09994 | 0.97740 |
| original | Without-Polarity | 0.88543 | 0.93223 | 0.74600 | 0.06594 | 0.98320 |


全部 5,820 个池/模型/阈值行保留在服务器；仓库 CSV 保留逐案例指标。E1 的 pooled weighted AP 与这里逐建筑 AP 平均不是同一估计量，不能直接当成矛盾或提升幅度。Without-Polarity 是无约束同特征拟合；Without-Origin 与 Without-Contradiction 的零收益也保留，不预设每种消融必须下降。

## 6. E4 与 E5：固定几何更新及结构假设

E4 共 388 条记录：Fixed-Evidence、Feature-Recalculation、KG-Evidence-Update、KG-Update-Then-Revision。前三组正式结构未变；更新了置信度不等于自动提交结构。候选/观测哈希不变，外部新观测计数为零；真实新增观测另用 E2 实验。完整逐条件数据见 [E4 CSV](../../results/v6/compact/e4_cases.csv)。

E4/E5 是开发阶段预先完成的机制对照，使用当时固定候选阈值 0.6；没有在选择最终阈值 0.5 后回填或重选这些机制结果。

E5 195 条记录。严格组使用同一候选、相同概率和同一假设集合，只更换候选联合评分与去重的结构级评分；预算组使用相同初始池和上限，允许假设集合不同。独立/联合/分隔对照均使用相同 KG 候选概率，普通 Mixed 的判别变化已经在 E3 隔离。

| 分布 | 选择/评分方式 | 有效建筑数 | Space F1 | Wall F1 | Adjacency F1 | 匹配 IoU |
| --- | --- | --- | --- | --- | --- | --- |
| bsp | Fixed-pool-Joint | 3 | 0.62897 | 0.88986 | 0.45221 | 0.93658 |
| bsp | Independent-Selection | 3 | 0.62113 | 0.88947 | 0.44622 | 0.93809 |
| bsp | Same-Hypothesis-Candidate-Joint | 3 | 0.62897 | 0.88986 | 0.45221 | 0.93658 |
| bsp | Same-Hypothesis-KG | 3 | 0.62617 | 0.89014 | 0.44759 | 0.93971 |
| bsp | Separator-set-Reasoning | 3 | 0.62897 | 0.88986 | 0.45221 | 0.93658 |
| original | Fixed-pool-Joint | 2 | 0.93646 | 0.93431 | 0.82730 | 0.97468 |
| original | Independent-Selection | 2 | 0.89253 | 0.92699 | 0.75530 | 0.95408 |
| original | Same-Hypothesis-Candidate-Joint | 2 | 0.94653 | 0.93666 | 0.86520 | 0.97734 |
| original | Same-Hypothesis-KG | 2 | 0.95524 | 0.93722 | 0.89373 | 0.97730 |
| original | Separator-set-Reasoning | 2 | 0.94653 | 0.93666 | 0.86520 | 0.97734 |


严格假设集合哈希检查通过；拓扑割集只提供候选结构与可行性，不直接提供墙存在分数。若表中结构评分没有独立收益，该零/负结果同样属于研究结论。

E3/E4/E5 的建筑配对区间保存在 [机制配对统计](../../results/v6/compact/mechanism_paired.json)。E5 预选原建筑中有一栋参考无效，有效原建筑仅 2 栋、BSP 3 栋，属于小规模机制诊断，不能把其许多候选或信息条件当作大样本显著性。E3 的候选统计也随空间有效子集共同筛选，与 E1 包含全部墙面有效案例的样本范围略有不同。

## 7. E6：保护、撤销及同提案验收

新独立输入的 Space F1：改善 11、退化 6、不变 111（逐条件描述，不能当成独立建筑样本）。正式判断使用前述建筑配对区间。Selective 对比实际 Hbase，并可撤销旧推断墙；观测墙不可撤销，事务回退和未受影响楼层均保留哈希检查。

| 同提案回放策略 | 评价侧类别 | 提案数 | 接受数 | 接受率 |
| --- | --- | --- | --- | --- |
| Always-Replace | beneficial | 77 | 77 | 1.00000 |
| Always-Replace | harmful | 303 | 303 | 1.00000 |
| Always-Replace | neutral | 42 | 42 | 1.00000 |
| Necessary-Checks-Only | beneficial | 77 | 41 | 0.53247 |
| Necessary-Checks-Only | harmful | 303 | 30 | 0.09901 |
| Necessary-Checks-Only | neutral | 42 | 0 | 0.00000 |
| Score-Only | beneficial | 77 | 43 | 0.55844 |
| Score-Only | harmful | 303 | 196 | 0.64686 |
| Score-Only | neutral | 42 | 0 | 0.00000 |
| V6-Selective | beneficial | 77 | 22 | 0.28571 |
| V6-Selective | harmful | 303 | 7 | 0.02310 |
| V6-Selective | neutral | 42 | 0 | 0.00000 |


这些回放使用相同提案和相同修改前状态，只改变验收策略；Always-Replace/Score-Only 等是局部反事实，不能当作重新运行后的完整算法轨迹。评价侧 beneficial/harmful 按 Space 变化优先、Wall 同分时补充判断，保留原始双指标差；Oracle 同时保留三指标 Pareto 关系。所有真值分析都位于评价脚本，不参与实际接受。

逐提案保留 `space_wall_tradeoff` 标记，避免把两指标冲突隐藏在单一类别中。对提交前后推断墙的物理并集作差，排除单纯分片变化：新独立集实际撤销了 273.38560 m² 真实墙面对应的推断支持，撤销错误推断墙面 0.00000 m²。这里的撤销暴露了错误风险，不能称为成功纠错。相反，验证集确有错误旧墙被撤销；该纠错效果没有在新独立/已接触诊断集普遍复现。新独立平均增益主要来自部分有效新增分隔与多数情况下保留基线。

## 8. E7：真实工程与 EnergyPlus

正式预选计划 740 条，实际求解成功 738/740；状态分布 `{'ok': 738, 'conversion_failed': 2}`。包含 reference 与所有转换失败条件，不将成功配对误差的较小分母当作成功率分母。开发 smoke 单列。

| 工况 | 方法 | 求解成功 | 计划 | 配对数 | 供暖 zone NMAE | 制冷 zone NMAE | 精确缓存复用 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| differential | CCR-Full | 47 | 48 | 47 | 0.41651 | 0.38409 | 3 |
| differential | Candidate-KG | 3 | 3 | 3 | 0.33932 | 0.43807 | 1 |
| differential | Flat-Fusion | 3 | 3 | 3 | 0.32889 | 0.39837 | 3 |
| differential | Frozen-V5.1 | 48 | 48 | 48 | 0.11573 | 0.12027 | 14 |
| differential | Mixed-domain-V5.1 | 48 | 48 | 48 | 0.17918 | 0.20888 | 23 |
| differential | Reference | 16 | 16 | 0 | NA | NA | 0 |
| differential | Repaired-Full-V4 | 48 | 48 | 48 | 0.10750 | 0.11281 | 11 |
| differential | Repaired-RAEK-V5 | 48 | 48 | 48 | 0.11123 | 0.12164 | 7 |
| differential | V6-Direct | 48 | 48 | 48 | 0.16275 | 0.19397 | 23 |
| differential | V6-Selective | 48 | 48 | 48 | 0.11694 | 0.12205 | 37 |
| differential | Without-Applicability | 3 | 3 | 3 | 0.32889 | 0.39837 | 3 |
| differential | Without-Contradiction | 3 | 3 | 3 | 0.32889 | 0.39837 | 3 |
| differential | Without-Origin | 3 | 3 | 3 | 0.32889 | 0.39837 | 3 |
| differential | Without-Polarity | 3 | 3 | 3 | 0.32639 | 0.36549 | 2 |
| uniform | CCR-Full | 47 | 48 | 47 | 0.38736 | 0.31609 | 1 |
| uniform | Candidate-KG | 3 | 3 | 3 | 0.25016 | 0.15512 | 1 |
| uniform | Flat-Fusion | 3 | 3 | 3 | 0.24040 | 0.15405 | 3 |
| uniform | Frozen-V5.1 | 48 | 48 | 48 | 0.08103 | 0.05303 | 15 |
| uniform | Mixed-domain-V5.1 | 48 | 48 | 48 | 0.13053 | 0.07221 | 23 |
| uniform | Reference | 16 | 16 | 0 | NA | NA | 0 |
| uniform | Repaired-Full-V4 | 48 | 48 | 48 | 0.07632 | 0.05162 | 11 |
| uniform | Repaired-RAEK-V5 | 48 | 48 | 48 | 0.07849 | 0.05184 | 7 |
| uniform | V6-Direct | 48 | 48 | 48 | 0.11952 | 0.06902 | 23 |
| uniform | V6-Selective | 48 | 48 | 48 | 0.08305 | 0.05389 | 38 |
| uniform | Without-Applicability | 3 | 3 | 3 | 0.24040 | 0.15405 | 3 |
| uniform | Without-Contradiction | 3 | 3 | 3 | 0.24040 | 0.15405 | 3 |
| uniform | Without-Origin | 3 | 3 | 3 | 0.24040 | 0.15405 | 3 |
| uniform | Without-Polarity | 3 | 3 | 3 | 0.23770 | 0.15230 | 2 |


| 工况 | 指标 | NMAE 增量 | 双侧 95% CI | 单侧 95% 上界 | 容忍值 | 非劣性 |
| --- | --- | --- | --- | --- | --- | --- |
| uniform | energy_comparison.heating.crosswalk_annual_zone_nmae | 0.00202 | [-0.00220, 0.00750] | 0.00647 | 0.01000 | 通过 |
| uniform | energy_comparison.cooling.crosswalk_annual_zone_nmae | 0.00086 | [-0.00095, 0.00275] | 0.00242 | 0.01000 | 通过 |
| differential | energy_comparison.heating.crosswalk_annual_zone_nmae | 0.00121 | [-0.00496, 0.00794] | 0.00668 | 0.01000 | 通过 |
| differential | energy_comparison.cooling.crosswalk_annual_zone_nmae | 0.00178 | [-0.00260, 0.00684] | 0.00594 | 0.01000 | 通过 |


建筑年度误差、空间逐时 MAE/RMSE、逐时峰值误差都在 [能耗汇总](../../results/v6/compact/energy_summary.json) 与 [能耗逐条件 CSV](../../results/v6/compact/energy_cases.csv)。IDF 由最终 RDF 工程图读回产生；边界/共享界面/空间到求解日志的映射保留服务器。求解成功只说明模型可计算，不证明分隔结构正确。由于控制采用 Ideal Loads，本结果是供暖/制冷热需求，不等同于实际设备用电或实测账单。

## 9. 失败、局限与可交付结论

主要局限：原空间参考存在数据质量问题；V6 的语义可信度依然有跨尺度校准偏差；同源并集是保守聚合，可能丢失相互独立但几何重合证据的额外信息；简单混合模型并未完全稳定；静态 Flat 与 KG 无独立精度差；Selective 的计算成本包括多个提案生成器；新测试全部为合成建筑。预算和未知状态没有被包装成成功重建。

结构非劣性 `通过` 与能耗非劣性 `通过` 均只对应本轮冻结设置、列出的建筑和预定容忍界限。独立测试中的退化、无增益或求解失败保持原样，不用测试结果再选模型。

## 10. 文件与原始证据索引

- [方法与复现](METHODS_AND_REPRODUCIBILITY.md)、[跨分布分析](CROSS_DOMAIN_DIAGNOSTICS.md)。
- [独立逐案例 JSON](../../results/v6/compact/independent_cases.json)、[历史诊断](../../results/v6/compact/diagnostic_cases.json)、[消融](../../results/v6/compact/ablations_cases.json)。
- [修订/同提案回放](../../results/v6/compact/independent_revision.json)、[评价侧 Oracle](../../results/v6/compact/independent_oracle.json)。
- [实际定性图索引](../../results/v6/compact/qualitative_index.json)、[图片](../../figures/v6/)。图片明确说明按最大改善、最差残余或预选控制选取，不能代替总体统计。
- [冻结清单](../../configs/v6/method_freeze.json)、[独立数据清单](../../results/v6/test_inventory.json)、[关键推断代码](../../src/fur_v6/)、[运行脚本](../../scripts/v6/)。
- 服务器原始：`data/v6/`；`experiments/v6/matrix/<input>/<method>/<signature>/`；`interventions/`、`mechanisms/`、`risk_replay/`；`energy/`、`energy_cache/`。保留 geometry registry、RDF、IDF、SQL、逐时结果及失败日志，不全部同步本地。
