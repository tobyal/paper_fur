# E5：工程任务充分性与结构歧义

全部 E5/E6 计划 148 个任务，实际成功 136；新求解 112 次，精确缓存复用 24 次。E5 使用四栋事前指定新建筑（00、04、08、10）及两栋已接触的同观测歧义建筑。Base 非自身参照比较中，建筑 5% 达标但空间 10% 不达标的供暖/制冷记录分别为 **8 / 0**；重复工况和双参考记录不视为独立建筑样本。

| 实验 | 计划任务 | 成功 | 转换失败 | 求解失败 | 新求解 | 精确复用 |
| --- | --- | --- | --- | --- | --- | --- |
| E5A | 96 | 96 | 0 | 0 | 72 | 24 |
| E5B | 36 | 36 | 0 | 0 | 36 | 0 |
| E6 | 16 | 4 | 12 | 0 | 4 | 0 |


## 模型与共同运行假设

新建筑固定使用 actual R3。Reference 为受控完整结构，仅供评价；Observed-Partial 为直接观测墙的 Cell 结构，同时承担 Observed 与尚未确定的 Partial Knowledge 角色，不人为制造两个不同预测。Reconstructed 为实际 Paper-RAEK；Alternative 为事前固定 V4 Horizontal-Robust 评分加共同支持守卫。若实际几何重复，原样保留并计数，不事后选择更有差异的竞争结果。未解决的候选/知识目标保留在图和 prepared 文件中。

歧义案例的开放/分隔参考是明确声明的两种受控物理结构，使用**同一观测路径和哈希**推断一次。两种参考统一使用观测可获得的开口，排除隐藏额外窗的混杂。不能将两个真实情景称为算法从同一观测作出的两个正确预测。

这两个同观测阶段没有可用开口，因此本次两种歧义情景均采用无窗外围护，是受控知识歧义试验。全部六栋任务案例的各角色外墙、屋面、地面及开口面积经实际工程状态审计，相差小于 1e-6 m²，见 [results/paper_validation/compact/envelope_and_geometry_audit.json](../../results/paper_validation/compact/envelope_and_geometry_audit.json)；没有用隐藏开口差异制造结构性能差。

全部模型经 V5.1 共享界面装配并从 RDF 导出 IDF，使用同一天气、热工材料和 EnergyPlus。uniform 统一运行；differential 根据观测坐标象限的共同物理区域分配时程、密度与温控。合并空间按面积/密度作加权，不按参考房间拆开再模拟，且共享控制会失去真实分区独立调节能力。

统一气象为北京南苑 TMYx（`third_party/moosas/MoosasPy/db/CHN_BJ_Beijing-Nanyuan.AP.545120_TMYx.epw`），EnergyPlus 23.1，每小时 6 个时间步。uniform 的供暖/制冷设定为 20 / 26 °C，渗透 0.3 ACH；人员、照明和设备采用预设工作日运行。详细差异化区域时程及合并规则见 [src/fur_v3/simulation.py](../../src/fur_v3/simulation.py)。这些是共同受控运行假设，不代表公开案例已按实际项目所在地气象、人员和设备校准。

结果是 Ideal Loads **供暖/制冷热需求**，不是 HVAC 用电。小时峰值是逐时平均负荷峰值，不是瞬时设计负荷。参数与内容哈希见 [configs/paper_validation/protocol.json](../../configs/paper_validation/protocol.json)、[configs/paper_validation/energy_plan.json](../../configs/paper_validation/energy_plan.json)；每项 IDF、SQL、小时数据和错误日志保存在服务器。

## 建筑与空间任务达标

建筑误差为年度相对误差，空间误差为守恒体积映射后的年度 NMAE。映射仅用于共同区域核算，不会把预测空间重新模拟成真值空间。5% / 10% 是研究容忍假设，不是行业验收标准。NA 和失败不当作达标。

下表保留每个 Base 非自身比较；“建/空”依次表示两个阈值达标。

| 建筑 | 模型 | 参照 | 工况 | 状态 | 供暖建误差 | 供暖空NMAE | 制冷建误差 | 制冷空NMAE | 供暖建/空 | 制冷建/空 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| paper_test_00 | Observed-Partial | Reference | uniform | ok | 0.0022 | 0.0688 | 0.0020 | 0.0468 | True/True | True/True |
| paper_test_00 | Observed-Partial | Reference | differential | ok | 0.0013 | 0.0971 | 0.0051 | 0.0565 | True/True | True/True |
| paper_test_00 | Reconstructed | Reference | uniform | ok | 0.0022 | 0.0689 | 0.0019 | 0.0468 | True/True | True/True |
| paper_test_00 | Reconstructed | Reference | differential | ok | 0.0013 | 0.0972 | 0.0052 | 0.0564 | True/True | True/True |
| paper_test_00 | Alternative | Reference | uniform | ok | 0.0022 | 0.0689 | 0.0019 | 0.0468 | True/True | True/True |
| paper_test_00 | Alternative | Reference | differential | ok | 0.0013 | 0.0972 | 0.0052 | 0.0564 | True/True | True/True |
| paper_test_04 | Observed-Partial | Reference | uniform | ok | 0.0001 | 0.0720 | 0.0010 | 0.0252 | True/True | True/True |
| paper_test_04 | Observed-Partial | Reference | differential | ok | 0.0017 | 0.1072 | 0.0074 | 0.0387 | True/False | True/True |
| paper_test_04 | Reconstructed | Reference | uniform | ok | 0.0001 | 0.0720 | 0.0010 | 0.0252 | True/True | True/True |
| paper_test_04 | Reconstructed | Reference | differential | ok | 0.0017 | 0.1070 | 0.0074 | 0.0386 | True/False | True/True |
| paper_test_04 | Alternative | Reference | uniform | ok | 0.0001 | 0.0720 | 0.0010 | 0.0252 | True/True | True/True |
| paper_test_04 | Alternative | Reference | differential | ok | 0.0017 | 0.1070 | 0.0074 | 0.0386 | True/False | True/True |
| paper_test_08 | Observed-Partial | Reference | uniform | ok | 0.0010 | 0.0550 | 0.0003 | 0.0219 | True/True | True/True |
| paper_test_08 | Observed-Partial | Reference | differential | ok | 0.0051 | 0.1095 | 0.0109 | 0.0491 | True/False | True/True |
| paper_test_08 | Reconstructed | Reference | uniform | ok | 0.0010 | 0.0550 | 0.0004 | 0.0219 | True/True | True/True |
| paper_test_08 | Reconstructed | Reference | differential | ok | 0.0051 | 0.1094 | 0.0109 | 0.0490 | True/False | True/True |
| paper_test_08 | Alternative | Reference | uniform | ok | 0.0010 | 0.0550 | 0.0004 | 0.0219 | True/True | True/True |
| paper_test_08 | Alternative | Reference | differential | ok | 0.0051 | 0.1094 | 0.0109 | 0.0490 | True/False | True/True |
| paper_test_10 | Observed-Partial | Reference | uniform | ok | 0.0014 | 0.0610 | 0.0029 | 0.0366 | True/True | True/True |
| paper_test_10 | Observed-Partial | Reference | differential | ok | 0.0103 | 0.0881 | 0.0253 | 0.0857 | True/True | True/True |
| paper_test_10 | Reconstructed | Reference | uniform | ok | 0.0020 | 0.0606 | 0.0021 | 0.0363 | True/True | True/True |
| paper_test_10 | Reconstructed | Reference | differential | ok | 0.0109 | 0.0878 | 0.0244 | 0.0866 | True/True | True/True |
| paper_test_10 | Alternative | Reference | uniform | ok | 0.0020 | 0.0606 | 0.0021 | 0.0363 | True/True | True/True |
| paper_test_10 | Alternative | Reference | differential | ok | 0.0109 | 0.0878 | 0.0244 | 0.0866 | True/True | True/True |
| identifiability_00 | Reference-Open | Reference-Partitioned | uniform | ok | 0.0017 | 0.0157 | 0.0011 | 0.0129 | True/True | True/True |
| identifiability_00 | Reference-Open | Reference-Partitioned | differential | ok | 0.0246 | 0.0538 | 0.1517 | 0.6336 | True/True | False/False |
| identifiability_00 | Reference-Partitioned | Reference-Open | uniform | ok | 0.0017 | 0.0067 | 0.0011 | 0.0084 | True/True | True/True |
| identifiability_00 | Reference-Partitioned | Reference-Open | differential | ok | 0.0252 | 0.0252 | 0.1788 | 0.1788 | True/True | False/False |
| identifiability_00 | Reconstructed | Reference-Open | uniform | ok | 0.0000 | 0.0000 | 0.0000 | 0.0000 | True/True | True/True |
| identifiability_00 | Reconstructed | Reference-Partitioned | uniform | ok | 0.0017 | 0.0157 | 0.0011 | 0.0129 | True/True | True/True |
| identifiability_00 | Reconstructed | Reference-Open | differential | ok | 0.0000 | 0.0000 | 0.0000 | 0.0000 | True/True | True/True |
| identifiability_00 | Reconstructed | Reference-Partitioned | differential | ok | 0.0246 | 0.0538 | 0.1517 | 0.6336 | True/True | False/False |
| identifiability_01 | Reference-Open | Reference-Partitioned | uniform | ok | 0.0019 | 0.0158 | 0.0009 | 0.0076 | True/True | True/True |
| identifiability_01 | Reference-Open | Reference-Partitioned | differential | ok | 0.0282 | 0.1156 | 0.1706 | 0.6105 | True/False | False/False |
| identifiability_01 | Reference-Partitioned | Reference-Open | uniform | ok | 0.0019 | 0.0061 | 0.0009 | 0.0076 | True/True | True/True |
| identifiability_01 | Reference-Partitioned | Reference-Open | differential | ok | 0.0290 | 0.0290 | 0.2057 | 0.2057 | True/True | False/False |
| identifiability_01 | Reconstructed | Reference-Open | uniform | ok | 0.0000 | 0.0000 | 0.0000 | 0.0000 | True/True | True/True |
| identifiability_01 | Reconstructed | Reference-Partitioned | uniform | ok | 0.0019 | 0.0158 | 0.0009 | 0.0076 | True/True | True/True |
| identifiability_01 | Reconstructed | Reference-Open | differential | ok | 0.0000 | 0.0000 | 0.0000 | 0.0000 | True/True | True/True |
| identifiability_01 | Reconstructed | Reference-Partitioned | differential | ok | 0.0282 | 0.1156 | 0.1706 | 0.6105 | True/False | False/False |


按事前阈值的敏感性计数如下（记录分母，不是独立样本数）：

| 通道 | 任务 | 阈值 | 达标记录 | 可评价记录 |
| --- | --- | --- | --- | --- |
| heating | building | 0.0100 | 31 | 40 |
| heating | building | 0.0200 | 34 | 40 |
| heating | building | 0.0500 | 40 | 40 |
| heating | building | 0.1000 | 40 | 40 |
| heating | zone | 0.0500 | 12 | 40 |
| heating | zone | 0.1000 | 32 | 40 |
| heating | zone | 0.2000 | 40 | 40 |
| heating | zone | 0.3000 | 40 | 40 |
| cooling | building | 0.0100 | 28 | 40 |
| cooling | building | 0.0200 | 31 | 40 |
| cooling | building | 0.0500 | 34 | 40 |
| cooling | building | 0.1000 | 34 | 40 |
| cooling | zone | 0.0500 | 28 | 40 |
| cooling | zone | 0.1000 | 34 | 40 |
| cooling | zone | 0.2000 | 35 | 40 |
| cooling | zone | 0.3000 | 36 | 40 |


新建筑 Reconstructed 在差异工况下建筑供暖/制冷均为 4/4 达标，空间供暖为 2/4、空间制冷为 4/4。相对于分隔真值，两个歧义案例差异工况的重建制冷平均建筑误差约 16.11%，空间 NMAE 约 62.20%；统一工况相应均值约 0.10% 和 1.02%。这支持“运行条件和任务尺度改变信息要求”，不支持从低建筑总量误差推出空间知识已恢复。

核心比较的建筑配对误差差值如下。E5-A 只有 4 栋、E5-B 只有 2 栋；区间是固定样本的描述性 bootstrap，不能作广泛泛化或显著性承诺。正误差差表示更差，完整逐栋差值及其他指标见 `task_summary.json`。

| 实验 | 工况比较 | 模型比较 | 通道 | 误差指标 | 建筑数 | 差值 [95% CI] |
| --- | --- | --- | --- | --- | --- | --- |
| E5A | uniform | Reconstructed minus Observed-Partial | heating | building_relative_error | 4 | 0.0002 [0.0000, 0.0004] |
| E5A | differential | Reconstructed minus Observed-Partial | heating | building_relative_error | 4 | 0.0001 [-0.0000, 0.0005] |
| E5A | paired differential minus uniform | Reconstructed | heating | building_relative_error | 4 | 0.0034 [0.0003, 0.0071] |
| E5B | paired differential minus uniform | Reconstructed | heating | building_relative_error | 2 | 0.0246 [0.0229, 0.0263] |
| E5A | uniform | Reconstructed minus Observed-Partial | heating | crosswalk_annual_zone_nmae | 4 | -0.0001 [-0.0003, 0.0001] |
| E5A | differential | Reconstructed minus Observed-Partial | heating | crosswalk_annual_zone_nmae | 4 | -0.0001 [-0.0002, 0.0000] |
| E5A | paired differential minus uniform | Reconstructed | heating | crosswalk_annual_zone_nmae | 4 | 0.0362 [0.0277, 0.0479] |
| E5B | paired differential minus uniform | Reconstructed | heating | crosswalk_annual_zone_nmae | 2 | 0.0690 [0.0381, 0.0998] |
| E5A | uniform | Reconstructed minus Observed-Partial | cooling | building_relative_error | 4 | -0.0002 [-0.0006, 0.0000] |
| E5A | differential | Reconstructed minus Observed-Partial | cooling | building_relative_error | 4 | -0.0002 [-0.0007, 0.0000] |
| E5A | paired differential minus uniform | Reconstructed | cooling | building_relative_error | 4 | 0.0106 [0.0048, 0.0183] |
| E5B | paired differential minus uniform | Reconstructed | cooling | building_relative_error | 2 | 0.1601 [0.1506, 0.1697] |
| E5A | uniform | Reconstructed minus Observed-Partial | cooling | crosswalk_annual_zone_nmae | 4 | -0.0001 [-0.0002, 0.0000] |
| E5A | differential | Reconstructed minus Observed-Partial | cooling | crosswalk_annual_zone_nmae | 4 | 0.0002 [-0.0001, 0.0006] |
| E5A | paired differential minus uniform | Reconstructed | cooling | crosswalk_annual_zone_nmae | 4 | 0.0251 [0.0115, 0.0411] |
| E5B | paired differential minus uniform | Reconstructed | cooling | crosswalk_annual_zone_nmae | 2 | 0.6118 [0.6029, 0.6207] |


## 空间逐时与峰值

以下先按每建筑比较计算，再组内均值；完整逐空间结果保留，不能只凭年度总量判定动态任务充分。

| 实验 | 模型 | 参照 | 工况 | 通道 | 建筑对数 | 小时RMSE kWh | 峰值MAE kW |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E5A | Alternative | Reference | differential | heating | 4 | 0.0632 | 0.1028 |
| E5A | Alternative | Reference | differential | cooling | 4 | 0.1541 | 0.2924 |
| E5A | Alternative | Reference | uniform | heating | 4 | 0.0586 | 0.0791 |
| E5A | Alternative | Reference | uniform | cooling | 4 | 0.0432 | 0.0402 |
| E5A | Observed-Partial | Reference | differential | heating | 4 | 0.0632 | 0.1029 |
| E5A | Observed-Partial | Reference | differential | cooling | 4 | 0.1541 | 0.2920 |
| E5A | Observed-Partial | Reference | uniform | heating | 4 | 0.0586 | 0.0793 |
| E5A | Observed-Partial | Reference | uniform | cooling | 4 | 0.0432 | 0.0402 |
| E5A | Reconstructed | Reference | differential | heating | 4 | 0.0632 | 0.1028 |
| E5A | Reconstructed | Reference | differential | cooling | 4 | 0.1541 | 0.2924 |
| E5A | Reconstructed | Reference | uniform | heating | 4 | 0.0586 | 0.0791 |
| E5A | Reconstructed | Reference | uniform | cooling | 4 | 0.0432 | 0.0402 |
| E5B | Reconstructed | Reference-Open | differential | heating | 2 | 0.0000 | 0.0000 |
| E5B | Reconstructed | Reference-Open | differential | cooling | 2 | 0.0000 | 0.0000 |
| E5B | Reconstructed | Reference-Partitioned | differential | heating | 2 | 0.2703 | 1.5093 |
| E5B | Reconstructed | Reference-Partitioned | differential | cooling | 2 | 1.1230 | 4.4115 |
| E5B | Reconstructed | Reference-Open | uniform | heating | 2 | 0.0000 | 0.0000 |
| E5B | Reconstructed | Reference-Open | uniform | cooling | 2 | 0.0000 | 0.0000 |
| E5B | Reconstructed | Reference-Partitioned | uniform | heating | 2 | 0.0320 | 0.0594 |
| E5B | Reconstructed | Reference-Partitioned | uniform | cooling | 2 | 0.0380 | 0.0178 |
| E5B | Reference-Open | Reference-Partitioned | differential | heating | 2 | 0.2703 | 1.5093 |
| E5B | Reference-Open | Reference-Partitioned | differential | cooling | 2 | 1.1230 | 4.4115 |
| E5B | Reference-Open | Reference-Partitioned | uniform | heating | 2 | 0.0320 | 0.0594 |
| E5B | Reference-Open | Reference-Partitioned | uniform | cooling | 2 | 0.0380 | 0.0178 |
| E5B | Reference-Partitioned | Reference-Open | differential | heating | 2 | 0.2305 | 1.5636 |
| E5B | Reference-Partitioned | Reference-Open | differential | cooling | 2 | 0.6110 | 1.0641 |
| E5B | Reference-Partitioned | Reference-Open | uniform | heating | 2 | 0.0425 | 0.0408 |
| E5B | Reference-Partitioned | Reference-Open | uniform | cooling | 2 | 0.0673 | 0.0162 |


完整表：[results/paper_validation/compact/task_sufficiency_cases.csv](../../results/paper_validation/compact/task_sufficiency_cases.csv)、[results/paper_validation/compact/zone_annual_and_peak_cases.csv](../../results/paper_validation/compact/zone_annual_and_peak_cases.csv)。逐时序列留在服务器 `energy_cache/*/zone_hourly.csv.gz`，年度及小时守恒审计见 [results/paper_validation/delivery_audit.json](../../results/paper_validation/delivery_audit.json)。

## 两个早期设计方案

A 将外墙总热阻从 2.0 提至 4.0 m²K/W，B 将屋面总热阻从 3.3 提至 6.6 m²K/W；内部墙不改。比较年度供暖+制冷热需求，差值在 Base 的 1e-6 内视为并列。两方案并非等成本，不能称为经济最优。

| 建筑 | 工况 | 各模型实际排序（较低热需求） |
| --- | --- | --- |
| identifiability_00 | differential | Reconstructed: A; Reference-Open: A; Reference-Partitioned: A |
| identifiability_00 | uniform | Reconstructed: A; Reference-Open: A; Reference-Partitioned: A |
| identifiability_01 | differential | Reconstructed: A; Reference-Open: A; Reference-Partitioned: A |
| identifiability_01 | uniform | Reconstructed: A; Reference-Open: A; Reference-Partitioned: A |
| paper_test_00 | differential | Alternative: A; Observed-Partial: A; Reconstructed: A; Reference: A |
| paper_test_00 | uniform | Alternative: A; Observed-Partial: A; Reconstructed: A; Reference: A |
| paper_test_04 | differential | Alternative: A; Observed-Partial: A; Reconstructed: A; Reference: A |
| paper_test_04 | uniform | Alternative: A; Observed-Partial: A; Reconstructed: A; Reference: A |
| paper_test_08 | differential | Alternative: B; Observed-Partial: B; Reconstructed: B; Reference: B |
| paper_test_08 | uniform | Alternative: A; Observed-Partial: A; Reconstructed: A; Reference: A |
| paper_test_10 | differential | Alternative: A; Observed-Partial: A; Reconstructed: A; Reference: A |
| paper_test_10 | uniform | Alternative: A; Observed-Partial: A; Reconstructed: A; Reference: A |


建筑级不同结构出现排序不一致的建筑-工况数为 0；排除 224 条参考自身对照后，共同区域方案排序变化 0 / 648 条（区域比较记录，不是独立样本）。本次建筑排序保持，表示这两种保温方案在当前结构集下相对稳定，不能外推所有设计。空间改善方向与排序均保存在 [results/paper_validation/compact/design_zone_cases.csv](../../results/paper_validation/compact/design_zone_cases.csv)；各方案实测 kWh 见 [results/paper_validation/compact/design_building_cases.csv](../../results/paper_validation/compact/design_building_cases.csv)。

## 有限结构假设的性能跨度

新建筑的跨度只包括 Observed-Partial、Reconstructed、Alternative；Reference 不混入预测假设集合，另列参考是否落在有限范围内。歧义实验包括声明的 Open/Partitioned 物理情景。共同空间跨度采用固定完整参考分区作守恒核算；它是受控评估区域，在实际无真值应用中需另行声明可获得的区域。

| 建筑 | 工况 | 假设成员 | 唯一热分区 | 年度热需求跨度 kWh | 供暖空间归一跨度 | 制冷空间归一跨度 | 参考落入范围 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| identifiability_00 | differential | 3 | 2 | 2595.9941 | 0.0538 | 0.6336 | NA |
| identifiability_00 | uniform | 3 | 2 | 65.5905 | 0.0157 | 0.0129 | NA |
| identifiability_01 | differential | 3 | 2 | 3801.9621 | 0.1156 | 0.6105 | NA |
| identifiability_01 | uniform | 3 | 2 | 83.2296 | 0.0158 | 0.0076 | NA |
| paper_test_00 | differential | 3 | 1 | 2.4200 | 0.0008 | 0.0002 | 否 |
| paper_test_00 | uniform | 3 | 1 | 0.9694 | 0.0007 | 0.0001 | 否 |
| paper_test_04 | differential | 3 | 1 | 0.5335 | 0.0003 | 0.0002 | 否 |
| paper_test_04 | uniform | 3 | 1 | 0.7434 | 0.0003 | 0.0001 | 否 |
| paper_test_08 | differential | 3 | 1 | 1.1340 | 0.0003 | 0.0002 | 否 |
| paper_test_08 | uniform | 3 | 1 | 0.2260 | 0.0002 | 0.0001 | 否 |
| paper_test_10 | differential | 3 | 1 | 38.3715 | 0.0007 | 0.0010 | 否 |
| paper_test_10 | uniform | 3 | 1 | 33.5630 | 0.0007 | 0.0009 | 否 |


**这是有限竞争集合的实测跨度，不是置信区间，也不是保证包含真实结构的误差界。** 重复几何导致零跨度不证明现实无歧义。无参考真值时只能分析敏感性，无法保证实际误差达到 5% 或 10%。歧义示例图：[figures/paper_validation/ambiguity_and_actual_thermal_demand.png](../../figures/paper_validation/ambiguity_and_actual_thermal_demand.png)。

本轮四个新案例的三个非参考角色均折叠为一个唯一热分区结构，不能据此声称已生成丰富的竞争分区。不同角色仍可能产生不同 IDF 细节和小幅热需求差，故表中“唯一热分区”按空间几何去重，精确 BEM/求解按完整 IDF 哈希另行计数。所有新案例的完整参考热需求均在当前有限预测跨度之外，直接说明过窄的假设集合无法覆盖真实结构不确定性。实际两种不同分区结构的明确对照来自两个事前声明的歧义案例。

00、04、08 的非参考角色连规范几何签名也一致，其小幅非零求解跨度不能归因于不同空间结构；本轮未追加同 IDF 重复求解或数值不变性试验，不进一步断言数值差异来源。10 的非参考角色具有工程表示/物理面差异，但热分区仍相同。相关签名一并保留，避免将重复模型的求解差异包装为充分的结构不确定性估计。

## 失败与历史去重

本次全部失败：`[{'id': 'public_07__original__uniform__Base', 'status': 'conversion_failed', 'error': "FileNotFoundError(2, 'No such file or directory')"}, {'id': 'public_07__original__differential__Base', 'status': 'conversion_failed', 'error': "FileNotFoundError(2, 'No such file or directory')"}, {'id': 'public_07__controlled_missing__uniform__Base', 'status': 'conversion_failed', 'error': "FileNotFoundError(2, 'No such file or directory')"}, {'id': 'public_07__controlled_missing__differential__Base', 'status': 'conversion_failed', 'error': "FileNotFoundError(2, 'No such file or directory')"}, {'id': 'public_04__original__uniform__Base', 'status': 'conversion_failed', 'error': "FileNotFoundError(2, 'No such file or directory')"}, {'id': 'public_04__original__differential__Base', 'status': 'conversion_failed', 'error': "FileNotFoundError(2, 'No such file or directory')"}, {'id': 'public_04__controlled_missing__uniform__Base', 'status': 'conversion_failed', 'error': "FileNotFoundError(2, 'No such file or directory')"}, {'id': 'public_04__controlled_missing__differential__Base', 'status': 'conversion_failed', 'error': "FileNotFoundError(2, 'No such file or directory')"}, {'id': 'public_10__original__uniform__Base', 'status': 'conversion_failed', 'error': "BadEPFieldError('unknown field Vertex_5_Xcoordinate')"}, {'id': 'public_10__original__differential__Base', 'status': 'conversion_failed', 'error': "BadEPFieldError('unknown field Vertex_5_Xcoordinate')"}, {'id': 'public_10__controlled_missing__uniform__Base', 'status': 'conversion_failed', 'error': "BadEPFieldError('unknown field Vertex_5_Xcoordinate')"}, {'id': 'public_10__controlled_missing__differential__Base', 'status': 'conversion_failed', 'error': "BadEPFieldError('unknown field Vertex_5_Xcoordinate')"}]`。无失败不代表参考准确、空间充分或所有工况可用。V4 原有 445 条任务成员对应 207 组可核查的 IDF/天气/引擎组合；重复成员不当成独立求解，也没有为修正摘要重跑 V4。审计见 [results/paper_validation/compact/v4_unique_simulation_audit.json](../../results/paper_validation/compact/v4_unique_simulation_audit.json)。本轮开发的单次真实求解冒烟检查单独记录，不计入正式 148 项分母。
