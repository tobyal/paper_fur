#!/usr/bin/env python3
"""Chinese experimental report generated from finalized, audited measurements."""
import sys,json,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import numpy as np,pandas as pd
from fur.io import load,dump

MAIN=['CCR-Full','Geometry','Ours-V1','V2-C','V2-F','GeometryEvidence','GEKR']
ABL=['GeometryEvidence','GeometryCell','GeometryRelations','NoPreservation','NoFeedback','GEKR']

def table(frame,columns=None,digits=4):
    if columns is not None:frame=frame[[c for c in columns if c in frame]]
    def fmt(v):
        if v is None or (isinstance(v,(float,np.floating)) and np.isnan(v)):return 'NA'
        if isinstance(v,(float,np.floating)):return f'{v:.{digits}f}'
        return str(v).replace('|','/')
    if frame.empty:return '无可用结果。'
    return '| '+' | '.join(frame.columns)+' |\n| '+' | '.join(['---']*len(frame.columns))+' |\n'+'\n'.join('| '+' | '.join(fmt(v) for v in row)+' |' for row in frame.itertuples(index=False,name=None))

def means(frame,methods,metrics):
    out=[]
    for method in methods:
        g=frame[frame.method==method]
        if not len(g):continue
        row={'method':method,'n':len(g),'buildings':g.case_id.nunique()}
        if 'status' in g:row['ok']=int((g.status=='ok').sum())
        for m in metrics:
            if m in g:row[m]=float(g[m].mean())
        out.append(row)
    return pd.DataFrame(out)

def main():
    tables=ROOT/'results/v3/tables';f=pd.read_csv(tables/'case_metrics.csv');test=f[f.split=='test'];core=f[f.method.isin(MAIN)]
    energy=pd.read_csv(tables/'energy_cases.csv');model=load(ROOT/'configs/v3/evidence_model.json');frozen=load(ROOT/'configs/v3/frozen_protocol.json');summary=load(ROOT/'results/v3/summary.json')
    audit=load(ROOT/'results/v3/final_audit.json');ga=load(ROOT/'results/v3/geometry_audit.json');sa=load(ROOT/'results/v3/sql_audit.json');protocol=load(ROOT/'configs/v3/protocol.json')
    assert all(a['passed'] for a in audit),'Report requires a passing final completeness/provenance audit'
    full=means(test,MAIN,['space_f1','wall_surface_f1','area_relative_error','volume_relative_error'])
    values={r['method']:r for r in full.to_dict('records')};gtest=test[test.method=='GEKR'];clean=gtest[gtest.variant=='clean'];clean_false=int((clean.false_added_wall_area_m2>.03).sum())
    changed=[r for r in ga if r.get('feedback_changes')];changed_levels=sum(len(r.get('feedback_changes',[])) for r in ga)
    text=[]
    def add(s):text.append(s.strip())
    add(f'''# GEKR-V3 实验报告

本报告记录服务器上实际执行的 V3 增量实验。基于 `research/v2` 的 `{protocol['parent_commit']}`，新分支为 `research/v3`。推断冻结 SHA256：`{frozen['v3_sha256']}`。冻结时间（UTC）：{frozen['time_utc']}。

## 1. 结果概览与结论范围

完成 {summary['conditions_with_results']} 个核心输入条件、{summary['geometry_results']} 条几何／空间方法结果；状态为 {summary['geometry_status']}。候选选择实验与上述几何结果单独计数。完成 {summary['energy_conditions']} 个仿真／参考条件，状态为 {summary['energy_status']}；底层对应 {len(sa)} 个经 SQL 核查的独立成功运行目录。主几何矩阵的 ok 表示重建与显式边界流程完成，不表示每个输入都做了 IDF 导出或全年仿真；后两者的成功率只在固定能耗子集上报告。

历史核心测试集 GEKR 的平均空间 F1 为 **{values['GEKR']['space_f1']:.4f}**；相同输入下 Ours-V1 为 {values['Ours-V1']['space_f1']:.4f}，V2-C 为 {values['V2-C']['space_f1']:.4f}，V2-F 为 {values['V2-F']['space_f1']:.4f}。GEKR 的平均墙体面积 F1 为 {values['GEKR']['wall_surface_f1']:.4f}，平均面积相对误差为 {values['GEKR']['area_relative_error']:.4%}。

仅使用候选证据分类器后接 CCR 的 GeometryEvidence 已达到 {values['GeometryEvidence']['space_f1']:.4f}，GEKR 相对它的平均空间 F1 差为 {values['GEKR']['space_f1']-values['GeometryEvidence']['space_f1']:.6f}。完整流程相对旧版本的差异不能全部归因为工程约束或反馈。

这些数值是既有数据上的探索性历史比较。V1/V2 已经分析过同一测试建筑，本报告不宣称新的盲测泛化结论。水平面分片在墙体破坏后仍保留，是本数据集的重要几何证据；不能把当前结果直接外推到水平面也缺损或没有房间分片的扫描数据。表中 n 指任务数；存在 NA 的指标只对其有效条件求均值，精确有效分母另见汇总 CSV 的 `_n` 字段。

工程反馈在 {len(changed)} 个条件、{changed_levels} 个楼层实际改变了选择。其余条件未改变时按无增益报告。历史 clean 输入中，有 {clean_false}/{len(clean)} 个条件出现超过 0.03 m² 的误增墙体；结构保持并未消除全部退化。

![GEKR pipeline](../../figures/v3/01_pipeline.png)

## 2. 数据、训练及可复现性

72 个去重建筑的原始划分保持为 44 个开发、13 个验证、15 个历史测试。主实验使用 24 个核心建筑（6/6/12），共 447 个已存在输入：24 个 clean、423 个可用缺陷条件。不存在的内墙破坏情形保留为不适用，未伪造样本。分类器使用全部 57 个开发／验证建筑的六类条件，共 342 个训练／验证输入；与核心输入去重后，服务器共保存 717 个 V3 准备产物。三个非核心历史测试建筑只保留原始库存，不纳入本次正式候选与主几何矩阵。

逻辑回归使用 {model['training_rows']} 条开发候选和 {model['validation_rows']} 条验证候选，排除部分覆盖标签 {model['excluded_partial_labels']} 条。模型选择 C={model['selected_C']}、分类阈值={model['threshold']}。验证集按建筑等权、候选墙面积加权的 precision/recall/F1 分别为 {model['selected_validation']['precision']:.4f}/{model['selected_validation']['recall']:.4f}/{model['selected_validation']['f1']:.4f}，Brier 为 {model['selected_validation']['brier']:.6f}。这组数值属于候选分类，不是建筑重建精度。

推断代码只接受观测几何衍生的候选与初始空间。完整几何、原始 IDF 房间和缺陷标签仅用于数据生成、训练标签、评价及参考模型。模型均值、标准差、系数、全部验证试验和建筑划分保存在 `configs/v3/evidence_model.json`。原 V1/V2 源码校验保持 `{frozen['v2_sha256']}`。

## 3. 确定的方法实现

GEKR 将候选可信度、候选墙选择与原子单元归属连接起来。固定几何包括吸附后的观测墙及由观测水平面轮廓恢复的外部围护。内部候选先保持高覆盖，再由逻辑回归证据、空间闭合／细长区域惩罚、非分隔墙惩罚、原有空间保持及后续几何宿主检查共同评分。

原子单元由有限墙线及辅助延长线形成。选中墙体阻断邻接，其余单元合并；辅助线不会自动变成推断墙。小问题穷举，较大问题按冻结的束宽、轮次和每楼层预算搜索。记录了访问过的竞争假设、所有目标项、第一次选择、反馈后选择和不确定性。该方法采用有界离散搜索，并不保证全局最优。

工程图谱显式保存 CandidateWall、ObservedWall、InferredWall、AtomicCell、Space、Boundary、Opening、Evidence、SpatialHypothesis，以及证据、归属、分隔、宿主、构件对应和假设冲突关系。共享边界由 bounds/pairedWith 与空间邻接共同表示。最后的空间边界同时用于拓扑评价和 KG→IDF 导出。模型、目标函数、标签口径和运行程序的完整定义见 [方法与复现说明](METHODS_AND_REPRODUCIBILITY.md)。

![Candidates and atomic cells](../../figures/v3/02_candidate_cells.png)

![Actual hypothesis scores](../../figures/v3/03_hypothesis_scores.png)

## 4. Experiment 1：候选池覆盖与错误候选

V1_horizontal 是 V1 水平面机制产生的内部候选在共同节点化后的集合；V3_all 加入延伸、邻层、开口和 CCR 来源。来源可重叠，不能把来源行相加。候选覆盖分母为完整墙线减去归一化观测支持，并剔除观测占地轮廓附近的部分；没有剩余缺失墙时记为 NA。false_candidate_area 包括池中所有不受完整几何支持的候选，不等于最终输出的误增墙。
''')
    pool=pd.read_csv(tables/'candidate_pools.csv');add(table(pool[(pool.split=='test')&pool.pool.isin(['V1_horizontal','V3_all'])],['pool','conditions','buildings','candidates','candidate_coverage','candidate_coverage_n','false_candidate_area_m2']))
    add('历史测试集按候选来源分解：\n\n'+table(pool[(pool.split=='test')&~pool.pool.isin(['V1_horizontal','V3_all'])],['pool','conditions','candidates','candidate_coverage','false_candidate_area_m2']))
    selection=pd.read_csv(tables/'candidate_selection_cases.csv');seltest=selection[selection.split=='test']
    add('评价专用 Oracle 只按完整墙几何选择共同池中的候选。它不补造池外墙，也不是空间全局最优解；Oracle 的空间指标在下一表保留，以分离候选覆盖与选择算法的限制。')
    add('''## 5. Experiment 2：相同候选池上的选择方法

以下 Static、MILP、FactorGraph、Classifier、GEKR 和 Oracle 使用同一候选池。MILP 和因子图是原项目机制在共同池／闭合组上的适配，不能标成文献完整官方复现。墙精度含固定围护；误增面积与新墙精度单列，防止大量原有墙掩盖选择错误。''')
    add(table(means(seltest,['Static','MILP','FactorGraph','Classifier','GEKR','Oracle'],['wall_precision','wall_recall','wall_surface_f1','new_wall_precision','false_added_wall_area_m2','space_f1']),digits=4))
    add('不确定性及可靠度结果基于核心矩阵，建筑与条件范围不同于前述 13 个验证建筑的选参数据；两组 Brier 不应直接混为同一个估计：\n\n'+table(pd.read_csv(tables/'uncertainty.csv'))+'\n\n![Reliability](../../figures/v3/09_calibration.png)')
    coef=pd.read_csv(tables/'evidence_coefficients.csv');coef=coef.iloc[np.argsort(-np.abs(coef.coefficient_standardized.to_numpy()))]
    add('标准化逻辑回归系数如下。特征间存在相关性，系数的正负不是独立工程规律或因果贡献。CCR 可靠度与轴向性在本数据上的系数接近零，说明增加特征名称本身不等于获得新的有效证据。\n\n'+table(coef[['feature','coefficient_standardized']]))
    add('''## 6. Experiment 3：空间生成与联合推断

以下只比较历史核心建筑的严重内部缺失条件，各方法使用相同输入。ExteriorCell 使用外部修复后的几何与原 V2 cell 机制。GeometryEvidence 为分类器选墙后运行 CCR；GEKR 同时决定墙体与单元归属。拆分和合并按三维交体积阈值统计，与能耗核算映射中的非零重叠计数口径分开。''')
    spatial=test[(test.defect=='missing')&(test.location=='interior')&(test.severity==3)]
    add(table(means(spatial,['CCR-Full','V2-C','ExteriorCell','V2-F','GeometryEvidence','GEKR'],['space_f1','mean_matched_iou','split_reference_spaces','merged_prediction_spaces','omitted_reference_spaces','area_relative_error'])))
    add('''## 7. Experiment 4：完整缺陷矩阵

历史核心集总体结果如下。F1 类指标越大越好，面积与体积相对误差越小越好。成功数与指标分母保留在 CSV；空模型或失败不当作正常重建。''')
    add(table(full))
    pivot=test[test.method.isin(MAIN)].pivot_table(index=['defect','location','severity'],columns='method',values='space_f1',aggfunc='mean').reindex(columns=MAIN).reset_index()
    add('各缺陷、位置、严重度的空间 F1：\n\n'+table(pivot))
    add('![Historical geometry](../../figures/v3/07_historical_geometry_summary.png)')
    boot=pd.read_csv(tables/'paired_building_bootstrap.csv');add('配对建筑 bootstrap：Δ=GEKR−对照。F1 的正值有利于 GEKR；面积误差的负值有利。区间描述本组历史建筑的离散性，不补充新的独立测试证据。\n\n'+table(boot[boot.baseline.isin(['Ours-V1','V2-C','V2-F','GeometryEvidence'])&boot.metric.isin(['space_f1','area_relative_error'])]))
    add('''## 8. Experiment 5：工程知识约束消融

本表限制在 clean 与 missing L3 内／外的共同历史输入集合。GeometryCell、GeometryRelations、NoPreservation、NoFeedback 和 GEKR 共用候选、单元和搜索预算；GeometryEvidence 使用阈值选择加 CCR，另列用于区分分类器贡献。''')
    ablation=test[(test.variant=='clean')|((test.defect=='missing')&(test.severity==3))]
    ablation_means=means(ablation,ABL,['space_f1','wall_surface_f1','false_added_wall_area_m2','adjacency_f1','geometry_constraint_violation_rate','area_relative_error'])
    add(table(ablation_means))
    av=ablation_means.set_index('method')
    if all(np.isclose(av.loc['GEKR',m],av.loc['NoPreservation',m],rtol=0,atol=1e-10) for m in ['space_f1','wall_surface_f1','adjacency_f1']):
        add('本次共同历史消融集合中，NoPreservation 与 GEKR 的平均空间 F1、墙体面积 F1 和邻接 F1 相同；这些指标没有提供保持项带来增益的证据。')
    add(f'全体核心条件中，有 {len(changed)} 个条件发生反馈选择变化，共 {changed_levels} 个楼层。此计数以同一假设集合、同一保守近优规则的无反馈选择作为对照；消融条件还核对了实际 NoFeedback 输出，避免把单纯近优择简误归因为反馈。选择不变不代表验证没有运行，也不代表反馈增加了精度。完整前后图谱与假设记录保留在服务器。')
    add('''## 9. Experiment 6：工程拓扑、构件对应与知识图谱

Adjacency、1LSB、2LSB 来自最终显式边界；Boundary–Element 与 Opening–Host 准确率使用独立完整几何派生支持，不只是检查关系字段是否自洽。它们并非人工 IFC 构件身份标签。本数据 Opening 为 category=1 的玻璃面，不代表门洞识别。SHACL 检查与几何约束检查分别统计，SHACL 通过不能替代几何正确性。''')
    add(table(means(test,MAIN,['adjacency_f1','boundary_1lsb_area_f1','shared_2lsb_area_f1','boundary_element_accuracy','opening_host_accuracy','aligned_graph_similarity','geometry_constraint_violation_rate'])))
    add(f"GEKR 的 SHACL 合规条件为 {sum(bool(r.get('shacl_conforms')) for r in ga)}/{len(ga)}。第一阶段最优假设到最终选择的几何违规累计数为 {sum(r.get('before_feedback_violations',0) for r in ga)} → {sum(r.get('after_feedback_violations',0) for r in ga)}；这一图谱前后统计包含保守近优选择，纯反馈选择变化另按第 8 节控制。违规是边界覆盖或可观测开口宿主检查结果，其分母在逐条件表中。\n\n![Engineering graph](../../figures/v3/06_engineering_graph.png)\n\n![Actual reconstructed model](../../figures/v3/10_engineering_model_3d.png)")
    delta=pd.read_csv(ROOT/'results/v3/graph_changes.csv');active=delta[(delta.graph_added_edges+delta.graph_removed_edges+delta.graph_added_nodes+delta.graph_removed_nodes)>0]
    add('工程实体／关系变化按几何、类型与边界所属空间规范化后比较，避免把重新编号误计为新增知识；只比较两阶段共有的物理工程关系，不把最后附加的候选或假设节点混入增益。下面列出发生变化的条件，完整清单在 `results/v3/graph_changes.csv`。\n\n'+table(active[['id','graph_added_edges','graph_removed_edges','before_spaces','after_spaces','before_feedback_violations','after_feedback_violations']].head(30),digits=0))
    add('''## 10. Experiment 7：真实全年工程性能计算

统一工况沿用 V2 的六个建筑、23 个输入条件；差异工况取预先固定的三个建筑，各两个条件。每种工况比较 CCR-Full、Geometry、Ours-V1、V2-C、V2-E、V2-F 和 GEKR。九个参考条件单列。所有预测使用相同热工与天气规则；V2-E 执行既有图谱修复路线。只有输入 IDF、天气与引擎散列均相同才复用底层真实运行。

热负荷不是空调电耗；本报告的能耗误差相对于相同模板下的参考仿真，不是相对于实测计量数据。建筑年相对误差、空间全年 NMAE、逐时 MAE/RMSE、小时平均峰值及未映射能量均保存在表中。没有匹配到的参考空间仍进入重叠映射误差；这里的映射是会计分配，不是把预测模型按真实房间重新仿真。''')
    for regime in ['uniform','differential']:
        add(('### 10.1 统一工况' if regime=='uniform' else '### 10.2 差异化工况')+'\n\n'+table(means(energy[energy.regime==regime],['Reference','CCR-Full','Geometry','Ours-V1','V2-C','V2-E','V2-F','GEKR'],['heating_building_relative_error','cooling_building_relative_error','heating_crosswalk_annual_zone_nmae','cooling_crosswalk_annual_zone_nmae'])))
    em=energy.groupby(['regime','method']).mean(numeric_only=True)
    for regime,label in [('uniform','统一'),('differential','差异')]:
        a=em.loc[(regime,'GEKR')];b=em.loc[(regime,'V2-C')]
        add(f"{label}工况下，GEKR 的空间供暖 NMAE 为 {a['heating_crosswalk_annual_zone_nmae']:.4%}，V2-C 为 {b['heating_crosswalk_annual_zone_nmae']:.4%}；对应建筑供暖相对误差为 {a['heating_building_relative_error']:.4%} 与 {b['heating_building_relative_error']:.4%}。这组结果说明空间误差与建筑总量误差需要分别判断，不能概括为所有性能指标都改善。")
    ce=load(ROOT/'results/v3/v2_ce_comparison.json');add(f"V2-C/E 的 {len(ce)} 组导出中，{sum(r['idf_identical'] for r in ce)} 组 IDF 逐字节一致；相同导出不提供独立的能耗改善证据。")
    eb=pd.read_csv(tables/'energy_paired_bootstrap.csv');add('能耗误差的建筑级配对 bootstrap（Δ=GEKR−对照，负值表示误差降低）；统一与差异工况仅 6 与 3 个建筑，区间只作探索性描述：\n\n'+table(eb[(eb.baseline=='V2-C')&eb.metric.isin(['heating_building_relative_error','heating_crosswalk_annual_zone_nmae'])]))
    diff=energy[(energy.regime=='differential')&(energy.method!='Reference')];uniform=energy[energy.regime=='uniform'];pairs=diff[['case_id','variant','method','heating_building_relative_error','heating_crosswalk_annual_zone_nmae']].merge(uniform[['case_id','variant','method','heating_building_relative_error','heating_crosswalk_annual_zone_nmae']],on=['case_id','variant','method'],suffixes=('_differential','_uniform'))
    add('同三建筑、同两个输入条件的配对工况对照，避免将 23 条件统一工况均值直接与 6 条件差异工况均值混比：\n\n'+table(pairs.groupby('method').mean(numeric_only=True).reindex(['CCR-Full','Geometry','Ours-V1','V2-C','V2-E','V2-F','GEKR']).reset_index()))
    add('''运行分区由观测水平面包围盒中心定义，与真实房间标签无关。跨区预测空间保持原几何，按面积分数混合设定点，按设计负荷混合逐时人员／照明／设备曲线。相同信息与面积负荷会计的一致性得到保留，但混合控制无法等价于多个独立控温区。这一限制是差异工况实验的解释边界。V3 各消融没有全部重复运行能耗，不能把完整 V3 相对外部路线的性能差异全部归因为反馈项。

![Uniform and differential energy](../../figures/v3/08_energy_comparison.png)

## 11. Experiment 8：效率、规模与版本比较

耗时包括实际读取／计算及共享服务器负载影响。V1 几何从不可变历史产物复用，其原始 pipeline 时间单列；V2 共享阶段缓存；V3 准备、单元和推断分别记录。因此下表不用于宣称严格的算法加速比，进程 RSS 为逐条件进程运行期间累计峰值。
''')
    add(table(means(f,MAIN,['inference_seconds','preparation_seconds','arrangement_seconds','candidate_count','cell_count','hypothesis_count','peak_rss_mb','original_v1_pipeline_seconds']),digits=3))
    add('版本空间、墙体及工程关系的同输入比较已在第 7/9 节给出，同工况性能在第 10 节给出。V2 旧报告中不同任务子集的均值不混入本次同输入表；旧的大型学习模型复现和 native 26.1 兼容性检查仍留在 V2 报告，没有冒充本次新增实验。')
    add('''## 12. 定性案例与失败边界

开发建筑示例固定为 4205_4_24_34_118 的内部严重缺失条件，用于展示机制。历史失败图按内部 missing L3 中 GEKR 空间 F1 最低、再按 ID 排序选择；在该建筑中展示楼层空间 F1 最低的楼层，并以面积误差最大、楼层高度最低依次打破并列。各面板仍标注整栋建筑 F1，图题另外标注所选楼层的 GEKR F1。候选／反馈图优先选择实际发生反馈变化的第一个历史条件。选择规则与每幅图的数据源保存在 `figures/v3/manifest.json`。

![Development mechanism example](../../figures/v3/04_development_mechanism.png)

![Historical failure case](../../figures/v3/05_historical_failure.png)

主要限制如下：

- 观测楼板／顶板分片可能已经携带较强的房间结构线索。缺少这些线索、相邻楼层布局不重复且没有端点或开口证据的内部墙不能唯一恢复。
- 保守上下水平面交集能保留庭院，但对上下轮廓不一致区域可能丢失空间面积；即使房间匹配 F1 很高，体积与围护面仍可能错误。
- 邻层重复不保证同层内部功能一致；高召回候选会引入虚假分隔。学习概率、软保持项和反馈都不能保证完全消除 clean 输入退化。
- 未修改的观测墙和吸附后观测墙必须通过 normalization 记录区分。结构保持是对固定几何及初始空间的软约束，不是原始坐标完全不变的声明。
- 几何派生参考关系与匈牙利匹配对分片方式敏感。工程图谱是研究原型，未完成完整 IFC 规则认证。
- 有界搜索可能遗漏更好的组合，能量间隔只是当前候选假设集合中的不确定性指标；候选概率也不是不存在几何证据时的真实性证明。
- 统一工况可能弱化房间划分错误的热负荷影响。差异化工况仅三个建筑、六个条件，不能据此推导普遍的工程节能收益。

## 13. 审计、交付与复现入口
''')
    add(table(pd.DataFrame([{'check':a['check'],'passed':a['passed']} for a in audit])))
    add('''关键代码在 `src/fur_v3/` 与 `scripts/v3/`，冻结配置与轻量模型在 `configs/v3/`，逐条件汇总与来源审计在 `results/v3/`，PNG/SVG 在 `figures/v3/`。原始输入、原子单元、全部假设、前后图谱、IDF、SQL 及逐时数据保留在服务器 `/mnt/sda/ubuntu/lkx/papers/paper_fur` 的 `data/v3/` 和 `experiments/v3/`。

按用户最新要求，本次不再把完整原始结果复制到本地。提交仓库的是关键代码、模型参数、必要统计、图表和报告。详细原始路径、输入散列、环境版本和数据保留政策见 `results/v3/server_inventory.json`。

复现命令、指标定义与缓存说明见 [METHODS_AND_REPRODUCIBILITY.md](METHODS_AND_REPRODUCIBILITY.md)；文献来源及“官方实现／机制适配”的边界见 [SOURCE_AUDIT.md](../../references/v3/SOURCE_AUDIT.md)。
''')
    report='\n\n'.join(text)+'\n';folder=ROOT/'reports/v3';folder.mkdir(parents=True,exist_ok=True);(folder/'EXPERIMENT_REPORT_V3.md').write_text(report)
    import markdown
    html='<html><head><meta charset="utf-8"><style>body{font-family:system-ui,sans-serif;max-width:1250px;margin:40px auto;line-height:1.65;color:#172033}table{border-collapse:collapse;font-size:12px;display:block;overflow-x:auto}th,td{border:1px solid #ccd3df;padding:6px}th{background:#edf2fa}img{max-width:100%}code{background:#f3f5f8}h1,h2,h3{line-height:1.3}</style></head><body>'+markdown.markdown(report,extensions=['tables','fenced_code'])+'</body></html>'
    (folder/'EXPERIMENT_REPORT_V3.html').write_text(html);print('report characters',len(report))

if __name__=='__main__':main()
