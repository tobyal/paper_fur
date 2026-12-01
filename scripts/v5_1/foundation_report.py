"""Report and freeze only measured Phase A outputs, before Phase B implementation."""
import sys,json,statistics,collections,datetime,platform,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from fur.io import load,dump,sha256

def mean(rows,key):
    v=[r[key] for r in rows if r.get(key) is not None];return statistics.mean(v) if v else None

def run():
    diag=load(ROOT/'results/v5_1/foundation_repaired.json');energy=load(ROOT/'results/v5_1/foundation_energy.json');cand=load(ROOT/'results/v5_1/candidate_diagnostics.json');models=load(ROOT/'results/v5_1/evidence_models.json');preflight=load(ROOT/'results/v5_1/boundary_preflight.json')
    assert len(energy)==300 and len(preflight)==150
    assert all(r['status']=='ok' for r in preflight),'Foundation preflight has unresolved failures'
    assert all(r['metrics']['space_f1']>.999 for r in diag if r['experiment'] in ['D1-reference','D2-full-walls-CCR','D3-full-walls-Cell'])
    known=[r for r in energy if r['method']=='RAEK-V5' and r['case_id'].startswith('independent')];assert len(known)==72
    report=['# V5.1 基础计算诊断（Phase A）','',
        '本报告在新机制实施前生成。V5 R3 父提交为 `48d8534472efe9575c263c3a1d1f8fa8d80513f8`；旧推断空间、墙体与旧实验结果保持冻结。',
        '', '## A1：正确墙体、候选池与空间生成', '',
        '15 栋诊断建筑：已知 BSP 12 栋、历史建筑 3 栋。Oracle 仅由评估驱动读取参考墙体，以覆盖率 ≥0.9 选墙；这是参考支持选择对照，不能称为最优可达上界。D5 使用初始池，D6 使用 R3 最终池。','',
        '| 对照 | BSP 空间 F1 | 历史空间 F1 |','|---|---:|---:|']
    for experiment in sorted({r['experiment'] for r in diag}):
        values=[]
        for co in ['known_bsp','historical']:
            rows=[r['metrics']['space_f1'] for r in diag if r['experiment']==experiment and r['cohort']==co and r['status']=='ok'];values.append(f'{statistics.mean(rows):.6f}' if rows else '失败')
        report.append('|'+experiment+'|'+'|'.join(values)+'|')
    report+=['','D4 修订说明：首轮按墙 ID 追加缺失真墙，历史案例仍残留被缩短的墙段，不是严格的正确墙体对照。正式 D4 使用完整正确竖向墙体替换受损竖向墙体，保留当前水平面和开口观测。首轮结果保存在 `foundation_original.json`，不用于声称“正确墙体仍失败”。',
        '', '## A2：规范共享界面与真实 EnergyPlus', '',
        '同一接口只计算一次，两个空间边界从同一几何反向派生；统一处理水平相交、共面分解与竖向分段。全部方法和参考模型使用同一实现。建筑空间原件保留；数值热工表示保留每个空间 ID，并记录逐空间面积/体积变化。', '',
        '| 方法 | 已知 BSP 成功/总数 | 历史成功/总数 |','|---|---:|---:|']
    for method in ['Reference','Full-V4','Local-Routing','RAEK-V5']:
        values=[]
        for co in ['independent','historical']:
            rows=[r for r in energy if r['method']==method and r['case_id'].startswith('independent')==(co=='independent')];values.append(f'{sum(r["status"]=="ok" for r in rows)}/{len(rows)}')
        report.append('|'+method+'|'+'|'.join(values)+'|')
    actual=sum(r.get('performance',{}).get('simulation_executed',False) and not r.get('performance',{}).get('cache_hit',False) for r in energy)
    hits=sum(r.get('performance',{}).get('cache_hit',False) for r in energy)
    changes=[r['canonical_summary']['absolute_area_delta_m2']/max(r['canonical_summary']['architectural_area_m2'],1e-12) for r in energy if r['canonical_summary']['architectural_area_m2']]
    report += ['',f'本轮记录 {len(energy)} 个工况；本轮调用真实引擎 {actual} 次，V5.1 内精确 IDF/天气/引擎内容缓存命中 {hits} 次。缓存来源逐条记录，失败与中断的开发轮保留在服务器；不能把这些缓存命中计为新调用。',
        f'150 份唯一几何预检查全部通过。逐建筑绝对空间面积变化之和/原面积的最大值为 {max(changes):.6%}。微小空间的相对面积变化可能很大，详见逐空间审计，不能仅据建筑总量判断其物理真实性。',
        '', '数值修订过程：r0 暴露窗面与宿主法向不一致；r1 拒绝坐标归并后消失的微小空间；r2 保留微小空间但预检查发现候选工具的 2.5 cm 线段过滤造成边界遗漏；r3 使用不丢段的边界分解并检查闭合、面积与体积守恒。所有失败轮单独归档，没有覆写 V5。',
        '', '热工数值修订既不证明新增墙体为真，也不改善原建筑空间 F1。本实验只检验下游模型可计算性。',
        '', '## A3：逐项候选修订', '', '| 版本 | 缺失墙覆盖率 | 假候选面积 m² | 执行次数/输入 | 不适用执行/输入 |','|---|---:|---:|---:|---:|']
    for variant in ['initial_original','initial_unified','global_dedup','storey_dedup','domain_refresh','target_anchors','all_fixes']:
        rows=[r for r in cand if r['variant']==variant];cov=mean(rows,'coverage')
        report.append(f'|{variant}|{cov:.6f}|{mean(rows,"false_candidate_area_m2"):.3f}|{mean(rows,"operation_executions"):.3f}|{mean(rows,"inapplicable_executions"):.3f}|')
    report+=['','以上为配对候选几何诊断。`global_dedup` 至 `all_fixes` 是逐项加入修订；`initial_unified` 单独量化共同裁剪、noding 与特征管线。覆盖率无分母的输入不参与该列平均。候选覆盖提高不能直接解释为最终重建改善。',
        '', '## A4：同池模型对照与冻结', '', '| 模型 | 建筑平均 Brier ↓ | 候选平均 Brier ↓ | AP ↑ |','|---|---:|---:|---:|']
    for row in models['scores']:report.append(f'|{row["model"]}|{row["group_mean_brier"]:.6f}|{row["brier"]:.6f}|{row["average_precision"]:.6f}|')
    report += ['',f'新开发建筑 8 栋、验证建筑 4 栋，全部缺损版本随建筑分组。已知 BSP 训练记录为 0。按验证集建筑平均 Brier 选择 `{models["selected_model"]}`，阈值 {models["selected_threshold"]}。来源/目标条件模型并未在该选择标准上胜出，主实验采用选中的统一模型；来源、目标和相关性证据仍进入适用性、假设验收和审计。',
        '', '## 可复核材料', '',
        '- `scripts/v5_1/foundation_diagnostics.py`：D1–D7 评估驱动。',
        '- `src/fur_v5_1/canonical.py`：共同共享界面与守恒检查。',
        '- `scripts/v5_1/foundation_energy.py`：固定旧结构的真实全年模拟。',
        '- `scripts/v5_1/candidate_diagnostics.py`、`train_evidence.py`：逐项基础对照与模型校准。',
        '- `results/v5_1/foundation_*.json`、`candidate_diagnostics.json`、`evidence_models.json`：紧凑结果。',
        '- 服务器 `experiments/v5_1/`：原始 IDF、SQL、日志、逐空间审计和失败轮。','']
    path=ROOT/'reports/v5_1/FOUNDATION_DIAGNOSTICS.md';path.parent.mkdir(parents=True,exist_ok=True);path.write_text('\n'.join(report),encoding='utf-8')
    gm=load(ROOT/'results/v5_1/model_geometry_diagnostics.json')
    more=['','## A4 补充：相同候选池的下游结果','','全部模型共用 0.6 阈值与同一 Cell 构造，验证集 32 个输入；每个建筑拥有相同数量的输入。下表不用于事后更改模型选择标准。','','| 池 | 模型 | Space F1 | 墙面 F1 | 所选面积精度 | 高置信错误/输入 | ECE |','|---|---|---:|---:|---:|---:|---:|']
    for pool in ['initial','acquired']:
        for model in ['Frozen-V4','Unified-C0.1','SourceTarget-C0.1']:
            rr=[r for r in gm if r['pool']==pool and r['model']==model]
            more.append(f'|{pool}|{model}|{mean(rr,"space_f1"):.6f}|{mean(rr,"wall_surface_f1"):.6f}|{mean(rr,"selected_area_precision"):.6f}|{mean(rr,"high_confidence_false_count"):.3f}|{mean(rr,"ece_10_bins"):.6f}|')
    invariants=load(ROOT/'results/v5_1/precision_invariants.json')
    controlled=[r for r in invariants if r['case_id'].startswith(('independent','v51_validation'))]
    more+=['','## A1 科学修订与新增不变量','',
        'A0 下游对照发现，三位小数 CCR 边界与观测墙的亚毫米偏移可被误当成新的真墙；高置信选择会产生极小伪空间。A0 校准成绩和冻结被明确撤回为开发记录，保存为 `_a0`，不作为最终模型结果。',
        'A1 采用共同 1 mm 推断精度，去除已由观测墙覆盖的重复候选，并保留全部非零 Cell 邻接线段。热工边界算法及 300 个全年工况未改变。详细过程见 `references/v5_1/SCIENTIFIC_REVISIONS.md`。',
        f'新增不变量：正确完整观测墙加入候选及辅助分割线但不选墙，{len(controlled)} 栋已知/验证受控建筑全部保持 Space F1=1，且无面积低于 0.01 m² 的伪空间。此检查仅用于基础正确性，不用于拟合已知测试建筑。','']
    path.write_text(path.read_text(encoding='utf-8')+'\n'.join(more)+'\n',encoding='utf-8')
    files=[p for d in ['src/fur_v5_1','scripts/v5_1','references/v5_1'] for p in (ROOT/d).glob('*') if p.is_file() and p.suffix in ['.py','.ps1','.md']]+[ROOT/'configs/v5_1/evidence_model.json']
    freeze={'phase':'A','timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':platform.python_version(),
        'files':{str(p.relative_to(ROOT)):sha256(p) for p in files},'diagnostic_buildings':15,'known_bsp_energy_success':sum(r['status']=='ok' for r in known),'known_bsp_energy_total':72,
        'evidence_model_sha256':sha256(ROOT/'configs/v5_1/evidence_model.json'),'foundation_report_sha256':sha256(path),'status':'foundation passed; Phase B may begin'}
    assert all(r['status']=='ok' for r in known),'Required 72-case numerical gate has unresolved failures'
    dump(ROOT/'configs/v5_1/foundation_freeze.json',freeze);print('PHASE A FROZEN',freeze['timestamp_utc'],flush=True)

if __name__=='__main__':run()
