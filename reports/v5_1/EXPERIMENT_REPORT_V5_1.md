# RAEK-V5.1 B0 首轮冻结实验报告

> 本轮最终审计发现作用域替换/回退比较及 canonical 控制操作的实现错误。原始结果全部保留；E2 效率和 Without-Need 净效应受控制分支错误混杂，不能形成严格因果结论。后续 R1 仅修订确定性实现错误，保持所选模型和阈值，再用重新冻结后生成的新建筑评价。

## 主要结果与结论边界

本次完成基础修订、目标/依赖/证据/事务机制实现、冻结后独立评价和实际全年 EnergyPlus。V5.1 在 12 栋新测试建筑、96 个输入上的建筑平均 Space F1 为 **0.7425**；修订后 V4 为 **0.7441**，修订后 V5 为 **0.7372**。相对 V4 的配对差为 -0.0016，建筑 bootstrap 95% 区间为 [-0.0229, 0.0135]。不能据此宣称新方法已全面优于修订后的强基线。
基础边界修订在固定旧空间/墙体条件下，使原已知 BSP 的 RAEK 72 个条件从 0/72 提升为 72/72；扩展的公共基础实验为 300/300。这是下游数值兼容性收益，不是新知识推理恢复精度的收益。
新方法独立测试推断成功 95/96；失败保留并在 Space F1 中计零。E8 预选 540 个参考/方法/工况组合，真实引擎成功 540/540；本轮新启动 444 次、精确内容缓存命中 96 次。转换失败也计入预选总分母，热需求误差只对双方成功的配对计算。

本报告只总结已测结果。事务并未消除有害更新，拓扑模块不预设有效，同观测不可辨识性也不被描述为已解决。实现、参数和限制见 [复现说明](METHODS_AND_REPRODUCIBILITY.md)。

## 数据与执行记录

方法冻结：`2026-12-01T04:57:20.643495+00:00`，代码签名 `05d46dd9c6be6ad540a4d7283dbd0afdb9a52aa8ec22f570346cd6ba175543f7`。新开发 8 栋、验证 4 栋；模型与方法选定后才生成独立 12 栋。已知 12 栋 BSP 与历史 12 栋用于诊断比较，不重新称作盲测。新各划分及既有来源未发现精确几何重复；所有缺损版本按建筑分组。
主表共 2580 条：历史/已知 1620 条，冻结后独立 960 条。机制表 480 条；同池选择 120 条；可辨识性 54 条。重叠表使用同一个内容寻址结果，不能相加宣称独立运行次数。

## E1：基础诊断和因果分离

完整 D1–D7、数值修订与模型同池对照见 [FOUNDATION_DIAGNOSTICS.md](FOUNDATION_DIAGNOSTICS.md)。最终 A1 完整墙体检查及加入未选候选的不变量通过；初版 A0 中的亚毫米重复候选问题已显式撤回、修订并归档。D4 使用真实完整墙体替换不完整墙体，只在评价侧构造；D5/D6 的支持阈值 Oracle 是候选池诊断，不是全局最优上界。
共享界面先计算一次，再生成互反两侧边界；原建筑空间保持，热工数值空间单独记录。300 个基础工况包含真实模拟及可核对的精确缓存，原始失败开发轮没有删除。微小区可能被数值扩大，工程可计算性不等同于空间真实性。
模型按验证建筑 Brier 选用 Unified-C0.1、阈值 0.6；来源/目标条件模型在部分空间指标较好，但未胜出预定选择准则。该结果不支持“加入更多条件特征必然改善”。

## E7：完整方法与核心消融

主表为建筑宏平均；Space F1 的失败计零，其余缺测项只在有效观测上汇总。以下先列冻结后独立评价。
|方法|成功/条件|Space F1|Wall F1|Adjacency F1|误增面积 m²|操作/输入|推断秒/输入|
|---|---|---|---|---|---|---|---|
|CCR-Full|93/96|0.5392|0.8943|0.3532|12.52|1.0|1.20|
|GeometryEvidence|95/96|0.6326|0.9061|0.4621|19.86|2.0|3.31|
|Repaired-Full-V4|96/96|0.7441|0.9049|0.5636|19.02|4.5|3.12|
|Adaptive-Routing|96/96|0.6603|0.8921|0.4420|18.38|2.5|1.83|
|Repaired-RAEK-V5|96/96|0.7372|0.9295|0.5544|17.61|52.9|9.73|
|Without-Need|96/96|0.7304|0.9025|0.5412|19.34|46.8|25.33|
|Without-Goal|95/96|0.7409|0.9040|0.5625|20.90|21.5|12.30|
|Without-Topology|95/96|0.7425|0.9038|0.5659|22.01|21.8|8.83|
|Without-Transaction|95/96|0.7444|0.9041|0.5642|23.82|25.4|10.64|
|RAEK-V5.1|95/96|0.7425|0.9038|0.5659|22.01|25.7|10.60|

时间包含并发竞争，不是专用机器的严格延迟基准。操作定义与累计搜索量因方法不同而不同，应结合实际耗时、假设数和内存读取。完整指标含 1LSB/2LSB、匹配 IoU、Split/Merge、Boundary–Element、Opening–Host，见 [case_metrics.csv](../../results/v5_1/case_metrics.csv) 与 [main_summary.csv](../../results/v5_1/main_summary.csv)。

独立建筑的分条件结果（clean H3/H5/I4 指墙体未移除但信息仍被破坏）：
|墙版本|信息条件|修订 V4|修订 V5|V5.1|V5.1 成功|
|---|---|---|---|---|---|
|clean|H0|0.9979|0.9979|0.9965|12/12|
|clean|H3|0.9979|0.9979|0.9965|12/12|
|clean|H5|0.8552|0.8969|0.8241|11/12|
|clean|I4|0.7879|0.7478|0.7799|12/12|
|missing|H0|0.9817|0.9737|0.9678|12/12|
|missing|H3|0.4690|0.4690|0.4986|12/12|
|missing|H5|0.4169|0.4253|0.4464|12/12|
|missing|I4|0.4462|0.3889|0.4301|12/12|

历史与已知诊断数据：
|方法|历史 Space F1|已知 BSP Space F1|历史成功|已知成功|
|---|---|---|---|---|
|CCR-Full|0.6722|0.5083|76/78|82/84|
|GeometryEvidence|0.4987|0.7079|77/78|83/84|
|Repaired-Full-V4|0.6075|0.7738|78/78|84/84|
|Adaptive-Routing|0.7863|0.5876|78/78|84/84|
|Repaired-RAEK-V5|0.6169|0.7646|78/78|84/84|
|Without-Need|0.5724|0.7111|67/78|79/84|
|Without-Goal|0.6063|0.7678|73/78|84/84|
|Without-Topology|0.6050|0.7569|73/78|83/84|
|Without-Transaction|0.6405|0.7706|78/78|84/84|
|RAEK-V5.1|0.6050|0.7569|73/78|83/84|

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
|Repaired-Full-V4|12|0.9979|0.470|4.5|
|Repaired-RAEK-V5|12|0.9979|1.402|53.8|
|Without-Need|12|0.9935|1.232|63.4|
|RAEK-V5.1|12|0.9965|1.514|5.5|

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

独立主表移除拓扑后 Space F1 为 0.7425，完整方法为 0.7425。不能把实际计算了最小割解释为已经证明它改善结果。全部整数割证书、实际新增候选和未进入正式结构的备选均保留。

## E5：事务式修订

以下是端到端实际轨迹，策略分叉后不再拥有相同提案集合：
|方法|Space F1|提交/输入|备选/输入|回退/输入|有益接受/提案|有害接受/提案|
|---|---|---|---|---|---|---|
|Without-Revision|0.7165|2.53|0.20|0.33|35/48|41/44|
|Unconditional-Update|0.7274|3.93|0.00|0.00|54/54|46/46|
|Validation-only|0.7274|3.93|0.00|0.00|54/54|46/46|
|RAEK-V5.1|0.7208|3.30|0.20|0.80|38/63|43/48|

为单独分析验收，还对完整方法的每个实际提案复位到同一之前状态。下面仅列独立测试提案，不能当作完整策略性能：
|同提案验收策略|有益接受/提案|有害接受/提案|中性接受/提案|
|---|---|---|---|
|Without-Revision|0/237|0/40|0/44|
|Unconditional-Update|237/237|40/40|44/44|
|Validation-only|237/237|40/40|44/44|
|Transactional|195/237|20/40|44/44|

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
|Repaired-Full-V4|uniform|54/54|54|0.0163|0.0453|
|Repaired-Full-V4|differential|54/54|54|0.0188|0.0703|
|Adaptive-Routing|uniform|54/54|54|0.0167|0.0456|
|Adaptive-Routing|differential|54/54|54|0.0238|0.0912|
|Repaired-RAEK-V5|uniform|54/54|54|0.0162|0.0453|
|Repaired-RAEK-V5|differential|54/54|54|0.0192|0.0725|
|RAEK-V5.1|uniform|54/54|54|0.0160|0.0451|
|RAEK-V5.1|differential|54/54|54|0.0194|0.0720|
|Without-Need|uniform|12/12|12|0.0215|0.0569|
|Without-Need|differential|12/12|12|0.0325|0.1024|
|Without-Topology|uniform|12/12|12|0.0216|0.0570|
|Without-Topology|differential|12/12|12|0.0324|0.1012|
|Without-Transaction|uniform|12/12|12|0.0214|0.0567|
|Without-Transaction|differential|12/12|12|0.0320|0.0961|

误差为成功配对的建筑宏平均。空间级按体积重叠分配进行守恒核算，不是将预测空间物理重切后再模拟。逐时 RMSE/MAE、空间热需求、峰值误差、未映射能量及不同 cohort 完整见 [energy_summary.csv](../../results/v5_1/energy_summary.csv) 和 [energy_matrix.json](../../results/v5_1/energy_matrix.json)。IdealLoads 结果为热需求，非真实 HVAC 用电。

## 失败、审计与尚未解决的问题

|方法|错误（保留原异常）|记录数|
|---|---|---|
|CCR-Full|ValueError('min() arg is an empty sequence')|7|
|RAEK-V5.1|AssertionError()|6|
|Without-Topology|AssertionError()|6|
|Without-Goal|AssertionError()|5|
|GeometryEvidence|ValueError('min() arg is an empty sequence')|3|
|Without-Need|ValueError('Overlapping thermal volumes: 0x220078h630g49b/s51_a6edfd440c2e135a5c16')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0xk2006efi30a58g/s51_3f1f5382a87733e90d64')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0x5200fjdg3075c1/s51_48f891c986137a7ef544')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0xg22009ke33ff02/s51_fa8d0aec51bbf564bd7b')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0xe2801jhh3c6c03/s51_0b27134293f90a406bdf')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0x7200bjg930cdkk/s51_d80cf95b77dbbe6c62a8')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0xj201b6ki3007ck/s51_630a93c5bd6b52565298')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0xh200i89a30dhed/s51_a54d3535c700dba73fb0')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0x820017eb3081b7/s51_a898fae764f63affe4d7')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0xf20065gb30ig18/s51_45f557e6dd0f45c4769d')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0x12800db43c5b0d/s51_a31c84f6686331b28316')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0x0100555db0be5j/s51_707bfc5efd6a0011a557')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0x21103446bb8f1a/s51_3dfa2d9b1769a9e95c13')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0x9100543ga0cdid/s51_bb29cb18edf8dd9097fd')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0x11000d5cb0407c/s51_3aba1c12a8d4d53c7bd2')|1|
|Without-Need|ValueError('Overlapping thermal volumes: 0x6100586cb0e342/s51_5284d7568cfedf04e1ee')|1|
|RAEK-V5.1|ValueError('Overlapping thermal volumes: 0xg1102758abdadh/s51_2a05a7ad3f9ea51ac06c')|1|
|Without-Goal|ValueError('Overlapping thermal volumes: 0xg1102758abdadh/s51_2a05a7ad3f9ea51ac06c')|1|
|Without-Topology|ValueError('Overlapping thermal volumes: 0xg1102758abdadh/s51_2a05a7ad3f9ea51ac06c')|1|
|Without-Transaction|ValueError('Overlapping thermal volumes: 0xg1102758abdadh/s51_2a05a7ad3f9ea51ac06c')|1|

上述包含机制消融，存在同输入多方法相同失败，不能当作独立建筑数。完整逐案例异常见 [failures.json](../../results/v5_1/failures.json)。对完整方法另用冻结代码进行只增加观测的诊断回放，保存失败正式几何、事务和依赖状态，见 [failure_diagnostics.json](../../results/v5_1/failure_diagnostics.json)；回放不替换原失败分数。

**独立测试的具体实现缺陷：** `v51_test_02__clean__H5` 的楼层域修订中，`pipeline.scope` 即使作用域是整层，仍用空间代表点是否在域内划分 `before/outside`。一个面积 344.620864 m² 的原空间因代表点判定被放入 outside，域重建又覆盖了它的部分范围。局部验证只检查 proposed，未检查 proposed 与 outside 的组合；提交 `outside + proposed` 后，两个实际重叠面积分别达到 164.505600 和 141.365264 m²。最终统一边界检查拒绝了模型。这不是求解器短边噪声，而是整层替换集合与事务验证作用域不一致。冻结后的诊断确认相同错误可复现；本轮保留原失败，不把事后修正混入独立成绩。后续修订需要整层范围纳入全部原空间，并在提交前验证组合后的完整受影响状态。

历史/已知 H4 的中止断言另行核查：
|输入|停止时决策|局部哈希检查|完整正式空间实际未变|
|---|---|---|---|
|1082_33_71_166_497__missing_interior_L3_S31__H4|RetainAlternative|False|True|
|1196_26_63_131_358__missing_interior_L3_S31__H4|RetainAlternative|False|True|
|5273_26_87_753_219__missing_interior_L3_S31__H4|RetainAlternative|False|True|
|5914_33_53_142_380__missing_interior_L3_S31__H4|RetainAlternative|False|True|
|6630_24_60_119_332__missing_interior_L3_S31__H4|RetainAlternative|False|True|
|independent_bsp_03__missing_interior_L3_S51__H4|RetainAlternative|False|True|

若完整正式空间未变而局部哈希检查失败，说明 before/after 比较集合不一致，属于回退审计的作用域错误，不能称为实际几何被回退破坏。它仍导致程序无法交付结果，因此主表继续计失败。
|执行证据/不变量|实际计数|
|---|---|
|successful_new_mechanism_runs|1757|
|operation_budget_violations|0|
|hypothesis_budget_violations|0|
|assessments|33628|
|missing_H0_competitor|0|
|integer_cut_certificates|23322|
|invalid_cut_certificates|0|
|existence_topology_bonus_violations|0|
|transactions|7430|
|rollback_integrity_failures|0|
|unaffected_geometry_failures|0|
|observation_preservation_failures|0|
|temporary_formal_state_mutations|0|
|rejected_transaction_invalidations|0|
|missing_transaction_RDF_links|0|
|acquisition_invalidations|0|

目标类型实际计数：`{'StructuralHypothesis': 6369, 'ComputationalAdmissibility': 1757, 'GeometricConnection': 3090, 'EngineeringRelation': 2789, 'SpatialSeparation': 1286, 'DomainCompatibility': 1071}`。以上审计针对成功保存的推断记录；失败状态的诊断回放单列，不用成功样本覆盖失败。

成功结束的整次推断中，仍可能有单个操作执行失败：
|方法|操作|错误|次数|
|---|---|---|---|
|Without-Need|canonical|TypeError('string indices must be integers')|1002|
|Always-Recovery|canonical|TypeError('string indices must be integers')|159|
|Availability-aware|canonical|TypeError('string indices must be integers')|159|
|RAEK-V5.1|cross|required derived knowledge was not acquired|48|

主要限制：

- 修订后的 V4 是强基线，新增机制的总体优势尚未建立；需要按条件和配对区间区分局部收益。
- 最小割及知识依赖有真实计算记录，但计算参与不等于独立精度贡献；部分消融可能无效。
- Without-Goal 是获取范围与完成规则的消融，保留了目标相关性验收；不能把它解释为完全移除所有目标语义。Always/Availability 中不适用调用的失败也需与实质性恢复收益分开。
- 事务验收仍依赖不完美的候选概率与局部检查。局部通过不保证整栋建筑的最终热区无重叠；该失败不能被数值成功样本抵消。
- 不可辨识观测无法确定唯一真结构；即使增加真实证据，当前获取与验收规则仍有未恢复情况。
- 1LSB 的旧精确相交指标对微小坐标偏移敏感。补充容差指标单独提供，不覆写或选择性替代旧指标。
- 12 栋新 BSP 测试仍属于有限程序化分布；历史案例不等于新的真实外部验证集。
- 物理结构更新局部化，最终公共热工边界仍整栋重建；尚不能声称所有下游计算都已增量化。

## 真实定性案例与材料索引

![实际计算案例](figures/case_clean.png)

v51_test_00__clean__H0：初始、最终与参考，红线为实际提交墙体。

![实际计算案例](figures/case_recovery.png)

v51_test_00__missing__H0：初始、最终与参考，红线为实际提交墙体。

![实际计算案例](figures/case_difficult.png)

v51_test_00__missing__I4：初始、最终与参考，红线为实际提交墙体。

![实际计算案例](figures/transaction_case.png)

橙色为实际目标；提案有益/有害判断仅来自参考侧评价。

![实际计算案例](figures/identifiability_evidence.png)

同观测双真值采用同一预测；此图展示 stage 0/2/4 的实际证据和残留未恢复结构。

![实际计算案例](figures/failed_scope_overlap.png)

冻结测试中的真实重叠失败；局部 proposed 合法，但与保留的 outside 空间组合后非法。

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
