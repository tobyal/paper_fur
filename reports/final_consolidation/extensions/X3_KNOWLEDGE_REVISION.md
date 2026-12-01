# X3：受控修订与一致性

三栋旧多楼层建筑、三种固定修订，共 9 条。直接墙是方法已预测位置的受控假设性观测，不宣称真实现场采集；邻层对应修改实际平移一面观测内部墙；支持撤回仅改变 B 验证适用性，不改变冻结 A 特征。

基于既有 KnowledgeGraph 依赖失效传播及 Paper 修订对照，本轮检验工程回读和实际导出是否一致。独立增量贡献要求在一致性之外展示非空未受影响对象上的计算节约；本实现没有满足该计算优势条件。

| case | edit | status | IDF_equal | unaffected_storeys | NoUpdate_IDF_equal |
| --- | --- | --- | --- | --- | --- |
| 1196_26_63_131_358 | AddDirectWall | ok | True | 5 | True |
| 1196_26_63_131_358 | ChangeCrossStoreyCorrespondence | ok | True | 5 | False |
| 1196_26_63_131_358 | WithdrawEvidenceSupport | ok | True | 6 | True |
| 2193_19_54_128_409 | AddDirectWall | ok | True | 6 | True |
| 2193_19_54_128_409 | ChangeCrossStoreyCorrespondence | ok | True | 6 | False |
| 2193_19_54_128_409 | WithdrawEvidenceSupport | ok | True | 7 | True |
| 5914_33_53_142_380 | AddDirectWall | ok | True | 7 | True |
| 5914_33_53_142_380 | ChangeCrossStoreyCorrespondence | ok | True | 7 | True |
| 5914_33_53_142_380 | WithdrawEvidenceSupport | ok | True | 8 | True |


全重算与依赖驱动重算使用同一冻结结构流程，候选池在物理编辑后实际重新生成，导出实际 IDF 比较。保存旧图失效状态、新图、事件、逐层几何比较、耗时、处理对象数及陈旧边检查。物理上未编辑楼层分母非空；但实现保守地重算全楼，不能把物理未修改楼层当成跳过计算的楼层。

本轮支持 C2 的基本可验证修订；不纳入独立的局部增量速度贡献。撤回 B 后重新确认 A 的结构决策是明确的证据角色隔离，不是把未知当作不存在。

证据：[X3_revisions.json](../../../results/final_consolidation/X3_revisions.json)、[knowledge_role_reconciliation.json](../../../results/final_consolidation/knowledge_role_reconciliation.json)；[实际修订脚本](../../../scripts/final_consolidation/revision.py)。
