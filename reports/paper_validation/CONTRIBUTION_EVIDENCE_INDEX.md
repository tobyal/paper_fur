# 贡献—证据索引

以下区分科学问题、已实现计算、实测结论与不能支持的主张，供后续论文定型使用；没有预先画论文框架或包装总体优势。

| 问题/机制 | 实测证据 | 研究定位与边界 | 可复核入口 |
| --- | --- | --- | --- |
| RQ1 来源冗余与替代 | 12 栋新建筑；actual R3−R4 恢复差 0.0000 [0.0000, 0.0000] | 结合已接触原作者正例和新分布结果解释；观测 B 域不保证端到端成功 | [reports/paper_validation/INFORMATION_RECOVERABILITY.md](../../reports/paper_validation/INFORMATION_RECOVERABILITY.md) |
| 来源生成与判别分离 | actual/access 与 FixedPool 独立结果；等覆盖水平表达 | 来源开关前置，不把隐藏候选来源当作推理收益 | [src/fur_paper/information_intervention.py](../../src/fur_paper/information_intervention.py) |
| RQ2 最小支持与查询 | 36 条自动目标记录；5 条有最小支持（去重 3 个目标）；5 条非单调记录 | 有限目标局部机制；Flat 等价，未证明 RDF 独立准确率优势 | [reports/paper_validation/EXECUTABLE_KNOWLEDGE_REASONING.md](../../reports/paper_validation/EXECUTABLE_KNOWLEDGE_REASONING.md) |
| 动态知识更新 | 开发与新建筑各 24 事件；新实验 24 个知识状态一致 | 实际几何/BEM 与 Flat/全量等价；全楼装配、保守空间范围且耗时不占优 | [results/paper_validation/compact/e3_independent_cases.json](../../results/paper_validation/compact/e3_independent_cases.json) |
| 拓扑关键性 | 4 栋相近面积配对；合并数量差全部 0 | 仅补充空间影响范围诊断；不作为新优化贡献 | [results/paper_validation/compact/e4_diagnostics.json](../../results/paper_validation/compact/e4_diagnostics.json) |
| RQ3 工程任务充分性 | E5 132/132 任务成功，含年度/空间/逐时/峰值/方案实算；E6 单列 | 误差阈值是研究设定；建筑达标不等于空间任务达标 | [reports/paper_validation/TASK_SUFFICIENCY.md](../../reports/paper_validation/TASK_SUFFICIENCY.md) |
| 结构歧义的任务影响 | 同一观测的 Open/Partitioned 实际模拟；有限假设性能跨度 | 非置信区间；无真值不能保证真实误差 | [results/paper_validation/compact/finite_hypothesis_ranges.json](../../results/paper_validation/compact/finite_hypothesis_ranges.json) |
| 公开应用 | 全部15案例审计，事前选4，原观测+局部删除 | 工程链路应用证据；无独立真值，不给准确率 | [reports/paper_validation/REAL_BUILDING_VALIDATION.md](../../reports/paper_validation/REAL_BUILDING_VALIDATION.md) |


同来源去重、实际计算日志、输入与引擎内容哈希、父版本不变和冻结后新数据验证见 [results/paper_validation/delivery_audit.json](../../results/paper_validation/delivery_audit.json)。参考数据不进入推断的接口边界见 [reports/paper_validation/METHOD_INTEGRATION.md](../../reports/paper_validation/METHOD_INTEGRATION.md)。本轮保留负向、零增益和失败结果，后续论文应优先陈述有实测支撑的连续问题，不声称所有建筑/指标全面最优。
