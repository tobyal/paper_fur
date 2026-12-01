# X5：沿固定实际恢复路径的任务充分性

三栋 C3 建筑 H3，两种运行制度，K0—K3 共 24 条真实性能任务。将共同出现在冻结闭合假设中的已选内部墙关联成组，按平均原概率及稳定几何键排序，取空、前 1/3、前 2/3 和全部组；只提交方法实际选择的内部结构。外围护固定为观测模型，不用参考墙替代算法输出。

这些是已选墙的关联分组，不保证每一组单独构成闭合空间。初始配置“完整闭合组”的措辞过强，实际实现从未补选未被方法接受的墙。本轮仅纠正文档定义，并核对全部四个已执行状态的选墙列表一致；初始配置及旧结果不被改写。见 [recovery_group_semantics.json](../../../results/final_consolidation/recovery_group_semantics.json)。每个提交状态仍实际重建空间、导出 IDF 并评价性能。

继承 C3 的真实恢复、共同 BEM 与任务阈值，本轮检验是否存在早于全恢复的有用充分状态。事前纳入条件包括真实中间状态首次充分或有解释价值的非单调性，不能通过事后改顺序制造跨阈值结果。

| case_id | regime | channel | metric | first_sufficient_index | later_sufficiency_loss | nonmonotonic_error |
| --- | --- | --- | --- | --- | --- | --- |
| 1196_26_63_131_358 | uniform | heating | building_relative_error | 0 | False | False |
| 1196_26_63_131_358 | uniform | heating | crosswalk_annual_zone_nmae | 0 | False | False |
| 1196_26_63_131_358 | uniform | cooling | building_relative_error | 0 | False | False |
| 1196_26_63_131_358 | uniform | cooling | crosswalk_annual_zone_nmae | 0 | False | False |
| 1196_26_63_131_358 | differential | heating | building_relative_error | 0 | False | False |
| 1196_26_63_131_358 | differential | heating | crosswalk_annual_zone_nmae | 0 | False | False |
| 1196_26_63_131_358 | differential | cooling | building_relative_error | 0 | False | True |
| 1196_26_63_131_358 | differential | cooling | crosswalk_annual_zone_nmae | 0 | False | False |
| 2193_19_54_128_409 | uniform | heating | building_relative_error | 0 | False | False |
| 2193_19_54_128_409 | uniform | heating | crosswalk_annual_zone_nmae | 0 | False | False |
| 2193_19_54_128_409 | uniform | cooling | building_relative_error | 0 | False | True |
| 2193_19_54_128_409 | uniform | cooling | crosswalk_annual_zone_nmae | 0 | False | False |
| 2193_19_54_128_409 | differential | heating | building_relative_error | 0 | False | True |
| 2193_19_54_128_409 | differential | heating | crosswalk_annual_zone_nmae | 0 | False | False |
| 2193_19_54_128_409 | differential | cooling | building_relative_error | 0 | False | True |
| 2193_19_54_128_409 | differential | cooling | crosswalk_annual_zone_nmae | 0 | False | False |
| 5914_33_53_142_380 | uniform | heating | building_relative_error | 0 | False | False |
| 5914_33_53_142_380 | uniform | heating | crosswalk_annual_zone_nmae | 0 | False | False |
| 5914_33_53_142_380 | uniform | cooling | building_relative_error | 0 | False | False |
| 5914_33_53_142_380 | uniform | cooling | crosswalk_annual_zone_nmae | 3 | False | False |
| 5914_33_53_142_380 | differential | heating | building_relative_error | 0 | False | False |
| 5914_33_53_142_380 | differential | heating | crosswalk_annual_zone_nmae | 0 | False | False |
| 5914_33_53_142_380 | differential | cooling | building_relative_error | 0 | False | False |
| 5914_33_53_142_380 | differential | cooling | crosswalk_annual_zone_nmae | 3 | False | False |


误差序列、每个阈值状态、首次充分索引均在逐路径表保留。K1/K2 如几何相同则原样记录，不能为了曲线漂亮另造状态。首次充分位置仅对这一固定路径成立，不能称作全局最小知识集；后续误差上升或充分性丢失同样记录。不同任务、尺度和工况可能在不同位置达到充分。

本轮 24 条建筑—工况—通道—尺度路径中，22 条在 K0 已充分，另外 2 条首次充分为 K3；没有 K1/K2 首次跨阈值的正向例子。4 条误差序列存在局部上升。故保留任务敏感性与非单调性的实际边界证据，不将本轮描述为发现了有用的最小中间知识集。

连续结果：[X5_paths.csv](../../../results/final_consolidation/X5_paths.csv)、[X5_comparisons.json](../../../results/final_consolidation/X5_comparisons.json)；结构/误增指标：[X5_models.json](../../../results/final_consolidation/X5_models.json)；[路径规则](../../../src/fur_final/recovery_path.py)。

![实际路径](../../../results/final_consolidation/figures/X5_actual_path.png)
