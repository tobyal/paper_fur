# 科学一致性核验

自动核验与人工视觉检查分开记录。机器结果：[validation.json](../../results/paper_figures_v4/validation.json)。

- 已核验 263 个源文件哈希、17 个实际 RDF 视图和 88 条显示边。
- 原图件交付文件不变：{'V1': 811, 'V2': 1596, 'V3': 1212}；Fig. 1–6 的 18 个主图格式文件逐项记哈希，V4 没有重新生成。
- 冻结方法及原 V4/Paper 资产逐一核验；本轮修改限定于 V4 图件路径。
- H0/H3 水平覆盖 union 等价；22 个共同池比较的 adapted probabilities 一致；c50 对应真实共享边，直接/联合选择有实际记录。
- 46 个输入的全部等价检查、12 对 IDF 等价和 9 次已记录关系操作保留各自分母。
- C1：12 栋 clean、11 栋 missing × H0/H3，共 46 输入；clean 缺失墙 recall 保留 NA。C3：独立建筑数为 3，H/工况/通道/尺度重复不扩大样本量。
- 每个 native→reference 映射满足体积权重行和 ≤1.00001，native=mapped+unmapped，残差 <1e-6 MWh。三建筑四角色均核验。
- Fig. 25 的 R14/R13 值与原逐区域性能记录逐项相等；CCR 两区域 coverage=0；没有将 zero allocation 写成 native zero。
- 96 条 C3 成对任务记录保留，两个基线各 48 条；Observed 的 4 次 I→S 全属 zone cooling。
- 公开应用完整保留 16 模型、32 任务；6 模型、12 任务完成，20 个上游未执行任务不是 20 次求解器失败。
- Public 10 窗口修复统计为 1691 个 canonical windows、26 个最终修复对象、52 次 setter calls；S12 的实际同窗几何/宿主及零面积差保留。

## 几何、图谱与性能身份

Fig. 17 的 B1/B2 多边形逆序相等，F1=c44，W1 是真实 B1 宿主窗口；共同平面与标注的边界箭头偏移分开。Fig. 18 保存 A 的十四原始特征、B 的真实观测表面和 typed EvidenceOrigin；B 的 similarity/conditions/reliability 来自记录而非重新推断。Fig. 19 对已记录的精确窗口/边界执行链作可视化，没有重跑删除操作。Fig. 20 的 IDF 局部直接读取保存文件中的 Boundary_0cf73175836dd58dc79a 和 Window_5299d7bf62a2a62345c4。

建筑空间、canonical thermal zone 和 reference evaluation region 分别保留身份；后者的几何对应不是 RDF 推理依赖。图表均为模拟理想负荷热需求，不是实测 HVAC 电耗。无新模型、bootstrap、推断或仿真。

## 已修复显示问题

修复 Observed x 标记白边不可见、Q4 节点遮挡、知识边长标签交叠、局部放大继承标题、月份非整数、共同池方法名称混用、native/reference 行含混、以及被采用 R04 历史阈值误标为 0.6。R04 历史诊断阈值为 0.5，Paper 为 0.6，最终联合选择不能等同于阈值化。最终图版查看记录以 SHA256 标识。
