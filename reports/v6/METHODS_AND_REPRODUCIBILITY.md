# EKR-V6：实现、冻结与复现

本实现基于 `e1daed55d5bb96aa88b50bf053d904efda72841e` 的 V5.1 R1，新增代码位于 `src/fur_v6/`，分支 `research/v6`。父版本代码、模型、实验与 1 mm 公共几何基础保持原样。冻结时间：`2026-12-01T08:26:50.204036+00:00`；冻结文件数：37。

## 1. 执行位置与数据边界

主工作区：`ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur`。本地 `E:\0-paper_projects\paper_fur` 只保留代码和轻量交付。通过 `scripts/remote.ps1` 执行，使用现有 17891 反向代理；不创建重复转发。固定 seed 6151，线程环境 OMP/OPENBLAS=1。BSP 新测试 seed 从 6401001 起、步长 101。

推断只接受 normalized observed faces、由其生成的候选及初始 CCR/Cell。clean、reference、缺损标签只在 `scripts/v6/` 的学习/评价侧读取。静态导入审计与实际 reference 读取位置见 [冻结审计](../../results/v6/pre_freeze_audit.json)。按建筑聚合条件，精确几何重复检查去除表面标识差异；这不是对旋转、同构或所有形态相似性的穷尽证明。

## 2. 可执行工程证据图

`EvidenceGraph` 继承原 RDF 图，新增 Observation、EvidenceAssertion、ApplicabilityCondition、EvidenceOrigin、EvidenceGroup、WallExistenceAssertion、StructuralHypothesis、EvidenceValidation。几何注册表保存真实坐标，内容哈希定位物理来源与候选。

`supports/contradicts` 决定正负通道；`applicableWhen` 的条件必须成立；`dependsOn/derivedFrom` 追溯实际观测；同源关系和几何并集参与支持聚合；`invalidates` 沿依赖传播。评分实际读取这些 RDF 关系，图不是推理后的示意附件。条件或观测失效后，对应证据不再进入评分；重新推断更新断言状态。

有效正证据贡献非负、有效冲突贡献非正；Unknown/Inapplicable 的支持为零，不把“没有观察到”写成反证。背景项仅包含 log length、relative length、axis alignment 和观测楼层尺度，不无约束地再次使用正证据。

观测楼层面积 A 的连续门控 `small = sigmoid(2*(7-log(max(A,1))))`，large=1-small；每个证据族分别与两种门控相乘。7 和斜率 2 为开发阶段固定设计值，未用测试选择。模型为受约束逻辑回归，按分布/建筑均衡训练，C∈{0.1,1,10}，近常量特征系数固定为零。所有正证据通道系数非负、冲突通道非正；Without-Polarity 使用相同特征的无约束拟合，单独保存模型。

## 3. 适用性、来源与信息获取

- 水平证据来自同高程、不同且不重叠的面片共享边，排除外围护边；不将任意面片边界当作墙。
- 延续证据检查裁剪后候选的真实共线端点连接，可靠性为 min(1, observed anchor length/candidate length)。
- 跨层只比较相邻楼层；局部搜索半径 max(3 m, 0.3√A)，排除目标两侧 0.10 m 范围，要求目标外上下层上下文各长于 0.5 m、双向覆盖相似度≥0.5。不会用候选本身证明该候选适用。
- 开口只支持实际平行开口的局部投影，不能把短开口变成整条长墙的充分证据。横穿开口的几何提供局部负证据。
- 同一证据族按唯一几何的最大可靠性积分，除以候选长度或共同目标区域 √A；不是累加证据条数。同源重复 ID、重复获取和候选分片均有实测不变性检查。Without-Origin 仅将唯一覆盖积分改为累计支持长度，仍保留公共观测身份去重，不能解释为移除全部来源机制。

几何内容哈希保持身份，查询可为已有几何合并新支持。日志区分新几何布尔标记以及 NewEvidence、RefinedEvidence、NewContradiction，依赖失效另记录 affected 节点；不是每次证据变化都生成新墙。已有观测的再次查询明确标记 `external_information_added=False`。真实新增观测只在可辨识性阶段实验中单列。

目标区域、证据搜索区域和修改区域分别保存。初始主要计算水平/连接证据，按目标获取跨层/开口等支持。Flat 与 KG 的严格同信息比较在 E3；完整 Flat/消融配置采用全部证据，会有获取轨迹差异，所以完整消融不能单独证明“图存储”的因果效果。

## 4. 假设与选择性修订

继承整数容量割集及共同 Cell，拓扑用于生成/可行性判断，不增加存在分数。分隔验证检查目标位置、边界覆盖及墙两侧不同空间归属，不以空间数量增加代替。

结构评分 S(H)=背景项+去重正证据贡献+非正冲突贡献；所有竞争方案在同一观测和区域尺度比较。先合并共线几何以保持分片不变性，候选概率仅用于筛选/搜索，不在最终假设分数中再次独立相加。E5 的严格组复用同一假设集合哈希；预算组允许生成不同假设，明确区分。

Selective 每层比较 H0、实际冻结 V5.1 的 Hbase、V6-Direct 的 Hnew、Mixed-domain-V5.1 的 Halternative；完全相同的空间和墙片集合去重但保留 aliases。分片不变性由评分前共线合并保证，假设身份哈希本身仍可能区分不同墙片分解。Hbase 不是用新模型重跑旧方法伪造。所有结构在 V6 同一评分上竞争。

旧推断墙允许撤销，直接观测不允许修改。验收包含目标相关、证据强度、比较增益、观测保持、空间域保持、整栋 canonical 工程预检查。未提交提案不算观测。选择参数 `{'kg_threshold': 0.5, 'revision_margin': 0.1, 'removal_confidence_limit': 0.05, 'revision_min_piece': 0.15}`，由验证集回放后完整再验证冻结。失败提案保留 Rollback；不修改时验证快照和未受影响楼层保持，正式状态最终重新组装。

形式依赖图保存旧 formal revision→space/boundary/host/BEM 的失效链，提交后重新执行真实工程装配；最终工程图经 RDF 读回导出 IDF。部分 formal revision 节点是待重算的依赖标记，不能将其本身当作已运行 BEM。EnergyPlus 的完成状态只能由实际求解结果写入。

## 5. 版本与方法区别

Frozen-V5.1 使用原旧模型/协议；Repaired-Full-V4、Repaired-RAEK-V5 是继承 R1 的公共基础适配，并非声称原 V4/V5 字节不变的全栈运行。原 Frozen-V4 特征/模型校准单列于 E1。Mixed-domain-V5.1 只适配混合证据模型。Direct 在明确函数绑定中替换证据、假设与验证接口，不修改父模块 globals。Selective 调用真实三种提案生成器，因此总成本包括这些前置阶段。

A0/A1/A2 的开发失败都保留。A2 参考侧错误修订只允许通过原完整签名验证后复用相同推断，记录 `inference_reused_from`；没有把缓存读取说成新一次实验运行。最终推断配置与新测试生成先后关系由不可变冻结 JSON 记录。

## 6. 数据、统计与工程仿真

新独立评价 16 栋：12 栋新 seed BSP（L/U/庭院/开放矩形、非重复楼层），4 栋不同规律的中央走廊建筑（重复楼层、局部合并）。clean/missing × H0/H3/H5/I4，共 128 输入。全部是受控合成建筑，没有宣称公共真实建筑外部有效性。V5.1 R1 以及已知 BSP/历史建筑都是诊断数据。

所有均值先在建筑内聚合条件，再在建筑间平均。5000 次建筑配对 bootstrap，seed 6151；报告双侧 95% CI 与单侧 95% 界。Space/Wall/Adjacency 非劣界为 -0.01；zone heating/cooling NMAE 增量界为 +0.01。失败保留计划分母，结构失败 F1=0；参考侧无效空间另列缺失；能耗误差仅限成功配对，求解成功分母含全部计划失败。

EnergyPlus 沿用旧工程模型、天气、材料、时程及理想负荷，uniform/differential 两工况。新写入只用 `experiments/v6/energy_cache`，IDF/weather/engine 哈希精确匹配。计划 16 栋×3 输入×7 方法×2 工况=672，加 32 reference 和 36 预选消融，总 740 条；开发 smoke 单列，不并入正式成功分母。所有楼层空间通过同一 reference→zone overlap-volume crosswalk 比较能耗；它是守恒分配记账，不是把预测分区重新做物理模拟。峰值是逐时平均负荷。

## 7. 可复现入口

依次执行（均在服务器工作区 `.venv_v2/bin/python`）：

```text
scripts/v6/gate1.py
scripts/v6/prepare.py --workers 32
scripts/v6/learn.py --phase all --workers 36
scripts/v6/causal.py --workers 36
scripts/v6/semantic_learning.py --phase all --workers 32
scripts/v6/same_pool.py --workers 32
scripts/v6/mechanisms.py --interventions
scripts/v6/mechanisms.py --workers 32
scripts/v6/reference_audit.py
scripts/v6/frozen_protocol.py --workers 24
scripts/v6/validate.py --workers 48
scripts/v6/risk_replay.py --workers 48
scripts/v6/validate.py --selected --workers 48
scripts/v6/select_method.py
scripts/v6/audit_freeze.py
scripts/v6/data.py --workers 32
scripts/v6/run_matrix.py --suite independent --workers 48
scripts/v6/run_matrix.py --suite diagnostic --workers 32
scripts/v6/run_matrix.py --suite ablations --workers 32
scripts/v6/run_matrix.py --suite identifiability --workers 18
scripts/v6/energy_matrix.py --workers 24
scripts/v6/analyze.py
scripts/v6/qualitative.py
scripts/v6/write_report.py
```

冻结脚本故意拒绝覆盖既有冻结，也拒绝在生成测试后重新冻结。重现实验需使用保留的数据/配置或独立干净工作目录，不能删除现有产物伪装为新独立测试。

Python `3.10.12`；包版本：`{'numpy': '2.2.6', 'scipy': '1.15.3', 'shapely': '2.1.2', 'networkx': '3.4.2', 'rdflib': '7.6.0', 'scikit-learn': '1.7.2', 'pandas': '2.3.3', 'eppy': '0.5.69', 'pyshacl': '0.30.1'}`。详见 [冻结清单](../../configs/v6/method_freeze.json)、[逐案例结果与索引](../../results/v6/compact/)、[关键源代码](../../src/fur_v6/)。原始 RDF、几何、IDF、SQL、逐时输出与失败日志只保留服务器 `experiments/v6/`、`data/v6/`。
