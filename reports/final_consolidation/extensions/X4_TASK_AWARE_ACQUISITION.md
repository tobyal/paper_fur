# X4：固定恢复预算下的任务区域优先级

固定 1196、2193 两栋 H3 输入，任务为观测平面域西半区/东半区。按实际已选内部墙关联组长度设置 25%/50% 上限，比较置信度、几何拓扑和任务区域优先级，并保留全恢复控制。候选、模型、概率及分组固定，不使用隐藏参考或热误差决定优先级。

继承 Full-V4 实际候选/概率和既有工程任务空间关系，本轮只检验固定预算下的提交优先级。事前独立贡献条件是公平开销下的实际工程收益及可接受误增风险，不能由更多提交长度或已缓存的全量计算替代证明。

52 条真实能耗任务全部保留。区域误差使用事前观测坐标区域，对真实 SQL 的参考空间 crosswalk 误差作面积分配评价。参考几何只用于评价，未参与区域定义或排序。

该实现是预计算候选上的选择性恢复提交：新增证据查询数为 0，实际已缓存候选检查数、提交候选数和物理长度开销分别记录。原字段 candidate_queries 曾混指提交数，已更正。不能声称节省完整候选生成、全量推断或外部信息采集成本。

相同长度预算上限下的区域年度 NMAE 配对结果：{'improved': 24, 'equal': 32, 'worse': 8}；任务策略没有花费更多长度且误差改善的记录数为 11。同一预算上限不保证实际消耗恰好相同，实际长度逐例列出，不能将较多提交量误写成同成本优势。

任务→观测区域→当前断言的 RDF 查询真实执行，并将查询结果交给冻结排序规则重放；所有选墙与原几何谓词计算完全一致。此核验说明查询可执行，不是 RDF 排序精度优势。由于完整恢复决策已预计算，本扩展只保留为有严格范围的预算分配诊断，不作为在线自适应获取的独立核心贡献。

区域归属采用候选中点位于观测坐标哪一半，图谓词明确为 containsCandidateMidpoint；它不是完整线段与区域的相交测试。早期谓词名 intersectsCandidate 已纠正，真实查询重新执行并核对全部选墙一致，原图与查询保留，见 [X4_relation_semantics_revision.json](../../../results/final_consolidation/X4_relation_semantics_revision.json)。

实际区域误差与开销：[X4_regional_errors.csv](../../../results/final_consolidation/X4_regional_errors.csv)；配对比较：[X4_task_priority_pairs.csv](../../../results/final_consolidation/X4_task_priority_pairs.csv)；区域真实恢复/误增/空间结构：[X4_regional_geometry.json](../../../results/final_consolidation/X4_regional_geometry.json)；完整结果：[X4_comparisons.json](../../../results/final_consolidation/X4_comparisons.json)；真实查询与选择一致性：[X4_task_query_audit.json](../../../results/final_consolidation/X4_task_query_audit.json)。
