# Recoverability-Aware Engineering Knowledge Reconstruction：实验总报告

本轮在 `research/paper-validation` 完成 Paper-RAEK 集成及 E1–E6 真实实验，基础提交 `5db8b0874d6546d4088eae8ae9a51deb086be365`。方法于 `2026-12-01T12:28:17.301586+00:00`（UTC）冻结后生成 12 栋新受控建筑。新建筑 E1 为 528 / 528 条重建产出；E2/E3 实际知识操作与结构更新均保存；E5/E6 为 **136 / 148 项真实 EnergyPlus 条件成功**，其中新求解 112 次、精确缓存复用 24 次。条件数、唯一求解数和建筑数分别解释。

必须分开看两个热工范围：受控任务实验 E5 为 **132 / 132**，公开应用 E6 为 **4 / 16**。受控案例的成功率不能代替公开复杂几何的可用性；转换失败的计划任务保留在分母中，且没有调用求解器。

## 主要发现

1. **可观测信息域不等于可恢复保证。** 新样本 Paper-RAEK 的 actual R3−R4 缺失恢复效应为 0.0000 [0.0000, 0.0000]。已接触原作者样本有替代恢复正例，但走廊、尺度迁移、候选与分类器的局限必须与新结果并列，不能用开发成功替代独立验证。
2. **知识依赖能够执行和追溯，但优势有限。** 新建筑 36 条自动目标记录，另有指定真目标控制；全部控制合计 5 条记录有最小支持集合（按建筑和目标去重为 3 个目标），5 条记录呈非单调。依赖引导与等价 Flat 查询没有独立准确率增益，Full-Evidence 不是理论上界。
3. **更新一致性成立，局部加速未成立。** 24 个新事件中，几何、知识状态及实际 IDF 与完整重算一致的计数分别为 24、24、24。全楼装配仍必需，当前更新耗时更长。
4. **任务充分性需要分层评价。** 年度建筑、空间、逐时、峰值和方案排序均来自实际求解。5%/10% 是事前研究容忍范围；有限结构跨度不是真实误差界。具体达标、误差、排序变化及无变化见任务报告。
5. **拓扑优先级降为补充，公开应用不冒充准确率。** 四对缺陷的合并数量差均为零；四个公开预选案例只验证实际工程链路与知识状态，没有独立参考准确率。

## 报告与证据导航

| 报告 | 内容 |
| --- | --- |
| [APPLICABILITY_DOMAIN](APPLICABILITY_DOMAIN.md) | 观测定义、事前域划分、12新建筑、旧数据与参考边界 |
| [METHOD_INTEGRATION](METHOD_INTEGRATION.md) | 版本继承、2394开发记录、模型选择、实际执行与复现 |
| [INFORMATION_RECOVERABILITY](INFORMATION_RECOVERABILITY.md) | E1 全条件、候选/判别、配对效应、完整保护 |
| [EXECUTABLE_KNOWLEDGE_REASONING](EXECUTABLE_KNOWLEDGE_REASONING.md) | E2最小支持/AND-OR、E3实际更新、E4配对诊断 |
| [TASK_SUFFICIENCY](TASK_SUFFICIENCY.md) | E5年度、空间、动态、设计排序、有限假设跨度 |
| [REAL_BUILDING_VALIDATION](REAL_BUILDING_VALIDATION.md) | E6全部15个案例审计及事前选择4个的应用 |
| [CONTRIBUTION_EVIDENCE_INDEX](CONTRIBUTION_EVIDENCE_INDEX.md) | 能支持和不能支持的贡献逐项对应 |


## 统计与诚实边界

建筑为统计单元，全部腐蚀条件建筑内配对，固定种子 9251 的 5,000 次 bootstrap 报告差值及 95% 区间；多条件不是更多独立建筑。E2 在建筑内先平均目标；E3 为少量事件诊断，实耗时包含并发环境影响，不据此宣称机器无关加速。旧测试、BSP、走廊和可辨识性数据均明确为已接触。新受控几何规模小，公开应用缺乏独立真值，因此本轮不能证明普适真实建筑泛化。

冻结后没有重新选择模型、阈值、建筑或设计工况以获得正结果。科学源码/配置与父版本校验见 [results/paper_validation/delivery_audit.json](../../results/paper_validation/delivery_audit.json)。全部失败、零分母、无增益、重复假设和不适用情况保留；成功生成 IDF 或通过 EnergyPlus 不是结构准确或任务充分的替代指标。

## 交付与原始材料

Git/本机仅包含关键源码、轻量配置、紧凑逐条件结果、必要真实几何图和本组八份报告。服务器 `ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur` 保存完整观测、候选、图谱、假设、IDF、SQL、逐时结果和失败日志。原始目录与规模见 [results/paper_validation/server_inventory.json](../../results/paper_validation/server_inventory.json)；交付文件校验见 [results/paper_validation/delivery_manifest.json](../../results/paper_validation/delivery_manifest.json)。没有将大体积实验数据同步到本机。
