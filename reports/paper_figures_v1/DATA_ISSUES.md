# 制图时发现的数据口径问题

本文件只补充只读核验，不改写冻结报告、原始模型、图谱、模拟或统计结果。

## public_10：修复调用数与最终窗口对象数

原 `C5_application_audit.json` 的 `collinear_window_fixes=52` 是导出适配器 setter 的调用日志计数。KG 导出先建立临时热工模板，再删除模板几何并写入权威 KG 边界/窗口，因此日志同时包含两阶段的窗口。

按最终 canonical state 的窗口 ID 对四个成功 public_10 导出逐项核对，每个导出含 1,691 个最终窗口，52 次修复由 **26 个临时模板窗口与 26 个最终 canonical 窗口**组成。不能表述成 52 个不同的最终窗口都进行了修复。A03 直接匹配第一个最终 canonical 窗口与实际 IDF 的顶点，显示 6→4 顶点且覆盖保持。

证据：[身份审计](../../results/paper_figures_v1/plot_data/public_window_fix_count_audit.json)、[T12 子表](../../results/paper_figures_v1/tables/T12_window_audit.md)、[原导出逻辑](../../src/fur_v2/m6_transformation/__init__.py)、[原适配器](../../src/fur_final/compatibility.py)。这是计数澄清，不改变最终窗口数量、几何或求解结果。

## C4：旧摘要中的 identical 字段并非本次同输入对照

`C4_reused_evidence.json` 的旧 `identifiability[].identical=false` 对比的是目录内 `observed_0` 到 `observed_4` 多个不同腐蚀阶段文件。它不能用于判断 E5B 的 Open/Partitioned 是否使用同一输入。

L01 改为直接读取实际 task-model provenance：每个 ambiguity case 的 Reconstructed、Reference-Open、Reference-Partitioned 都指向同一个 `observed_0.geo`，并核对其实际 SHA256 与三个角色保存的 SHA。两例均通过。新核验见 [L01 同输入审计](../../results/paper_figures_v1/plot_data/L01_same_input_audit.json)。没有删除或覆盖旧摘要。

## 未测量项和解释边界

X05 没有可比的逐任务内存测量，也没有控制共享服务器负载的独立规模实验，因此只展示同输入 X3 事件的已记录时间，不给出内存曲线或拟合扩展率。公开模型失败没有真实下游 SQL，保持未进入求解；没有以零值填充。部分图谱局部失败无法从日志唯一映射到物理多边形，A05 展示实际异常和栈位置，不伪造几何定位。

X2 的 11 栋计划建筑中有 2 栋目标层没有缺失墙面积，恢复率和候选覆盖分母为 9，空间指标分母仍为 11。公开案例没有独立结构真值，面积/体积等参考统计保持 NA。Full-V4 与 Integrated 的几何与 IDF 重复是等价证据，不是额外独立样本。
