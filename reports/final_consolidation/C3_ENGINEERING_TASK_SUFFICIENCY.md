# C3：工程恢复与任务充分性

固定三栋建筑：1196_26_63_131_358、2193_19_54_128_409、5914_33_53_142_380。严重内部墙缺失 H0/H3，uniform/differential 两种运行制度。参考、仅观测、CCR、Full-V4 与 Integrated 均通过共同 V5.1 转换接口评价。

历史审计复现了 12 条空间年度热需求通道记录中的 **10 条不充分→充分、2 条充分→充分**，阈值为 zone NMAE 10%。这些是三栋建筑的条件/通道记录，不是 12 个独立建筑。原文给出的 16.04%、3.85% 等是空间 NMAE，不能误写成建筑年度相对误差。原 445 条成员/207 组唯一真实仿真只复核来源，不全量重跑。

| case_id | regime | channel | CCR_error | V4_error | transition |
| --- | --- | --- | --- | --- | --- |
| 1196_26_63_131_358 | uniform | heating | 0.15208 | 0.03342 | I->S |
| 1196_26_63_131_358 | uniform | cooling | 0.15027 | 0.04489 | I->S |
| 1196_26_63_131_358 | differential | heating | 0.16039 | 0.03847 | I->S |
| 1196_26_63_131_358 | differential | cooling | 0.14008 | 0.02552 | I->S |
| 2193_19_54_128_409 | uniform | heating | 0.35851 | 0.00262 | I->S |
| 2193_19_54_128_409 | uniform | cooling | 0.24602 | 0.00547 | I->S |
| 2193_19_54_128_409 | differential | heating | 0.39220 | 0.00302 | I->S |
| 2193_19_54_128_409 | differential | cooling | 0.29324 | 0.00721 | I->S |
| 5914_33_53_142_380 | uniform | heating | 0.05866 | 0.04381 | S->S |
| 5914_33_53_142_380 | uniform | cooling | 0.12002 | 0.04301 | I->S |
| 5914_33_53_142_380 | differential | heating | 0.08271 | 0.05676 | S->S |
| 5914_33_53_142_380 | differential | cooling | 0.15769 | 0.05521 | I->S |


本轮 C3 共 54 条任务，状态 {'ok': 54}；固定外围护控制 8 条，状态 {'ok': 8}。两栋建筑的 Full-V4 各补入一面外墙，故其 H0/H3 均补充固定观测外围护、仅采用实际恢复内部墙的控制；没有把参考内部墙注入预测模型。第三栋无外墙新增。

进一步核对发现，8/8 固定外围护控制与对应 Integrated 的实际 IDF 完全相同，32/32 尺度—通道记录也均达标。新增物理外墙面在这些共同 BEM 中没有形成独立热工差异；共同空间域/共享界面转换已经给出相同的闭合工程边界。不能把这 8 条复用成员说成 8 次额外独立求解，也不能将“移除新增外墙面”等同于让 BEM 保留开洞。逐对数值和 IDF 哈希见 [C3_fixed_envelope_comparison.json](../../results/final_consolidation/C3_fixed_envelope_comparison.json)。

建筑年度误差 5%、空间年度 NMAE 10%，并保留既定敏感性阈值、逐时 RMSE、峰值误差及所有退化记录。新增共同表示下的状态迁移计数（同时包含两种尺度及两个通道）：

| baseline | I->S | S->S | I->I | S->I |
| --- | --- | --- | --- | --- |
| Observed-Partial | 4 | 44 | NA | NA |
| CCR-Full | 32 | 16 | NA | NA |


这 48 条状态记录/基线中，Observed-Partial 已有 44 条充分，新增恢复只使另外 4 条跨过阈值；相对 CCR-Full 则有 32 条跨过阈值。因此不能把 CCR 对照上的大幅收益推广为“大多数仅观测模型都不支持任务”。两类对照回答的问题不同。

Full-V4/Integrated 的 12 组实际 IDF、气象和引擎一致，使用同一求解源；知识层没有被宣称具有独立能耗精度增益。各研究共享缓存，跨研究新增次数应读取全局去重审计，不能相加各研究唯一计数。

[C3_comparisons.json](../../results/final_consolidation/C3_comparisons.json) 保存连续年度、空间、逐时与峰值结果；[C3_transitions.csv](../../results/final_consolidation/C3_transitions.csv) 保存全部迁移；[C3_envelope_audit.json](../../results/final_consolidation/C3_envelope_audit.json) 比较外围护、窗口、体积与空间域；[C3_IDF_equivalence.json](../../results/final_consolidation/C3_IDF_equivalence.json) 检查角色等价；[C3_local_knowledge_performance_traces.json](../../results/final_consolidation/C3_local_knowledge_performance_traces.json) 追踪预定中间楼层首个实际恢复候选、A/B 依据、相邻参考评价区域及实际 SQL 空间热需求。该局部对应不是单墙因果效应。

实际几何示例：

![1196 几何对照](../../results/final_consolidation/figures/1196_26_63_131_358_C3.png)
