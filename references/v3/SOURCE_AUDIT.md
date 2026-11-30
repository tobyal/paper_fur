# V3 方法依据与实现边界

核查日期：2026-11-30（Asia/Shanghai）。V1/V2 的上游版本及源码校验继续沿用 `configs/v2/frozen_protocol.json` 和 `reports/v2/METHODS_AND_REPRODUCIBILITY.md`。

| 来源 | 本次使用 | 实现范围 |
| --- | --- | --- |
| [Chen et al., Semantic-aware room-level indoor modeling from point clouds, 2024](https://www.sciencedirect.com/science/article/pii/S1569843224000396) | 平面单元分割、单元组合及几何证据组织 | 只借鉴机制；未声称运行其点云语义网络或复现其 S3DIS 指标 |
| [Dupty et al., Constrained Layout Generation with Factor Graphs, CVPR 2024](https://openaccess.thecvf.com/content/CVPR2024/papers/Dupty_Constrained_Layout_Generation_with_Factor_Graphs_CVPR_2024_paper.pdf) | 变量与关系约束共同影响布局的思路 | 共同候选池对比使用项目既有二元因子图适配器；没有称为该论文的完整官方模型 |
| [Wang, Zhang, Yan, Enhancement and validation of ifcOWL ontology based on SHACL, 2024](https://www.sciencedirect.com/science/article/pii/S0926580524000293) | 可执行工程关系检查 | 继续运行项目 SHACL 形状并加入几何对应检查；不声称完整实现 IFC 的 WHERE 规则集 |
| 本项目 `src/fur/knowledge.py` | 吸附、水平面候选和 MILP 闭合奖励 | 保留原始基线；V3 共同候选池实验单独标注机制适配 |
| 本项目 `src/fur_v2/` | 官方 CCR、边界投影、SHACL、KG→IDF、逐时能耗核查 | 原目录保持冻结；V3 独立缓存和实验目录 |

本次没有新增大型预训练模型。分类器为实际拟合的标准化逻辑回归；候选参考标签只由训练和评价脚本读取。V3 不是 IFC 认证工具，工程关系准确率是本数据集内的几何派生评价。
