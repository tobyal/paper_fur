"""Publish an audited V5 entry while retaining all historical README sections."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import pandas as pd
from fur.io import load
if __name__=='__main__':
    summary=load(ROOT/'results/v5/summary.json');audit=load(ROOT/'results/v5/final_audit.json');assert audit['status']=='passed' and audit['revision']=='R3'
    overall=pd.read_csv(ROOT/'results/v5/tables/geometry_overall.csv');score=overall[(overall.cohort=='independent')&(overall.method=='RAEK-V5')].iloc[0].space_f1_building_macro
    pairs=pd.read_csv(ROOT/'results/v5/tables/paired_building_bootstrap.csv');delta=pairs[(pairs.cohort=='independent')&(pairs.baseline=='Full-V4')&(pairs.metric=='space_f1')].iloc[0]
    energy=pd.read_csv(ROOT/'results/v5/tables/energy_cases.csv');independent_energy=energy[energy.cohort.eq('independent') & energy.method.eq('RAEK-V5')]
    old=(ROOT/'README.md').read_text();historical='## V4 '+old.split('## V4 ',1)[1]
    text=f'''# Engineering Knowledge-Constrained DM–BIM–BEM · V1 / V2 / V3 / V4 / V5

## V5 R3 可执行知识依赖图与拓扑引导恢复

RAEK-V5 按补充研究设计实现 RDFLib 权威知识图、类型化 AND-OR 反向搜索、约束分隔割集、观测支持的候选动态获取及失效传播。最终 BEM 的空间、边界、归属、配对和宿主关系从 RDF 提取。Graph-of-Skills 与 CoG 用作机制适配参考，未声称官方任务复现。

本轮完成 {audit['expected_reconstructions']:,} 条重建方法结果（状态 `{summary['reconstruction_statuses']}`）、{audit['shared_pool_records']} 条严格共同候选池/同墙控制，以及 {summary['energy_conditions']} 个真实能耗条件（状态 `{summary['energy_statuses']}`）。{len(audit['unique_sql_audits'])} 组唯一成功 SQL 通过全年小时数和守恒审计。12 栋 BSP 受控建筑在初始 R0 冻结后生成；R2 修正节点类型与执行 ID，R3 再修正浮点最小割的不一致分隔，均发生在检查部分独立结果之后，因此不能称为完全未触碰的盲测。模型、目标权重和预算未重调；R3 采用固定 1e-6 数值精度的整数容量及严格割集证书。

独立建筑的 RAEK Space F1 建筑宏平均为 {score:.5f}；相对 Full-V4 的配对差值 {delta.building_mean_delta:+.5f}，95% 建筑 bootstrap 区间 [{delta.ci_low:+.5f}, {delta.ci_high:+.5f}]。完整增益、退化、零增益和失败见报告，受控合成结果不能外推为真实建筑泛化。

新受控建筑的 RAEK 能耗条件中，成功 {int(independent_energy.status.eq('ok').sum())}/{len(independent_energy)}。成功条件不足时不能估计新建筑上的能耗改善；全部失败和实际 EnergyPlus 错误均保留，不能用历史成功样本替代这项工程兼容性结果。

- [V5 实验报告](reports/v5/EXPERIMENT_REPORT_V5.md) · [浏览器版](reports/v5/EXPERIMENT_REPORT_V5.html)
- [知识机制补充设计](references/v5/KNOWLEDGE_MECHANISM_ADDENDUM.md) · [实施与边界](references/v5/IMPLEMENTATION_PROTOCOL.md) · [来源核查](references/v5/SOURCE_AUDIT.md)
- [逐条件与紧凑统计](results/v5/tables/) · [最终审计](results/v5/final_audit.json) · [原始材料索引](results/v5/server_inventory.json)
- [实测图表](figures/v5/) · [R3 冻结协议](configs/v5/frozen_protocol_r3.json) · [初始冻结](configs/v5/frozen_protocol.json) · [七组实验映射](configs/v5/experiment_groups.json)
- [R3 修订检查](results/v5/revision_checks_r3.json) · [R2 修订检查](results/v5/revision_checks_r2.json) · [数值修订说明](references/v5/R3_NUMERICAL_REVISION.md) · [V4 标签重复修正](results/v5/v4_revision/)

研究分支为 `research/v5`。正式实现位于 `src/fur_v5_r3`，操作、输出知识和执行记录从注册起具有独立 ID，直接导出 `final_graph`。初始代码、图谱与失败记录保留在服务器，全部受影响方法重新执行。有限重现入口为 `PYTHONPATH=src:third_party/moosas .venv_v2/bin/python scripts/v5_r3/execute.py`；存在的成功或失败结果均保留并跳过，不能将缓存重跑解释为新测量。

原始观测、全部候选/图谱、IDF、SQL 和逐时输出只留在服务器。本机与 Git 同步关键源码、轻量配置、紧凑表、必要图和报告。能耗条件包含按完整 IDF/天气/引擎哈希复用的成功或明确 Fatal 拒绝记录，超时不复用；条件数不等于新引擎运行次数。

'''
    (ROOT/'README.md').write_text(text+historical,encoding='utf-8');print('README updated from audited V5 outcomes')
