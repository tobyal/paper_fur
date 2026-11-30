# V4 方法与复现

主计算目录：`ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur`。Git 分支 `research/v4` 继承 `30075f71d9c5b98a56723bfaf7dfb8368bd036fe`。本机仅交付源码与紧凑产物；原始数据和仿真仍在服务器。V1、V2、V3 既有结果和推断实现保持原样。

## 环境与输入

使用既有 `.venv_v2`、MOOSAS 固定上游、EnergyPlus 23.1 及原北京气象文件。精确 Python/包版本见 `results/v4/server_inventory.json`，原软件来源沿用 `references/v3/SOURCE_AUDIT.md`。下载通过已存在的本机反向代理 `127.0.0.1:17891`；不要另启重复反向转发。

```bash
cd /mnt/sda/ubuntu/lkx/papers/paper_fur
export PYTHONPATH=src:third_party/moosas
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
export http_proxy=http://127.0.0.1:17891 https_proxy=http://127.0.0.1:17891
```

Windows 使用 `scripts/remote.ps1 -Command '...'`。全新克隆须先恢复 V1 固定数据、建筑清单/划分/参考及 V3 缺陷、预处理和参考仿真；Git 内不包含这些大文件。`configs/v4/inputs.json` 的每条路径均指向服务器原始材料。训练与评价数据不输入 `src/fur_v4` 重建模块，评价专用的 `recoverability.py` 独立读取真值。

## 本轮执行顺序

以下是本轮实际阶段，不是要求在已冻结工作区再次覆盖模型。冻结之后直接复用配置；若要重新训练或修改协议，在独立研究分支/实验根目录记录科学修订，保留当前散列与结果。

1. `prepare.py --generate --phase pilot`，两栋开发建筑做 H0—H3 小试；`pilot.py` 检查实际候选覆盖与空间行为。
2. `prepare.py --phase development --workers 12`，生成全部开发/验证观测；`train.py` 拟合证据模型；`develop.py` 做 96 个开发/验证条件的推理权重选择；`exterior_trials.py --phase development` 做外部策略选择。
3. `prepare.py --phase historical --workers 12`，只构造观测输入；`checks.py` 核验隔离、散列与机制；`run_energy.py --plan-only --plan` 固定能耗计划；`freeze.py` 在历史推断前冻结 71 个文件。
4. `run_matrix.py --phase all --workers 12 --timeout 2400` 执行 664 条正式输入；`run_energy.py --workers 8` 并行等待相应几何再执行主能耗计划。
5. `exterior_trials.py --phase historical` 完成历史外部对照；`normalization_diagnostic.py` 检查 H3/H0 的 M1 垂直坐标；`hypotheses.py` 按固定规则提取竞争分区，随后 `run_energy.py --hypotheses --workers 4` 做真实全年模拟。
6. `finalize.py` 等待有限批次结束，按序执行 summarize、uncertainty、audit、figures、report；人工复核结果表及真实几何图，再 `package_delivery.py` 生成关键文件归档。

若仅修正报告展示，可在前置结果、审计和图均完整后运行 `finalize.py --from-step report`，复用已经通过的审计。`finalization.json` 记录恢复步骤；原执行日志保留。

完整矩阵和能耗 runner 会复用已保存条件，包括明确的失败结果。若进程异常尚未生成条件完成状态，修复操作问题后可继续；不得无记录覆盖科学失败。正式方法源文件和模型散列变化会使 worker 拒绝继续。分析脚本可修正统计/展示问题，但不能改变被冻结的模型和实际推断。

正式执行中根据服务器空闲 CPU 增加了 `--phase all_reverse --workers 16` 的反向有限队列，以及 `--phase all_middle --workers 16` 的中部起始有限队列，最多 44 个矩阵 worker（服务器 144 个逻辑 CPU）。每条件使用文件互斥锁并在锁内再次检查完成状态，三个队列共同消费相同 664 个条件，不重复推断；原始 12 worker 已在运行的首批条件与新增队列起点互不重叠。此调度变化不涉及冻结模型或科学参数。

备选假设的 10 次仿真结束后，对主能耗队列尾部增加 `run_energy.py --reverse --workers 6`。每个能耗条件同样用文件互斥锁，已存在失败和成功结果均复用；不同条件的相同 IDF 再由仿真缓存锁保护。此时最多 14 个主模拟 worker，原有 8 个前向 worker 与新增队列起点互不重叠。

## 方法和评价含义

- H1/H2 是正/负水平法向分组代理；H3 合并全部共面水平分片并保留洞/覆盖。H4/H5/I2/I4 还改变几何缺损，需与表达干预分开解释。
- 所有候选仅来自当前观测；真值≥90%/≤10% 重合标签用于模型拟合和评价，部分重合候选排除并记数。真值 Oracle 是评价限定候选池的参照，不进入推断。
- Classifier-Cell 与 GEKR 共享候选、概率和原子空间单元；几何证据+CCR 与 GEKR 的差别不全是知识约束。
- `GEKR-V4` 使用共同原始预处理池；`Full-V4` 额外采用验证选出的 EvidenceAware 外部策略。选定新增惩罚均为零，GEKR-V4 等价于 GEKR-Adapted。完整 V4 的改进不能冒称为新增约束的独立提升。
- 约束项消融固定已遍历假设，反馈控制固定同一反馈可选池与相同近似并列规则。保留全部原始分数与实际选择变化，包括恒零项和恶化案例。
- 按同一条件先取每栋建筑均值，再作建筑宏平均；另保存全部条件均值。不同信息条件的总体组成不同，纯信息比较应限定相同缺陷子集。bootstrap 在建筑层重采样 2,000 次、种子 41，保留同楼全部条件的相关性。
- 置信度表采用面积 Brier/ECE、0.1 分箱、阈值 PR 及风险覆盖；规则分数未校准。top-six 不同空间分区的目标差不具有 kWh 单位，best-visited 分层真值评分仅是诊断上界。
- 全年模拟使用冻结 V3 的同一知识→边界→IDF 导出；记录实际 EnergyPlus SQL、错误、输入/IDF 散列，保存 8760 小时结果。一对一空间匹配与几何 crosswalk 并行评价，核验总量守恒。热需求不是实测能耗或 HVAC 电耗。
- 参考模型仅用于评价和预设运行区域分配，不传入重建。对比方法拥有不同成功率时，重点使用共同成功条件的配对统计；失败不得当作零误差。
- 不对缓存/共享服务器运行时间作速度优越性结论，进程峰值内存是累计高水位。

## 输出与重建入口

`results/v4/tables/` 保存逐条件与汇总 CSV、紧凑 JSON。`results/v4/final_audit.json` 对完整性、冻结文件、几何、SQL/8760 小时与映射守恒给出核验结果。`results/v4/failures.json` 保存科学失败的上下文；成功审计不代表零算法失败。

服务器 `experiments/v4/matrix/<input>/Full-V4/` 包含 `inference.json`、最终 `reconstruction.geo`、`engineering_knowledge.json`、`knowledge.ttl`、`knowledge_provenance.json` 和 `information_to_engineering.json`。每个能耗条件保存 `model.idf`、实体映射、实际源几何散列及仿真缓存位置。`results/v4/server_inventory.json` 给出全部原始目录。

必要定性图使用实际几何和预先说明的选例规则，记录于 `figures/v4/manifest.json`；论文框架图和最终定量绘图按用户要求留到论文组织阶段。
