# 贡献—机制—证据索引

| 研究问题 | 实现机制与代码 | 实验/数据与对照 | 支持的主张 | 不支持的主张 | 论文相关性 |
| --- | --- | --- | --- | --- | --- |
| 信息是否可获得并实际恢复 | [冻结结构适配器](../../src/fur_final/structural.py) | [C1](C1_RECONSTRUCTION.md)，12 栋/46 输入；[X2](extensions/X2_INFORMATION_SUBSTITUTION.md) 实际来源干预 | 历史条件下信息来源与恢复能力有关 | 候选覆盖等于成功恢复、普适迁移 | Contribution 1 |
| 几何是否构成适用证据 | [继承语义及表达控制](../../scripts/final_consolidation/information_extensions.py) | [X1](extensions/X1_EVIDENCE_VALIDITY.md) 同候选/模型/概率/空间内核四守卫 | 可量化适用性、误增及恢复损失 | 当前守卫具有普遍分片不变性 | Contribution 2 的限制与条件证据 |
| 恢复如何形成可验证工程知识 | [A/B/C 知识层](../../src/fur_final/knowledge.py) | [C2](C2_KNOWLEDGE_AND_TRANSFORMATION.md) 真实查询、9 次破坏恢复及修订 | 原因与事后验证区分、转换关系可执行 | RDF 存储自然提升准确率 | Contribution 2/3 |
| 恢复是否满足实际任务 | [共同导出与求解](../../scripts/final_consolidation/energy.py) | [C3](C3_ENGINEERING_TASK_SUFFICIENCY.md) 共同 BEM/外壳控制；[X5](extensions/X5_RECOVERY_PATH_SUFFICIENCY.md) 固定路径 | 部分条件下恢复扩大任务充分性 | 单墙因果、全局最小知识 | Contribution 3 |
| 何时任务无法由现有观测保证 | [既有真实结果复核](../../scripts/final_consolidation/audit_prior.py) | [C4](C4_IDENTIFIABILITY_AND_LIMITS.md) 同观测多解释、实际 SQL | 可辨识性与任务尺度边界 | 有限范围是统计置信区间 | Contribution 1/3 的范围 |
| 工程应用能否完成 | [隔离兼容修复](../../src/fur_final/compatibility.py) | [C5](C5_PUBLIC_APPLICATION.md) 四个固定公开案例、两条管线 | 实际转换/求解能力及剩余失败 | 无独立真值的结构准确率 | 工程应用证据 |

[完整核心证据](CORE_RESEARCH_EVIDENCE.md)；[条件性扩展准入表](extensions/EXTENSION_EVIDENCE_INDEX.md)。本轮交付实验记录与研究结论，不代写最终论文正文或概念框架图。

| 证据 | 实际结果 | 解读边界 |
| --- | --- | --- |
| C1 | 46/46 原建筑空间一致；46/46 共同模型完成 | 12 栋已接触历史建筑，无新的结构准确率增益主张 |
| C2 | 9/9 关系破坏触发真实失败；恢复后 IDF 一致 | 查询/依赖可执行，不等同于 RDF 准确率优势 |
| C3 | 54/54 任务成功；相对 CCR 32/48 不充分→充分，相对 Observed-Partial 4/48 | 48 是尺度/通道/条件成员，只有 3 栋建筑 |
| C4 | 同观测不同结构的 differential 冷负荷差异约 16.11%/62.20% | 建筑/空间尺度；有限解释集不是置信区间 |
| C5 | 6/16 模型完成，12/32 求解任务成功 | 4 个固定公开案例、两条管线，无独立结构真值 |
| X1 | 176 条受控记录；部分误增下降伴随恢复损失 | 不满足普遍独立优势纳入条件 |
| X2 | 历史建筑平均真实恢复增量 0.53104 | 实际观测干预，限定历史条件性替代 |
| X3 | 9/9 重算 IDF 一致、9/9 有物理未编辑楼层 | 保守全楼重算，无增量速度贡献 |
| X4 | 64 条配对中 24 改善、32 相同、8 退化；11 条改善且实际长度不增 | 2 栋建筑；预计算候选提交，新增证据查询为 0 |
| X5 | 24 条路径中 22 条 K0 已充分、2 条首次 K3；4 条误差非单调 | 没有首次充分在 K1/K2 的结果，不支持最小中间知识发现 |

[复现与原始数据定位](REPRODUCIBILITY.md)。
