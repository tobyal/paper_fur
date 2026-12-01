# C5：公开应用与隔离兼容性修复

固定 public_02/04/07/10，每例 original/controlled_missing 两个原 Paper 输入，分别运行 Paper-compatible 与 Integrated-EGKR。两条管线的分母和成功率分开。编号沿用源数据，不赋予未核验的真实建筑名称。

修复仅位于新适配器：空几何交点在取端点前返回；超过四顶点的窗口只删除冗余共线点，并逐窗验证投影覆盖相同。保留窗口、宿主、顶点顺序和面积；真正复杂多边形不被静默删除。原 V5.1/Paper/V4 文件均未修改。Paper 已成功生成的模型按原 SHA 复用，实际转换和求解使用修复后的导出；这不算重新运行恢复算法。

| case | condition | pipeline | model | EP_success | reason |
| --- | --- | --- | --- | --- | --- |
| public_02 | original | Paper-compatible | ok | 2/2 |  |
| public_02 | original | Integrated-EGKR | ok | 2/2 |  |
| public_02 | controlled_missing | Paper-compatible | ok | 2/2 |  |
| public_02 | controlled_missing | Integrated-EGKR | ok | 2/2 |  |
| public_04 | original | Paper-compatible | failed | 0/2 | RuntimeBudgetExceeded: final compatibility attempt exceeded 1800 seconds |
| public_04 | original | Integrated-EGKR | failed | 0/2 | GEOSException('TopologyException: unable to assign free hole to a shell at 0.00049999999998817657 -1.9254000000000033 0') |
| public_04 | controlled_missing | Paper-compatible | failed | 0/2 | RuntimeBudgetExceeded: final compatibility attempt exceeded 1800 seconds |
| public_04 | controlled_missing | Integrated-EGKR | failed | 0/2 | GEOSException('TopologyException: unable to assign free hole to a shell at 0.00049999999998817657 -1.9254000000000033 0') |
| public_07 | original | Paper-compatible | failed | 0/2 | ValueError('Thermal reconciliation would collapse topology: paper_2_463_0') |
| public_07 | original | Integrated-EGKR | failed | 0/2 | ValueError('Invalid MoosasModel: space IDs must be unique') |
| public_07 | controlled_missing | Paper-compatible | failed | 0/2 | ValueError('Thermal reconciliation would collapse topology: paper_2_463_0') |
| public_07 | controlled_missing | Integrated-EGKR | failed | 0/2 | ValueError('Invalid MoosasModel: space IDs must be unique') |
| public_10 | original | Paper-compatible | ok | 2/2 |  |
| public_10 | original | Integrated-EGKR | failed | 0/2 | AttributeError("'MultiPolygon' object has no attribute 'exterior'") |
| public_10 | controlled_missing | Paper-compatible | ok | 2/2 |  |
| public_10 | controlled_missing | Integrated-EGKR | failed | 0/2 | AttributeError("'MultiPolygon' object has no attribute 'exterior'") |


| case | condition | pipeline | architectural_spaces | thermal_spaces | geometry_valid | semantic_valid | IDF_exported |
| --- | --- | --- | --- | --- | --- | --- | --- |
| public_02 | original | Paper-compatible | 30 | 30 | True | True | 2/2 |
| public_02 | original | Integrated-EGKR | 30 | 30 | True | True | 2/2 |
| public_02 | controlled_missing | Paper-compatible | 22 | 22 | True | True | 2/2 |
| public_02 | controlled_missing | Integrated-EGKR | 15 | 15 | True | True | 2/2 |
| public_04 | original | Paper-compatible | NA | NA | NA | NA | 0/2 |
| public_04 | original | Integrated-EGKR | NA | NA | NA | NA | 0/2 |
| public_04 | controlled_missing | Paper-compatible | NA | NA | NA | NA | 0/2 |
| public_04 | controlled_missing | Integrated-EGKR | NA | NA | NA | NA | 0/2 |
| public_07 | original | Paper-compatible | NA | NA | NA | NA | 0/2 |
| public_07 | original | Integrated-EGKR | NA | NA | NA | NA | 0/2 |
| public_07 | controlled_missing | Paper-compatible | NA | NA | NA | NA | 0/2 |
| public_07 | controlled_missing | Integrated-EGKR | NA | NA | NA | NA | 0/2 |
| public_10 | original | Paper-compatible | 331 | 331 | True | True | 2/2 |
| public_10 | original | Integrated-EGKR | NA | NA | NA | NA | 0/2 |
| public_10 | controlled_missing | Paper-compatible | 310 | 310 | True | True | 2/2 |
| public_10 | controlled_missing | Integrated-EGKR | NA | NA | NA | NA | 0/2 |


修复之后出现的新拓扑/孔洞/原生空间 ID 问题原样保留，未放宽拓扑保护来获取成功率。失败记录仍在计划分母中；转换失败没有伪造 EnergyPlus 输出。

04 的 Paper 准备阶段还暴露出反复缓冲相同墙线的运行开销。60 秒剖析中约 48 秒用于 buffer；两个原始尝试在超过一小时后中断，保留日志，再用单次 Cell 构建范围内的不可变几何缓冲缓存重试。原 build 代码、覆盖公式与阈值不变，两个机制案例及一个既有真实楼层的完整 Cell 输出逐项完全相同后才启用。该调整仅减少重复计算，不作为新算法或效率实验。核验见 [C5_runtime_equivalence.json](../../results/final_consolidation/C5_runtime_equivalence.json)。

第二次有界剖析确认候选特征仍在反复构造相同观测几何、并集和缓冲，故追加同一 node_pool 调用内的纯运算缓存后重试。保留原函数字节码、输入顺序与精度参数，在固定开发楼层 8 个真实候选上对全部特征、几何、来源和 proof 逐项核对完全相同；不缓存分类结果或改变证据。第二次尝试和第三次日志均保留。见 [C5_candidate_runtime_equivalence.json](../../results/final_consolidation/C5_candidate_runtime_equivalence.json)。

最终 04 尝试设置每输入 1,800 秒的端到端预算；该限制在运行诊断之后确定，记录于 [运行预算](../../configs/final_consolidation/C5_runtime_budget.json)，不能称作初始预注册。达到上限记为可计算性限制，不能解释为结构预测错误。部分候选、图谱和日志保留，不为满足时限删减候选或跳过验证。

没有独立测量参考，故本节只讨论实际模型、语义/几何检查、IDF、求解成功与失败原因，不报告“真实恢复精度”。有限兼容性修复不证明通用几何可靠性。

逐模型：[C5_models.json](../../results/final_consolidation/C5_models.json)；全部 32 条求解计划结果：[C5_energy_execution.json](../../results/final_consolidation/C5_energy_execution.json)；[修复适配器](../../src/fur_final/compatibility.py)、[独立应用驱动](../../scripts/final_consolidation/public.py)。

逐 IDF 的实际窗口数与规范化模型逐一相等；修复窗口的几何覆盖核验见 [C5_application_audit.json](../../results/final_consolidation/C5_application_audit.json)。该审计同时保留失败栈的项目内定位和运行中断原因，观测开口面数与热模型拆分后的窗口数分别列出，不能混作同一对象分母。

具体而言，public_10 的四个 IDF 均保留 1,691 个规范化窗口，其中各有 52 个窗口仅移除了冗余共线顶点；四个年度工况均实际求解成功。成功证明本次导出兼容性修复可用，不能据此证明其隐藏结构正确。
