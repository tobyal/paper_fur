# E6：公开建筑设计模型应用

先审计全部 15 个公开编号案例，再依据观测几何入域条件和面数复杂度分位预选 4 个案例。正式应用得到 4 / 8 个重建结果，以及 4 / 16 个真实 EnergyPlus 任务成功结果。这里评价工程链路、知识状态与可计算性，**不报告无独立真值的恢复准确率**。

## 来源与可核验程度

原作者论文将第三组编号数据归为真实建筑设计应用；本仓库数据来自 [TransformationTestingDataset v1](https://doi.org/10.6084/m9.figshare.30693461.v1)，原论文 [Table 6 与应用部分](https://arxiv.org/html/2601.16813v2)。本地来源核查使用归档论文正文 `references/paper_2601.16813v2.html` 和原始压缩包。15 个案例包含输入 `.geo`、SketchUp 设计文件及作者转换后的 `.geo`/拓扑 XML；原始文件哈希完整保留在审计中。

论文没有提供可独立核验的逐编号实物身份及真实空间测量。因此应称为**原作者公开的真实建筑设计应用数据**，不能宣称本轮完成实地测量校准。文中其他示范建筑名称不擅自对应到编号。作者转换 XML 和 out.geo 属于转换输出，不能作为独立准确率真值。

## 全部候选与事前选取

入选条件为可识别楼层、最多 8 个识别层、非水平/非竖直面比例 <5%、存在水平内部接缝。按合格案例面数排序选取四个分位，不查看 Paper-RAEK 结果。识别层数是当前水平标高检测输出，不必等于真实建筑楼层数；复杂平台可能使检测过分拆层。

| 编号 | 输入面数 | 识别层 | 观测楼面 m² | 合格 | 选中 | 原因 |
| --- | --- | --- | --- | --- | --- | --- |
| public_01 | 1776 | 6 | 18617.0500 | 是 | 否 | eligible; not selected by prespecified complexity quantiles |
| public_02 | 237 | 1 | 390.8000 | 是 | 是 | pre-outcome complexity quantiles over eligible public cases |
| public_03 | 3743 | 7 | 86030.8146 | 是 | 否 | eligible; not selected by prespecified complexity quantiles |
| public_04 | 1569 | 4 | 23206.0781 | 是 | 是 | pre-outcome complexity quantiles over eligible public cases |
| public_05 | 540 | 3 | 4773.2234 | 是 | 否 | eligible; not selected by prespecified complexity quantiles |
| public_06 | 1331 | 1 | 3339.0189 | 是 | 否 | eligible; not selected by prespecified complexity quantiles |
| public_07 | 1130 | 7 | 98682.0046 | 是 | 是 | pre-outcome complexity quantiles over eligible public cases |
| public_08 | 1398 | 5 | 185446.3060 | 是 | 否 | eligible; not selected by prespecified complexity quantiles |
| public_09 | 645 | 3 | 222392.9432 | 否 | 否 | basic horizontal-storey scope or oblique geometry or no observable indirect seams; no inference outcomes inspected |
| public_10 | 4018 | 7 | 57069.4172 | 是 | 是 | pre-outcome complexity quantiles over eligible public cases |
| public_11 | 477 | 5 | 22377.3921 | 是 | 否 | eligible; not selected by prespecified complexity quantiles |
| public_12 | 5109 | 88 | 397170.7743 | 否 | 否 | basic horizontal-storey scope or oblique geometry or no observable indirect seams; no inference outcomes inspected |
| public_13 | 4377 | 71 | 168479.8469 | 否 | 否 | basic horizontal-storey scope or oblique geometry or no observable indirect seams; no inference outcomes inspected |
| public_14 | 5721 | 56 | 151713.7738 | 否 | 否 | basic horizontal-storey scope or oblique geometry or no observable indirect seams; no inference outcomes inspected |
| public_15 | 1179 | 0 | 0 | 否 | 否 | basic horizontal-storey scope or oblique geometry or no observable indirect seams; no inference outcomes inspected |


源文件 `data/raw/extracted/<编号>/__temp/` 留在服务器。选择清单及原始审计哈希见 [configs/paper_validation/public_case_selection.json](../../configs/paper_validation/public_case_selection.json)、[results/paper_validation/compact/public_case_audit.json](../../results/paper_validation/compact/public_case_audit.json)。

## 实际运行

每个预选案例同时运行原观测和事前规则生成的局部内部墙删除条件（固定种子 9251）。保持现有水平分片；这是一种应用压力测试，没有将原设计的作者输出提升为真值。每结果检查规范共享界面、语义、几何及实际求解。

| 案例 | 输入 | 状态 | 观测域 | 工程空间 | 目标 | 验收目标 | 新增候选 | 语义 | 几何 | 求解成功/2 | 错误 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| public_02 | original | ok | ['A'] | 30 | 78 | 0 | 12 | 是 | 是 | 2 |  |
| public_02 | controlled_missing | ok | ['A'] | 22 | 80 | 6 | 55 | 是 | 是 | 2 |  |
| public_07 | original | failed | [] | NA | NA | NA | NA | NA | NA | 0 | IndexError('index 0 is out of bounds for axis 0 with size 0') |
| public_07 | controlled_missing | failed | [] | NA | NA | NA | NA | NA | NA | 0 | IndexError('index 0 is out of bounds for axis 0 with size 0') |
| public_04 | original | failed | [] | NA | NA | NA | NA | NA | NA | 0 | IndexError('index 0 is out of bounds for axis 0 with size 0') |
| public_04 | controlled_missing | failed | [] | NA | NA | NA | NA | NA | NA | 0 | IndexError('index 0 is out of bounds for axis 0 with size 0') |
| public_10 | original | ok | ['A'] | 331 | 2026 | 1 | 172 | 是 | 是 | 0 |  |
| public_10 | controlled_missing | ok | ['A'] | 310 | 2009 | 4 | 210 | 是 | 是 | 0 |  |


目标验收表示当前证据/结构规则完成，不代表目标必然对应真实墙。实际工程实体、知识来源、空间边界及求解日志分别存于服务器 `experiments/paper_validation/public/`、`engineering_models/`、`energy/`。语义、几何可计算和 EnergyPlus 成功也不证明工程参数已经校准。

以下逐案例抽取存储顺序中的首个已验收目标和首个未解决目标，展示实际知识痕迹；没有参考真值参与选择。每个目标最多展开四个候选，证据来源数量仅对应展示部分，不能解释为全楼证据总量。楼层为从 0 开始的内部索引。

| 案例 | 条件 | 目标 ID | 楼层 | 验收 | 全部候选 | 展示候选 | 适用正支持族 | 展示来源数 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| public_02 | original | goal:2af0900ddd18f711f316 | 0 | 否 | 1 | 1 | ['connection', 'horizontal'] | 5 |
| public_02 | controlled_missing | goal:2deb31cb44bb27e2ebe5 | 0 | 是 | 2 | 2 | ['connection', 'horizontal'] | 7 |
| public_02 | controlled_missing | goal:2af0900ddd18f711f316 | 0 | 否 | 1 | 1 | ['connection', 'horizontal'] | 5 |
| public_10 | original | goal:7a02f5f90e5de1394fd1 | 1 | 是 | 2 | 2 | ['cross', 'horizontal'] | 16 |
| public_10 | original | goal:d5aad85464773b33a34c | 0 | 否 | 2 | 2 | ['connection', 'cross', 'horizontal'] | 8 |
| public_10 | controlled_missing | goal:83c506d7cf87c98c0fc5 | 1 | 是 | 2 | 2 | ['cross', 'horizontal'] | 12 |
| public_10 | controlled_missing | goal:d5aad85464773b33a34c | 0 | 否 | 2 | 2 | ['connection', 'cross', 'horizontal'] | 8 |


候选坐标、冻结概率、支持向量、WallAssertion 当前状态、EvidenceAssertion、原始观测关联及失败条件保存在 [results/paper_validation/compact/public_knowledge_traces.json](../../results/paper_validation/compact/public_knowledge_traces.json)。痕迹对应实际观测到工程模型的执行结果；来源完整性另由全部工程边界审计，不以几个展示目标代替全量检查。

public_04 与 public_07 的原观测和局部删除条件均在继承的 `fur_v5_1/candidates.py:collect` 中遇到空 LineString 坐标索引错误，没有生成工程模型。因此对应 8 项热工任务为转换失败，未调用 EnergyPlus；后续缺失 audit.json 的 FileNotFoundError 是上游失败的结果。没有在看见结果后替换预选案例或修改旧候选内核。public_10 的重建执行使用原始查询并行与精确缓存，详见 [方法与修订](METHOD_INTEGRATION.md)。

热工阶段的实际失败逐项如下，转换失败与求解器失败分别列出：

| 案例 | 条件 | 工况 | 任务状态 | 求解状态 | 原始错误 |
| --- | --- | --- | --- | --- | --- |
| public_07 | original | uniform | conversion_failed | not_run | FileNotFoundError(2, 'No such file or directory') |
| public_07 | original | differential | conversion_failed | not_run | FileNotFoundError(2, 'No such file or directory') |
| public_07 | controlled_missing | uniform | conversion_failed | not_run | FileNotFoundError(2, 'No such file or directory') |
| public_07 | controlled_missing | differential | conversion_failed | not_run | FileNotFoundError(2, 'No such file or directory') |
| public_04 | original | uniform | conversion_failed | not_run | FileNotFoundError(2, 'No such file or directory') |
| public_04 | original | differential | conversion_failed | not_run | FileNotFoundError(2, 'No such file or directory') |
| public_04 | controlled_missing | uniform | conversion_failed | not_run | FileNotFoundError(2, 'No such file or directory') |
| public_04 | controlled_missing | differential | conversion_failed | not_run | FileNotFoundError(2, 'No such file or directory') |
| public_10 | original | uniform | conversion_failed | not_run | BadEPFieldError('unknown field Vertex_5_Xcoordinate') |
| public_10 | original | differential | conversion_failed | not_run | BadEPFieldError('unknown field Vertex_5_Xcoordinate') |
| public_10 | controlled_missing | uniform | conversion_failed | not_run | BadEPFieldError('unknown field Vertex_5_Xcoordinate') |
| public_10 | controlled_missing | differential | conversion_failed | not_run | BadEPFieldError('unknown field Vertex_5_Xcoordinate') |


public_10 原始模型虽通过内部语义/几何检查，两种工况均在 IDF 导出时出现 `BadEPFieldError: unknown field Vertex_5_Xcoordinate`。实际调用链为 `fur_v3.simulation.export` → `fur_v2.m6_transformation.export_kg` → 旧热工模板 `fur.simulation.export_idf` → `_set_vertices`；在向 `FenestrationSurface:Detailed` 写第五个顶点时被当前 Eppy/IDD 对象拒绝，尚未调用 EnergyPlus。保存的原始工程状态包含 26 个六顶点窗（其余 1,665 个为四顶点），各成功工程模型的完整窗顶点计数见上述知识痕迹文件。该错误表明当前内部几何检查未覆盖热工模板的多顶点开口兼容性；本轮保留冻结导出器和失败，没有事后修复后替换正式结果。

对保存状态的事后共线性检查显示，这 26 个六顶点窗均只有 4 个非共线拐点，存在冗余共线顶点。这提示表示层兼容性问题，不能仅凭顶点个数将其称为六个有效转角的复杂窗；检查定义和计数保存在知识痕迹文件中。该诊断没有改写几何或导出结果，也没有验证某种修复之后的 EnergyPlus 成功率。

对应仓库入口：[候选收集与空线坐标访问](../../src/fur_v5_1/candidates.py)、[KG 导出调用旧模板的路径](../../src/fur_v2/m6_transformation/__init__.py)、[窗对象和顶点写入](../../src/fur/simulation.py)。完整异常栈保存在 [results/paper_validation/compact/energy_execution.json](../../results/paper_validation/compact/energy_execution.json)。

预选最小/最大复杂度案例的实际图：[public_02](../../figures/paper_validation/public_public_02.png)、[public_10](../../figures/paper_validation/public_public_10.png)。图选择规则在推断前由复杂度分位确定，没有只展示成功案例。详细求解热需求、来源目录和错误见 [results/paper_validation/compact/energy_execution.csv](../../results/paper_validation/compact/energy_execution.csv)。

这些应用支持链路兼容性与可追溯性，尚不能支持真实建筑准确率或外部泛化。其他 11 个公开案例的未选原因完整保留，没有将未运行案例计为成功或失败。
