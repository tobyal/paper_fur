# 运行、核验与原始证据定位

计算工作区为 `ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur`，本机仅为源码与交付镜像。基础分支和提交见 [协议](../../configs/final_consolidation/protocol.json)。本轮使用既有 `.venv_v2`、原始数据、冻结模型和历史实验；单独克隆本分支不包含这些大体量资产，不能在缺失输入时把失败当成方法结果。

本机通过 `scripts/remote.ps1` 调用以下命令。下载复用既有 17891 反向代理，不建立重复转发。环境版本、EnergyPlus 和气象 SHA256 见 [实际核验](../../results/final_consolidation/delivery_audit.json)。

```bash
# 默认执行核心；历史产物通过输入和模型一致性检查后复用。
.venv_v2/bin/python scripts/final_consolidation/run.py --stage core

# 扩展显式启用，既有已完成记录可恢复读取。
.venv_v2/bin/python scripts/final_consolidation/run.py --stage extensions --enable X1 X2 X3 X4 X5

# 针对本轮完整 C1–C5/X1–X5 交付的审计与报告。
# 此阶段需要上述全部实验产物，不是核心算法的依赖。
.venv_v2/bin/python scripts/final_consolidation/run.py --stage audit
```

各任务有独立日志及结果文件；驱动保留失败结果，不自动删除失败后重新计数。修复后需要重试时须先保存旧尝试并说明原因。本轮 04 的运行优化经过 [Cell 等价门控](../../results/final_consolidation/C5_runtime_equivalence.json) 和 [候选完整特征门控](../../results/final_consolidation/C5_candidate_runtime_equivalence.json)，各次尝试在服务器 `public/<key>/runtime_attempt_01.json`、`runtime_attempt_02.json`、`runtime_attempt_02.log` 及 `runtime_attempt_03.log` 中保留。原父级编排器在原任务中断后产生的缺失结果错误也保留，最终按完整预定清单重新汇总。

EnergyPlus 仅按实际 IDF、气象、引擎版本及文件哈希完全相同复用。成员数、首次执行成员数、唯一实际求解源及建筑数分别统计；成功状态必须有真实求解产物。每个唯一成功 SQL 核验空间逐时数量、年度累计、峰值和建筑总量。转换失败没有 SQL，不记为模拟执行失败。

[交付清单](../../results/final_consolidation/delivery_manifest.json) 保存文件 SHA256；[服务器目录索引](../../results/final_consolidation/server_inventory.json) 保存原始数据规模与定位。`C1_cases.json`、各研究 `*_energy_execution.json` 和修订审计保留输入、角色、文件路径及复用来源，能定位到逐案例原始几何、知识图、IDF、SQL 和逐时数据。交付清单不含上述原始文件。

本轮所有阈值和案例的冻结均为项目内、时间戳可追溯的执行协议，不称作外部注册研究。原历史评价数据此前已被接触。X2 从访问控制改为实际几何干预、A/B 证据关系纠正、X1 浮点等价核验和物理面积评价修正分别有独立记录，不追溯改写为初始设计。

最终代码快照散列仅表示交付时版本，不冒充全部代码在实验前已冻结。原 V4 和 Paper 冻结清单另外逐文件验证，原研究代码没有被本轮适配器覆盖。
