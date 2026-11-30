#!/usr/bin/env python3
"""Render a factual Chinese report exclusively from completed measured artifacts."""
import sys,datetime,html,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
import pandas as pd,numpy as np
from fur.io import load,dump
T=ROOT/'results/v4/tables';OUT=ROOT/'reports/v4';OUT.mkdir(parents=True,exist_ok=True)

def read(name):return pd.read_csv(T/(name+'.csv'))
def fmt(x):
    if pd.isna(x):return '—'
    if isinstance(x,(float,np.floating)):return f'{x:.5f}'
    return str(x).replace('|','\\|').replace('\n',' ')
def table(f,columns=None):
    if columns is not None:f=f[[c for c in columns if c in f]]
    if f.empty:return '本范围无可计算记录。\n'
    return '| '+' | '.join(f.columns)+' |\n| '+' | '.join(['---']*len(f.columns))+' |\n'+'\n'.join('| '+' | '.join(fmt(v) for v in row)+' |' for row in f.itertuples(index=False,name=None))+'\n'
def macro(f,by,metrics):
    return f.groupby(by+['case_id'],dropna=False)[metrics].mean().groupby(level=list(range(len(by)))).mean().reset_index()
def pivot(f,metric,methods,condition=True):
    f=f[f.method.isin(methods)];by=['condition','method'] if condition else ['method']
    g=macro(f,by,[metric])
    return g.pivot(index='condition',columns='method',values=metric).reindex(columns=[m for m in methods if m in g.method.unique()]).reset_index() if condition else g

def main():
    audit=load(ROOT/'results/v4/final_audit.json');assert all(r['passed'] for r in audit),'Final report requires complete, audited experiments'
    summary=load(ROOT/'results/v4/summary.json');frozen=load(ROOT/'configs/v4/frozen_protocol.json');inventory=load(ROOT/'results/v4/server_inventory.json')
    inputs=pd.DataFrame(load(ROOT/'configs/v4/inputs.json'));geo=read('geometry_cases');test=geo[geo.split=='test'];severe=test[test.variant=='missing_interior_L3_S31'];clean=test[test.variant=='clean'];common=test[test.variant.isin(['clean','missing_interior_L3_S31'])]
    models=load(ROOT/'configs/v4/model_selection.json');reason=load(ROOT/'configs/v4/reasoning_selection.json');exsel=load(ROOT/'configs/v4/exterior_selection.json')
    sections=[]
    def add(title,text):sections.append('## '+title+'\n\n'+text.strip()+'\n')
    add('1. 实际完成范围与结论边界',f'''
本版在 `ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur` 执行，继承 V3 提交 `{frozen['parent_commit']}`，研究分支为 `research/v4`。V1—V3 推断实现与既有结果保持不变。冻结摘要为 `{frozen['sha256']}`，最终重新核验 {len(frozen['files'])} 个推断、协议与模型文件。

实际构建 {len(inputs)} 个信息条件，正式评价 {summary['geometry_conditions']}/{summary['planned_conditions']} 个条件，得到 {summary['geometry_results']} 条方法结果；状态为 `{json.dumps(summary['geometry_status'],ensure_ascii=False)}`。评价专用 Oracle {summary['oracle_results']} 条，分类器条件结果 {summary['classifier_case_results']} 条，特征对应空间重建 {summary['feature_spatial_results']} 条。实际能耗条件 {summary['energy_conditions']} 条，状态为 `{json.dumps(summary['energy_status'],ensure_ascii=False)}`。方法条件数与独立 EnergyPlus 执行数不同，完全一致的输入允许以散列复用既有真实仿真。

本版聚焦信息可用性及独立增益。历史测试建筑在此前版本已经使用；这里是冻结后的历史版本对照，不能解释为全新盲测泛化。不存在真实建筑实测能耗验证。报告中的均值、失败数及配对样本数均来自保存的实际结果。
''')
    add('2. 数据、划分及观测信息干预','''
原始清单为 72 栋唯一建筑，开发/验证/历史分别为 44/13/15；核心 24 栋为 6/6/12。本版使用全部 57 栋开发与验证建筑和 12 栋核心历史建筑，共 69 栋；其余 3 栋历史建筑未加入本轮评价。建筑及其全部缺陷和信息条件始终位于同一划分，继承既有源案例去重分组。600 个训练/验证条件与正式条件有重叠，不能相加当作独立样本。

H0—H3 覆盖 clean、内部墙缺失 L1/L3、外部墙缺失 L3，并保留既有全部 23 个能耗输入的 H0。L1/L3 继承原有 eligible 墙面 5%/30% 删除协议与种子 31。H4/H5/I1—I4 覆盖完整及内部墙严重缺失条件；某建筑无相应缺陷时不伪造样本。H0 原样复用 V3 预处理及输入散列。

| 条件 | 实际观测干预及解释边界 |
| --- | --- |
| H0 | 原有观测水平面分片。 |
| H1/H2 | 分别对正/负水平法向组作同标高合并；这是法向分组代理，不声称无歧义识别物理楼板/顶板。共享标高可同时影响相邻楼层的证据。 |
| H3 | 合并同标高全部水平多边形，去掉共线内部细分顶点（容差 1e-8），保留并集范围与洞；垂直面不变。 |
| H4 | 在按序选定标高的水平并集内部裁去确定性矩形；实际面积损失和新边界写入审计。水平缺口可能被原流程解释为洞或围护缺陷。 |
| H5 | H3 + H4 + 20% 不透明垂直面删除，属于组合退化。 |
| I1 | 确定性删除 50% 玻璃面；原不透明墙洞仍保留，不能理解为完全消除开口信息。 |
| I2 | 奇数观测楼层删除 50% 不透明墙面；同时改变本层及邻层证据，并非纯粹遮蔽 cross-storey 特征。 |
| I3 | 25% 墙面的两端各缩短 20%，洞随面作仿射缩放。 |
| I4 | H3 + I1 + I2 + I3。 |

所有操作只输入相应观测几何，不读取 clean、reference、缺陷标签或原始被删墙。真值只进入训练标签与独立评价。输入逐标高面积、接缝长度、对称差及面数保存在 `data/v4/geometry_audits/`；汇总见 `information_cases.csv`。

'''+table(inputs.groupby(['split','condition']).agg(inputs=('id','size'),buildings=('case_id','nunique'),formal=('formal','sum'),training=('training','sum')).reset_index())+'''
H3 的 94 个核心配对输入未出现相对 H0 的归一化垂直坐标变化，见 `normalization_diagnostic.json`。该检查用于排除本轮 H3 的 M1 坐标混杂，不等价于证明所有干预都与归一化无关。
''')
    add('3. 方法继承、受控对照及冻结选择','''
沿用 V3 观测几何预处理、候选生成、14 维特征、原子空间单元、联合目标、工程知识与 EnergyPlus 转换。V4 新增信息干预、候选覆盖/Oracle、特征训练与规则、严格共享假设消融、备选空间诊断及外部恢复过滤。没有把机制适配宣称为新的官方上游推断。

| 方法 | 本轮定义 |
| --- | --- |
| GeometryEvidence | 冻结 V3 概率与阈值，候选墙加入后使用 CCR 重建。 |
| Classifier-Cell | 同一冻结概率、阈值和候选池，直接使用与 GEKR 完全相同的原子单元分区。 |
| GEKR-V3 | 原冻结分类器和联合目标/反馈。 |
| V4-Evidence / V4-Classifier-Cell | 仅换成选定适配分类器，分别用 CCR / 同一原子单元。 |
| GEKR-Adapted | 适配分类器 + 原 V3 联合推断。 |
| GEKR-V4 | 在共同原始候选池上使用验证集选出的额外惩罚；最终两个权重均为零，因此应与 GEKR-Adapted 相同。 |
| Full-V4 | 选定 EvidenceAware 外部恢复 + 适配分类器 + 上述选定联合推断，代表完整 GEKR-V4 流程。 |
| High-Confidence / Conservative | 适配概率阈值 0.8 / 0.95 + 相同原子单元；是保守选择对照，不是可信区间。 |
| CCR-Full / V2-C | 继承原路线，按规定 H0 及部分信息条件执行。 |

训练仅使用 development；验证集选 C、阈值、改进与外部策略。Logistic C∈{0.1,1,3}，阈值∈{0.35,0.5,0.65,0.8}；每栋建筑内面积加权、建筑间等权。选择指标为先按条件、再按建筑等权的候选面积 F1。Horizontal-Robust 仅用 H0—H3 拟合，其阈值/参数选择仍使用可用验证信息条件；Multi-Evidence 使用全部训练条件。All-Evidence 与 Multi-Evidence 的训练定义相同，作为特征表中的别名对照，不算独立方法收益。

'''+table(pd.DataFrame([{'model':k,**v} for k,v in models['candidates'].items()]))+'''
最终采用 Horizontal-Robust（C=3、阈值 0.5）。对 96 个核心开发/验证条件，额外惩罚考察“被选墙未实现为分隔边界的长度”权重 0/0.3/1，以及“原可信空间的面积变化×选择不确定度”权重 0/0.5/2；固定原 top-six 反馈假设池，近似并列阈值 0.15。验证结果如下：

'''+table(pd.DataFrame(reason['validation_means']))+'''
零额外权重获选，不能宣称新增两项约束改善了重建。外部策略验证表如下；EvidenceAware 与额外 StructurePreserving 策略指标相同，最终选 EvidenceAware。

'''+table(pd.DataFrame(exsel['validation_means'])))
    main_methods=['GeometryEvidence','Classifier-Cell','GEKR-V3','V4-Classifier-Cell','GEKR-Adapted','Full-V4']
    add('4. E1/E2 水平及多源信息消融','''
下表统一限定历史建筑的内部墙严重缺失条件，逐建筑等权，避免把不同条件的 clean/缺陷组成差异当作信息效应。完整条件均值、建筑宏平均、clean 与其他缺陷分别见 `geometry_overall.csv`、`geometry_by_defect.csv` 和 `clean_preservation.csv`。

空间 F1（IoU≥0.5 的三维空间匹配）：

'''+table(pivot(severe,'space_f1',main_methods))+'''
邻接 F1：

'''+table(pivot(severe,'adjacency_f1',['GeometryEvidence','Classifier-Cell','GEKR-V3','Full-V4']))+'''
H1/H2 的变化必须结合有符号水平面和共享标高解释；H4/H5/I2/I4 含新增几何缺损，不能作为仅改变信息表达的 H3 同义对照。具体信息损失量可在逐案例信息审计表复核。
''')
    sections[-1]+='\n上述严重内部缺失子集的实际分母：\n\n'+table(severe[severe.method=='GEKR-V3'].groupby('condition').agg(conditions=('id','nunique'),buildings=('case_id','nunique')).reset_index())
    central=pivot(severe,'space_f1',main_methods).set_index('condition')
    if all(c in central.index for c in ['H0','H3']):
        sections[-1]+=f"\n在这一相同缺陷子集，冻结 GEKR-V3 的空间 F1 从 H0 的 {central.loc['H0','GEKR-V3']:.5f} 变为 H3 的 {central.loc['H3','GEKR-V3']:.5f}（差 {central.loc['H3','GEKR-V3']-central.loc['H0','GEKR-V3']:+.5f}）。H3 中，冻结 Classifier-Cell 为 {central.loc['H3','Classifier-Cell']:.5f}，适配 Classifier-Cell 为 {central.loc['H3','V4-Classifier-Cell']:.5f}，适配联合推断为 {central.loc['H3','GEKR-Adapted']:.5f}，完整 V4 为 {central.loc['H3','Full-V4']:.5f}。这些数值分别约束对表达变化、分类器适配、联合引擎及外部恢复的解释。\n"
        n=severe[(severe.condition=='H3')&(severe.method=='GEKR-V3')].case_id.nunique()
        sections[0]+=f"\n本轮核心现象：在 {n} 栋历史建筑的严重内部缺失配对条件中，H3 将冻结 GEKR-V3 空间 F1 从 H0 的 {central.loc['H0','GEKR-V3']:.5f} 降至 {central.loc['H3','GEKR-V3']:.5f}；适配分类器+相同原子单元恢复到 {central.loc['H3','V4-Classifier-Cell']:.5f}，再加原联合引擎为 {central.loc['H3','GEKR-Adapted']:.5f}。这一子集的主要改善来自证据适配，联合引擎的增量应单独按配对统计评价。\n"
    cp=read('candidate_pool_cases');cp=cp[(cp.split=='test')&(cp.variant=='missing_interior_L3_S31')];orc=read('oracle_cases');orc=orc[(orc.split=='test')&(orc.variant=='missing_interior_L3_S31')]
    add('5. E3 候选覆盖、独占来源与 Oracle','''
候选覆盖按当前 footprint 内部的真值缺失墙面积计算，排除 footprint 边界带（0.03 m）；它侧重内部候选，不代表全部外部围护恢复。来源可重叠，不能直接相加。`exclusive_coverage` 是仅该来源覆盖的部分，`source_overlap_cases.csv` 保存两两交集。无 eligible 缺失墙时 coverage 留空，分析候选瓶颈时使用严重内部缺失子集。

'''+table(macro(cp,['condition','source'],['coverage','exclusive_coverage','false_candidate_area_m2']))+'''
Oracle-Horizontal 仅使用 horizontal 来源中真值重合比例≥0.9 的候选；Oracle-All 使用所有来源的此类候选。两者都在实际原子单元中分区，外部预修复保持相同。它们是受既定候选、阈值、单元和预处理限制的评价参照，不是无限搜索的绝对理论上界，也不会传入实际推断。

'''+table(pivot(orc,'space_f1',['Oracle-Horizontal','Oracle-All']))+'''
比较 Oracle 与分类器空间结果时，需同时检查 fixed-exterior 指标：预修复外部误补不能通过内部候选真值选择撤销。覆盖不足说明当前候选生成缺失可用边界；Oracle 高而分类器低才支持证据判别瓶颈解释。若多个方法和 Oracle 同时退化，现有实验不能据此断言新分类器就能恢复不可辨识结构。
''')
    oracle_central=pivot(orc,'space_f1',['Oracle-Horizontal','Oracle-All']).set_index('condition')
    if 'H3' in oracle_central.index:
        sections[-1]+=f"\n该历史严重内部缺失子集的 H3 Horizontal Oracle 为 {oracle_central.loc['H3','Oracle-Horizontal']:.5f}，All Oracle 为 {oracle_central.loc['H3','Oracle-All']:.5f}。结合上节适配结果，其他来源确实提供了可用候选，冻结分类器没有充分利用这些候选；与此同时，All Oracle 相对 H0 的变化仍表明不能把剩余损失全部归因于分类器。该判断局限于这里的固定候选/单元与建筑子集。\n"
    clf=read('classifier_cases');ct=clf[(clf.split=='test')&(clf.variant=='missing_interior_L3_S31')&(clf.condition.isin(['H0','H3']))];fs=read('feature_spatial_cases');fs=fs[(fs.split=='test')&(fs.variant=='missing_interior_L3_S31')]
    add('6. E4/E5 特征贡献、规则与适配分类器','''
候选真值重合比例≥0.9 为正、≤0.1 为负，中间部分排除并单独计数。特征模型在同一实际候选集上评价；七组为水平分片、墙体连接、跨层、开口、空间、局部几何及全特征，并移除水平/跨层/开口/空间组。全部模型的特征名、系数和验证试验保存于 `configs/v4/models/`。

历史内部严重缺失 H0/H3 候选指标（建筑宏平均）：

'''+table(macro(ct,['condition','model'],['area_precision','area_recall','area_f1','area_brier','area_ece']))+'''
对应同一原子空间单元重建 F1：

'''+table(macro(fs,['condition','model'],['space_f1','adjacency_f1']))+'''
Rule-Dual 使用 dual_seam；Rule-Wall-Split 为 endpoint_support 与 potential_split 均值；Rule-Horizontal-Cross 为 dual_seam×repetition 的平方根；Rule-Multi 为 dual、endpoint、repetition、opening、potential_split 均值。规则阈值由验证集选取，分数未经概率校准；规则的 Brier/ECE 仅为统一分数诊断，不能解释为概率可靠性证明。归一化常数特征在训练时曾出现浮点方差警告，最终保存的全部模型参数经有限值检查通过。
''')
    cf=read('constraint_counterfactual_cases');cf=cf[cf.split=='test'];terms=read('constraint_term_cases');terms=terms[terms.split=='test'];pairs=read('paired_building_bootstrap')
    add('7. E6 工程知识独立增益与严格消融','''
GeometryEvidence 与 GEKR 的差别同时含空间单元构造，因此加入 Classifier-Cell 控制；两者与 GEKR 使用同一候选和概率。GeometryCell/GeometryRelations/NoFeedback/NoPreservation 的实际重跑结果在完整矩阵中。目标项反事实另用同一遍历假设集，移除各项后保持相同近似并列与最小修改规则。

反馈前/后严格对比只在完全相同的反馈候选假设池中进行；FirstStage-FixedPool 是全遍历池上的第一阶段对照。不同池之间的差别不能归因于反馈本身。

历史建筑配对差，按建筑聚类重采样 2,000 次、种子 41（正值表示新方法 F1 更高）：

'''+table(pairs[(pairs.scope.isin(['historical H0','historical H3','historical I4','historical all']))&(pairs.metric=='space_f1')])+'''
共享假设池反事实（历史样本）：

'''+table(macro(cf,['condition','method'],['space_f1','adjacency_f1','changed_from_control']))+'''
目标项的实际非零数与变化范围：

'''+table(terms.groupby('term').agg(storeys=('term','size'),hypotheses=('n','sum'),minimum=('minimum','min'),maximum=('maximum','max'),nonzero=('nonzero','sum'),mean_within_storey_std=('std','mean')).reset_index())+'''
若某项恒为零或在候选之间恒定，则该项在这组实验没有选择能力；不能仅凭公式或名称宣称它发挥作用。尤其 auxiliary_cut_length 与原子单元实现有关，须按上表实际统计解释。目标项去除会引起相互作用，不是可直接相加的贡献分解。小样本建筑 bootstrap 区间不代替独立外部验证。
''')
    all_terms=read('constraint_term_cases');aux=all_terms[all_terms.term=='auxiliary_cut_length']
    if len(aux) and aux.nonzero.sum()==0:
        sections[-1]+=f'\n全部受控条件共记录 {int(aux.n.sum())} 个逐层已遍历假设，auxiliary_cut_length 始终为零。原因与当前单元分区实现一致：未被观测/已选候选阻断的边会合并两侧单元，辅助边无法独立形成切分。因此本轮不存在该项提供独立判别信号的证据。\n'
    pr=pairs[(pairs.scope=='historical I4')&(pairs.method=='GEKR-Adapted')&(pairs.baseline=='V4-Classifier-Cell')&(pairs.metric=='space_f1')]
    if len(pr):
        r=pr.iloc[0];sections[-1]+=f'\n知识联合引擎的作用有条件依赖：在历史 I4 的共同条件中，适配联合推断相对适配 Classifier-Cell 的建筑平均差为 {r.mean_building_delta:+.5f}（建筑 bootstrap 95% 区间 {r.ci_low:.5f} 至 {r.ci_high:.5f}，{int(r.buildings)} 栋、{int(r.paired_conditions)} 条配对条件）。这与 H3 子集的微小增量不同，不能把某一条件的结论推广到所有信息退化情形。\n'
    graphs=pd.read_csv(ROOT/'results/v4/graph_changes.csv');controlled=graphs[graphs.controlled_feedback_changed.notna()] if 'controlled_feedback_changed' in graphs else pd.DataFrame()
    add('8. 反馈引起的真实工程关系变化','''
工程图比较对 Space、Boundary、Window/Opening、Observed/InferredWall、Slab 使用物理几何签名，避免重新编号造成假变化。记录 bounds、pairedWith、hostedBy、hostedByElement、correspondsTo、adjacentZone 的差异。

`graph_changes.csv` 区分：①同一反馈假设池中反馈前后变化；②Full-V4 与冻结 V3 的整体版本差异。第二项包含分类器及外部恢复，不能叫“知识反馈贡献”。发生受控变化时，服务器保存实际前后图、几何约束检查和新增/删除关系。

'''+(table(controlled.groupby('split').agg(conditions=('id','size'),changed=('controlled_feedback_changed','sum'),mean_space_delta=('feedback_space_f1_delta','mean'),mean_adjacency_delta=('feedback_adjacency_f1_delta','mean')).reset_index()) if not controlled.empty else '本轮未记录可用受控图变化样本。'))
    if not controlled.empty:
        changed=controlled[controlled.controlled_feedback_changed==True]
        sections[-1]+=f'\n固定反馈池的 {len(controlled)} 条控制条件中，{len(changed)} 条改变选墙；其中 {int((changed.feedback_space_f1_delta>1e-10).sum())} 条改善空间 F1，{int((changed.feedback_space_f1_delta<-1e-10).sum())} 条恶化，其余变化不改变空间 F1。选墙/图变化与空间精度变化不是同一指标。\n'
    uncertain=read('uncertainty_storeys');uncertain=uncertain[uncertain.split=='test'];ctall=clf[(clf.split=='test')&clf.model.isin(['V3-Frozen','Horizontal-Robust','Multi-Evidence'])]
    add('9. E7 置信度、结构不确定性及备选假设','''
概率可靠性保存 0.1 宽分箱的预测均值/真阳性比例、面积 Brier/ECE、precision–recall 阈值表和风险–覆盖表。ECE 是每条件内面积加权分箱误差，再按建筑宏平均；不是把全部候选混在一起的单个 ECE。风险表按 |p−0.5| 筛选可接受候选，实际分类采用各模型选定阈值；对阈值≠0.5 的模型，这不是距决策边界的对称拒绝规则。

'''+table(macro(ctall,['condition','model'],['area_brier','area_ece','high_confidence_error_count','high_confidence_positive_error_area_m2','probability_08_09_negative_count','low_confidence_positive_count']))+'''
保守阈值的空间效果（严重内部缺失）：

'''+table(pivot(severe,'space_f1',['V4-Classifier-Cell','High-Confidence','Conservative','GEKR-Adapted']))+'''
对预先限定的核心 clean/严重内部缺失 H0/H3，额外检查每层实际 top-six 反馈池中的不同单元分区。objective_gap 是目标函数分数差，单位不是 kWh；近似并列优先少改动，最终选择未必为数值最低分。以下 best_visited_space_f1 由评价真值选择每层最好分区，仅诊断候选假设是否包含更好解；不是可执行的全楼 Oracle，更不是新推断结果。

'''+table(macro(uncertain,['condition','method','gap_bin'],['selected_space_f1','best_visited_space_f1','alternative_gain','missed_better_partition','best_partition_imperfect']))+'''
原始分层假设、概率、候选及分数均留服务器，CSV 只保存紧凑诊断。备选结构的真实能耗差另见第 12 节。没有把小目标差直接当作有统计覆盖保证的可信区间。
''')
    ex=read('exterior_cases');ex=ex[ex.variant=='clean']
    add('10. E8 完整建筑与外部围护保持','''
三个策略固定 V3 分类器与联合推断，以隔离外部恢复模块。EvidenceAware 要求候选至少有一个观测墙端点，或开口支持≥0.5，或邻层墙覆盖≥0.5；StructurePreserving 再对原 CCR 覆盖≥0.98 且开口支持<0.1 的区域拒绝额外恢复。全部 24 核心建筑×clean/严重外部缺失×H0/H3，共 96 条条件，每条三策略。

各划分完整建筑的最终及仅外部预修复指标（保留开发/验证中的完整建筑误补）：

'''+table(macro(ex,['split','condition','method'],['space_f1','wall_surface_f1','false_added_wall_area_m2','fixed_false_added_wall_area_m2','fixed_wall_surface_f1']))+'''
完整流程 clean 对照：

'''+table(macro(clean[clean.method.isin(['GEKR-V3','GEKR-V4','Full-V4'])],['condition','method'],['space_f1','false_added_wall_area_m2','split_reference_spaces','merged_prediction_spaces']))+'''
selected policy 是开发/验证结果，历史表不用于再选规则。StructurePreserving 若与 EvidenceAware 相同，不能被描述为额外收益。所有方法允许保留观测错误；观测优先不等价于观测必然正确。

本轮 EvidenceAware 的验证收益主要来自部分外部缺失条件。完整建筑的固定外部误补没有因此消除：例如验证建筑 5497 和 1028 仍存在误加外墙；历史完整建筑的外部误补为零也不能代表全部 24 核心建筑没有该问题。定性图同时展示保留的 clean 失败和确实改善的外部缺失案例。
''')
    add('11. 工程模型转换与最终审计','''
Full-V4 输出最终几何、空间、共享边界、边界所属构件、开口宿主、工程知识 JSON/RDF 及信息来源记录。观测面前缀、所选候选、空间覆盖/重叠、输入散列和冻结文件均审计。原始推断中的工程知识保持物理内容，信息条件与选择来源另存 provenance，避免修改已用于仿真的几何源散列。

'''+table(pd.DataFrame(audit).assign(detail=lambda x:x.detail.map(lambda v:json.dumps(v,ensure_ascii=False) if v is not None else '')))+'''
审计通过表示所有计划条件有可解释结果且成功模拟具有真实 SQL/全年序列；它不表示每个几何模型都能成功仿真，也不表示每个推断正确。未启动/失败模拟保存原模型、错误和状态，不进入正常能耗误差均值。

部分 H4 输入在 CCR 路线产生重叠空间，后续边界构建拒绝转换，状态为 `empty_or_boundary_failed`。仍可计算的空间 F1 保留，因此几何平均不等于端到端成功率；汇总另给 `space_f1_failure_as_zero`。没有边界时，边界覆盖及违规率等字段在紧凑表中置为空，避免原始空集约定形成虚假的满分/零违规。原始推断与原始指标不覆盖，工程失败原因写入 `failures.json`。
''')
    sections[-1]+='\n几何/工程转换非成功记录：\n\n'+table(geo[geo.status!='ok'],['id','method','status','predicted_spaces','space_f1','failure_stage','error'])
    energy=read('energy_cases');eg=read('energy');ep=read('energy_paired_bootstrap');failed=energy[energy.status!='ok']
    add('12. E9 实际全年建筑与空间性能','''
采用既有 EnergyPlus 23.1 和北京南苑 TMYx 气象，统一构造、运行模板与理想供暖/制冷负荷。沿用 V3 的 6 栋、23 条统一运行缺陷输入及 3 栋、6 条差异化运行输入，增加 Classifier-Cell/GeometryRelations/NoFeedback 等受控消融。信息条件实验在预设 3 栋建筑的 clean/严重内部缺失 H0/H3/H4/I4 中运行六种方法，两种运行制度。9 个参考条件及预测条件共享时去重，主计划共 435 个条件。

差异化运行按预先固定的参考区域模板通过几何相交分配到预测空间；这是评价工况定义，不是让重建算法读取参考空间。相同 IDF、气象与版本的既有真实结果可复用。成功运行均核对 SQL、8760 小时、总量与空间映射守恒。输出是理想热需求，不是 HVAC 电耗或现场测量。

实际完成/失败数与平均误差（数值为比例，0.01=1%；均值只用有相应指标的成功条件）：

'''+table(eg,[ 'experiment','regime','condition','method','conditions','buildings','ok','failed','heating_building_relative_error','cooling_building_relative_error','heating_crosswalk_annual_zone_nmae','cooling_crosswalk_annual_zone_nmae'])+'''
空间级同时保存一对一匹配及几何重叠 crosswalk，后者保留合并/分裂映射；未覆盖空间及未映射热量单独记录。不应从建筑总量误差较小推断空间划分更准确。不同方法失败数不同，公平比较使用同时成功的配对条件。

建筑聚类配对能耗误差差值（负数为新方法误差较低）：

'''+table(ep)+'''
失败条件：

'''+table(failed,['id','status','failure_stage','severe_errors','fatal_errors','error'])+'''
H4 的水平内部缺口会触发冻结流程产生退化小面片，EnergyPlus 可在几何初始化阶段拒绝该模型。这类结果是信息退化下的实际工作流失败，保留失败 IDF、错误日志及缓存来源；没有删除失败条件或给它们填入预测能耗。

备选空间：按预声明规则，从三栋既定差异化工况建筑中选首两栋具有至少两种不同反馈分区的建筑，取最小目标差的楼层、最多四个不同分区，其余楼层不变。选择不读取真值；随后评价各结构并运行两类全年工况。具体规则与数量：

```json
'''+json.dumps(load(ROOT/'results/v4/hypothesis_selection.json'),ensure_ascii=False,indent=2)+'''
```

这组是结构歧义案例诊断，不能估计全体建筑的能耗不确定性分布。实际结果及空间指标分别在 `energy_cases.csv` 的 hypotheses 范围和 `hypothesis_diagnostics.json`，支持逐结构对照。
''')
    sections[-1]+='\n各竞争假设的实际空间与热需求结果：\n\n'+table(read('hypothesis_energy_cases'),['case_id','regime','method','status','score','energy_gap','space_f1','heating_kwh','cooling_kwh','heating_crosswalk_annual_zone_nmae','cooling_crosswalk_annual_zone_nmae'])
    sections[-1]+='\n成功备选假设的最小/最大热需求和跨度（有限备选集范围，不是统计置信区间）：\n\n'+table(read('hypothesis_energy_ranges'))
    add('13. E10 完整 GEKR-V4 版本比较','''
完整方法为 EvidenceAware 外部恢复、Horizontal-Robust 证据分类、原有联合空间推断和工程转换。开发证据支持适配和外部策略，未支持新增惩罚，因此保留其零权重结果。所有版本比较保持相同原始建筑、缺陷与信息条件对应关系。

历史共同 clean/严重内部缺失范围的建筑宏平均：

'''+table(macro(common[common.method.isin(main_methods+['GEKR-V4'])],['condition','method'],['space_f1','wall_surface_f1','adjacency_f1','boundary_1lsb_area_f1','shared_2lsb_area_f1','aligned_graph_similarity']))+'''
完整流程在改变外部预修复时会重新生成候选池，因此其整体收益不可全归因于知识推断。共同原始池下的 GEKR-V4、GEKR-Adapted、V4-Classifier-Cell 才用于分离分类器与联合引擎。GEKR-V4 与 GEKR-Adapted 的选择相同是选定零权重的预期结果，不应包装成新推理算法的提升。
''')
    fm=load(ROOT/'figures/v4/manifest.json')
    add('14. 真实定性结果', '仅生成实际几何、候选、空间假设和工程边界的定性图；未制作论文概念图或最终定量科研图。每张图的选例规则及数据来源见 `figures/v4/manifest.json`。\n\n'+''.join('### '+str(x.get('figure',x.get('name',x.get('file',i))))+'\n\n'+str(x.get('selection',x.get('selection_rule','')))+'\n\n' for i,x in enumerate(fm if isinstance(fm,list) else fm.get('figures',[]))))
    # The figure script records exact paths; link all generated PNGs independently of manifest layout.
    sections[-1]+='\n'.join(f'![{p.stem}](../../figures/v4/{p.name})\n' for p in sorted((ROOT/'figures/v4').glob('*.png')))+'\n'
    add('15. 完成记录、复现与资源索引',f'''
最终记录时间（北京时间）：{datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds')}。

| 内容 | 路径 |
| --- | --- |
| 用户完整任务 | `references/v4/RESEARCH_BRIEF_V4.md` |
| 方法、精确命令与解释边界 | `reports/v4/METHODS_AND_REPRODUCIBILITY.md` |
| 配对输入、模型、选择与冻结 | `configs/v4/` |
| 逐条件、汇总及配对统计 | `results/v4/tables/` |
| 失败记录、机制检查及最终审计 | `results/v4/failures.json`, `mechanism_checks.json`, `final_audit.json` |
| 环境版本及服务器原始材料索引 | `results/v4/server_inventory.json` |
| 实际几何定性图及选例规则 | `figures/v4/` |
| 原始观测及信息审计（服务器） | `data/v4/observations/`, `data/v4/geometry_audits/` |
| 候选、训练样本、全部假设与图（服务器） | `experiments/v4/prepared/`, `training_samples.json`, `matrix/`, `hypotheses/` |
| 实际 IDF、SQL、逐时及失败日志（服务器） | `experiments/v4/energy/`, `energy_cache/` |

早期试运行发生过 GEOS 线交集维度异常和直接单元输出目录未创建错误，在历史评价冻结前修正并完整重跑，原失败日志保留。没有把这些初始失败或未完成选择作为最终结果。正式能耗失败如上单独保留。后期汇总/审计/图表只读取冻结后的结果；完整外部策略与原准备完全相同时按 faces/candidates/levels 逐对象相等复用同一推断，记录复用来源。

运行时间受缓存、真实结果复用及共享服务器负载影响，不能作为严格速度基准。`wall_seconds`、`inference_seconds` 与进程峰值内存逐条件保存；峰值内存为该进程累计高水位，不能当作方法的独立瞬时峰值。

Git/本机仅交付关键代码、配置、轻量模型、紧凑指标、图及报告；原始大体量几何、候选、图、假设和仿真数据持续留在服务器。全新克隆需先恢复固定 V1 数据及 V3 预处理/参考产物，不能仅凭 Git 内小文件重建完整输入。
''')
    add('16. 实验支持的解释与限制','''
1. H3 直接检验在保持水平并集范围的情况下去除内部接缝；其结果应同时读取候选覆盖、Oracle、冻结/适配分类器及 Classifier-Cell 控制，不能只比较两个最终方法均值。
2. 候选覆盖、候选标签、空间可分性和工程可计算性是不同问题。真值覆盖高仍可能有等价/歧义分区；空间 F1 高也可能出现 EnergyPlus 几何拒绝。
3. 目标项实际变化和同池反事实支持局部机制分析；没有变化的项无独立证据。反馈改动可能改善也可能恶化几何，逐案例和图差异均保存。
4. 更高概率阈值只代表更少候选，不保证更正确的空间。概率校准、错误高置信候选和备选结构热需求需分别检验。
5. 训练/验证/历史建筑数量有限，来源与此前版本相同；训练条件与缺陷不是独立建筑样本。适配收益只在当前数据与协议范围成立。
6. 新惩罚零权重、结构保持额外规则无增益，以及真实失败均属于本版结果；不预设创新贡献、不虚构成功或补齐缺失测量。下一轮科学问题由完整数据再讨论。
''')
    text='# 建筑工程信息可用性与知识联合推断研究：V4 实验报告\n\n'+ '\n'.join(sections)
    (OUT/'EXPERIMENT_REPORT_V4.md').write_text(text,encoding='utf-8')
    # A dependency-free browser copy keeps exact tables and links available.
    try:
        import markdown
        body=markdown.markdown(text,extensions=['tables','fenced_code'])
    except ImportError:body='<pre style="white-space:pre-wrap">'+html.escape(text)+'</pre>'
    (OUT/'EXPERIMENT_REPORT_V4.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>V4 实验报告</title><style>body{max-width:1500px;margin:32px auto;padding:0 24px;font:16px/1.65 system-ui}table{border-collapse:collapse;display:block;overflow:auto;font-size:13px}td,th{border:1px solid #ccc;padding:6px}img{max-width:100%}pre{overflow:auto;background:#f4f5f6;padding:12px}h2{margin-top:2em}</style><body>'+body+'</body></html>',encoding='utf-8')
    print('Report written',len(text),'characters',flush=True)
if __name__=='__main__':main()
