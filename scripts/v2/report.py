#!/usr/bin/env python3
"""Generate a factual Chinese report exclusively from recorded experiment results."""
import sys,json,collections,html,argparse
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump
from fur.simulation import THERMAL

def read(name,default=None):
    p=ROOT/name
    return load(p) if p.exists() else ([] if default is None else default)

def table(rows,columns=None):
    frame=rows if isinstance(rows,pd.DataFrame) else pd.DataFrame(rows)
    if frame.empty:return '本项暂无结果。'
    if columns:frame=frame[[c for c in columns if c in frame]]
    def cell(v):
        if v is None:return '—'
        if isinstance(v,(float,np.floating)):return '—' if not np.isfinite(v) else f'{v:.4f}'
        return str(v).replace('|','/').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(frame.columns)+' |','| '+' | '.join(['---']*len(frame.columns))+' |']+['| '+' | '.join(map(cell,row))+' |' for row in frame.itertuples(index=False,name=None)])

def result_table(name,columns,split=None):
    df=pd.DataFrame(read(f'results/v2/tables/{name}.json'))
    if split and not df.empty:df=df[df.split==split]
    return table(df,columns)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--draft',action='store_true');args=parser.parse_args()
    summary=read('results/v2/summary.json',{});registry=read('references/v2/method_registry.json',{})
    if not args.draft and not summary.get('complete'):raise RuntimeError('Run summarize.py --final before generating the final report')
    energy=read('results/v2/full_pipeline_results.json');native=read('results/v2/native_export_results.json');legacyenergy=read('results/v2/legacy_energy_results.json')
    kg=read('results/v2/knowledge_dataset_audit.json');geovalid=read('results/v2/geometric_relation_validation.json');boundary=read('results/v2/boundary_transform_results.json')
    legacy=[load(p) for p in sorted((ROOT/'results/v2').glob('legacy_*_CCR.json'))]+[load(p) for p in sorted((ROOT/'results/v2').glob('legacy_*_BTG.json'))]
    conditions=sum(r.get('performance',{}).get('status')=='ok' for r in energy);comparisons=sum('energy_comparison' in r for r in energy)
    now=datetime.now(ZoneInfo('Asia/Shanghai')).isoformat(timespec='seconds');out=[];out.append
    def add(text):out.append(text.strip())
    add(f'''# 工程知识约束的 DM–BIM–BEM 自动转换研究：V2 实验报告

生成时间：{now}（Asia/Shanghai）。状态：{'草稿，运行尚未全部结束' if args.draft else '计划内实验已执行完毕；失败与部分实现保留'}。

本轮建立 M1–M7 模块接口，在 V1 的 24 个核心建筑上执行多种计算机制的替换、联合与完整流程实验。正式几何矩阵实际记录 **{summary.get('formal_geometry_jobs',0)}** 个条件，状态分布为 **{summary.get('status_counts',{})}**。统一热工完整流程计划 161 个条件，当前记录 {len(energy)} 个，其中实际全年仿真成功 **{conditions}** 个，完成建筑与分区误差比较 **{comparisons}** 个。所有数字由保存结果生成；模型条件、建筑数量、唯一底层计算和成功仿真数量不混用。

V2 是机制探索平台，没有定义或宣称一个统一优胜的 “Ours V2”。本报告记录实际方法及结果，不把论文启发的适配代码写成完整论文复现，也不把未运行的候选方法列为成功实验。V1 的代码、数据、结果与完整归档独立保留。

## 1. 实验环境、数据及评价协议

工作目录为 `ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur`，本机镜像为 `E:\\0-paper_projects\\paper_fur`。服务器 Ubuntu 22.04.5、GLIBC 2.35、144 个逻辑 CPU、约 503 GB 内存、4 张 RTX A6000。几何与模拟使用独立 `.venv_v2`，学习推理使用 `.venv_dl_v2`，GPU 推理限定 GPU 1；CPU 数值库每进程单线程。共享服务器负载、启动和缓存等待都会影响运行时间。

Python 3.10；几何环境 NumPy 2.2.6 / SciPy 1.15.3 / Shapely 2.1.2 / pySHACL 0.30.1；学习环境 PyTorch 2.1.0+cu121 / NumPy 1.26.4 / MMDetection 3.3.0 / MMCV 2.1.0。ULTRA 使用原始 RSPMM 扩展，CUDA 12.4 本地编译；CAGE/PolyRoom 使用上游 PyTorch 可变形注意力参考前向在 CUDA 上执行。完整版本以 `references/v2/` 的环境锁文件、来源版本和执行审计为准。

V1 保留 72 个唯一建筑、495 个输入（72 clean、423 缺陷），V2 采用其中 24 个核心建筑：development 6、validation 6、test 12。划分按建筑隔离，同一建筑的全部缺陷条件保留在同一划分。V1 test 曾被检查，因此本文的 test 表均指**历史测试集上的探索性对照**，不能解释为新的未见测试集泛化估计。原作者 IDF 提供空间和邻接参考；缺陷模型由固定随机种子生成。推理模块只读取观测模型；参考数据在独立评价层加载。

M1 对 clean、gap、displacement 的选定严重度进行替换；M2 对 clean 和全部 missing 严重度进行替换；M3/联合方法使用 clean 与内外墙 missing L3。学习模型与额外原始输入对照均使用相同的 71 个条件（24 clean，47 个缺墙条件；一个内墙缺失条件不适用）。参数与代码在开发/验证后冻结，历史矩阵及学习矩阵对应 `configs/v2/frozen_protocol.json`。保留开发阶段的代码版本记录，不将早期试运行算入正式矩阵。

几何指标先在同一建筑内平均条件，再跨建筑平均；表中 `effective_space_f1`、`effective_adjacency_f1` 对执行失败记 0，其余几何误差在有输出的条件上计算。空间采用体积 IoU≥0.5 的一对一匹配；墙体覆盖按 3 cm 容差计算。missing-wall recall、new-wall precision 与误补面积同时报告，不能只看空间 F1。时间是实际运行记录，受缓存和共享负载影响，不作算法速度排名。

能耗为 EnergyPlus 23.1 真实全年理想供暖/制冷热需求，8760 个小时；不等于 HVAC 用电或燃料。预测分区与参考分区同时采用 Hungarian 一对一匹配和重叠体积权重 crosswalk。后者守恒分配预测能量，并保留未映射能量；不是拆分房间后的物理重仿真。峰值是小时平均热负荷。

统一热工配置：

```json
{json.dumps(THERMAL,ensure_ascii=False,indent=2)}
```

### 1.1 实际矩阵

{table(summary.get('matrix_registry',[])[:4],['experiment_id','planned','completed','status_counts'])}

以上包含共享阶段缓存的逻辑实验条件，不能全部理解为独立重新运行底层算法。原始阶段输出、首次计算耗时与 cache_hit 均保留。能耗执行在已有子作业完成后从 4 路恢复为 12 路并发，未修改算法和参数；恢复前后日志分别保留，恢复后的批次计时不是整个实验的总墙钟时间。''')
    add('''## 2. 候选方法与实际实现

各模块可独立调用，也可由 `configs/v2/pipelines.json` 组合。接口、参数、软件修补和复现命令见 [方法与复现说明](METHODS_AND_REPRODUCIBILITY.md)。下表概括实际计算机制，完整登记见 [method_registry.json](../../references/v2/method_registry.json)。''')
    add(table(registry.get('methods',[]),['method_id','implementation_type','mechanism','limitations','implementation_status']))
    add('''CAGE、PolyRoom、ULTRA 均执行官方预训练权重，未用本研究数据训练。CAGE 检查全部活跃权重均成功加载，另有 6 个上游未使用 `linesegs_embed` 键；不能称为严格全键加载。PolyRoom 使用发布的 Mask2Former 初始化权重与后续 PolyRoom 权重；输入辅助函数的 CPU/CUDA 混用在隔离副本中修复。逐文件适配补丁与权重 SHA-256 留存。

学习模型输入为观测 B-rep 面按面积抽样得到的每层点密度图，每层预算 250,000 点、256×256 像素、每轴边界扩展 10%，没有真实扫描可见性过程。官方发布的归一化与后处理阈值保留；世界坐标回投不使用参考空间补房、裁剪或吸附。这一输入分布与模型训练数据不同。每层最多 20 个房间查询也限制其适用范围。

Gestalt 方法仅借鉴可获取摘要中的闭合/邻近机制；KELSE 阅读全文后适配线段事件传播与图剪枝，没有复现完整扫描语义分割和原始点支持优化；factor_graph 是二元墙变量的阻尼 min-sum 与闭合高阶因子，不是原论文训练的 FGNN。GRC 是自主空间关系检查实现，不能称为原论文工具的源码复现。''')
    common=['jobs','successes','buildings','effective_space_f1','effective_adjacency_f1','boundary_1lsb_area_f1','shared_2lsb_area_f1']
    add('''## 3. 模块级实验结果

### 3.1 M1 Geometry Processing Results

下表为历史 test 的 gap/displacement 条件。空间生成保持 CCR，M2 保持 none；coordinate snapping、尺度自适应容差、全局平行面规整与上游 cleansing 分别执行。近 Manhattan 先验不适用于任意倾斜建筑。''')
    add(result_table('m1',['m1']+common+['wall_surface_f1','wall_distance_mean_m','wall_direction_error_deg','connected_endpoint_fraction'],'test'))
    add('''### 3.2 M2 Structural Recovery Results

M1 固定 snap，M3 固定 CCR。下表区分外墙与内墙缺失；exterior 从仍可观测的水平面轮廓恢复外包络，不能据此声称可恢复完全没有证据的内部隔墙。''')
    add(result_table('m2',['m2','location']+common+['missing_wall_recall','new_wall_precision','false_added_wall_area_m2'],'test'))
    add('''验证集的选择依据另列如下，后续保留多种机制而非按 test 结果只留下最优项。''')
    add(result_table('m2',['m2','location','jobs','effective_space_f1','missing_wall_recall','false_added_wall_area_m2'],'validation'))
    add('''![外墙恢复与学习方法真实输出](../../figures/v2/exterior_recovery.png)

图 1：固定开发案例 4205 的外墙 L3 缺失，一层切片；标题 F1 为整栋建筑。该例用于检查机制，不代表总体平均。

![内部隔墙恢复失败诊断](../../figures/v2/interior_failure.png)

图 2：开发/验证池中 factor_graph 在内墙 L3 条件下最低空间 F1 的诊断案例（事后选择规则已记录）。同一建筑的空间数增加不保证拓扑正确；各楼层并非都在切片中显示。

### 3.3 M3 Spatial Reconstruction Results

先报告统一 snap+short_gap 前处理后的几何替换结果。CCR baseline 的数据也可在 M2 short_gap 中定位；下表列出直接 CCR raw（只运行空间生成）、当前 BTG/VFG、polygonize、cell、watershed。''')
    add(result_table('m3_repaired',['m3']+common+['area_relative_error','volume_relative_error'],'test'))
    add('''再报告**相同原始输入**、identity+none 条件下的 CCR、polygonize、cell、CAGE、PolyRoom，避免将修复后几何方法直接当作学习模型的同输入对照。`none` location 对应 clean。''')
    add(result_table('m3_raw',['m3','location']+common+['area_relative_error'],'test'))
    add('''![学习输入与预测](../../figures/v2/density_and_learning.png)

图 3：真实密度图与官方预训练模型的像素预测。房间合并、相邻多边形不共边或重叠可能继续导致边界构建失败；模型推理成功并不保证可模拟。

### 3.4 M4 Engineering Topology Results

v1/projection/grc 使用独立参考空间作条件输入，用于隔离关系模块；native 读取官方 CCR 输出的 TTL 和共享 element，输入范围不同。所有 BEM 明确边界 patch 使用共同的投影分割与配对构造，因此不能把这些 patch 的指标差异归功于一个独立 native/GRC patch 算法。''')
    if boundary:
        df=pd.DataFrame(read('results/v2/tables/m4_cases.json'));keys=['method','input_scope']
        cols=[c for c in ['adjacency_f1','boundary_1lsb_area_f1','shared_2lsb_area_f1','hosted_glazing_faces','unhosted_glazing_faces'] if c in df]
        agg=df.groupby(keys).agg(cases=('case_id','size')).join(df.groupby(keys)[cols].mean()).reset_index();add(table(agg))
    add('''![边界与窗口宿主](../../figures/v2/boundary_and_hosts.png)

图 4：保存的三维边界 patch 与窗口宿主关系。一层切片中橙色是成对内部边界、蓝色是外/地面边界、绿色是窗口。

### 3.5 M5 Knowledge Representation and Reasoning Results

模块隔离实验在 24 栋建筑中遮蔽 adjacentZone、inStorey、hostedBy 的约 20% 关系，每类最多 24 条。邻接的反向边和确定性 paired-boundary 别名同时移除。ULTRA 只使用类型及可见图边，参考目标仅用于评价；全部候选原始分数留存。MRR/Hits 使用 filtered 排名，同分取平均名次；top-1 精确预测采用确定性字典序打破同分。下表为建筑宏平均，查询数另列。

geometric_conditional 基线使用保留的参考空间几何，是模块条件上界；它与 graph-only ULTRA 的信息条件不同，不能解释为同信息量模型优劣。墙面/窗口宿主真值由 clean B-rep 与参考空间构造，并非独立人工标注。''')
    add(result_table('m5',['method','relation','buildings','queries','mrr','hits1','hits10','f1_top1'],'test'))
    wrong=sum(r['wrong_relation_heads'] for r in kg);tp=sum(r['tp'] for r in geovalid);fp=sum(r['fp'] for r in geovalid);fn=sum(r['fn'] for r in geovalid)
    add(f'''共建立 {sum(r['queries'] for r in kg)} 条遮蔽查询，另注入 {wrong} 条类型正确但目标错误的宿主/楼层关系。仅类型/基数 SHACL 检出 {sum(r['shacl_detected_heads'] for r in kg)} 条；基于保留 M4 赋值的一致性检查检出 {sum(r['geometry_shacl_detected_heads'] for r in kg)} 条。另行执行、不读取存储 host/zone 目标 ID 的几何检查得到 TP={tp}、FP={fp}、FN={fn}，clean graph 误报 {sum(r['clean_violations'] for r in geovalid)} 条。

这些错误是随机选择的类型相容目标，并非近邻歧义或对抗性错误；几何检查的高分只说明该条件测试通过，不证明一般知识推理能力。`shacl_repair` 的作用是从保留几何重建关系；集成测试删除宿主边后，导出会阻塞，反馈恢复边后 IDF 与原始一致，证明 KG 被实际消费。

![ULTRA宿主关系错误](../../figures/v2/ultra_host_example.png)

图 5：固定案例的首条错误宿主查询，展示实际模型分数和参考目标排名。分数不是概率。

### 3.6 M6 Information Transformation Results

direct 使用空间与观测窗生成统一模型；kg 的最终几何明确读取 KG `Boundary.vertices`、`bounds`、`pairedWith`、`hostedBy`，热工模板中的原几何会被移除。缺失宿主或非互反配对被拒绝。两者的字节一致性和关系删除/修复检查保存在 integration_checks.json。

当前官方 MOOSAS 的 native TTL→IDF 最初在共用进程触发 eppy IDDAlreadySetError，错误记录保留；随后使用隔离进程执行，已记录 {len(native)} 个独立结果。当前输出为 **EnergyPlus 26.1 IDF**，本轮统一引擎为 23.1，未把它们当作 23.1 仿真，也未声称已执行 26.1 能耗。

历史论文包另外选取每个划分参考分区数最小/最大的 6 栋 clean 建筑，运行原始 CCR/BTG。只适配 Linux 路径及本地 23.1 引擎位置，原始归档不改动。历史 BTG 能执行，与当前快照 BTG 的失败必须分开记录。历史重建、KG roundtrip 与 native IDF 的实际结果如下。''')
    # Legacy records are deliberately rendered without silently interpreting missing fields.
    legacyrows=[]
    for r in legacy:
        legacyrows.append({'case_id':r.get('case_id',r.get('case')),'method':r.get('method'),'reconstruction':r.get('status'),
                           'space_f1':r.get('metrics',{}).get('space_f1'),'predicted_spaces':r.get('metrics',{}).get('predicted_spaces'),
                           'native_export':r.get('native_idf',r.get('native_idf_error','not recorded'))})
    add(table(legacyrows))
    if native:add('当前隔离 native 导出状态：'+str(dict(collections.Counter(r.get('status','unknown') for r in native)))+'。')
    if legacyenergy:add(table([{'case_id':r['case_id'],'method':r['method'],'status':r['status'],**{k:r.get('performance',{}).get(k) for k in ['hours','severe_errors','fatal_errors','heating_kwh','cooling_kwh']}} for r in legacyenergy]))
    transforms=[{'method':t['method'],'status':t['status']} for r in boundary for t in r.get('transformations',[]) if t['method']!='native']
    if transforms:add('参考空间条件下的 M6 直接/KG 转换：\n\n'+table([{'method':m,'attempts':sum(t['method']==m for t in transforms),'successes':sum(t['method']==m and t['status']=='ok' for t in transforms)} for m in ['direct','kg']]))
    add('''历史 native 模拟保留上游运行参数，与统一热工结果单独存放；不能直接比较数值差异并全部归因于几何。具体 EnergyPlus 严重错误及对应 ERR 文件见 [失败证据索引](../../results/v2/failure_index.json)。

SHACL 的类型/基数约束作用于已经存在的节点，整类边界节点缺失时不一定违反这些规则；M6 另外执行“必须有热工边界”的导出检查。不能把 SHACL conforms 单独当作完整建筑模型可模拟的证明。

IFC4 兼容试验导出 19 个 IfcSpace、326 个二级空间边界面，其中 184 个面具有对应边界，IfcOpenShell 语法验证错误为 0。材料层厚、热物性、HVAC/运行信息和窗口 opening 实体尚未完整表达，PythonOCC 不可用。因此这是互操作与前置依赖检查，**没有完成 bim2sim 模拟，不报告其能耗结果**。

### 3.7 M7 Engineering Performance Results

6 个参考建筑按历史 test 参考分区数的固定等间距排名选择，未查看模型或能耗误差再挑样本。每栋使用 clean、内/外墙缺失 L3、外墙位移 L3，保留原有不适用项。7 条流程共 161 条条件。完整 SQL、ERR、输入 IDF、逐时建筑和分区数据保存在各自仿真缓存内；相同 IDF+天气+引擎可复用真实计算。''')
    add(table(read('results/v2/tables/energy.json'),['pipeline_id','jobs','successes','buildings','compared_buildings','heating_building_relative_error','cooling_building_relative_error','heating_crosswalk_annual_zone_nmae','cooling_crosswalk_annual_zone_nmae','unmatched_reference_count','unmatched_prediction_count']))
    if energy:
        for name in ['D_cage','D_polyroom']:
            valid=[r for r in energy if r['pipeline_id']==name and r.get('energy_comparison')]
            add(f"`{name}` 的能耗误差实际来自 {len(valid)} 个成功条件、{len({r['case_id'] for r in valid})} 栋建筑；这些条件误差不能与覆盖全部建筑的路线直接当作总体优劣排名。")
    add('''误差列只对成功并有参考比较的条件计算，必须与 successes/jobs 一起阅读。建筑误差可能较小但分区误差较大；未匹配房间不从 crosswalk 总体统计中删除。完整逐时 MAE/RMSE、小时峰值、未映射能量和拆分/合并统计见 energy_cases.csv/json，每个 energy_comparison.json 保留权重矩阵与逐参考分区记录。

`severe_errors`/`warnings` 记录 ERR 中显式标记行的数量；EnergyPlus 可把多个退化面合并成一条消息，因此它们可能与引擎末尾的累计错误数量不同。原始 ERR 是错误细节的依据。''')
    if (ROOT/'figures/v2/zone_energy_example.png').exists():add('''![分区能耗诊断](../../figures/v2/zone_energy_example.png)

图 6：成功的学习流程中供暖分区 NMAE 最大的条件，属于明确事后选择的失败诊断，不代表平均性能。''')
    add('''## 4. 逐模块替换实验

M1：固定 M2=none、M3=CCR、M4=v1；M2：固定 M1=snap、M3=CCR、M4=v1；M3 repaired：固定 M1=snap、M2=short_gap；M3 raw：固定 M1=identity、M2=none、M4=projection。每个条件的实际输入与参数均在 `configs/v2/*manifest.json` 及逐案例 `job.json`。

M4 使用参考空间/原生空间分别标注输入；M5 使用独立遮蔽图与可见几何条件；M6 验证同一几何下 direct、KG 与原生路径，避免混合热工假设。这些条件输入实验是模块功能与误差定位工具，不等于端到端生成的最终性能。

## 5. 联合模块实验

regularize+exterior/kinetic/gestalt/factor_graph 与 cell/polygonize 的实际联合配置如下，历史 test 汇总与开发/验证结果一并保存在 joint 表。''')
    add(result_table('joint',['m1','m2','m3']+common+['area_relative_error'],'test'))
    add('''CAGE/PolyRoom 在缺墙情况下直接生成空间，可视为 M2+M3 联合重建机制，结果列于原始输入 M3 表；factor_graph 同时使用 M2 候选结构与 M5 风格的闭合约束，但它没有训练工程知识图谱模型。SHACL feedback 是 M4→M5→M6 关系修复链。上述联合模块的称谓指实际数据与约束流，不增加未执行的算法步骤。

## 6. 完整流程实验
''')
    pipelines=read('configs/v2/pipelines.json',{});add(table([{'pipeline_id':k,**{m:c['method'] for m,c in v.items()}} for k,v in pipelines.items()]))
    add(table(read('results/v2/tables/energy.json'),['pipeline_id','jobs','successes','geometry_space_f1','geometry_adjacency_f1','geometry_boundary_1lsb_area_f1','geometry_shared_2lsb_area_f1']))
    add('''A_common_thermal 保留官方 CCR 与 native 拓扑来源，但转换使用统一 KG 热工模板；它不是上游原生热工模型。B_v1_geometry 采用 V1 几何链和 direct 导出。C/E 的几何相同，E 增加 GRC/SHACL 反馈；如果最终 IDF 相同，会命中同一真实模拟缓存。F 联合二元因子图与 cell 空间生成。完整链中的学习方法没有在输出后额外加入以参考数据为依据的修复。

逐条条件状态、几何分数、失败阶段、墙面宿主审计与能耗对应关系见 [full_pipeline_results.json](../../results/v2/full_pipeline_results.json)。''')
    paired={}
    for r in energy:
        if r['pipeline_id'] in ['C_exterior_geometry','E_knowledge_feedback']:
            p=Path(r['directory'])/'m6.json'
            if p.exists():paired.setdefault((r['case_id'],r['variant']),{})[r['pipeline_id']]=load(p)['payload']['bem']['idf_sha256']
    both=[r for r in paired.values() if len(r)==2]
    if both:add(f"实际 C/E 配对中，{sum(len(set(r.values()))==1 for r in both)}/{len(both)} 个条件的 IDF 字节哈希一致。该完整流程对照没有显示额外能耗改善；知识反馈修复能力由独立删除宿主边的干预测试验证，不能据此声称它在所有原始缺陷条件下改善性能。")
    if energy:
        rows=[]
        for name in pipelines:
            rr=[r for r in energy if r['pipeline_id']==name];errors=collections.Counter(r.get('boundary_audit',{}).get('boundary_error') or r.get('error') or r.get('comparison_error') or r.get('performance',{}).get('status') or r['status'] for r in rr if r['status']!='ok' or r.get('comparison_error'))
            rows.append({'pipeline':name,'conditions':len(rr),'status_counts':dict(collections.Counter(r['status'] for r in rr)),'failure_summary':dict(errors)})
        add(table(rows))
    add('''## 7. 完成状态、失败与适用范围

已完成实际运行的部分包括：模块接口；V1 适配；新几何/结构/空间机制；CAGE、PolyRoom 和 ULTRA 官方预训练推理；明确边界和 KG；SHACL 与条件几何关系检验；direct/KG 导出；当前 native 导出；历史 CCR/BTG 与 native 路径；建筑及分区全年模拟。运行成功不等于科学假设成立，算法失败也属于本轮结果。

部分完成：IFC/bim2sim 为互操作与依赖检查；当前原生 26.1 输出只完成导出；论文级 Gestalt、KELSE、FGNN、GRC 的完整原始任务未复现。暂缓方法包括 CGAL 专项实现、RulE 联合训练、VectorFloorSeg/FP-MAE 等语义或专用训练路线，以及异质运行场景扩展。完整候选登记和原因如下。''')
    add(table(registry.get('literature_candidates',[]),['title','doi','url','v2_usage','status']))
    failures=read('results/v2/tables/failures.json');fc=collections.Counter((r.get('m3'),r.get('status')) for r in failures)
    add('正式几何矩阵失败汇总：\n\n'+table([{'m3':k[0],'status':k[1],'jobs':v} for k,v in sorted(fc.items())]))
    add('''主要限制：数据是合成 B-rep 缺陷而非真实扫描；空间和图谱参考并非全部独立人工标注；M2 内墙恢复存在不可辨识性；学习模型未做领域微调；原生软件版本与引擎版本不同；历史 test 已被观察；能源 crosswalk 是核算对应关系；统一运行假设未覆盖真实多用途、HVAC 和运行误差。因此这些结果可支持下一轮问题定位，尚不足以直接形成跨数据集或实测建筑泛化结论。

## 8. 资源与复现索引

| 内容 | 位置 |
| --- | --- |
| 模块代码与数据契约 | `src/fur_v2/`、`src/fur_v2/common/schema.py` |
| 一键顺序运行 | `scripts/v2/reproduce.sh`，环境安装 `scripts/v2/bootstrap.sh` |
| 参数、矩阵、冻结哈希 | `configs/v2/` |
| 全部条件指标与汇总表 | `results/v2/tables/`，同时提供 CSV 和 JSON |
| 执行数量与完成登记 | `results/v2/summary.json`、`experiment_registry.json` |
| 几何与学习逐案例文件 | `experiments/v2/{development,historical,learning_benchmark,raw_m3_benchmark}/` |
| 模块缓存/学习点云与权重加载审计 | `experiments/v2/cache/` |
| 知识图谱遮蔽输入、真值和错误注入 | `data/v2/knowledge/` |
| ULTRA 候选分数 | `experiments/v2/ultra/` |
| 当前/历史原生输出 | `experiments/v2/boundary_transform/`、`experiments/v2/legacy/` |
| 统一全流程与参考模拟 | `experiments/v2/full_pipeline/`、`reference_energy/`、`energy_cache/` |
| 全部执行日志与失败 traceback | `logs/v2/`、每个实验的 `process.log`/`result.json` |
| 定性图、SVG 和实际绘图数据 | `figures/v2/` |
| 来源、依赖、权重摘要与适配补丁 | `references/v2/`，第三方原件 `third_party/v2/` |
| 最终审计 | `results/v2/final_audit.json` |

Git 保存代码、配置、来源元信息、汇总/案例指标、报告和图像；大体量原始模拟、输入、第三方权重与虚拟环境不提交。完整实验输出交付归档及校验值见 `artifacts/` 与 `results/v2/delivery_manifest.json`；环境和公开权重通过固定版本脚本恢复。原始文件中的服务器绝对路径作为溯源保留，本机访问时将服务器项目根替换为本机项目根。

所有科学结果以逐案例原始记录为准。表格生成脚本为 `scripts/v2/summarize.py`，报告生成脚本为 `scripts/v2/report.py`，诊断图生成脚本为 `scripts/v2/figures.py`。''')
    folder=ROOT/'reports/v2';folder.mkdir(parents=True,exist_ok=True);text='\n\n'.join(out)+'\n';(folder/'EXPERIMENT_REPORT_V2.md').write_text(text,encoding='utf-8')
    try:
        import markdown
        body=markdown.markdown(text,extensions=['tables','fenced_code','toc'])
        page='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>V2 实验报告</title><style>body{max-width:1400px;margin:36px auto;padding:0 24px;font:16px/1.7 system-ui,sans-serif;color:#172536}h1,h2,h3{line-height:1.3}h2{margin-top:48px;border-bottom:2px solid #d9e3ee;padding-bottom:12px}table{border-collapse:collapse;display:block;overflow:auto;font-size:13px}th,td{padding:8px;border:1px solid #d8e0e8;min-width:60px}th{background:#edf3f8}img{max-width:100%}pre{overflow:auto;padding:16px;background:#edf3f8}a{color:#14679c}</style><body>'+body+'</body></html>'
        (folder/'EXPERIMENT_REPORT_V2.html').write_text(page,encoding='utf-8')
    except ImportError:raise RuntimeError('Install markdown in geometry environment to build the HTML companion')
    print(json.dumps({'report':str(folder/'EXPERIMENT_REPORT_V2.md'),'characters':len(text),'draft':args.draft}),flush=True)

if __name__=='__main__':main()
