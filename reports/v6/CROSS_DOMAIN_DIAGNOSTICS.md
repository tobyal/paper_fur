# EKR-V6：跨分布退化诊断与证据模型分析

本报告区分候选校准、空间选择和工程转换。旧模型的跨分布失配是原建筑退化的主要可测因素；简单混合训练改善了原建筑，却没有同时保持 BSP 的空间恢复能力。新增图谱并未自动消除这个冲突，最后采用的是经过验证的保守选择性修订。

## 1. 数据与评价有效性

训练：原建筑 44 栋、BSP 8 栋；验证：原建筑 13 栋、BSP 4 栋。共 381 个输入，97 个验证输入，初始/获取后两种公共候选池。全部使用冻结 V5.1 的观测归一化、节点化与几何基础；训练标签只在评价脚本读取 clean 墙面。建筑及其全部缺损版本保持同一 split。

参考审计发现两栋原建筑存在重叠参考空间：开发 `3024_17_33_78_228`，验证 `2455_35_63_443_420`。后者重叠面积 1140.48 m²、高度 4.5 m，不是数值舍入误差。原文件没有修改。候选 clean 墙面标签与空间参考分开；空间/邻接有效比较使用其余 12 栋原建筑及 4 栋 BSP，仍保留全部 97 个输入的推断记录。墙体几何指标可单独计算。最初 60 条验证失败记录实际是同一无效参考在 4 方法 × 3 参数 × 5 条件中的重复评价错误，并非 60 次推断崩溃。

原 A0/A1 数据、失败和后续修订保留于服务器 `experiments/v6/revisions/`；本次审计及有限风险搜索见 [A2 记录](../../references/v6/DEVELOPMENT_REVISION_A2.md) 和 [参考审计](../../results/v6/reference_audit.json)。空间参考无效的建筑不参与有效空间性能结论，不把其删去后宣称全部条件成功。

## 2. 候选校准

Brier、ECE、AP 按建筑及分布加权；Precision/Recall 和高置信错误数是候选行统计（阈值 0.6），不能将候选行数解释为独立样本量。初始与获取后候选均包含在候选评价中。Frozen-V4 使用原特征方程；AdaptedFeatures 单列共同特征适配，不冒充原协议。

| 模型 | 分布 | Brier | ECE | AP | Precision | Recall | p≥0.9 错误数 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Original-domain | original | 0.02820 | 0.01856 | 0.99710 | 0.98349 | 0.96162 | 7 |
| Original-domain | bsp | 0.32457 | 0.33526 | 0.09350 | 0.07124 | 0.23414 | 990 |
| BSP-domain | original | 0.71638 | 0.71738 | 0.51135 | 0.21921 | 0.04621 | 1104 |
| BSP-domain | bsp | 0.02257 | 0.01866 | 0.93218 | 0.96687 | 0.70241 | 0 |
| Mixed-domain | original | 0.04376 | 0.04664 | 0.99480 | 0.98434 | 0.93715 | 0 |
| Mixed-domain | bsp | 0.14801 | 0.14969 | 0.12140 | 0.09054 | 0.09847 | 69 |
| Balanced-Mixed | original | 0.09447 | 0.06114 | 0.97545 | 0.95152 | 0.81418 | 0 |
| Balanced-Mixed | bsp | 0.08168 | 0.05537 | 0.38368 | 0.51737 | 0.29322 | 2 |
| Source-conditioned | original | 0.06822 | 0.04982 | 0.98728 | 0.97221 | 0.87356 | 12 |
| Source-conditioned | bsp | 0.07080 | 0.04021 | 0.46977 | 0.51870 | 0.45514 | 44 |
| Frozen-V5.1 | original | 0.71993 | 0.71414 | 0.51030 | 0.21701 | 0.04596 | 1104 |
| Frozen-V5.1 | bsp | 0.02255 | 0.01894 | 0.93212 | 0.96707 | 0.70678 | 0 |
| Frozen-V4-AdaptedFeatures | original | 0.03680 | 0.02901 | 0.99075 | 0.98210 | 0.96100 | 133 |
| Frozen-V4-AdaptedFeatures | bsp | 0.29059 | 0.30046 | 0.08917 | 0.09815 | 0.26696 | 908 |
| Frozen-V4 | original | 0.03680 | 0.02901 | 0.99075 | 0.98210 | 0.96100 | 133 |
| Frozen-V4 | bsp | 0.29335 | 0.30277 | 0.08872 | 0.09729 | 0.26696 | 922 |
| V6 semantic conditional | original | 0.07924 | 0.04580 | 0.98224 | 0.96480 | 0.87840 | 6 |
| V6 semantic conditional | bsp | 0.07826 | 0.03077 | 0.30638 | 0.60920 | 0.11597 | 0 |


原建筑与 BSP 的系数/特征关系存在明显冲突。原模型在本分布良好的校准不等于跨分布可靠。V6 条件模型使用观测楼层面积的连续尺度基函数与证据交互；没有读取数据集名称、split、缺损标签或真值。它减少了证据方向反常，但 BSP 的召回与 AP 仍可能低于冻结 V5.1，因此其输出称为经评价的可信度，不宣称普适校准概率。

## 3. 严格因素替换

以下是原验证建筑 clean H0、missing H0/H3 上的建筑宏平均；排除上述不可评分空间参考，保留对应原始行。每个 CCR/Cell 对使用相同的 selected-geometry SHA256。其他因素分别替换，不能把多个因素同时变化的版本差当成单一因果效应。

| 替换因素 | 模型 | 特征协议 | 空间内核 | Space F1 | Wall F1 | Adjacency F1 |
| --- | --- | --- | --- | --- | --- | --- |
| Common | Frozen-V4 | adapted_common | CCR | 0.97387 | 0.99854 | 0.94097 |
| Common | Frozen-V4 | adapted_common | Cell | 0.96473 | 0.99854 | 0.91911 |
| Common | Frozen-V4 | original_protocol | CCR | 0.97387 | 0.99854 | 0.94097 |
| Common | Frozen-V4 | original_protocol | Cell | 0.96473 | 0.99854 | 0.91911 |
| Common | Frozen-V5.1 | common | CCR | 0.69227 | 0.94775 | 0.46051 |
| Common | Frozen-V5.1 | common | Cell | 0.68590 | 0.94775 | 0.45103 |
| Common | Mixed-strong | common | CCR | 0.89626 | 0.98730 | 0.76889 |
| Common | Mixed-strong | common | Cell | 0.88814 | 0.98730 | 0.75166 |
| EvidenceAware-envelope | Frozen-V4 | adapted_common | CCR | 0.96473 | 0.98988 | 0.91911 |
| EvidenceAware-envelope | Frozen-V4 | adapted_common | Cell | 0.96473 | 0.98988 | 0.91911 |
| EvidenceAware-envelope | Frozen-V4 | original_protocol | CCR | 0.96473 | 0.98988 | 0.91911 |
| EvidenceAware-envelope | Frozen-V4 | original_protocol | Cell | 0.96473 | 0.98988 | 0.91911 |
| EvidenceAware-envelope | Frozen-V5.1 | common | CCR | 0.68878 | 0.94043 | 0.45244 |
| EvidenceAware-envelope | Frozen-V5.1 | common | Cell | 0.68800 | 0.94043 | 0.45142 |
| EvidenceAware-envelope | Mixed-strong | common | CCR | 0.88736 | 0.97848 | 0.74994 |
| EvidenceAware-envelope | Mixed-strong | common | Cell | 0.88736 | 0.97848 | 0.74994 |
| Original-initial | Frozen-V4 | adapted_common | CCR | 0.97387 | 0.99854 | 0.94097 |
| Original-initial | Frozen-V4 | adapted_common | Cell | 0.96473 | 0.99854 | 0.91911 |
| Original-initial | Frozen-V4 | original_protocol | CCR | 0.97387 | 0.99854 | 0.94097 |
| Original-initial | Frozen-V4 | original_protocol | Cell | 0.96473 | 0.99854 | 0.91911 |
| Original-initial | Frozen-V5.1 | common | CCR | 0.69290 | 0.94787 | 0.46093 |
| Original-initial | Frozen-V5.1 | common | Cell | 0.68761 | 0.94787 | 0.45305 |
| Original-initial | Mixed-strong | common | CCR | 0.89572 | 0.98724 | 0.76836 |
| Original-initial | Mixed-strong | common | Cell | 0.88787 | 0.98724 | 0.75136 |
| Original-pool | Frozen-V4 | adapted_common | CCR | 0.97387 | 0.99844 | 0.94097 |
| Original-pool | Frozen-V4 | adapted_common | Cell | 0.96473 | 0.99844 | 0.91911 |
| Original-pool | Frozen-V4 | original_protocol | CCR | 0.97387 | 0.99844 | 0.94097 |
| Original-pool | Frozen-V4 | original_protocol | Cell | 0.96473 | 0.99844 | 0.91911 |
| Original-pool | Frozen-V5.1 | common | CCR | 0.69097 | 0.94772 | 0.45807 |
| Original-pool | Frozen-V5.1 | common | Cell | 0.68463 | 0.94772 | 0.44873 |
| Original-pool | Mixed-strong | common | CCR | 0.89426 | 0.98687 | 0.76407 |
| Original-pool | Mixed-strong | common | Cell | 0.88624 | 0.98687 | 0.74655 |


Common 下换分类器产生的差异明显大于单独替换 Original-pool、Original-initial 或 EvidenceAware-envelope。相同选墙下 CCR 与 Cell 的差异也小于分类器替换效应。因此本验证范围支持“分类器失配主导退化”，但不证明候选和外围护在其他分布上无影响。EvidenceAware 只在诊断中使用，没有改变正式公共几何。

## 4. 强基线与选择约束

普通模型最终保留 `Balanced-Mixed`、阈值 `0.5`，命名 `Mixed-domain-V5.1`；原 Frozen-V5.1 继续使用其旧模型和旧配置。总体选择规则在拟合前记录于 [开发协议](../../configs/v6/development_protocol.json)。候选 Brier 的最优模型没有直接成为最终方法；另检查实际空间、完整建筑误增墙以及最差分布表现。

简单混合模型仍不是已证明稳定的跨分布替代品。保留它作为独立强对照，继续研究语义约束、同源去重和保守撤销。A1 的撤销阈值 0.35 过于激进，A2 在验证集同提案回放后选择 `{'kg_threshold': 0.5, 'revision_margin': 0.1, 'removal_confidence_limit': 0.05, 'revision_min_piece': 0.15}`，并执行完整再验证。独立测试生成之前冻结这些决定。

## 5. 原可辨识性案例的真实证据变化

固定诊断候选由 stage 1 的观测锚点确定；下面是各阶段真实观测变化后的完整重新计算，另有固定其他特征的严格干预。这个预选诊断目标不用于生产推断的候选注入。

| 案例 | 阶段 | 新增信息 | 冻结 V5.1 | V6 |
| --- | --- | --- | --- | --- |
| identifiability_00 | 0 | equivalent_observation | 0.04000 | 0.01528 |
| identifiability_00 | 1 | connection | 0.09941 | 0.04597 |
| identifiability_00 | 2 | horizontal_seams | 0.98711 | 0.12149 |
| identifiability_00 | 3 | cross_storey | 0.25950 | 0.21339 |
| identifiability_00 | 4 | opening | 0.22564 | 0.40592 |
| identifiability_01 | 0 | equivalent_observation | 0.04471 | 0.01487 |
| identifiability_01 | 1 | connection | 0.10998 | 0.04089 |
| identifiability_01 | 2 | horizontal_seams | 0.98847 | 0.10072 |
| identifiability_01 | 3 | cross_storey | 0.28161 | 0.24014 |
| identifiability_01 | 4 | opening | 0.24926 | 0.41644 |
| identifiability_02 | 0 | equivalent_observation | 0.04190 | 0.01558 |
| identifiability_02 | 1 | connection | 0.10463 | 0.04239 |
| identifiability_02 | 2 | horizontal_seams | 0.98781 | 0.10340 |
| identifiability_02 | 3 | cross_storey | 0.27092 | 0.25211 |
| identifiability_02 | 4 | opening | 0.24215 | 0.41377 |


新增跨层支持不再导致 V6 可信度下降；但最终分数低于结构接受阈值的案例仍保留为未解决，不能仅凭方向正确宣称结构恢复成功。严格干预、实际空间结果和独立测试是不同证据层次。

## 6. 可复核资源

- [冻结 V4 校准](../../results/v6/frozen_v4_calibration.json)、[候选模型](../../configs/v6/model_families/)、[语义模型](../../configs/v6/semantic_families/)。
- [因素对照逐案例 CSV](../../results/v6/compact/causal_diagnostics_cases.csv)、[同池逐案例 CSV](../../results/v6/compact/same_pool_cases.csv)。
- [学习脚本](../../scripts/v6/learn.py)、[原协议特征复算](../../scripts/v6/causal.py)、[语义学习](../../scripts/v6/semantic_learning.py)。
- 原始候选、标签、图谱及查询：服务器 `experiments/v6/learning/`、`semantic_learning/`、`causal/`、`same_pool/`。只交付紧凑表和关键代码。
