# C1：冻结恢复结果与集成等价性

46/46 输入完成。四个角色为 CCR-Full、GeometryEvidence、Full-V4、Integrated-EGKR。前三者的测量结果按原路径和 SHA256 复用；Integrated 的结构指标只在物理墙和原始建筑空间一致性通过后继承。共同热模型的新增性能另在 C3 评价，不计作新的结构精度收益。

| variant | condition | method | members | space_f1 | adjacency_f1 | missing_wall_recall |
| --- | --- | --- | --- | --- | --- | --- |
| clean | H0 | CCR-Full | 12 | 0.99731 | 0.99390 | NA |
| clean | H0 | Full-V4 | 12 | 0.99577 | 0.98943 | NA |
| clean | H0 | GeometryEvidence | 12 | 0.99577 | 0.98943 | NA |
| clean | H0 | Integrated-EGKR | 12 | 0.99577 | 0.98943 | NA |
| clean | H3 | CCR-Full | 12 | 0.99506 | 0.98254 | NA |
| clean | H3 | Full-V4 | 12 | 0.99577 | 0.98943 | NA |
| clean | H3 | GeometryEvidence | 12 | 0.99352 | 0.97807 | NA |
| clean | H3 | Integrated-EGKR | 12 | 0.99577 | 0.98943 | NA |
| missing_interior_L3_S31 | H0 | CCR-Full | 11 | 0.78365 | 0.55065 | 0.00000 |
| missing_interior_L3_S31 | H0 | Full-V4 | 11 | 0.99246 | 0.98251 | 0.99765 |
| missing_interior_L3_S31 | H0 | GeometryEvidence | 11 | 0.99001 | 0.96952 | 0.99579 |
| missing_interior_L3_S31 | H0 | Integrated-EGKR | 11 | 0.99246 | 0.98251 | 0.99765 |
| missing_interior_L3_S31 | H3 | CCR-Full | 11 | 0.78365 | 0.55065 | 0.00000 |
| missing_interior_L3_S31 | H3 | Full-V4 | 11 | 0.97218 | 0.93842 | 0.91794 |
| missing_interior_L3_S31 | H3 | GeometryEvidence | 11 | 0.79160 | 0.54917 | 0.28323 |
| missing_interior_L3_S31 | H3 | Integrated-EGKR | 11 | 0.97218 | 0.93842 | 0.91794 |


输入 SHA、最终候选池、重算概率、选中物理面、建筑空间、原始邻接、外部面/窗口以及 RDF 边界回读分别检查。原建筑空间与冻结原结果等价为 46/46。不能只凭 Space F1 相同声称实现相同。

结论：知识集成保留了已有 Full-V4 的历史结构恢复能力；没有证据表明静态 RDF 本身进一步提高结构精度。首次构造 Observed-Partial 时的空候选索引错误属于新驱动脚本缺陷，已修正并保留失败日志；原 V4 文件未修改。

逐例指标与来源：[C1_cases.json](../../results/final_consolidation/C1_cases.json)、[C1_summary.csv](../../results/final_consolidation/C1_summary.csv)；独立建筑空间核对：[C1_independent_architectural_check.json](../../results/final_consolidation/C1_independent_architectural_check.json)；驱动：[core.py](../../scripts/final_consolidation/core.py)。

建筑配对统计见 [building_paired_statistics.json](../../results/final_consolidation/building_paired_statistics.json)：每栋先对 H0/H3 的有效配对取平均，再以整栋为单位 bootstrap 10,000 次，报告有效分母、配对均值、标准差及描述性 95% 区间。clean 的缺失墙分母为零时保留 NA，不补零。
