# C2：可执行知识表达与一致性转换

A 类证据保存原 V4 实际使用的特征、候选来源族、概率与决策。原流程没有保存的精确观测对象关联明确记为 unknown。B 类证据由当前观测几何重新查询，标明事后验证，不冒充原始推断原因。C 类是空间、共享界面、边界、窗口宿主和工程任务的实际依赖。

选中候选是 AcceptedForReconstruction，不是独立实测的物理真值；未选中候选是 Unresolved，不等于墙不存在。所有候选断言保留；B 查询范围是每例所有选中候选及固定前三个未选中候选，其覆盖数在逐例审计中明确记录。

| case | Q1 | Q2 | Q3 | Q4 | intervention_failures | restored_IDF_equal |
| --- | --- | --- | --- | --- | --- | --- |
| 2193_19_54_128_409 | 79 | 158 | 261 | 316 | 3 | True |
| 1196_26_63_131_358 | 50 | 92 | 234 | 184 | 3 | True |
| 5914_33_53_142_380 | 90 | 156 | 242 | 312 | 3 | True |


Q1 查询实际选墙的决策依据；Q2 查询建筑空间的物理墙依赖；Q3 查询边界、空间与共享界面；Q4 查询任务、当前热区、建筑空间与断言。Q4 是依赖追踪，不能据此声称某面墙的热敏感性。

三栋建筑各删除 hostedBy、bounds、pairedWith 的一条实际关系，共 9 次。真实 RDF 回读/转换器全部拒绝这些破坏；恢复关系后实际导出的 IDF 全部与原 IDF 哈希相同。不是手工置失败标记。Full-V4 与 Integrated 在共同规范化界面的建筑空间、热区、边界、窗口和邻接对照见逐例结果。

实现核查发现，继承的 B 验证图曾把事后验证连成结构决策的输入依赖。本轮将其改为 validatedBy，保留 A 的 dependsOn；撤回 B 条件只使相关验证链失效，不能自动否定独立由 A 决定的结构。修正前后逐图工程回读完全相同，已完成的仿真未被重新标记为新增实验。见 [knowledge_role_reconciliation.json](../../results/final_consolidation/knowledge_role_reconciliation.json)。

C2-D 的小规模修订与 X3 共用真实执行记录：添加方法预测位置的受控直接墙观测、撤回 B 支持适用性、改变邻层墙对应。全重算和保守依赖重算实际 IDF 对照，不声称局部增量算法。见 [X3_revisions.json](../../results/final_consolidation/X3_revisions.json)。

证据：[C2_knowledge_checks.json](../../results/final_consolidation/C2_knowledge_checks.json)；[知识实现](../../src/fur_final/knowledge.py)、[真实干预脚本](../../scripts/final_consolidation/knowledge_checks.py)。
