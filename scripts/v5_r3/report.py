"""Generate the report only from completed measured tables and audited records."""
import sys,json,datetime,html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import pandas as pd
from fur.io import load,sha256,dump

def table(name,columns,filter_fn=None,limit=45):
    path=ROOT/'results/v5/tables'/f'{name}.csv'
    try:f=pd.read_csv(path)
    except pd.errors.EmptyDataError:return '本组无记录。'
    if filter_fn:f=f[filter_fn(f)]
    columns=[c for c in columns if c in f];f=f[columns].head(limit)
    if f.empty:return '本组无记录。'
    def cell(v):
        if pd.isna(v):return '—'
        if isinstance(v,float):return f'{v:.5f}'
        return str(v).replace('|','/')
    return '| '+' | '.join(columns)+' |\n| '+' | '.join('---' for _ in columns)+' |\n'+'\n'.join('| '+' | '.join(cell(x) for x in row)+' |' for row in f.itertuples(index=False,name=None))

def main():
    report=ROOT/'reports/v5';report.mkdir(parents=True,exist_ok=True);summary=load(ROOT/'results/v5/summary.json');audit=load(ROOT/'results/v5/final_audit.json');assert audit['status']=='passed' and audit['revision']=='R3'
    selection=load(ROOT/'results/v5/model_selection.json');freeze=load(ROOT/'configs/v5/frozen_protocol_r3.json');correction=load(ROOT/'results/v5/v4_revision/revision_audit.json');inventory=load(ROOT/'results/v5/independent_inventory.json');figures=load(ROOT/'figures/v5/figure_index.json')
    key_methods=['CCR-Full','V2-C','GeometryEvidence','GEKR-V3','Full-V4','Building-Routing','Local-Routing','Oracle-Routing','RAEK-V5','Without-Dependency','Without-Topology','Without-Refinement']
    geometry=pd.read_csv(ROOT/'results/v5/tables/geometry_overall.csv');pairs=pd.read_csv(ROOT/'results/v5/tables/paired_building_bootstrap.csv');coverage=pd.read_csv(ROOT/'results/v5/tables/candidate_coverage_cases.csv');transition=load(ROOT/'results/v5/revision_transition_r2.json')
    findings=[]
    for cohort,title in [('historical','历史建筑'),('independent','新受控建筑（R3 修订前已检查）')]:
        a=geometry[(geometry.cohort==cohort)&(geometry.method=='RAEK-V5')].iloc[0];b=geometry[(geometry.cohort==cohort)&(geometry.method=='Full-V4')].iloc[0]
        d=pairs[(pairs.cohort==cohort)&(pairs.baseline=='Full-V4')&(pairs.metric=='space_f1')].iloc[0]
        meaning='区间跨越零，不能据此确认平均提升' if d.ci_low<=0<=d.ci_high else '区间位于零上方' if d.ci_low>0 else '区间位于零下方，当前方法平均更差'
        gain=coverage[(coverage.cohort==cohort)&(coverage.method=='RAEK-V5')&(coverage.stage=='final')]
        findings.append(f"- {title}：RAEK Space F1 建筑宏平均 {a.space_f1_building_macro:.5f}，Full-V4 {b.space_f1_building_macro:.5f}；配对差值 {d.building_mean_delta:+.5f}，95% 区间 [{d.ci_low:+.5f}, {d.ci_high:+.5f}]（{meaning}）。{int((gain.exclusive_new_correct_area>1e-6).sum())}/{len(gain)} 个输入增加了真实缺失墙的覆盖面积。")
    independent_feedback=summary['raek_feedback_outcomes']['independent']
    findings.append(f"- 新受控建筑的 RAEK 实际反馈轮次中，{independent_feedback['improved']} 次改善、{independent_feedback['worsened']} 次退化、{independent_feedback['unchanged']} 次不变；这些轮次存在建筑内相关性，不能当作独立样本。候选获取确有发生，但不能以调用或新增候选次数代替最终任务收益。")
    energy_cases=pd.read_csv(ROOT/'results/v5/tables/energy_cases.csv');energy_notes=[]
    for method in ['Reference','Full-V4','Local-Routing','RAEK-V5']:
        rows=energy_cases[energy_cases.cohort.eq('independent') & energy_cases.method.eq(method)]
        energy_notes.append(f"{method} {int(rows.status.eq('ok').sum())}/{len(rows)}")
    findings.append('- 新受控建筑的真实能耗成功条件数：'+ '；'.join(energy_notes)+'。RAEK 没有成功条件时，无法估计其在新建筑上的能耗误差或相对改进；参考模型成功不代表预测模型已通过工程兼容性检验。')
    sections=[f'''# RAEK-V5 R3 实验报告

本报告记录已执行的计算、实际失败与实现边界。依据原始 V5 任务和后续知识机制补充设计，在 `research/v5` 上实施 RDFLib 权威知识图、AND-OR 反向搜索、NetworkX 约束分隔割集、候选动态获取和依赖失效重算。原始数据与完整运行产物保留在服务器 `/mnt/sda/ubuntu/lkx/papers/paper_fur`。

## 1. 执行范围与完成口径

- 重建结果：{summary['reconstruction_rows']} 条，状态分布 `{summary['reconstruction_statuses']}`。失败条件也保留在分母与逐案例表中。
- 建筑数量：`{summary['buildings_by_cohort']}`。历史建筑已参与前期研究，不是全新盲测。
- 新独立受控建筑：{len(inventory['buildings'])} 栋、{inventory['conditions']} 个观测条件；非重复 BSP 楼层、邻接房间合并、L/U/庭院/开放矩形轮廓。它们是合成受控数据，不是公开真实建筑。数据在初始 R0 方法冻结后生成，但 R3 实现修订发生在检查部分独立结果之后，不能将 R3 称为完全未触碰的盲测。
- 能耗条件：{summary['energy_conditions']}，状态分布 `{summary['energy_statuses']}`；成功运行中 {len(audit['unique_sql_audits'])} 组唯一 SQL 输出通过 8760 小时、引擎/天气/IDF 校验和能量守恒检查。
- 能耗执行阶段统计：`{summary['energy_stage_counts']}`；分别记录导出、EnergyPlus 和成功仿真后的比较失败。条件数包含按完全相同 IDF/天气/引擎 SHA-256 复用的成功仿真或明确 Fatal 拒绝结果（不复用超时），不能解释为同样数量的独立引擎运行。
- R3 中 {summary['energy_measurement_reuse_conditions']} 个条件明确复用已有测量，{summary['new_engine_invocations']} 次调用启动了新的引擎计算。复用不改变其成功/失败状态，实际来源路径及标志保存在能耗逐条件表中。
- R3 方法冻结 SHA-256：`{audit['freeze_sha256']}`，时间 `{freeze['created_utc']}`。初始冻结 SHA-256 为 `{audit['original_freeze_sha256']}`，时间 `{freeze['original_freeze_created_utc']}`。模型、预算和目标权重沿用初始选择；R3 新增固定 1e-6 精度的整数容量表示，没有按独立结果重新调优。
- 初始 R0 验证集选择：`{selection['selected']}`；详见 `results/v5/model_selection.json`。证据分类器继承冻结的 V4 Horizontal-Robust，恢复操作收益估计仅用开发集；R3 保持这组选型。

### 主要实测结果

{chr(10).join(findings)}
- 依赖干预改变执行序列 {summary['intervention_changed_execution']} 条，改变所选墙几何 {summary['intervention_changed_geometry']} 条，改变空间划分 {summary['intervention_changed_partition']} 条。执行路径变化和精度改善分别报告。
- RAEK 自身的逐轮反馈结果：`{summary['raek_feedback_outcomes']}`。反馈可退化或无变化，不以调用次数代替效果。

![实测汇总](../../figures/v5/measured_outcomes.png)

## 2. 实际实现与来源边界

正式 R3 核心文件位于 `src/fur_v5_r3`：`knowledge_graph.py`、`knowledge_state.py`、`dependency_reasoner.py`、`operation_registry.py`、`topology_separator.py`、`adaptive_recovery.py`、`knowledge_refinement.py`、`pipeline.py`。原 `src/fur_v5` 和初始冻结文件保留，正式指标重新运行，未混用初始 V5 方法结果。未改动的基线和路由结果可按 SHA-256 复用。详见 `references/v5/IMPLEMENTATION_PROTOCOL.md` 与 `SOURCE_AUDIT.md`。

RDF 保存知识状态与可执行关系；坐标保存在实体 ID 和几何版本引用的注册表中。候选几何与墙体存在断言分离，操作成功只表示获得候选证据。依赖图通过 requires/produces 决定可执行操作和替代分支；dependsOn/invalidates 驱动实际局部重算。最终空间、边界、归属、配对和宿主从最终 RDF 提取用于 BEM。

操作优先级采用 A×R×T/(C+ε)。当前 R 是按操作类别从开发集估计的 Beta 平滑成功率，成功定义为产生至少一个真墙覆盖比例不低于 0.9 的新候选；C 来自实测耗时归一化。它是操作级先验，尚未实现以完整局部信息状态为输入的条件收益模型。当前观测状态通过 A、目标影响通过 T 进入排序；候选真实性仍由冻结的证据分类器及联合选择处理。

分隔算法在原子单元对偶图上运行有界 s-t 最小割。可靠观测墙固定阻断；无几何依据辅助边不可割；有共线锚点的缺口形成知识目标，经恢复操作验证后才能进入候选池。割集只提供组合搜索移动和获取优先级，不直接奖励墙体存在；开放空间假设始终保留。恒零 auxiliary-cut 惩罚移除。

Graph-of-Skills 与 CoG 均属于机制适配，不是原论文完整复现。官方代码固定提交、论文摘要/方法与实现差异见来源核查。尤其不能将 CoG 官方补答函数等同于本项目几何失效传播。RDF 表达本身不被声称具有相对等价规则实现的独立算法增益。

## 3. V4 独立修正

V4 原始能耗条件 {correction['source_rows']} 个；重复仿真条件 {correction['duplicate_simulation_conditions']} 个。重复实验标签将记录展开为 {correction['expanded_rows_before']} 行；唯一标签展开为 {correction['expanded_rows_after']} 行。修正后的汇总与按建筑聚类配对 bootstrap 保存在 `results/v5/v4_revision`，不覆盖 V4。

候选覆盖拆分为空间域覆盖、域内缺失墙覆盖、全部缺失墙覆盖。全局分母包含当前域外缺失结构；无缺失墙的分母不填 1。正常建筑的新增墙误差、同墙 CCR/Cell 差异与拓扑关键候选均单独记录。

## 4. Experiment 1：信息状态诊断

直接证据标志与参考候选支持的对应是可观测线索代理检验，不是每条知识断言的绝对真值。知识缺口定位另按真实缺失墙区域与预测查询区域计算。候选/域不足与选择/划分不足由参考 Oracle 和实际 Space F1 区分；这些参考计算仅在评价模块使用。
''']
    sections.append(table('localization',['cohort','method','correct_storey_gap_flag','localized_recall'],lambda f:f.method.eq('RAEK-V5')))
    sections.append(table('diagnosis',['cohort','information','agreement','observed_flag','reference_candidate_support'],lambda f:f.method.eq('RAEK-V5') & f.cohort.isin(['historical','independent'])))
    sections.append(table('bottleneck',['cohort','rows','correct'],lambda f:f.method.eq('RAEK-V5')))
    sections.append('\n## 5. Experiment 2：依赖推理与受控干预\n\n统一操作库和预算上限，记录实际用量，不假定各方法墙钟耗时相等。Scheduler 四组保持相同空间算法与无反馈条件，分别比较直接选择、正向搜索、无优先级反向搜索与完整优先级反向搜索。\n')
    sections.append(table('geometry_overall',['cohort','method','space_f1','operation_count','seconds','failed'],lambda f:f.method.str.startswith('Scheduler-') & f.cohort.isin(['historical','independent'])))
    sections.append(f"\n依赖干预改变执行序列的记录 {summary['intervention_changed_execution']} 条，改变所选候选 ID 的记录 {summary['intervention_changed_selection']} 条。候选数量、Space F1 变化及未变化案例见表。ID 变化不是几何改善的充分条件。\n")
    sections.append(table('interventions',['cohort','condition','method','operation_sequence_changed','selected_geometry_changed','space_partition_changed','new_candidate_delta','space_f1_delta'],lambda f:f.cohort.isin(['historical','independent']),24))
    sections.append('\n## 6. Experiment 3：候选动态获取\n\n初始候选与新增候选均有来源、执行记录和独立参考标签。正确新增面积采用相对初始覆盖的增量；不以候选条数作为恢复成功。表中 exclusive_new_correct_area 是每个输入的最终减初始覆盖面积，在不同 stage 行中重复记录；false_candidate_area 是整个候选池的错误支持面积，不等于最终选中墙体的错误面积。Topology-Driven-Recovery 在首次空间/工程验证之前执行一次受支持分隔缺口获取，不进入失败反馈循环，因而可以和完整 RAEK 的后续失败回溯分开比较。全部候选路线在 CSV 中。\n')
    sections.append(table('candidate_coverage',['cohort','condition','stage','domain_coverage','within_domain_candidate_coverage','global_candidate_coverage','false_candidate_area','exclusive_new_correct_area','oracle_space_f1'],lambda f:f.method.eq('RAEK-V5') & f.cohort.isin(['historical','independent']) & f.stage.isin(['initial','final']),30))
    sections.append(table('geometry_strict_controls',['cohort','method','space_f1','new_candidates','missing_wall_recall','new_wall_precision','false_added_wall_area_m2'],lambda f:f.cohort.isin(['historical','independent']) & f.method.isin(['Independent-Selection','Adaptive-Operations','Dependency-Reasoning','Topology-Driven-Recovery','RAEK-V5'])))
    sections.append('\n## 7. Experiment 4：拓扑分隔与严格共同候选池\n\n初始池独立分类/联合搜索/分隔集合对照，以及最终 RAEK 池的三路对照，分别隔离候选获取与选择机制。同墙 CCR 使用完全一致的最终物理墙面，仅替换空间生成途径。完整逐案例结果见 `shared_pool_cases.csv`。\n')
    sections.append(table('shared_pool',['cohort','condition','method','space_f1','adjacency_f1','boundary_element_accuracy'],lambda f:f.cohort.isin(['historical','independent']),32))
    sections.append(table('critical_separator_recovery',['cohort','condition','rows','selected_complete','critical_candidates'],lambda f:f.cohort.isin(['historical','independent']) & f.method.eq('RAEK-V5')))
    sections.append(table('shared_pool_paired_building_bootstrap',['cohort','baseline','building_mean_delta','ci_low','ci_high','buildings'],lambda f:f.cohort.isin(['historical','independent'])))
    sections.append('\n## 8. Experiment 5：失败回溯\n\n实际触发、依赖路径、新操作、候选变更及反馈前后状态均保存在逐楼层 trace 中。汇总含所有方法与条件的实际反馈轮次；同一建筑可能贡献多条记录，不能当作独立建筑样本。\n')
    sections.append(f"\n反馈结果：`{summary['feedback_outcomes']}`。改善、退化和无变化均保留。\n")
    sections.append(table('feedback',['cohort','method','new_candidates','delta_space_f1','changed_selection'],lambda f:f.cohort.isin(['historical','independent']),24))
    sections.append(table('geometry_strict_controls',['cohort','method','rows','failed','space_f1_failure_as_zero','new_candidates','operation_count','feedback_rounds'],lambda f:f.cohort.isin(['historical','independent']) & f.method.isin(['Without-Refinement','Fixed-pool-Refinement','Repeated-Recovery','Without-Topology','RAEK-V5'])))
    sections.append('\n## 9. Experiment 6：完整方法与消融\n\n以下为建筑宏平均和失败按零计分的 Space F1；不可将历史版本均值当作新建筑泛化证据。Oracle Routing 仅供评价参照。\n')
    sections.append(table('geometry_overall',['cohort','method','rows','failed','space_f1_building_macro','space_f1_failure_as_zero','adjacency_f1_building_macro','wall_surface_f1_building_macro','false_added_wall_area_m2'],lambda f:f.cohort.isin(['historical','independent']) & f.method.isin(key_methods),30))
    sections.append('\n按建筑聚类的配对差值及 95% bootstrap 区间：\n')
    sections.append(table('paired_building_bootstrap',['cohort','baseline','metric','building_mean_delta','ci_low','ci_high','buildings'],lambda f:f.cohort.isin(['historical','independent']) & f.metric.eq('space_f1')))
    sections.append('\n## 10. Experiment 7：真实工程转换与性能\n\n统一/差异化工况沿用 EnergyPlus 23.1、同一天气、材料和 HVAC 模板。运行成功须由真实 SQL 与结束日志确认。预测与参考空间通过体积重叠交叉映射，报告建筑与空间级全年误差、逐时 RMSE 和峰值误差。所有指标及 paired bootstrap 在能耗表中，以下仅摘录主要全年误差。\n')
    sections.append(table('energy',['cohort','regime','variant','condition','method','rows','failed','heating_building_relative_error','cooling_building_relative_error','heating_crosswalk_annual_zone_nmae','cooling_crosswalk_annual_zone_nmae'],lambda f:f.method.isin(['Full-V4','RAEK-V5','Local-Routing']),36))
    sections.append(table('energy_paired_building_bootstrap',['cohort','regime','baseline','metric','buildings','building_mean_delta','ci_low','ci_high'],lambda f:f.baseline.eq('Full-V4'),16))
    sections.append('\n能耗差值只使用双方均成功且具有有效指标的配对条件，不能代表全部失败条件。少于两个有效配对建筑时不估计 bootstrap 区间；建筑数很少时按描述性结果解释。\n')
    sections.append('\n## 11. 实际定性图\n\n按新增正确覆盖面积选择示例，并额外覆盖独立建筑与实际反馈退化。它们是用于解释机制的极值案例，不代表总体分布；总体结论来自完整表和建筑聚类比较。\n')
    for f in figures:sections.append(f"\n案例 `{f['case']}`，分组 `{f['cohort']}`，楼层 {f['storey']}。整栋建筑 Space F1 为 {f['building_space_f1']:.5f}，新增正确缺失墙覆盖 {f['new_correct_wall_area_m2']:.4f} m²。黑色为观测/已接受围护，橙色为新增候选，绿色为所选结构，红色点线为待查询分隔缺口；参考面板只显示评价真值。\n\n![实际几何过程](../../figures/v5/{f['figure']})\n")
    sections.append('\n![实际执行依赖路径](../../figures/v5/executed_dependency_paths.png)\n')
    episode_path=ROOT/'figures/v5/refinement_episode.json'
    if episode_path.exists():
        episode=load(episode_path);m=episode['metrics']
        sections.append(f"\n实际反馈退化示例：`{episode['case']}`（{episode['cohort']}），楼层 {m['storey']}、第 {m['iteration']} 轮。新增 {episode['new_candidates']} 个候选后，楼层 Space F1 从 {m['before_space_f1']:.5f} 变为 {m['after_space_f1']:.5f}。该例按独立受控建筑中最负的单轮差值选取，是失败机制示例，不代表总体均值。图中反馈前后空间来自同一条实际 trace，参考几何仅用于评价。\n\n![实际反馈前后](../../figures/v5/refinement_episode.png)\n")
    sections.append(f'''\n## 12. 失败、限制与审计

重建失败和空空间/边界失败见 `results/v5/tables/failures.csv`；能耗失败见 `energy_cases.csv` 和服务器对应 `process.log`、`eplusout.err`。失败不会被替换为估计能耗。局部恢复采用楼层范围，整体工程组装仍重新检查跨层边界，不能声称实现了任意多边形区域级增量 BEM。

程序异常的堆栈与保留下来的逐层预算、未解决目标见 `results/v5/failure_audit.json`。这类异常单列为执行失败，不解释为正确完成但几何精度较低。`unresolved_goals` 统计所有当前不可用目标，包括失效的历史目标，不等于只有 Unresolved 枚举状态。

本轮反馈由空间几何、宿主与分隔缺口触发，没有把 EnergyPlus 数值几何拒绝再回传到重建控制器。极小退化面及配对面顶点不一致等失败作为工程兼容性结果保留，不能把 RDF/几何验证通过等同于全年仿真必然成功。真实错误摘录见 `results/v5/energy_failure_diagnosis.json`。

RDF 和具体几何实现中的实体状态、操作前置条件、预算、受支持缺口、最终 RDF 几何一致性、原版本文件哈希均经审计。原 V4 冻结文件 {audit['parent_frozen_files_unchanged']} 项保持不变。本次审核全部 V5 方法的 {len(audit['rdf_view_checks'])} 个完整几何视图；RAEK 主方法的实际失效更新统计为 `{audit['trace_counts']}`。

初始冻结版本暴露两个结构问题：各楼层执行记录的局部 ID 在全楼合并时碰撞；部分核心操作与输出知识使用同一节点。R1 只修正导出溯源。R2 从注册开始分开操作和知识节点，执行记录使用包含操作作用域的唯一 ID，按 logicalName 保持调度顺序；重复恢复对照补齐既定的下游重算预算预留，整体组装拒绝未绑定操作。初始 {transition['preserved_results']} 条记录仍在 `experiments/v5`；完整 R2 的 9062 条重建、560 条共同池对照、582 个能耗条件均保留在 `experiments/v5_r2`，其统计快照在 `reporting_snapshot`，不能把 R2 审计失败隐藏为通过。

R2 全量审计发现浮点最小割的数值不一致：已知独立建筑干预案例返回割值 13.3182232557，却在分隔边集合中包含容量 1e9 的无支持辅助边。该记录违反既定禁止边约束。R3 继承 R2 的类型修正，将容量按固定 1e-6 数值精度转为整数，在每次最小割之后严格检查返回割值等于割边容量之和，再拒绝含禁止边的方案。该数值精度没有通过测试集指标选择。已知失败案例和三项回归检查在 `revision_checks_r3.json`；所有受影响方法重新执行，完整 R2–R3 指标对照在 `revision_r2_r3_comparison.csv`。{audit['typed_graph_checks']} 个最终图通过操作/输出分离、唯一执行、整数割集证书、受支持缺口及 BEM 几何往返检查。

R2 和 R3 均为检查独立数据后的实现纠错，不是事前注册的完全盲测。没有重选证据分类器、操作收益先验、空间目标权重或预算。不能以纠错后的表现掩盖初始失败；三个阶段的冻结文件、修订检查和结果快照分别保留。R3 能耗按完全相同 IDF/天气/引擎哈希复用已实测成功或明确 Fatal 拒绝结果，不复用超时；条件数不是新启动 EnergyPlus 的次数，失败复用也不改变失败状态。

48 的操作预算按楼层计算，192 的空间搜索预算也按楼层计算；表中的操作与假设数量是建筑总和。`peak_rss_mb` 是案例进程累计内存高水位，不是各方法隔离峰值。历史基线混有原测量复用和缓存加载后重评价，两者成本不直接作为 V5 的速度比较。能耗 crosswalk 是按体积重叠分摊的统计映射，不能解释为对分割热区重新进行物理仿真；峰值为逐小时平均负荷峰值。能耗表的 runtime_seconds 是来源仿真的实测耗时；逐条件 seconds 包括本次导出、缓存读取及比较，不可混作新的引擎运行时间。

开发修订记录见 `IMPLEMENTATION_PROTOCOL.md`，调试失败保留在服务器，不混入正式评价。V5 `cell_view.py` 对精度归整后塌缩为空的单元作数值过滤；新数据基线共用该兼容适配，V3/V4 原代码未变。全部运行的有限搜索不保证全局最优；拓扑可分隔不证明真实存在墙体；新建筑为受控合成，真实建筑外部泛化尚未建立。

## 13. 复现与资源索引

环境与初始选择见 `configs/v5/frozen_protocol.json`；正式纠错版本见 `configs/v5/frozen_protocol_r3.json`。初始数据与开发入口仍在 `scripts/v5`。正式 R3 重现入口为 `scripts/v5_r3/execute.py`，依次执行独立的 `run_matrix.py`、`shared_pool.py`、`run_energy.py`、汇总、审计、图和报告。不得重跑选择覆盖冻结文件。

服务器原始目录：`data/v5/independent`；初始开发、确认与运行在 `experiments/v5`，正式修订运行在 `experiments/v5_r3`。每个 R3 输入下的 `level_*/initial`、`level_*/final`、`level_*/trace.json` 和 `final_graph` 保存完整 RDF、几何引用、操作路径、候选、分隔方案和反馈；R3 不依赖事后 ID 修补。目录体积和文件数见 `results/v5/server_inventory.json`；七组实验与具体方法的映射见 `configs/v5/experiment_groups.json`。Git/本地仅保存关键代码、配置、紧凑表、必要图与本报告，不复制原始几何、全部图谱或逐时 SQL。体积较大的 `operations_cases.csv`、`separator_groups_cases.csv`、`diagnosis_cases.csv` 仅保留在服务器 `results/v5/tables`；相应汇总表随报告交付，排除清单记录在 `key_files_manifest.json`。
''')
    text='\n\n'.join(section.strip() for section in sections)+'\n';(report/'EXPERIMENT_REPORT_V5.md').write_text(text,encoding='utf-8')
    import markdown
    (report/'EXPERIMENT_REPORT_V5.html').write_text('<!doctype html><meta charset="utf-8"><title>RAEK-V5 实验报告</title><style>body{max-width:1200px;margin:40px auto;font:16px/1.7 sans-serif;padding:20px}table{border-collapse:collapse;font-size:12px;display:block;overflow:auto}td,th{border:1px solid #ddd;padding:6px}img{max-width:100%}code{overflow-wrap:anywhere}</style>'+markdown.markdown(text,extensions=['tables','fenced_code']),encoding='utf-8')
    print(report/'EXPERIMENT_REPORT_V5.md')
if __name__=='__main__':main()
