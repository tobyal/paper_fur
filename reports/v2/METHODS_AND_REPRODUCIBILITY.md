# V2 方法边界与复现接口

V2 是多模块探索平台。V1 保留在原目录；V2 的公共接口、记录与缓存位于 `src/fur_v2`、`configs/v2`、`experiments/v2`、`results/v2`。所有推理入口只接收观测几何、上游状态与配置；评价程序在推理结束后加载真值。研究范围、数值结果及未完成的候选方法以 `EXPERIMENT_REPORT_V2.md` 和 `references/v2/method_registry.json` 为准。

## 环境与执行

主执行环境为 Ubuntu 22.04、Python 3.10、RTX A6000。几何与能耗使用 `.venv_v2`；官方学习模型使用 `.venv_dl_v2`。学习环境固定 PyTorch 2.1.0、CUDA 12.1 运行库、NumPy 1.26.4，避免旧 PyTorch 与 NumPy 2 的 ABI 冲突。MMCV 2.1.0 使用官方预编译 wheel。ULTRA 的稀疏算子使用本机 CUDA 12.4 编译器；模型推理使用 GPU 1。新机器若没有 GPU 1，应在方法参数中指定可用 GPU，并调整 ULTRA 的 `CUDA_VISIBLE_DEVICES`。

已有 V1 数据时：

```bash
bash scripts/v2/bootstrap.sh
bash scripts/v2/reproduce.sh
```

新克隆目录先运行 V1 的 `scripts/bootstrap.sh` 获取固定源码与公开数据，再运行 `.venv/bin/python scripts/inspect_data.py` 和 `.venv/bin/python scripts/prepare.py` 构建相同划分与缺陷输入，无须先重跑全部 V1 能耗实验。环境锁文件记录实际安装版本；其中的本机 editable 路径仅作审计，不应直接当作跨机器安装清单。

本次服务器通过已有 SSH 反向端口使用本机代理。Windows 中使用 `scripts/remote.ps1` 执行远程命令；它设置远程 HTTP/HTTPS 代理为 `127.0.0.1:17891`。不要建立重复转发。其他部署环境应自行设置可用代理，安装脚本不强制该端口。

## 单模块、单案例与批量

几何模块可直接接收 `.geo`，例如：

```bash
.venv_v2/bin/python scripts/v2/run_module.py \
  --module m2 --method exterior \
  --input data/corrupted/4205_4_24_34_118/missing_exterior_L3_S31/observed.geo \
  --output experiments/v2/manual/recovery.json
```

对 M4–M7 的替换可使用已保存 `pipeline.json` 中的完整状态；程序会读取其 `state`。例如将同一空间、边界和几何状态交给另一种 M4 关系方法：

```bash
.venv_v2/bin/python scripts/v2/run_module.py \
  --module m4 --method grc --params '{"tolerance":0.025}' \
  --input experiments/v2/manual_case/pipeline.json \
  --output experiments/v2/manual/grc.json
```

单案例通过包含 `m1`…`m7` 的 JSON 配置运行，`--stop-after` 决定输出截止模块。每个模块配置包含 `method` 和实际传入的 `params`。`configs/v2/pipelines.json` 保存本轮完整路线，批次 manifest 保存逐案例配置。

```bash
.venv_v2/bin/python scripts/v2/run_case.py \
  --input path/to/observed.geo --config path/to/one_pipeline.json \
  --output experiments/v2/manual_case --stop-after m4

.venv_v2/bin/python scripts/v2/run_matrix.py \
  --manifest configs/v2/full_pipeline.json --workers 4 --timeout 1200 --resume
```

`pipelines.json` 是多路线字典；单案例命令需要其中一个路线对象，不能把整个字典直接作为单路线配置。上面 `path/to` 为用户待替换路径。

## 数据契约与缓存

M1/M2 输出面片列表和修正/候选证据；M3 输出带高度的空间多边形；M4 输出邻接边、显式边界面片、配对关系和窗面宿主；M5 输出类型化 JSON 图及 RDF 验证记录；M6 输出 IDF；M7 输出真实仿真状态和原始结果位置。完整 `state` 保留上下文，供下游模块和单模块替换使用。模块 JSON 还包含 schema、参数、代码指纹、输入依赖指纹和首次计算时间。

模块缓存同时包含代码、输入和参数；EnergyPlus 缓存仅复用 IDF 字节、气象和引擎二进制均相同的结果。`fcntl` 锁避免同一阶段被并发重复写入。缓存命中与首次计算耗时分开保存。作业总耗时包括缓存等待和进程启动，不应直接用于算法速度排名。失败结果和进程日志保留；`--resume` 跳过已有结果，包括已记录的失败，故要重试失败应使用新的 phase/输出目录，或明确移走该失败记录并保留原始日志。

`configs/v2/frozen_protocol.json` 标识固定比较版本。开发阶段包含兼容性修复；历史比较与学习批次使用冻结版本。V1 测试结果先前已经用于研究诊断，本轮沿用该划分作探索性历史比较，不宣称新留出集上的泛化结论。

## 复现层级

- CAGE、PolyRoom 和 ULTRA 运行官方网络及公开权重。CAGE/PolyRoom 的训练损失与数据集导入在独立源码副本中移除，推理前向未替换为自拟预测。注意力使用上游 PyTorch 参考算子在 CUDA 上执行。PolyRoom 使用作者提供的 Mask2Former 权重初始化，并修复其均匀采样辅助函数中的 CPU/CUDA 混用。全部补丁与权重校验值保留。
- CAGE 检查点额外带有发布前向代码未使用的 `linesegs_embed` 参数。按官方非严格加载方式读取，但断言所有活跃网络参数都已加载，只允许这个已确认的额外头；不接受缺失活跃权重。
- Gestalt 方法是闭合/邻近启发式，KELSE 方法是墙线动态扩展及图剪枝适配。二者均不等价于论文完整扫描点云流程。
- 因子图使用二元墙变量、几何单项代价和高阶闭合因子进行真正的 min-sum 消息传递；不是原论文训练的 FGNN。
- `grc` 是空间索引与几何关系检查的自主实现，不是原论文 IFC/CAD GRC 工具。不同 M4 关系方法共享的投影边界构建器会明确标注。
- KG→IDF 保留 V1 的统一热工模板，但删除模板中的全部几何对象，最终边界、空间归属、双向配对和窗宿主来自 KG。缺失宿主或非互反配对会阻止导出，已通过干预测试。
- 归档 MOOSAS 在隔离副本中运行，仅适配 Linux 路径和本机 EnergyPlus 路径。当前 MOOSAS 原生导出为 26.1，归档版为 23.1；原生运行参数与统一热工模型分开评价。
- IFC 试验验证空间与二级边界的互通；尚未补齐 bim2sim 所需环境和完整工程信息，不能据此声称完成 bim2sim 转换。

## 指标与解释

空间匹配使用三维 IoU≥0.5 的 Hungarian 匹配。墙面精度以逐层墙线长度乘高度度量，使用 3 cm 平面容差。空间/邻接 F1 的失败惩罚均值将执行失败计为 0；其他指标仅在有对应输出时计算，失败数另列。模块表先在每栋建筑内部平均条件，再对建筑平均。

独立 KG 任务的目标关系、显式逆边及可直接编码目标邻接的配对边同时移除。ULTRA 不读取几何属性、原始宿主编号和目标标签。几何基线使用保留的参考空间几何，是条件上界，不应与图结构模型混为同等输入的信息量。随机注入的错误宿主/楼层关系通常几何差异较大，验证准确率不能推广到精细或对抗式错误。

EnergyPlus 使用全年 8760 小时输出。供暖、制冷为理想热需求，不是 HVAC 电耗。空间级结果同时报告一对一匹配和体积重叠 crosswalk，保留拆分、合并、未覆盖及未映射能量。crosswalk 是守恒分配的评价办法，不代表把预测空间拆开后重新做过物理仿真。峰值为逐时平均负荷峰值。
