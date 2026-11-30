"""Publish an audited V5 entry while retaining all historical README sections."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import pandas as pd
from fur.io import load
if __name__=='__main__':
    summary=load(ROOT/'results/v5/summary.json');audit=load(ROOT/'results/v5/final_audit.json');assert audit['status']=='passed'
    overall=pd.read_csv(ROOT/'results/v5/tables/geometry_overall.csv');score=overall[(overall.cohort=='independent')&(overall.method=='RAEK-V5')].iloc[0].space_f1_building_macro
    pairs=pd.read_csv(ROOT/'results/v5/tables/paired_building_bootstrap.csv');delta=pairs[(pairs.cohort=='independent')&(pairs.baseline=='Full-V4')&(pairs.metric=='space_f1')].iloc[0]
    old=(ROOT/'README.md').read_text();historical='## V4 '+old.split('## V4 ',1)[1]
    text=f'''# Engineering Knowledge-Constrained DM–BIM–BEM · V1 / V2 / V3 / V4 / V5

## V5 可执行知识依赖图与拓扑引导恢复

RAEK-V5 按补充研究设计实现 RDFLib 权威知识图、类型化 AND-OR 反向搜索、约束分隔割集、观测支持的候选动态获取及失效传播。最终 BEM 的空间、边界、归属、配对和宿主关系从 RDF 提取。Graph-of-Skills 与 CoG 用作机制适配参考，未声称官方任务复现。

本轮完成 {audit['expected_reconstructions']:,} 条重建方法结果（状态 `{summary['reconstruction_statuses']}`）、{audit['shared_pool_records']} 条严格共同候选池/同墙控制，以及 {summary['energy_conditions']} 个真实能耗条件（状态 `{summary['energy_statuses']}`）。{len(audit['unique_sql_audits'])} 组唯一成功 SQL 通过全年小时数和守恒审计。12 栋独立 BSP 受控建筑在方法冻结后生成，原始历史测试不被当作新的泛化证据。

独立建筑的 RAEK Space F1 建筑宏平均为 {score:.5f}；相对 Full-V4 的配对差值 {delta.building_mean_delta:+.5f}，95% 建筑 bootstrap 区间 [{delta.ci_low:+.5f}, {delta.ci_high:+.5f}]。完整增益、退化、零增益和失败见报告，受控合成结果不能外推为真实建筑泛化。

- [V5 实验报告](reports/v5/EXPERIMENT_REPORT_V5.md) · [浏览器版](reports/v5/EXPERIMENT_REPORT_V5.html)
- [知识机制补充设计](references/v5/KNOWLEDGE_MECHANISM_ADDENDUM.md) · [实施与边界](references/v5/IMPLEMENTATION_PROTOCOL.md) · [来源核查](references/v5/SOURCE_AUDIT.md)
- [逐条件与紧凑统计](results/v5/tables/) · [最终审计](results/v5/final_audit.json) · [原始材料索引](results/v5/server_inventory.json)
- [实测图表](figures/v5/) · [冻结协议](configs/v5/frozen_protocol.json) · [七组实验映射](configs/v5/experiment_groups.json)
- [R1 图谱导出溯源修订](results/v5/provenance_revision.json) · [V4 标签重复修正](results/v5/v4_revision/)

研究分支为 `research/v5`。全楼图中的局部执行记录 ID 冲突通过独立的 R1 导出步骤修正，原始图、冻结推断代码和几何结果保留。全楼路径查询使用 `final_graph_provenance_r1`。在已准备历史数据与依赖的服务器上，有限重现入口为 `PYTHONPATH=src:third_party/moosas .venv_v2/bin/python scripts/v5/execute_frozen.py`；存在的成功或失败结果均保留并跳过，不能将缓存重跑解释为新测量。

原始观测、全部候选/图谱、IDF、SQL 和逐时输出只留在服务器。本机与 Git 同步关键源码、轻量配置、紧凑表、必要图和报告。

'''
    (ROOT/'README.md').write_text(text+historical,encoding='utf-8');print('README updated from audited V5 outcomes')
