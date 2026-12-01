# E1：工程信息冗余、替代与可恢复性

新建筑正式计划 528 条方法记录，成功产出 528 条；开发诊断 160 条，产出 160 条。独立建筑中，Paper-RAEK 的真实几何 R3−R4 缺失墙恢复差为 **0.0000 [0.0000, 0.0000]**（建筑配对 95% bootstrap 区间）。判断依据是实测条件差，不能从“存在跨层证据”直接推导“端到端可恢复”。

## 干预与评价

实际观测干预 actual 改变水平面分片表达或撤去其他层内部不透明墙；目标层、外围护与水平覆盖保持。access 保留同一观测字节，候选生成、特征、假设评分和恢复操作同时受来源许可控制。FixedPool-Paper 另用全来源共同候选，仅测试条件判别，不能与来源关闭后的端到端候选覆盖混淆。

R1=H+X，R2=H，R3=X，R4=无 H/X；连接与开口许可保留。Arbitrary 是事前随机分片，不根据预测生成。合并/随机分片按标高与法向分别处理，实际审计覆盖差、重叠和无退化约束。图：[三种实际水平面表达](../../figures/paper_validation/horizontal_expression.png)。

缺失墙分母由固定被删除面和剩余原始物理墙确定，剔除原本重复面仍留下的墙，不随规范化、候选或当前空间域缩小。分别保留全目标缺失墙面积及当前域内面积。零分母是 NA。分隔恢复须实际重建物理墙且墙两侧点属于不同空间；因此 CCR 的轮廓恢复可改善 Space F1，而物理墙恢复仍为零。Space/Adjacency 评价目标层，历史辅助 Wall F1 是全楼指标，不用于隔离跨层干预。

## 全部条件结果

以下为建筑宏平均；每条件预定 12 栋，失败未排除。候选覆盖 CCR 为 NA；所有比例取 0–1。

| 干预 | 条件 | 方法 | 产出数 | 候选覆盖 | 缺失恢复 | 分隔恢复 | 错误新增 m² | Space F1 | Adj F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| access | R1 | CCR-Full | 12 | NA | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| access | R1 | FixedPool-Paper | 12 | 1.0000 | 0.0281 | 0.0417 | 1.6814 | 0.5633 | 0.2083 |
| access | R1 | GeometryEvidence | 12 | 1.0000 | 0.1150 | 0.0972 | 4.2954 | 0.5811 | 0.2313 |
| access | R1 | Paper-RAEK | 12 | 1.0000 | 0.0281 | 0.0417 | 1.6814 | 0.5633 | 0.2083 |
| access | R1 | V4-Horizontal-Robust | 12 | 1.0000 | 0.0242 | 0.0208 | 11.5894 | 0.5258 | 0.1702 |
| access | R2 | CCR-Full | 12 | NA | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| access | R2 | FixedPool-Paper | 12 | 1.0000 | 0.0400 | 0.0417 | 0.2115 | 0.5587 | 0.2103 |
| access | R2 | GeometryEvidence | 12 | 1.0000 | 0.0189 | 0.0000 | 0.5344 | 0.5414 | 0.1765 |
| access | R2 | Paper-RAEK | 12 | 1.0000 | 0.0400 | 0.0417 | 0.2115 | 0.5587 | 0.2103 |
| access | R2 | V4-Horizontal-Robust | 12 | 1.0000 | 0.0184 | 0.0000 | 5.4803 | 0.5359 | 0.1737 |
| access | R3 | CCR-Full | 12 | NA | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| access | R3 | FixedPool-Paper | 12 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| access | R3 | GeometryEvidence | 12 | 1.0000 | 0.0004 | 0.0000 | 0.6982 | 0.5414 | 0.1765 |
| access | R3 | Paper-RAEK | 12 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| access | R3 | V4-Horizontal-Robust | 12 | 1.0000 | 0.0207 | 0.0000 | 16.8541 | 0.5157 | 0.1608 |
| access | R4 | CCR-Full | 12 | NA | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| access | R4 | FixedPool-Paper | 12 | 1.0000 | 0.0049 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| access | R4 | GeometryEvidence | 12 | 0.7186 | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| access | R4 | Paper-RAEK | 12 | 0.7186 | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| access | R4 | V4-Horizontal-Robust | 12 | 0.7186 | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| actual | Arbitrary | CCR-Full | 12 | NA | 0.0028 | 0.0000 | 0.0000 | 0.5007 | 0.1508 |
| actual | Arbitrary | GeometryEvidence | 12 | 0.8479 | 0.0173 | 0.0000 | 38.8324 | 0.4968 | 0.1540 |
| actual | Arbitrary | Paper-RAEK | 12 | 0.8479 | 0.1469 | 0.0167 | 10.1967 | 0.5067 | 0.1623 |
| actual | Arbitrary | V4-Horizontal-Robust | 12 | 0.8479 | 0.2386 | 0.0583 | 236.9597 | 0.2024 | 0.0516 |
| actual | R1 | CCR-Full | 12 | NA | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| actual | R1 | GeometryEvidence | 12 | 1.0000 | 0.1150 | 0.0972 | 4.2954 | 0.5811 | 0.2313 |
| actual | R1 | Paper-RAEK | 12 | 1.0000 | 0.0281 | 0.0417 | 1.6814 | 0.5633 | 0.2083 |
| actual | R1 | V4-Horizontal-Robust | 12 | 1.0000 | 0.0242 | 0.0208 | 11.5894 | 0.5258 | 0.1702 |
| actual | R2 | CCR-Full | 12 | NA | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| actual | R2 | GeometryEvidence | 12 | 1.0000 | 0.0230 | 0.0000 | 0.6982 | 0.5389 | 0.1748 |
| actual | R2 | Paper-RAEK | 12 | 1.0000 | 0.0188 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| actual | R2 | V4-Horizontal-Robust | 12 | 1.0000 | 0.0242 | 0.0208 | 7.9800 | 0.5399 | 0.1822 |
| actual | R3 | CCR-Full | 12 | NA | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| actual | R3 | GeometryEvidence | 12 | 1.0000 | 0.0004 | 0.0000 | 0.6982 | 0.5414 | 0.1765 |
| actual | R3 | Paper-RAEK | 12 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| actual | R3 | V4-Horizontal-Robust | 12 | 1.0000 | 0.0207 | 0.0000 | 16.8541 | 0.5157 | 0.1608 |
| actual | R4 | CCR-Full | 12 | NA | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| actual | R4 | GeometryEvidence | 12 | 0.7186 | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| actual | R4 | Paper-RAEK | 12 | 0.7186 | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |
| actual | R4 | V4-Horizontal-Robust | 12 | 0.7186 | 0.0000 | 0.0000 | 0.0000 | 0.5367 | 0.1786 |


## 条件贡献与统计

每栋建筑内配对；同栋的全部干预不会当作独立样本。bootstrap 5,000 次，种子 9251。少量、人工控制的建筑给出的区间只描述本样本，不是外部真实建筑泛化保证。未进行多重比较校正，效应与区间按探索性机制证据解释。

| 干预 | 条件差 | 指标 | 建筑数 | 均值 [95% CI] |
| --- | --- | --- | --- | --- |
| access | cross_given_no_horizontal | missing_recovery | 12 | 0.0000 [0.0000, 0.0000] |
| access | cross_given_no_horizontal | separation_recovery | 12 | 0.0000 [0.0000, 0.0000] |
| access | cross_given_no_horizontal | space_f1 | 12 | 0.0000 [0.0000, 0.0000] |
| access | cross_given_horizontal | missing_recovery | 12 | -0.0119 [-0.0309, 0.0000] |
| access | cross_given_horizontal | separation_recovery | 12 | 0.0000 [0.0000, 0.0000] |
| access | cross_given_horizontal | space_f1 | 12 | 0.0046 [0.0000, 0.0139] |
| access | horizontal_given_cross | missing_recovery | 12 | 0.0281 [0.0000, 0.0807] |
| access | horizontal_given_cross | separation_recovery | 12 | 0.0417 [0.0000, 0.1250] |
| access | horizontal_given_cross | space_f1 | 12 | 0.0266 [0.0000, 0.0706] |
| access | horizontal_given_no_cross | missing_recovery | 12 | 0.0400 [0.0000, 0.1117] |
| access | horizontal_given_no_cross | separation_recovery | 12 | 0.0417 [0.0000, 0.1250] |
| access | horizontal_given_no_cross | space_f1 | 12 | 0.0220 [0.0000, 0.0660] |
| access | interaction_R1-R2-R3+R4 | missing_recovery | 12 | -0.0119 [-0.0309, 0.0000] |
| access | interaction_R1-R2-R3+R4 | separation_recovery | 12 | 0.0000 [0.0000, 0.0000] |
| access | interaction_R1-R2-R3+R4 | space_f1 | 12 | 0.0046 [0.0000, 0.0139] |
| actual | cross_given_no_horizontal | missing_recovery | 12 | 0.0000 [0.0000, 0.0000] |
| actual | cross_given_no_horizontal | separation_recovery | 12 | 0.0000 [0.0000, 0.0000] |
| actual | cross_given_no_horizontal | space_f1 | 12 | 0.0000 [0.0000, 0.0000] |
| actual | cross_given_horizontal | missing_recovery | 12 | 0.0093 [0.0000, 0.0248] |
| actual | cross_given_horizontal | separation_recovery | 12 | 0.0417 [0.0000, 0.1250] |
| actual | cross_given_horizontal | space_f1 | 12 | 0.0266 [0.0000, 0.0706] |
| actual | horizontal_given_cross | missing_recovery | 12 | 0.0281 [0.0000, 0.0807] |
| actual | horizontal_given_cross | separation_recovery | 12 | 0.0417 [0.0000, 0.1250] |
| actual | horizontal_given_cross | space_f1 | 12 | 0.0266 [0.0000, 0.0706] |
| actual | horizontal_given_no_cross | missing_recovery | 12 | 0.0188 [0.0000, 0.0559] |
| actual | horizontal_given_no_cross | separation_recovery | 12 | 0.0000 [0.0000, 0.0000] |
| actual | horizontal_given_no_cross | space_f1 | 12 | 0.0000 [0.0000, 0.0000] |
| actual | arbitrary_minus_room | missing_recovery | 12 | 0.1189 [0.0170, 0.2057] |
| actual | arbitrary_minus_room | separation_recovery | 12 | -0.0250 [-0.1250, 0.0500] |
| actual | arbitrary_minus_room | space_f1 | 12 | -0.0566 [-0.1307, 0.0060] |
| actual | interaction_R1-R2-R3+R4 | missing_recovery | 12 | 0.0093 [0.0000, 0.0248] |
| actual | interaction_R1-R2-R3+R4 | separation_recovery | 12 | 0.0417 [0.0000, 0.1250] |
| actual | interaction_R1-R2-R3+R4 | space_f1 | 12 | 0.0266 [0.0000, 0.0706] |


R1−R2 为已有 H 时 X 的贡献，R3−R4 为无 H 时 X 的贡献；交互项为 R1−R2−R3+R4。正负交互本身不是普适的冗余/冲突定理，须结合实际候选及正确恢复。Paper 与各基线的建筑配对差值、标准差、区间和逐栋值完整保存在 [results/paper_validation/compact/e1_independent_summary.json](../../results/paper_validation/compact/e1_independent_summary.json)。

## 建筑类型与完整保护

事前固定的 actual R3 分组：

| 生成类型 | 建筑数 | Paper 缺失恢复 | 错误新增 m² | Space F1 |
| --- | --- | --- | --- | --- |
| locally_varying_corridor | 2 | 0.0000 | 0.0000 | 0.5584 |
| repeated_corridor | 4 | 0.0000 | 0.0000 | 0.5131 |
| repeated_grid | 4 | 0.0000 | 0.0000 | 0.5366 |
| weak_grid | 2 | 0.0000 | 0.0000 | 0.5625 |


完整输入保护：

| 方法 | 计划 | 产出 | 错误新增 m² | Space F1 | Adj F1 |
| --- | --- | --- | --- | --- | --- |
| CCR-Full | 12 | 12 | 0.0000 | 1.0000 | 1.0000 |
| GeometryEvidence | 12 | 12 | 1.2484 | 0.9924 | 0.9940 |
| Paper-RAEK | 12 | 12 | 0.8097 | 0.9924 | 0.9940 |
| V4-Horizontal-Robust | 12 | 12 | 7.3472 | 0.9762 | 0.9609 |


开发阶段两个原作者样本在无水平分片时有跨层恢复增益；两个既有走廊端到端没有改善。新建筑结果独立列出，不用已接触正例替代新测试。定性图固定选择第一原作者开发案例与第一新案例，无论结果正负：[开发案例](../../figures/paper_validation/substitution_development.png)、[新案例](../../figures/paper_validation/substitution_independent.png)。

已支持的局部固定候选不一定由当前来源受限生成器产生；产生候选也不保证通过现有分类器及闭合分隔要求。人工接缝若导致错误新增墙，按错误面积原样保留。Domain B 只是观测替代支持条件，不能事后改为“成功域”。本轮更适合呈现来源条件、候选召回、判别和空间构造之间的分离，而不是声称统一方法全面优于 V4。

## 新建筑 R3 零恢复的具体原因

本轮 actual R3 的缺失候选覆盖宏平均为 1.0，Paper 恢复率为 0。逐存储候选诊断如下（真候选定义为参考墙覆盖 ≥0.9，仅在评价侧使用）：

| 建筑 | 真候选片段 | 最大概率 | 概率≥0.6 | 适用支持≥0.5 | 最终选中真片段 |
| --- | --- | --- | --- | --- | --- |
| paper_test_00 | 4 | 0.0000 | 0 | 4 | 0 |
| paper_test_01 | 3 | 0.0000 | 0 | 3 | 0 |
| paper_test_02 | 3 | 0.0000 | 0 | 3 | 0 |
| paper_test_03 | 3 | 0.0000 | 0 | 3 | 0 |
| paper_test_04 | 3 | 0.0144 | 0 | 3 | 0 |
| paper_test_05 | 3 | 0.0054 | 0 | 3 | 0 |
| paper_test_06 | 5 | 0.0158 | 0 | 5 | 0 |
| paper_test_07 | 6 | 0.0350 | 0 | 6 | 0 |
| paper_test_08 | 3 | 0.0066 | 0 | 3 | 0 |
| paper_test_09 | 5 | 0.2247 | 0 | 5 | 0 |
| paper_test_10 | 7 | 0.9954 | 1 | 4 | 0 |
| paper_test_11 | 10 | 0.6866 | 2 | 4 | 0 |


00–09 的真候选没有一个达到冻结分类阈值；10–11 少量高分真候选未同时满足支持守卫。因而本组主要瓶颈是既有模型判别，弱重复边界另有支持覆盖不足，不能归咎于候选完全缺失，也不能将 RDF 表达本身视为失败原因。

对存储特征直接分解已有线性 logit，R3 真候选平均负贡献包括 opening_support −4.229、dual_seam −3.935、endpoint_support −2.772、potential_split −2.081、log_length −1.789；正贡献如 repetition +0.533 不足以抵消。这些是**标准化后特征相对于训练均值的数值贡献**，不是因果效应；水平两单通道在零值时也给正贡献，必须连同 dual_seam 一起解释。现有模型从原作者候选分布迁移到共同 Cell 与新网格/走廊时的特征分布偏移，与该拒绝模式一致，尚未通过独立因果实验确定各因素贡献。完整分解见 [results/paper_validation/compact/frozen_score_diagnostics.json](../../results/paper_validation/compact/frozen_score_diagnostics.json)。本轮没有据此重调模型或重选测试案例。

复核：[scripts/paper_validation/e1.py](../../scripts/paper_validation/e1.py)、[scripts/paper_validation/evaluate.py](../../scripts/paper_validation/evaluate.py)、[results/paper_validation/compact/e1_independent_cases.csv](../../results/paper_validation/compact/e1_independent_cases.csv)。完整中间几何在服务器 `experiments/paper_validation/e1/`。
