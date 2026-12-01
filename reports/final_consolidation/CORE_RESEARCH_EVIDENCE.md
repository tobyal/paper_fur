# 核心研究证据总表

C1 保留了冻结 Full-V4 的实际结构恢复能力；C2 实现可查询、可干预和可回读的工程知识转换；C3 用真实热计算评价恢复是否使任务达到预设容忍值；C4 给出可辨识性与任务尺度边界；C5 记录固定公开应用的兼容性结果及剩余失败。

| study | memberships | statuses |
| --- | --- | --- |
| C3 | 54 | {'ok': 54} |
| C3_controls | 8 | {'ok': 8} |
| C5 | 32 | {'ok': 12, 'conversion_failed': 20} |
| X4 | 52 | {'ok': 52} |
| X5 | 24 | {'ok': 24} |


全局共有 170 条任务成员，72 个唯一实际求解源；其中 60 个位于本轮新缓存，72 个成功年度 SQL 完成逐空间 8760 小时、年度/逐时和建筑/空间守恒核验。成员复用不增加独立建筑数或求解数。

核心结果没有证明通用隐藏结构唯一可恢复，也没有证明知识图谱存储本身产生精度增益。支持的是：在限定历史分布中可恢复的信息经冻结方法形成工程结构；知识及转换关系可验证；恢复价值取决于实际工程任务。公开失败和条件性扩展不能从分母中剔除。

- [方法与范围](CORE_METHOD_AND_SCOPE.md)
- [C1 恢复](C1_RECONSTRUCTION.md)
- [C2 知识与转换](C2_KNOWLEDGE_AND_TRANSFORMATION.md)
- [C3 任务充分性](C3_ENGINEERING_TASK_SUFFICIENCY.md)
- [C4 适用边界](C4_IDENTIFIABILITY_AND_LIMITS.md)
- [C5 公开应用](C5_PUBLIC_APPLICATION.md)
- [扩展准入结论](extensions/EXTENSION_EVIDENCE_INDEX.md)

复核入口：[delivery_audit.json](../../results/final_consolidation/delivery_audit.json)、[unique_solver_audit.json](../../results/final_consolidation/unique_solver_audit.json)。全部原始实验位于 `ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur/experiments/final_consolidation`，未同步本地。
