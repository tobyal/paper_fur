"""Publish local repository entry points from completed, verified records."""
import datetime,subprocess,re,collections
from common import *

def main():
    a=load(RESULTS/'delivery_audit.json');energy=load(RESULTS/'C5_energy_execution.json')
    counts={role:(sum(r['status']=='ok' for r in energy if r['role']==role),sum(r['role']==role for r in energy)) for role in ['Paper-compatible','Integrated-EGKR']}
    section=f'''<!-- FINAL_CONSOLIDATION_START -->
## Integrated-EGKR 核心确认与条件性扩展

分支 `research/final-consolidation`，基于 Paper 冻结提交 `0b33a84`。完成 C1–C5 与独立 X1–X5；46/46 历史输入保留原 Full-V4 建筑空间，原 V4/Paper 冻结资产通过逐文件散列核验。

全部 {a['task_memberships']} 条工程任务均有最终记录；{a['unique_actual_sources']} 个唯一实际求解源，其中 {a['annual_sql_verified']} 个成功年度 SQL 通过逐空间 8760 小时及能量守恒核验。C3 为 54/54，外围护控制 8/8；公开 C5 分别为 Paper-compatible {counts['Paper-compatible'][0]}/{counts['Paper-compatible'][1]}、Integrated-EGKR {counts['Integrated-EGKR'][0]}/{counts['Integrated-EGKR'][1]}。转换、资源限制及求解失败保留在分母中。

共同 BEM 下，相对 CCR 有 32/48 条记录由不充分变充分，相对仅观测模型为 4/48；这些条件/尺度/通道记录来自三栋建筑。X1 未证明普遍独立优势，X2 支持历史条件性来源替代，X3 没有增量速度收益，X4 仅为预计算候选的预算分配，X5 未发现首次充分位于中间状态的例子。

- [核心证据总报告](reports/final_consolidation/CORE_RESEARCH_EVIDENCE.md) · [贡献—证据索引](reports/final_consolidation/CONTRIBUTION_EVIDENCE_INDEX.md)
- [方法与范围](reports/final_consolidation/CORE_METHOD_AND_SCOPE.md) · [公开应用与失败](reports/final_consolidation/C5_PUBLIC_APPLICATION.md) · [扩展准入结论](reports/final_consolidation/extensions/EXTENSION_EVIDENCE_INDEX.md)
- [复现说明](reports/final_consolidation/REPRODUCIBILITY.md) · [建筑配对统计](results/final_consolidation/building_paired_statistics.json) · [真实求解审计](results/final_consolidation/delivery_audit.json)
- [紧凑结果](results/final_consolidation/) · [实际几何示例](results/final_consolidation/figures/) · [交付清单](results/final_consolidation/delivery_manifest.json)

原始观测、图谱、IDF、SQL 和逐时结果留在服务器；Git/本机只同步代码、配置、紧凑结果、定性图与报告。本轮不生成最终论文正文或概念框架图。
<!-- FINAL_CONSOLIDATION_END -->
'''
    path=ROOT/'README.md';text=path.read_text(encoding='utf-8')
    if '<!-- FINAL_CONSOLIDATION_START -->' in text:text=re.sub(r'<!-- FINAL_CONSOLIDATION_START -->.*?<!-- FINAL_CONSOLIDATION_END -->\n?',section,text,flags=re.S)
    else:
        title,body=text.split('\n',1);text=title+'\n\n'+section+'\n'+body.lstrip('\n')
    path.write_text(text,encoding='utf-8')
    files=[p for folder in ['src/fur_final','scripts/final_consolidation','configs/final_consolidation'] for p in (ROOT/folder).rglob('*') if p.is_file() and p.suffix in ['.py','.json'] and p.name!='delivery_source_snapshot.json']
    dump(CONFIG/'delivery_source_snapshot.json',{'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'purpose':'final code/config delivery snapshot, not pre-experiment preregistration','parent_commit':'0b33a84de20c426c7e630e416c7f2a0abc384092','files':{str(p.relative_to(ROOT)):sha256(p) for p in sorted(files)}})
    print('README AND FINAL SOURCE SNAPSHOT',len(files),flush=True)

if __name__=='__main__':main()
