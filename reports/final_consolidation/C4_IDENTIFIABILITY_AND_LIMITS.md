# C4：可辨识性与迁移边界

复用 Paper 的真实实验，未生成新数据或重跑大矩阵。Paper 新数据 R3 中“候选覆盖达到 100%、真实缺失恢复为 0”属于候选可得但冻结判别/推断未正确利用，不能直接称作结构不可辨识。

identifiability_00/01 则是不同问题：同一观测 SHA 对应 Open 与 Partitioned 两种预先构造物理解释。二者共享外围护、开口假设、材料、气象和运行设置，并有真实 EnergyPlus SQL。该对照中没有窗口。相对于有隔墙参考，重建的平均冷负荷误差为：

| regime | building_relative_error | crosswalk_annual_zone_nmae |
| --- | --- | --- |
| uniform | 0.00102 | 0.01023 |
| differential | 0.16114 | 0.62203 |


即 uniform 约 0.10%/1.02%，differential 约 16.11%/62.20%（建筑/空间）。不能把 Open 和 Partitioned 两种参考的误差混合平均，再把得到的一半数值说成原结论。

结论是工程任务对缺失信息的敏感程度随运行制度和评价尺度变化。有限候选模型的性能范围不是统计置信区间，也不保证包含真实结构；此实验没有自动穷举所有物理解。原作者应用案例也没有独立结构真值。

来源、同观测核对与实际求解路径：[C4_reused_evidence.json](../../results/final_consolidation/C4_reused_evidence.json)。原 Paper 结果仍完整保留于 [迁移实验](../../results/paper_validation/compact/e1_independent_cases.json) 和 [任务比较](../../results/paper_validation/compact/task_sufficiency_cases.json)。
