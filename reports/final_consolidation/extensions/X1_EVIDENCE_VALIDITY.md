# X1：同模型证据守卫与表达鲁棒性

固定 11 栋具有实际严重内部缺失输入的历史建筑，每栋 Room/Merged/Arbitrary/Fragmented 四种表达。每个表达内共用候选、V4 冻结概率及 V3 Cell 内核，比较统计判别、支持、冲突、两者联合。此处是分类器+Cell 的机制控制，不冒充 Full-V4 联合推断的新版本。每次选择后实际重算空间。

研究基础是既有 V4 分类器、V6 几何证据聚合和 Paper 的支持/冲突条件。本轮问题是这些条件能否在相同统计模型下抑制表达诱发误增，同时保持真实恢复；未重新训练证据模型。

| expression | guard | n | false_wall_m2 | true_wall_m2 | recovery | space_f1 |
| --- | --- | --- | --- | --- | --- | --- |
| Arbitrary | Both | 11 | 660.96925 | 568.94966 | 0.90564 | 0.85123 |
| Arbitrary | Conflict | 11 | 706.43452 | 576.04487 | 0.91609 | 0.85275 |
| Arbitrary | Statistical-only | 11 | 706.43452 | 576.04487 | 0.91609 | 0.85275 |
| Arbitrary | Support | 11 | 660.96925 | 568.94966 | 0.90564 | 0.85123 |
| Fragmented | Both | 11 | 565.38736 | 602.13436 | 0.96415 | 0.83898 |
| Fragmented | Conflict | 11 | 602.49518 | 626.67164 | 0.99579 | 0.84235 |
| Fragmented | Statistical-only | 11 | 602.49518 | 626.67164 | 0.99579 | 0.84235 |
| Fragmented | Support | 11 | 565.38736 | 602.13436 | 0.96415 | 0.83898 |
| Merged | Both | 11 | 50.60536 | 571.30282 | 0.90913 | 0.95497 |
| Merged | Conflict | 11 | 52.81445 | 576.03600 | 0.91608 | 0.96972 |
| Merged | Statistical-only | 11 | 52.81445 | 576.03600 | 0.91608 | 0.96972 |
| Merged | Support | 11 | 50.60536 | 571.30282 | 0.90913 | 0.95497 |
| Room | Both | 11 | 71.85927 | 626.67164 | 0.99579 | 0.99001 |
| Room | Conflict | 11 | 74.06836 | 626.67164 | 0.99579 | 0.99001 |
| Room | Statistical-only | 11 | 74.06836 | 626.67164 | 0.99579 | 0.99001 |
| Room | Support | 11 | 71.85927 | 626.67164 | 0.99579 | 0.99001 |


物理分片保持覆盖、标高、法向、孔洞与窗口，保存片段→来源映射；不把片段数当成物理对象数，也不依据预测位置生成分片。错误墙按独立参考几何评价，不能因一条线来自人工分片就自动判错。继承守卫并未获得可靠的物理分片不变性；部分误增减少伴随真实恢复或空间指标损失。按事前“降低误增且不损失真实恢复”的严格条件，本扩展不升级为普遍独立优势，停止调参。

Flat/RDF 的同规则选择一致。曾有单个数值相差 2.22e-16，原精确浮点断言失败已保留；仅将核验改为 1e-12 数值容差，并仍要求各守卫的选墙列表完全相同，未改阈值或任何科学规则。来源重复通过家族内几何并集处理，不累加为独立票数。

评价修正：原墙面积函数按完整 (z0,z1) 分组，会把沿高度切分的已有墙误计为新增。本轮按三组几何的共同高度区间计算并集覆盖，保持原 gross-wall 定义和 0.03 m 容差。没有修改预测、参考标签、候选或空间。旧/新面积、同一选墙指纹及分片不变性单元核验逐条保留于 [X1_physical_metric_revision.json](../../../results/final_consolidation/X1_physical_metric_revision.json)；本表使用修正后的物理面积。

证据：[X1_cases.csv](../../../results/final_consolidation/X1_cases.csv)、[X1_guard_pairs.csv](../../../results/final_consolidation/X1_guard_pairs.csv)、[X1_origin_and_coverage_audit.json](../../../results/final_consolidation/X1_origin_and_coverage_audit.json)、[X1_rdf_flat_diagnostic.json](../../../results/final_consolidation/X1_rdf_flat_diagnostic.json)；[预定规则](../../../configs/final_consolidation/X1.json)。

各表达内的建筑配对差、离散性及 95% bootstrap 区间见 [building_paired_statistics.json](../../../results/final_consolidation/building_paired_statistics.json)；11 栋为统计单位，176 条不是独立建筑样本。区间为未作多重比较调整的历史描述，不用于挑选有利守卫。
