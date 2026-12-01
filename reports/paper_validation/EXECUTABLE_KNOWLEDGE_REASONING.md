# E2–E4：可执行知识依赖、更新与拓扑诊断

本轮真实执行 RDF 依赖操作并重算工程结构；没有观察到 RDF 相对等价 Flat 目标策略的独立准确率优势。更新一致性是主要可验证结果，查询策略及时间优势按实测限定。

## E2-A：规则相对的最小支持集合

12 栋新建筑产生 36 条自动目标记录（其中参考评价为真 16 条），另外 10 条评价侧指定真目标记录。自动目标由**所有观测楼层**的 Cell 候选闭合产生，每栋最多三个，按片段数和稳定 ID 选择；没有读取缺陷楼层。指定真目标独立单列，不能算自动定位成功。闭合组可能重复同一几何目标，自动记录按建筑+目标 ID 去重后为 29 个；冻结实现没有事后替换重复目标。

每个目标枚举 H/X/Connection/Opening 全部 16 个子集，共 736 个目标-证据组合，固定候选与 H0/H_split 竞争。验收同时检查模型阈值、适用支持、冲突、实际 Cell 分隔与无辅助切割。5 个目标记录有支持集合，0 个有多个最小集合，5 个出现增加证据后失去验收的非单调转换。自动与指定控制可能涉及同一几何目标；按建筑+目标 ID 去重为 32 个目标，其中 3 个有支持集合，不能将重复控制累计为更多独立目标。

| 建筑 | 目标来源 | 目标 ID | 参考为真 | 全部最小集合 | 非单调转换数 |
| --- | --- | --- | --- | --- | --- |
| paper_test_05 | automatic | goal:6f281878427b240cfef9 | 是 | [['cross']] | 9 |
| paper_test_05 | evaluation_supplied_true_target | goal:6f281878427b240cfef9 | 是 | [['cross']] | 9 |
| paper_test_07 | automatic | goal:16439ed81335a277bb91 | 是 | [['cross']] | 9 |
| paper_test_07 | automatic | goal:2768fd59fc5115142150 | 是 | [['cross']] | 9 |
| paper_test_07 | evaluation_supplied_true_target | goal:16439ed81335a277bb91 | 是 | [['cross']] | 9 |


最小集合相对于当前候选、模型和验收规则，不是墙体物理存在的逻辑证明；没有支持集合也不证明结构不可恢复。当前全证据评分会将部分支持后的目标拒绝，来源越多不必越好。参考正确性只作评价，不能进入执行器。开发与独立结果、完整 16 子集和非单调转换分别保留在 [results/paper_validation/compact/e2_independent_subsets.csv](../../results/paper_validation/compact/e2_independent_subsets.csv) 与 [results/paper_validation/compact/e2_independent_goals.json](../../results/paper_validation/compact/e2_independent_goals.json)。

这里的非单调结果来自冻结分类器的来源特征置零/恢复、既有权重及支持验收的共同作用，不能自动解释为新观测构成物理冲突。所选模型的部分结构支持特征有负系数；依赖策略较早停在通过子集，可能避开后续负分。它验证了当前计算规则的行为，没有证明“少看证据”普遍更正确。

## E2-B：实际查询执行

KnowledgeGoal 对候选 WallAssertion 和 realized geometry 是 AND；候选的可用证据获取路径是 OR。继承 V5.1 `Reasoner.ready/execute/run` 检查前提、记录执行节点并调用几何操作；Dependency-guided 根据尚未满足的 RDF 前提及候选来源目录选择下一操作。Flat 直接用相同来源目录排序。四策略共享初始状态、操作库、验收和预算。

| 目标来源 | 策略 | 预算 | 目标数 | 正确恢复率 | 错误接受率 | 操作数 | 候选几何查询数 | 总秒/目标 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| automatic | Dependency-guided | 2 | 36 | 0.0556 | 0.0000 | 2.0000 | 2.0556 | 1.0476 |
| automatic | Dependency-guided | 4 | 36 | 0.0556 | 0.0000 | 3.8889 | 4.0000 | 1.1217 |
| automatic | Fixed-order | 2 | 36 | 0.0000 | 0.0000 | 2.0000 | 2.0556 | 1.0786 |
| automatic | Fixed-order | 4 | 36 | 0.0000 | 0.0000 | 4.0000 | 4.1111 | 1.1578 |
| automatic | Flat-Goal-aware | 2 | 36 | 0.0556 | 0.0000 | 2.0000 | 2.0556 | 1.0722 |
| automatic | Flat-Goal-aware | 4 | 36 | 0.0556 | 0.0000 | 3.8889 | 4.0000 | 1.1726 |
| automatic | Full-Evidence budget-truncated | 2 | 36 | 0.0000 | 0.0000 | 2.0000 | 2.0556 | 1.0287 |
| automatic | Full-Evidence | 4 | 36 | 0.0000 | 0.0000 | 4.0000 | 4.1111 | 1.1871 |
| evaluation_supplied_true_target | Dependency-guided | 2 | 10 | 0.1000 | 0.0000 | 2.0000 | 2.0000 | 1.0175 |
| evaluation_supplied_true_target | Dependency-guided | 4 | 10 | 0.1000 | 0.0000 | 3.8000 | 3.8000 | 1.2773 |
| evaluation_supplied_true_target | Fixed-order | 2 | 10 | 0.0000 | 0.0000 | 2.0000 | 2.0000 | 1.0292 |
| evaluation_supplied_true_target | Fixed-order | 4 | 10 | 0.0000 | 0.0000 | 4.0000 | 4.0000 | 1.1857 |
| evaluation_supplied_true_target | Flat-Goal-aware | 2 | 10 | 0.1000 | 0.0000 | 2.0000 | 2.0000 | 1.0348 |
| evaluation_supplied_true_target | Flat-Goal-aware | 4 | 10 | 0.1000 | 0.0000 | 3.8000 | 3.8000 | 1.3051 |
| evaluation_supplied_true_target | Full-Evidence budget-truncated | 2 | 10 | 0.0000 | 0.0000 | 2.0000 | 2.0000 | 1.0866 |
| evaluation_supplied_true_target | Full-Evidence | 4 | 10 | 0.0000 | 0.0000 | 4.0000 | 4.0000 | 1.2587 |


上表保留预定执行记录并先按建筑内平均，再跨建筑平均。重复闭合目标会影响建筑内权重；以下补充按各来源内部的建筑+目标 ID 去重后的结果敏感性，未重跑推断。重复记录的验收、正确性和操作计数已核对一致。它与原计划统计分开，不将重复执行当作更多独立知识目标。

| 目标来源 | 策略 | 预算 | 去重目标 | 正确恢复率 | 错误接受率 | 操作数 |
| --- | --- | --- | --- | --- | --- | --- |
| automatic | Dependency-guided | 2 | 29 | 0.0556 | 0.0000 | 2.0000 |
| automatic | Dependency-guided | 4 | 29 | 0.0556 | 0.0000 | 3.8889 |
| automatic | Fixed-order | 2 | 29 | 0.0000 | 0.0000 | 2.0000 |
| automatic | Fixed-order | 4 | 29 | 0.0000 | 0.0000 | 4.0000 |
| automatic | Flat-Goal-aware | 2 | 29 | 0.0556 | 0.0000 | 2.0000 |
| automatic | Flat-Goal-aware | 4 | 29 | 0.0556 | 0.0000 | 3.8889 |
| automatic | Full-Evidence budget-truncated | 2 | 29 | 0.0000 | 0.0000 | 2.0000 |
| automatic | Full-Evidence | 4 | 29 | 0.0000 | 0.0000 | 4.0000 |
| evaluation_supplied_true_target | Dependency-guided | 2 | 10 | 0.1000 | 0.0000 | 2.0000 |
| evaluation_supplied_true_target | Dependency-guided | 4 | 10 | 0.1000 | 0.0000 | 3.8000 |
| evaluation_supplied_true_target | Fixed-order | 2 | 10 | 0.0000 | 0.0000 | 2.0000 |
| evaluation_supplied_true_target | Fixed-order | 4 | 10 | 0.0000 | 0.0000 | 4.0000 |
| evaluation_supplied_true_target | Flat-Goal-aware | 2 | 10 | 0.1000 | 0.0000 | 2.0000 |
| evaluation_supplied_true_target | Flat-Goal-aware | 4 | 10 | 0.1000 | 0.0000 | 3.8000 |
| evaluation_supplied_true_target | Full-Evidence budget-truncated | 2 | 10 | 0.0000 | 0.0000 | 2.0000 |
| evaluation_supplied_true_target | Full-Evidence | 4 | 10 | 0.0000 | 0.0000 | 4.0000 |


统计先在建筑内平均目标，再跨建筑平均。Full-Evidence 在预算 2 时是明确标注的截断对照，只有预算 4 查询全部来源。提前完成时目标策略停止，但在非单调模型下停止可能避免后续分数下降；这是当前操作/验收规则的结果，不是充分证据的理论上界。所有目标中重复执行总数为 0，执行器失败数为 0。

实际总耗时包括 EvidenceContext 初始化；几何查询数按候选×证据族计，不用 RDF 查询条数代替成本。共同候选和来源目录已计算，不将这部分当作免费端到端加速。配对差及区间见 [results/paper_validation/compact/e2_independent_summary.json](../../results/paper_validation/compact/e2_independent_summary.json)，自动目标与指定真目标分别分析。固定池机制的局部成功不能替代 E1 的端到端恢复结论。

具体实现会重新查询来源的支持几何并写入 RDF，但旧分类器的来源特征值从共同 prepared 缓存按访问许可解封；不是每次从零生成全部分类特征。因此本实验属于固定候选/共同缓存上的证据访问与验收机制控制，查询次数减少不表示已经节省整个预处理阶段。

## E3：真实知识更新及严格 Flat 对照

四个已接触案例和事前指定前四个新建筑，各六个独立事件。Add H/X 是访问变化，Invalidate 是适用条件失效；Remove Observation 和 Add Direct Wall 是真实物理观测编辑；Duplicate 是同一来源重复提交。直接墙控制由评价侧选择真实候选，明确是指定获取事件。每事件从共同初态开始，未宣称覆盖任意长事件历史。

Flat 重新计算证据后执行与 KG 相同的结构重新选择和工程装配，补齐 V6 旧控制。所有正式事件比较几何、空间、边界、当前知识状态、实际 IDF、未受影响层和概率。旧来源失效及历史依赖保留在 RDF；新来源实际进入判别。

| 数据 | 事件 | 计划 | 几何一致 | 知识一致 | IDF一致 | 全量候选 | 更新候选 | 全量证据秒 | 更新证据秒 | 图管理秒¹ | 共享预处理秒 | 更新装配秒 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| development | Add Cross-storey Evidence | 4 | 4 | 4 | 4 | 129.0000 | 33.2500 | 13.9179 | 8.7377 | 0.8497 | 0.0729 | 22.1190 |
| development | Add Direct Wall Observation | 4 | 4 | 4 | 4 | 129.0000 | 65.2500 | 10.5820 | 14.7586 | 3.7830 | 6.0417 | 32.2826 |
| development | Add Horizontal Evidence | 4 | 4 | 4 | 4 | 129.0000 | 33.2500 | 13.2531 | 10.3706 | 1.0586 | 0.3024 | 23.2542 |
| development | Duplicate Evidence | 4 | 4 | 4 | 4 | 129.0000 | 0.0000 | 10.8035 | 6.9249 | 0.0000 | 0.0449 | 25.9279 |
| development | Invalidate Evidence Condition | 4 | 4 | 4 | 4 | 129.0000 | 33.2500 | 12.5011 | 10.3264 | 2.8184 | 0.0650 | 21.1547 |
| development | Remove Observation | 4 | 4 | 4 | 4 | 129.0000 | 65.2500 | 12.0601 | 12.4770 | 2.4084 | 6.3186 | 20.4399 |
| independent | Add Cross-storey Evidence | 4 | 4 | 4 | 4 | 3.2500 | 3.2500 | 0.6788 | 1.9089 | 0.3086 | 0.0182 | 4.6150 |
| independent | Add Direct Wall Observation | 4 | 4 | 4 | 4 | 3.2500 | 3.2500 | 0.8181 | 2.4244 | 0.6190 | 0.3495 | 4.8773 |
| independent | Add Horizontal Evidence | 4 | 4 | 4 | 4 | 3.2500 | 3.2500 | 0.7592 | 2.0110 | 0.3386 | 0.0190 | 5.1477 |
| independent | Duplicate Evidence | 4 | 4 | 4 | 4 | 3.2500 | 0.0000 | 0.8552 | 1.6788 | 0.0000 | 0.0222 | 5.0495 |
| independent | Invalidate Evidence Condition | 4 | 4 | 4 | 4 | 3.2500 | 3.2500 | 0.8639 | 2.9972 | 1.1042 | 0.0235 | 4.4455 |
| independent | Remove Observation | 4 | 4 | 4 | 4 | 3.2500 | 3.2500 | 0.6976 | 2.1879 | 0.6618 | 0.3000 | 5.2144 |


¹ 图管理耗时是更新证据总耗时的一部分，不能重复相加。完整成本还包括两类物理编辑的全楼特征/初始 Cell 刷新，以及**每种方法都执行的全楼规范工程装配**。增量候选范围由同/邻层保守范围限定，图关系传播失效并更新依赖对象，尚不是纯图查询得到的最小空间影响集合。新小建筑除重复事件外通常全部候选均受影响，重复事件虽省去候选重查仍需图上下文与装配。实测更慢不能包装成加速；一致性也不代表重建结构一定正确。

新三层建筑的两类物理编辑采用目标层及相邻层范围后覆盖全楼，没有剩余未受影响层可检验；这些记录的 `unaffected_floors_preserved=True` 是空集合上的约定，不能当作额外保持证据。变化候选数为零时 recall=1 同样是记录约定，尤其不能用重复事件证明非空变化定位率。紧凑记录同时保留 `unaffected_floors_checked` 与 `changed_candidates_count`，应结合实际非零分母解释。

来源链覆盖 Observation/Evidence → WallAssertion → FloorHypothesis/Goal → ArchitecturalSpace → EngineeringSpace/SharedInterface/Boundary → EngineeringModel。准确率归参考评价，来源完整性归关系审计，二者不同。逐事件状态、计数、哈希、成本见 [results/paper_validation/compact/e3_independent_cases.json](../../results/paper_validation/compact/e3_independent_cases.json)；真实编辑图见 [figures/paper_validation/actual_dependency_update.png](../../figures/paper_validation/actual_dependency_update.png)。

## E4：降低为补充诊断

四栋既有建筑，每栋最多检查 18 个单墙删除，并在面积相差 ≤15% 中由评价侧选取影响差最大的配对。完整拓扑只用于缺陷构造，不进入实际优先级。

| 建筑 | 配对状态 | 相对缺失面积差 | 合并数量差 | 最大受影响空间面积差 m² |
| --- | --- | --- | --- | --- |
| 1014_42_44_625_704 | paired | 0.0000 | 0 | 311.0400 |
| 6096_25_22_849_339 | paired | 0.0000 | 0 | 311.0400 |
| v6_test_12 | paired | 0.0635 | 0 | 76.4600 |
| v6_test_13 | paired | 0.0451 | 0 | 65.0200 |


本样本所有配对的**空间合并数量差均为零**，只能支持相似缺失量可能影响不同空间范围，不能写成合并数量显著不同。四种优先级共享相同合格候选、模型、支持/冲突约束及每层 25% 候选预算：

| 优先级 | 计划 | 产出 | 完整分隔恢复 | 错误合并数 | Adj F1 | 错误新增 m² |
| --- | --- | --- | --- | --- | --- | --- |
| Confidence-first | 8 | 8 | 0.5000 | 0.5000 | 0.8379 | 24.2325 |
| Geometry-first | 8 | 8 | 0.5000 | 0.5000 | 0.8379 | 24.2325 |
| Joint-Reconstruction | 8 | 8 | 0.5000 | 0.5000 | 0.8379 | 24.2325 |
| Topology-aware | 8 | 8 | 0.5000 | 0.5000 | 0.8379 | 24.2325 |


无新优化器。四种优先级本次的分隔恢复、合并数量、邻接和误增面积宏平均完全相同，没有观察到拓扑优先级的独立收益；本轮将其保留为补充诊断。完整配对、方法痕迹和失败见 [results/paper_validation/compact/e4_diagnostics.json](../../results/paper_validation/compact/e4_diagnostics.json)。
