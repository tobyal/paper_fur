# Integrated-EGKR：核心方法与范围

本轮在 `research/paper-validation` 的 `0b33a84de20c426c7e630e416c7f2a0abc384092` 上建立独立实现。结构层是冻结 Full-V4 完整协议；知识层表达实际推断、事后验证与工程依赖；转换层统一使用 V5.1 共享界面、RDF 回读和 EnergyPlus。没有训练新模型，也没有用本轮能耗结果调整恢复规则。

原 V4 提交为 `2be1247790f4dcfed7a59b4d46d44f31edc6f498`。模型 Horizontal-Robust、阈值 0.5、EvidenceAware 外部恢复、原 V3/V4 候选、特征、空间内核与联合假设规则均保持。原冻结清单的 71 个文件以及 Paper 的既有冻结资产通过散列检查。历史重用读取 **Full-V4 的最终 prepared.json**，并重算概率及物理面；不把基础候选池误当成外部恢复后的最终候选池。

开发集 H0/H3 端到端重放通过候选、概率、选墙及建筑空间一致性检查。46 个核心历史输入的原始建筑空间也独立重建并与原 V4 状态逐一核对。建筑空间与规范化热区分别保存；热区细分不是新增物理房间。

适用输入限定为楼层、空间域和基本外围护可识别的单表面、楼层化 B-rep，以平面墙和水平楼板为主，研究内部隔墙及间接空间信息缺失。不能据此推广到原始点云、任意厚墙双表面、自由曲面、空间域完全缺失或施工级 BIM/HVAC 重建。性能量为既定材料、气象与运行制度下的理想供暖/制冷热需求，不是实测能耗校准。

所有原作者案例和旧开发/测试划分均已在此前研究中接触，不能称作新的盲测。12 栋历史建筑有 24 个 clean 输入和 22 个实际存在的严重内部缺失输入，即 46 条；一个案例没有对应严重缺失输入，不补造条件。H3 使用原 V4 的同标高水平面并集干预，不能与 Paper R3 混用。

推断模块仅接收观测几何及冻结参数；参考空间、完整几何和缺陷评价留在实验驱动脚本。原始数据、图谱、IDF、SQL、逐时结果全部保留服务器。Git/本地只交付代码、协议、紧凑结果、几何示意和本报告。

实现：[结构适配器](../../src/fur_final/structural.py)、[知识层](../../src/fur_final/knowledge.py)、[范围与停止规则](../../configs/final_consolidation/protocol.json)、[原始要求](../../references/final_consolidation/RESEARCH_BRIEF.md)。核验见 [delivery_audit.json](../../results/final_consolidation/delivery_audit.json)。
