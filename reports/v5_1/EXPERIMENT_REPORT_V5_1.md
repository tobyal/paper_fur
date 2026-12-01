# RAEK-V5.1 R1 实验报告

## 主要结果与结论边界

本次完成基础修订、目标/依赖/证据/事务机制实现、冻结后独立评价和实际全年 EnergyPlus。V5.1 在 12 栋新测试建筑、96 个输入上的建筑平均 Space F1 为 **0.7563**；修订后 V4 为 **0.7535**，修订后 V5 为 **0.7547**。相对 V4 的配对差为 0.0027，建筑 bootstrap 95% 区间为 [-0.0017, 0.0084]。不能据此宣称新方法已全面优于修订后的强基线。
基础边界修订在固定旧空间/墙体条件下，使原已知 BSP 的 RAEK 72 个条件从 0/72 提升为 72/72；扩展的公共基础实验为 300/300。这是下游数值兼容性收益，不是新知识推理恢复精度的收益。
新方法独立测试推断成功 96/96；失败保留并在 Space F1 中计零。E8 预选 540 个参考/方法/工况组合，真实引擎成功 540/540；本轮新启动 271 次、精确内容缓存命中 269 次。转换失败也计入预选总分母，热需求误差只对双方成功的配对计算。

本报告只总结已测结果。事务并未消除有害更新，拓扑模块不预设有效，同观测不可辨识性也不被描述为已解决。实现、参数和限制见 [复现说明](METHODS_AND_REPRODUCIBILITY.md)。

## 数据与执行记录

R1 方法冻结：`2026-12-01T05:46:48.319444+00:00`，代码签名 `9b566c26ad02c6648e484a8e269fd0f16b3d75f46df9427dda4093fd08af3c90`。新开发 8 栋、验证 4 栋；R1 仅修正确定性实现错误，保留 B0 选定模型与参数，重新冻结后以种子基数 5401001 生成独立 12 栋。已知 BSP、历史建筑及已查看的 B0 12 栋均是诊断数据，不重新称作盲测。新各划分及既有来源未发现精确几何重复；所有缺损版本按建筑分组。
主表共 2580 条：历史/已知 1620 条，冻结后独立 960 条。机制表 480 条；同池选择 120 条；可辨识性 54 条。重叠表使用同一个内容寻址结果，不能相加宣称独立运行次数。

## B0 → R1 的科学修订

B0 的完整源码、结果和初次报告保存在 [提交 ea9c45c](https://github.com/tobyal/paper_fur/tree/ea9c45cd026a75526ccd9ff6851110c98aee2841)。原始数据和版本化输出没有覆写。B0 已经看过的测试不再作为 R1 独立测试。最终审计发现整层替换漏纳入旧空间、回退比较范围不一致，以及 Always/Availability canonical 调用的类型错误。R1 修正这些确定性错误，并在另一次冻结后生成新的独立评价数据；没有使用测试分数调整模型、阈值或预算。详见 [修订记录](../../references/v5_1/SCIENTIFIC_REVISIONS.md)。
R1 回归门：7 个旧失败案例均完成、12 个开发控制条件通过、39 次 canonical 控制调用真实执行且无错误、固定参数验证集 32 条通过，另有 64 条机制开发检查通过。B0 的 E2 效率/Without-Need 结论因控制分支错误受混杂，不作为 R1 机制效果的证据。

## E1：基础诊断和因果分离

完整 D1–D7、数值修订与模型同池对照见 [FOUNDATION_DIAGNOSTICS.md](FOUNDATION_DIAGNOSTICS.md)。最终 A1 完整墙体检查及加入未选候选的不变量通过；初版 A0 中的亚毫米重复候选问题已显式撤回、修订并归档。D4 使用真实完整墙体替换不完整墙体，只在评价侧构造；D5/D6 的支持阈值 Oracle 是候选池诊断，不是全局最优上界。
共享界面先计算一次，再生成互反两侧边界；原建筑空间保持，热工数值空间单独记录。300 个基础工况包含真实模拟及可核对的精确缓存，原始失败开发轮没有删除。微小区可能被数值扩大，工程可计算性不等同于空间真实性。
模型按验证建筑 Brier 选用 Unified-C0.1、阈值 0.6；来源/目标条件模型在部分空间指标较好，但未胜出预定选择准则。该结果不支持“加入更多条件特征必然改善”。

## E7：完整方法与核心消融

主表为建筑宏平均；Space F1 的失败计零，其余缺测项只在有效观测上汇总。以下先列冻结后独立评价。

|方法|成功/条件|Space F1|Wall F1|Adjacency F1|误增面积 m²|操作/输入|推断秒/输入|
|---|---|---|---|---|---|---|---|
|CCR-Full|92/96|0.5464|0.8864|0.3722|20.47|1.0|1.12|
|GeometryEvidence|94/96|0.6391|0.8979|0.4758|29.42|2.0|3.12|
|Repaired-Full-V4|96/96|0.7535|0.8936|0.5791|31.27|4.5|2.69|
|Adaptive-Routing|96/96|0.6828|0.8810|0.4791|29.07|2.6|1.74|
|Repaired-RAEK-V5|96/96|0.7547|0.9151|0.5816|28.39|52.3|8.13|
|Without-Need|96/96|0.7494|0.8935|0.5804|28.68|47.1|22.15|
|Without-Goal|96/96|0.7565|0.8937|0.5834|29.61|20.2|9.64|
|Without-Topology|96/96|0.7563|0.8934|0.5795|30.07|20.8|7.28|
|Without-Transaction|96/96|0.7578|0.8936|0.5784|32.25|23.4|8.44|
|RAEK-V5.1|96/96|0.7563|0.8934|0.5795|30.07|23.2|8.27|


时间包含并发竞争，不是专用机器的严格延迟基准。操作定义与累计搜索量因方法不同而不同，应结合实际耗时、假设数和内存读取。完整指标含 1LSB/2LSB、匹配 IoU、Split/Merge、Boundary–Element、Opening–Host，见 [case_metrics.csv](../../results/v5_1/case_metrics.csv) 与 [main_summary.csv](../../results/v5_1/main_summary.csv)。

独立建筑的分条件结果（clean H3/H5/I4 指墙体未移除但信息仍被破坏）：

|墙版本|信息条件|修订 V4|修订 V5|V5.1|V5.1 成功|
|---|---|---|---|---|---|
|clean|H0|1.0000|1.0000|1.0000|12/12|
|clean|H3|1.0000|1.0000|1.0000|12/12|
|clean|H5|0.8741|0.8984|0.9021|12/12|
|clean|I4|0.8031|0.7979|0.8135|12/12|
|missing|H0|0.9834|0.9805|0.9438|12/12|
|missing|H3|0.4793|0.4793|0.5052|12/12|
|missing|H5|0.4478|0.4610|0.4647|12/12|
|missing|I4|0.4405|0.4208|0.4208|12/12|


历史与已知诊断数据：

|方法|历史 Space F1|已知 BSP Space F1|历史成功|已知成功|
|---|---|---|---|---|
|CCR-Full|0.6722|0.5083|76/78|82/84|
|GeometryEvidence|0.4987|0.7079|77/78|83/84|
|Repaired-Full-V4|0.6075|0.7738|78/78|84/84|
|Adaptive-Routing|0.7863|0.5876|78/78|84/84|
|Repaired-RAEK-V5|0.6169|0.7646|78/78|84/84|
|Without-Need|0.6362|0.7706|78/78|84/84|
|Without-Goal|0.6394|0.7678|78/78|84/84|
|Without-Topology|0.6379|0.7688|78/78|84/84|
|Without-Transaction|0.6405|0.7706|78/78|84/84|
|RAEK-V5.1|0.6379|0.7688|78/78|84/84|


这些结果不能与旧版表直接相减归因于知识推理，因为共同候选、模型、Cell 和边界均有修订。核心机制贡献应读取本次共享基础的消融及建筑级配对差。全部配对区间见 [paired_building_bootstrap.csv](../../results/v5_1/paired_building_bootstrap.csv)。

## E2：恢复必要性


|方法|成功/条件|Space F1|获取次数|不适用执行|错误目标/输入|误增面积 m²|
|---|---|---|---|---|---|---|
|Always-Recovery|30/30|0.7203|26.67|17.00|2.47|200.14|
|Availability-aware|30/30|0.7203|26.67|17.00|2.47|200.14|
|Need-aware|30/30|0.7242|8.87|0.00|2.93|210.72|
|RAEK-V5.1|30/30|0.7208|12.27|0.00|3.33|225.15|


完整 H0 建筑的保持：

|方法|输入|Space F1|误增面积 m²|操作/输入|
|---|---|---|---|---|
|Repaired-Full-V4|12|1.0000|0.000|4.5|
|Repaired-RAEK-V5|12|1.0000|0.000|53.2|
|Without-Need|12|1.0000|0.000|64.2|
|RAEK-V5.1|12|1.0000|0.000|5.8|


“错误目标”由目标区域是否覆盖真实缺墙在评价侧判断，不能直接解释为运行时已知错误。目标不存在仍保留结构未知断言。必要性减少无效工作是否改善精度，必须结合上述两类指标判断。

## E3：可执行知识依赖


|方法|Space F1|操作/输入|前置计算/输入|完成目标/输入|
|---|---|---|---|---|
|Fixed-Workflow|0.7208|49.60|12.20|3.23|
|Flat-Goal-aware|0.7185|34.73|7.80|2.97|
|Forward-Dependency|0.7208|92.33|55.13|3.23|
|Backward-Dependency|0.7208|48.57|12.17|3.43|
|RAEK-V5.1|0.7208|48.43|12.07|3.23|


真实依赖干预（相对同输入完整方法）：

|干预|条件数|操作有变化|空间 F1 有变化|平均操作差|平均 Space F1 差|
|---|---|---|---|---|---|
|remove_dependency|30|12|0|-1.37|0.0000|
|mask_alternative|30|13|0|-4.17|0.0000|
|completion_ablation|30|3|0|-0.87|0.0000|


删除依赖、屏蔽跨层路径和以新增候选提前完成均由执行器实际读取。若路径或操作数变化而精度不变，结论仅是计算依赖有效参与，不能证明 RDF 表达本身带来准确率增益。等价逻辑可以由其他数据结构实现。

## E4：拓扑组合与定向获取

同池选择：每个输入的四个方法拥有完全相同候选、特征和楼层几何散列。

|方法|成功/条件|Space F1|Wall F1|假设数/输入|
|---|---|---|---|---|
|Independent-Selection|30/30|0.7076|0.9078|7.1|
|Fixed-pool-Joint|30/30|0.7218|0.9073|387.8|
|Separator-set-Reasoning|30/30|0.7234|0.9074|380.0|
|Full-Shared-Pool|30/30|0.7178|0.9079|380.0|


Full-Shared-Pool 为隔离选择/验收效应的控制，不等同于完整方法的局部 CCR 保持、动态获取和顺序事务轨迹。动态对照共享初始池及核心预算：

|方法|Space F1|新增覆盖缺墙面积 m²|新增假候选面积 m²|获取次数/输入|
|---|---|---|---|---|
|Topology-guided-Acquisition|0.7270|29.62|145.59|12.50|
|Evidence-constrained-Acquisition|0.7165|0.00|0.00|11.43|
|RAEK-V5.1|0.7208|1.19|1.18|12.27|


独立主表移除拓扑后 Space F1 为 0.7563，完整方法为 0.7563。不能把实际计算了最小割解释为已经证明它改善结果。全部整数割证书、实际新增候选和未进入正式结构的备选均保留。

## E5：事务式修订

以下是端到端实际轨迹，策略分叉后不再拥有相同提案集合：

|方法|Space F1|提交/输入|备选/输入|回退/输入|有益接受/提案|有害接受/提案|
|---|---|---|---|---|---|---|
|Without-Revision|0.7165|2.53|0.20|0.33|35/48|41/44|
|Unconditional-Update|0.7274|3.93|0.00|0.00|54/54|46/46|
|Validation-only|0.7274|3.93|0.00|0.00|54/54|46/46|
|RAEK-V5.1|0.7208|3.30|0.20|0.80|38/63|43/48|


端到端 Without-Revision 关闭初始候选评估后的动态获取与反馈，仍可接受初始提案，因此其提交数不为零。Validation-only 记录检查但不据此回退，与 Unconditional-Update 的正式几何决策相同；两者在本实现中不能提供独立验收增益。

为单独分析验收，还对完整方法的每个实际提案复位到同一之前状态。下面仅列独立测试提案，不能当作完整策略性能；回放表中的 Without-Revision 表示对当前给定提案一律不更新，与上表保留初始评估的端到端控制定义不同：

|同提案验收策略|有益接受/提案|有害接受/提案|中性接受/提案|
|---|---|---|---|
|Without-Revision|0/197|0/42|0/52|
|Unconditional-Update|197/197|42/42|52/52|
|Validation-only|197/197|42/42|52/52|
|Transactional|176/197|19/42|51/52|


有益/有害先按 Space F1 变化判断，空间不变时再按墙 F1；参考结构只在评价器中使用。验证通过不等于真结构正确，当前机制仍可能接受有害更新，也可能拒绝有益更新。Rollback 保证的是状态可恢复，不保证判别器无误。

## E6：可辨识性与证据增量

9/9 个建筑—方法双真值对使用相同准备输入并生成相同几何。开放空间和不可观测分隔空间不能同时被唯一正确恢复；系统保留未知断言。

|证据阶段|真值|平均 Space F1|未解决目标/输入|提交/输入|
|---|---|---|---|---|
|0|open|1.0000|0.00|0.00|
|0|partitioned|0.6667|0.00|0.00|
|1|partitioned|0.6667|1.00|0.00|
|2|partitioned|0.8571|0.00|1.00|
|3|partitioned|0.8571|1.00|0.00|
|4|partitioned|0.8571|4.00|0.00|


stage 1 为局部墙端段，stage 2 再加入下层水平分片，stage 3 再加入上层完整分隔，stage 4 再加入开口。几何可辨识性随证据增加而变化，但本实现没有把所有这些证据都转化为完整正确分隔。不同阶段重新从观测建立初始状态，表中的“提交数量”不能当作跨阶段累计恢复量。

**真实证据增加却降低置信度的原因：** 在 `identifiability_00` 中，同一候选从 stage 2 的概率 0.9871 降至 stage 3 的 0.2595。新增上层真实隔墙使 repetition 从 0 变 1，而所选统一逻辑回归的该特征系数为 −2.1472，标准化后贡献的 logit 变化为 −5.4340；layout_similarity 的变化只贡献约 +0.0475。模型在训练分布上学到的负相关压过了新增真实证据，导致选择 H0。详见 [特征贡献分解](../../results/v5_1/identifiability_evidence_diagnosis.json)。这说明建筑平均 Brier 最优并不保证证据语义单调性或跨分布可靠性。

## E8：实际 BEM 与 EnergyPlus

全部 540 个预选组合中，IDF 成功导出 540，引擎实际接受 540，成功误差配对 504。其中参考模型 36 个；参考也通过同一共享界面与 RDF 导出管线。主推断表范围大于能耗子集，不能用本子集的高成功率替代全推断域的失败记录。

|方法|工况|引擎成功/预选|成功配对|供暖建筑相对误差|制冷建筑相对误差|
|---|---|---|---|---|---|
|Reference|uniform|18/18|0|—|—|
|Reference|differential|18/18|0|—|—|
|Repaired-Full-V4|uniform|54/54|54|0.0171|0.0477|
|Repaired-Full-V4|differential|54/54|54|0.0195|0.0700|
|Adaptive-Routing|uniform|54/54|54|0.0173|0.0481|
|Adaptive-Routing|differential|54/54|54|0.0235|0.0873|
|Repaired-RAEK-V5|uniform|54/54|54|0.0168|0.0478|
|Repaired-RAEK-V5|differential|54/54|54|0.0198|0.0723|
|RAEK-V5.1|uniform|54/54|54|0.0167|0.0476|
|RAEK-V5.1|differential|54/54|54|0.0199|0.0723|
|Without-Need|uniform|12/12|12|0.0179|0.0705|
|Without-Need|differential|12/12|12|0.0244|0.1039|
|Without-Topology|uniform|12/12|12|0.0185|0.0709|
|Without-Topology|differential|12/12|12|0.0248|0.1090|
|Without-Transaction|uniform|12/12|12|0.0183|0.0707|
|Without-Transaction|differential|12/12|12|0.0251|0.1062|


误差为成功配对的建筑宏平均。空间级按体积重叠分配进行守恒核算，不是将预测空间物理重切后再模拟。逐时 RMSE/MAE、空间热需求、峰值误差、未映射能量及不同 cohort 完整见 [energy_summary.csv](../../results/v5_1/energy_summary.csv) 和 [energy_matrix.json](../../results/v5_1/energy_matrix.json)。IdealLoads 结果为热需求，非真实 HVAC 用电。

差异化工况的空间级与逐时误差（四个主要方法采用相同预选输入）：

|方法|供暖空间 NMAE|制冷空间 NMAE|供暖逐时 RMSE kWh|制冷逐时 RMSE kWh|供暖峰值相对误差|制冷峰值相对误差|
|---|---|---|---|---|---|---|
|Repaired-Full-V4|0.0853|0.1126|1.9185|3.8078|0.0540|0.0398|
|Adaptive-Routing|0.1419|0.1838|1.7897|3.6581|0.0842|0.0489|
|Repaired-RAEK-V5|0.0871|0.1174|1.9604|3.8968|0.0567|0.0414|
|RAEK-V5.1|0.0948|0.1219|1.8642|3.8033|0.0567|0.0435|


## 失败、审计与尚未解决的问题


|方法|错误（保留原异常）|记录数|
|---|---|---|
|CCR-Full|ValueError('min() arg is an empty sequence')|8|
|GeometryEvidence|ValueError('min() arg is an empty sequence')|4|


失败汇总覆盖主表与机制表；本轮这些失败均来自 CCR-Full 或 GeometryEvidence 的空空间输出。同输入多方法失败不能当作独立建筑数。完整逐案例异常见 [failures.json](../../results/v5_1/failures.json)。R1 完整方法没有推断失败，因此 [failure_diagnostics.json](../../results/v5_1/failure_diagnostics.json) 为空；B0 的实际失败状态、事务和依赖诊断仍在归档中保留，未用修订后的成功替换原失败分数。

**已修复的 B0 失败仍保留：** `v51_test_02__clean__H5` 曾因整层代表点筛选漏纳入一个 344.620864 m² 的旧空间，产生 164.505600 和 141.365264 m² 的重叠。另有 6 个 H4 反例的实际正式空间未变，但 before/after 比较范围不同导致中止断言。R1 纳入整层全部旧空间、验证 proposed 与保留空间的组合，7 个已知反例通过回归检查。B0 原失败分数不被替换，见 [B0 诊断](../../results/v5_1/revisions/b0/failure_diagnostics.json) 和 [R1 回归](../../results/v5_1/regression_r1.json)。

同一批 B0 已接触建筑上的修订前后比较，仅用于诊断修订，不能与新的独立评价混合：

|方法|B0 成功/96|R1 诊断成功/96|B0 Space F1|R1 同输入 Space F1|
|---|---|---|---|---|
|RAEK-V5.1|95/96|96/96|0.7425|0.7516|
|Without-Need|96/96|96/96|0.7304|0.7304|


|执行证据/不变量|实际计数|
|---|---|
|successful_new_mechanism_runs|1794|
|operation_budget_violations|0|
|hypothesis_budget_violations|0|
|assessments|34548|
|missing_H0_competitor|0|
|integer_cut_certificates|22644|
|invalid_cut_certificates|0|
|existence_topology_bonus_violations|0|
|transactions|7697|
|rollback_integrity_failures|0|
|unaffected_geometry_failures|0|
|observation_preservation_failures|0|
|temporary_formal_state_mutations|0|
|rejected_transaction_invalidations|0|
|missing_transaction_RDF_links|0|
|acquisition_invalidations|0|


目标类型实际计数：`{'StructuralHypothesis': 6530, 'ComputationalAdmissibility': 1794, 'GeometricConnection': 3060, 'EngineeringRelation': 2890, 'SpatialSeparation': 1228, 'DomainCompatibility': 1165}`。以上审计针对成功保存的推断记录；失败状态的诊断回放单列，不用成功样本覆盖失败。

成功结束的整次推断中，仍可能有单个操作执行失败：

|方法|干预|操作|错误|次数|
|---|---|---|---|---|
|RAEK-V5.1|remove_dependency|cross|required derived knowledge was not acquired|48|


主要限制：

- 修订后的 V4 是强基线，新增机制的总体优势尚未建立；需要按条件和配对区间区分局部收益。
- 最小割及知识依赖有真实计算记录，但计算参与不等于独立精度贡献；部分消融可能无效。
- Without-Goal 是获取范围与完成规则的消融，保留了目标相关性验收；不能把它解释为完全移除所有目标语义。R1 的 Always/Availability 没有操作异常，但仍存在不适用调用，其计算开销与实质性恢复收益分开报告。
- 事务验收仍依赖不完美的候选概率。R1 修复了 B0 的作用域实现错误，仍不意味着通过验收的墙体必然真实或所有分布下均可计算。
- 不可辨识观测无法确定唯一真结构；即使增加真实证据，当前获取与验收规则仍有未恢复情况。
- 1LSB 的旧精确相交指标对微小坐标偏移敏感。补充容差指标单独提供，不覆写或选择性替代旧指标。
- 12 栋新 BSP 测试仍属于有限程序化分布；历史案例不等于新的真实外部验证集。
- 物理结构更新局部化，最终公共热工边界仍整栋重建；尚不能声称所有下游计算都已增量化。

## 真实定性案例与材料索引

![实际计算案例](figures/case_clean.png)

v51_test_r1_00__clean__H0：初始、最终与参考，红线为实际提交墙体。

![实际计算案例](figures/case_recovery.png)

v51_test_r1_00__missing__H0：初始、最终与参考，红线为实际提交墙体。

![实际计算案例](figures/case_difficult.png)

v51_test_r1_00__missing__I4：初始、最终与参考，红线为实际提交墙体。

![实际计算案例](figures/transaction_case.png)

橙色为实际目标；提案有益/有害判断仅来自参考侧评价。

![实际计算案例](figures/identifiability_evidence.png)

stage 0/2/4 的底层墙体与空间投影；蓝色为预测、灰色为参考，重合处显示蓝色。水平分片、上层隔墙和开口证据未在墙体投影中显示；F1 为整栋建筑指标。

![实际计算案例](figures/scope_revision_b0_r1.png)

B0 原始重叠失败与 R1 同输入诊断修订；该已接触案例不作为 R1 新独立测试。

![实际计算案例](figures/canonical_geometry_change.png)

固定原空间后的实际热工数值修订，显示对称差最大空间而非理想示意。

逐图来源与失败诊断目录见 [qualitative_index.json](../../results/v5_1/qualitative_index.json)。

- [基础诊断](FOUNDATION_DIAGNOSTICS.md)：D1–D7、72 条旧 RAEK 边界干预、模型与候选修订。
- [方法及复现](METHODS_AND_REPRODUCIBILITY.md)：具体算法、冻结参数、运行入口和测量口径。
- [主逐案例 CSV](../../results/v5_1/case_metrics.csv)、[建筑配对统计](../../results/v5_1/paired_building_bootstrap.csv)。
- [依赖干预](../../results/v5_1/dependency_interventions.json)、[同池对照](../../results/v5_1/shared_pool.json)、[同提案事务回放](../../results/v5_1/proposal_replay.csv)。
- [可辨识性](../../results/v5_1/identifiability_analysis.json)、[真实仿真](../../results/v5_1/energy_matrix.json)、[计算审计](../../results/v5_1/mechanism_audit.json)。
- 原始几何、RDF、候选、假设、事务、IDF、SQL、逐时数据与失败轮保留在远程 `data/v5_1/` 和 `experiments/v5_1/`；紧凑结果逐条含远程相对目录。

本次交付的贡献是可复核的机制实现与受控证据。后续研究应依据实际局部收益、无增益和失败确定论文主张，不能预设 V5.1 各机制均有效。
