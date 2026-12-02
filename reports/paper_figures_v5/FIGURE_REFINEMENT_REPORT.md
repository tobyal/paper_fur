# Paper Figures V5 定向精修

2026-12-03（Asia/Shanghai）。基于 `research/paper-figures-v4` / `62429058661613dc6a003ce698f5eab7faf40ea1`，保持现有实验、案例及统计总体。无训练、推断、参数搜索、bootstrap或EnergyPlus重跑。

[图册](../../figures/paper_v5/index.html) · [Table 12](../../results/paper_figures_v5/tables/Table_12_transformation_outcomes.md)。

| 图 | 实际修改 | 科学核验 | 正文候选与剩余组版建议 |
|---|---|---|---|
| [7](../../figures/paper_v5/main/Fig_07.pdf) | 四类生成建筑统一同坐标叠加与真实差异放大；歧义图标为预设参考。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_07.json)；完整队列保留 | 已达正文候选；四类同坐标墙线叠加及差异局部可辨；Weak grid位移真实保留。180 mm跨栏使用。 |
| [8](../../figures/paper_v5/main/Fig_08.pdf) | 保留二维干预，补水平 union 核验、目标层不变和几何图例。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_08.json)；完整队列保留 | 已达正文候选；H0/H3 union核验可读；R1/R2与R3/R4目标层相同，四类几何图例颜色一致。 |
| [9](../../figures/paper_v5/main/Fig_09.pdf) | 保留五统计面板，补四个关键覆盖率及建筑均值含义。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_09.json)；完整队列保留 | 已达正文候选；五子图及11栋散点完整；关键覆盖率直接标出，均值文字未遮挡数据。 |
| [10](../../figures/paper_v5/main/Fig_10.pdf) | 标远端/目标层高程，区分候选、支持重叠与恢复墙。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_10.json)；完整队列保留 | 已达正文候选；远端与目标层高程、橙色候选和青色恢复墙可分；R3/R4真实指标保留。 |
| [11](../../figures/paper_v5/main/Fig_11.pdf) | 压缩条件分布，保留四组配对和原95%区间，标R3−R4均值。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_11.json)；完整队列保留 | 已达正文候选；四指标及四计划配对完整；原95%区间和n=9/11保留；压缩后行间可读。 |
| [12](../../figures/paper_v5/main/Fig_12.pdf) | 缩小建筑定位图、统一列标题、补实际合并/分隔局部放大及网纹图例。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_12.json)；完整队列保留 | 已达正文候选；三案例六列平面对照完整；新增1196/2193局部对照清楚，网纹图例可辨。定位模型较小，精读可用独立子图。 |
| [13](../../figures/paper_v5/main/Fig_13.pdf) | 补建筑楼层、全楼指标口径与缺失参考邻接语义。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_13.json)；完整队列保留 | 已达正文候选；孤立节点、合并网纹和缺失参考邻接仍可见；指标明确标全楼。 |
| [14](../../figures/paper_v5/main/Fig_14.pdf) | 标三方法恢复—错误新增均值；保留大误差点及Clean NA。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_14.json)；完整队列保留 | 已达正文候选；完整高值离群点保留；三方法均值位于空白区域；六统计面板可读。 |
| [15](../../figures/paper_v5/main/Fig_15.pdf) | 统一三机制名称及代码对应，标H3均值和重复点含义。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_15.json)；完整队列保留 | 已达正文候选；冻结/适配/联合名称及三H3均值清楚；重合点数量和建筑级差值保留。 |
| [16](../../figures/paper_v5/main/Fig_16.pdf) | 保留c50同分数机制，补长度/共享边/真实指标和成对条件数、12栋建筑。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_16.json)；完整队列保留 | 已达正文候选；Cell 2/7共享边c50及未选到选中可辨；森林图明确成对条件，完整负向错误新增值保留。 |
| [17](../../figures/paper_v5/main/Fig_17.pdf) | 删除过时display_faces，F1统一c44；扩大几何、压缩身份表、说明箭头不是法向。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_17.json)；完整队列保留 | 已达正文候选；平面A1/A2、热区T1/T2与边界标识清楚；偏移箭头明确不是法向，RDF关系未遮挡。 |
| [18](../../figures/paper_v5/main/Fig_18.pdf) | 以实际K1为中心连接D1、VG1与F1/A/T/Task；扩大真实B观测、压缩两表。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_18.json)；完整队列保留 | 已达正文候选；K1中心断言到D1、VG1与C依赖路径清楚；真实邻层观测图扩大，三行表格可读。 |
| [19](../../figures/paper_v5/main/Fig_19.pdf) | 统一真实对象别名，Q1–Q4完整路径；明确hostedBy删除拒绝原因与恢复IDF一致性。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_19.json)；完整队列保留 | 已达正文候选；Q1–Q4完整，Task可见；W1/B1图谱与几何一致，删除拒绝及恢复IDF状态清楚。 |
| [20](../../figures/paper_v5/main/Fig_20.pdf) | 目标楼层定位、共享界面I1、与17/18一致的对象别名；保存IDF的完整楼层及局部B1/W1。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_20.json)；完整队列保留 | 已达正文候选；a–h顺序、目标层、I1、完整保存IDF楼层及B1/W1定位清楚；月度整楼输出保留。图高宜整页跨栏。 |
| [21](../../figures/paper_v5/main/Fig_21.pdf) | 微调残差嵌图间距，完整残差和重复记录保留。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_21.json)；完整队列保留 | 已达正文候选；四组年度对应及完整残差保留；重复记录数量可读，嵌图与坐标标签分离。 |
| [22](../../figures/paper_v5/main/Fig_22.pdf) | 图形逐字节沿用V4；图注补实际参考峰周小时索引及残差方向。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_22.json)；完整队列保留 | 已达正文候选；直接检查V4复用的六面板；月度、小时、残差完整，大制冷偏差未裁切。 |
| [23](../../figures/paper_v5/main/Fig_23.pdf) | 补Differential cooling两尺度均值，完整三建筑/H0/H3口径不变。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_23.json)；完整队列保留 | 已达正文候选；Differential cooling两尺度六均值可读；Observed叉号、5%/10%阈值和大误差点可见。 |
| [24](../../figures/paper_v5/main/Fig_24.pdf) | 按展示楼层重算共享色标；移除重复零误差图，明确零覆盖网纹与完整全楼数据保留。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_24.json)；完整队列保留 | 已达正文候选；展示层共享误差色标约±1.7 MWh，R16的EGKR局部正误差突出；三行语义及零覆盖说明清楚，无负零。 |
| [25](../../figures/paper_v5/main/Fig_25.pdf) | 显式A1/T1/R13、A2/T2/R14链；区分工程对应与评价映射，空间同色、四模型数据不变。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_25.json)；完整队列保留 | 已达正文候选；最终主图与独立映射链均复查；A1/T1/R13、A2/T2/R14两类关系和同色区域清楚，四模型点保留。 |
| [26](../../figures/paper_v5/main/Fig_26.pdf) | 扩大真实坐标嵌图，显示Observed与EGKR；完整阈值失败点保留。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_26.json)；完整队列保留 | 已达正文候选；放大图同时容纳Observed和EGKR；外部完整坐标保留所有阈值失败点。 |
| [27](../../figures/paper_v5/main/Fig_27.pdf) | 保留完整两基线迁移；主图仅分尺度/通道，完整16分层与工况转辅助板。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_27.json)；完整队列保留 | 已达正文候选；两基线各48任务及四种迁移完整；六面板消除工况重复，分尺度/通道可读。 |
| [28](../../figures/paper_v5/main/Fig_28.pdf) | 压缩真实工况表、两空间误差图共用色条并明确参考方向。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_28.json)；完整队列保留 | 已达正文候选；共同观测与预设结构区分；四关键均值、两实际案例、共享制冷差异色条完整可见。 |
| [29](../../figures/paper_v5/main/Fig_29.pdf) | 保留删除墙、四空间输出、真实关系与八任务，补成功EGKR完整IDF BEM及窗口定位。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_29.json)；完整队列保留 | 已达正文候选；两输入与四输出空间数、W2/B1/T3关系、成功完整BEM和窗口定位可读；八仿真任务未重复绘制。 |
| [30](../../figures/paper_v5/main/Fig_30.pdf) | 图形及独立面板逐字节保留V4；补16行Table 12与实际失败原因。 | [保存数据、对象及源哈希](../../results/paper_figures_v5/plot_data/Fig_30.json)；完整队列保留 | 已达正文候选；原状态矩阵逐字节保留；模型失败和下游未执行明显区分。正文建议优先Table12。 |

Fig.1–6原样引用V3；Fig.22与30逐项哈希一致复用V4。旧正向、负向案例和原始全图保持可追溯。V5继承的历史摘录仅作来源存档；当前17/18绘图入口统一c44，旧c42完整案例仍在V3/V4。
