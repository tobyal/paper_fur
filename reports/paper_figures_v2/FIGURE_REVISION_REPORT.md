# Paper Figures V2 逐图修改报告

完成日期：2026-12-02（Asia/Shanghai）。分支 `research/paper-figures-v2`；V1 来源提交 `d909132c5c9d25c7f37c2208c1c4fe1c486b4d04`。

完成 **40 组 V2 图、333 张主板独立子图**，另保留 47 张完整案例附板子图。所有主组及独立子图均提供 PNG/PDF/SVG。未重训练、调参、执行新推断或运行 EnergyPlus。数据、RDF、IDF、SQL、逐时流留在服务器，交付绘图代码、紧凑绘图数据、图件和报告。

[HTML 图册](../../figures/paper_v2/index.html) · [总览](../../figures/paper_v2/contact_sheets/ALL.jpg) · [英文 captions](FIGURE_CAPTIONS.md) · [验证记录](../../results/paper_figures_v2/validation.json)。

结构性重绘（36 组）：A01, A02, A03, A04, D01, D03, D04, D05, E01, E02, E04, E06, K01, K02, K03, K04, K05, K07, L01, Q02, Q03, Q04, Q05, Q07, R01, R02, R03, R04, R05, S02, S03, S04, X01, X02, X03, X04。

统计形式改进：Q01, Q02, Q03, Q04, Q05, Q07, E01, E02, E03, S01, S02, S03, S04, X01, X02, X03, X04。

工程/知识渲染改进：D01, D03, D04, D05, R01, R02, R03, R04, R05, K01, K02, K03, K04, K05, K07, E04, E06, L01, L02, A01, A02, A03, A04, X01, X02, X04。

科学口径修正：D01, D05, R02, R03, R04, R05, Q01, Q04, Q07, K03, K07, E04, E06, S02, S04, L01, A01, A03, A04, X02, X03, X04。这些类别可重叠，不相加作为组数。

关键核验：5273 c85 确实选中并在最终结构形成 5.4 m 墙，不误写成已拒绝；R3/R4 分别读取真实候选/推断状态并复核目标 Space/Adjacency 指标；公开 77/124 几何标高不能称物理楼层；2193 CCR 无重叠产生零映射，不能称原生房间零负荷；Knowledge B 为事后验证，不回写为 A 的冻结决策来源；所有热需求均为 EnergyPlus 模拟值。

渲染说明：三维层、组合板中的图谱预览嵌入位图；统计及平面为矢量，独立知识图 PDF/SVG 为 Graphviz 直接生成的真矢量。剖切/楼层爆炸/共面构件独立视图仅为显示，原始几何不修改；IDF 宿主面按其实际窗多边形做显示遮罩，避免共面遮挡。大图为审阅板，论文排版应使用独立子图；未将40组预先压缩为论文主图。

## D01

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 四类数据缺乏明确分组；新建筑空间组织被统一透明外观掩盖。 |
| V2 modifications | 四类队列明确唯一建筑数 12/12/2/4；四种生成家族使用相同剖切和平面表达；历史子集计数另列数据表。 |
| Data checks | 所有面、候选、选中状态、评价指标从冻结文件读取；只进行渲染和记录一致性检查。 |
| Visual improvements | 四类数据以分组几何与真实平面区分；新建筑重复网格、弱网格、走廊形态可辨，公开规模口径已修正。 |
| Remaining issues | 规模是当前实验的唯一建筑子集；公开模型无独立结构真值。 |
| Output paths | [PNG](../../figures/paper_v2/01_datasets/D01.png) · [PDF](../../figures/paper_v2/01_datasets/D01.pdf) · [SVG](../../figures/paper_v2/01_datasets/D01.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/D01.json) |

## D03

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 缺墙、水平退化和跨层移除的整体外观近似，目标层与邻层未分开。 |
| V2 modifications | 同楼目标层与邻层分开展示；剖切显示实际物理墙，平面叠加缺失墙及水平面；目标层不变检查见 R03。 |
| Data checks | 所有面、候选、选中状态、评价指标从冻结文件读取；只进行渲染和记录一致性检查。 |
| Visual improvements | 缺墙评价叠加、水平分片和邻层移除分开显示；目标楼层与局部范围保持一致。 |
| Remaining issues | 参考墙仅评价叠加；低剖切与三维深度排序是显示处理。 |
| Output paths | [PNG](../../figures/paper_v2/01_datasets/D03.png) · [PDF](../../figures/paper_v2/01_datasets/D03.pdf) · [SVG](../../figures/paper_v2/01_datasets/D03.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/D03.json) |

## D04

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 全楼外观弱化真实水平分片；接缝与物理墙容易混淆。 |
| V2 modifications | 真实水平面单独斜视；统一范围平面与接缝放大；物理墙深灰、对应墙接缝青绿、非对应接缝紫色点线、缺失参考墙橙色虚线；保存同层覆盖并集面积。 |
| Data checks | 所有面、候选、选中状态、评价指标从冻结文件读取；只进行渲染和记录一致性检查。 |
| Visual improvements | 统一范围的水平表达和局部对照可辨；对应物理墙的接缝为青色，非对应接缝为紫色点线，不将任意接缝画成墙。 |
| Remaining issues | 0.03 m 接缝对应判断仅用于事后显示；几何覆盖一致不代表工程信息一致。 |
| Output paths | [PNG](../../figures/paper_v2/01_datasets/D04.png) · [PDF](../../figures/paper_v2/01_datasets/D04.pdf) · [SVG](../../figures/paper_v2/01_datasets/D04.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/D04.json) |

## D05

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 历史与新建筑的条件排列松散；协议差异依靠说明框。 |
| V2 modifications | 历史 X2 与新 Paper 各自构成独立 2×2 输入矩阵；核验所有八个观测文件存在，不允许回退至其他条件；显示偏移不修改数据。 |
| Data checks | 所有面、候选、选中状态、评价指标从冻结文件读取；只进行渲染和记录一致性检查。 |
| Visual improvements | 历史与新建筑各自按四条件分组；三层显示窗口和爆炸间距使邻层有无可见，目标层标识清楚。 |
| Remaining issues | 历史与 Paper 是两个不同实际协议；三个显示楼层不代表模型仅有三层。 |
| Output paths | [PNG](../../figures/paper_v2/01_datasets/D05.png) · [PDF](../../figures/paper_v2/01_datasets/D05.pdf) · [SVG](../../figures/paper_v2/01_datasets/D05.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/D05.json) |

## R01

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 40 子图反复显示全楼，目标分区和局部细节太小。 |
| V2 modifications | 主板采用三栋不同建筑，每栋一个全楼定位和五种方法同层空间分区；四栋完整局部对照另存独立案例板；加入真实空间/邻接指标及正确、缺失、错误墙评价层。 |
| Data checks | 所有面、候选、选中状态、评价指标从冻结文件读取；只进行渲染和记录一致性检查。 |
| Visual improvements | 主板减少重复全楼模型，三案例的分区、缺墙和恢复墙可直接比较；高分辨率查看 CCR 与 Integrated 平面。四完整案例另有附板。 |
| Remaining issues | 主板三案例是诊断展示；四完整案例均保留。标题 F1 为整例，平面为一个楼层。 |
| Output paths | [PNG](../../figures/paper_v2/02_reconstruction/R01.png) · [PDF](../../figures/paper_v2/02_reconstruction/R01.pdf) · [SVG](../../figures/paper_v2/02_reconstruction/R01.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/R01.json) |

## R02

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 局部裁剪过小、缺乏定位；5273 高亮候选的实际选择状态不清。 |
| V2 modifications | 逐候选核对 ID、概率、选择记录、最终重叠；5273 c85 实际选中并形成 5.4 m 错墙。各案例有全层定位、参考、观测、独立候选状态和最终结构，扩大局部上下文；另有真实拒绝的伪候选。 |
| Data checks | 所有面、候选、选中状态、评价指标从冻结文件读取；只进行渲染和记录一致性检查。 |
| Visual improvements | 每类候选都有楼层定位与共同局部范围；接受、拒绝及最终误加状态分开，5273 的实际误加墙保留。 |
| Remaining issues | 0.1 m 短候选不能承担整墙恢复功劳；诊断例按实际现象选择，不估总体频率。 |
| Output paths | [PNG](../../figures/paper_v2/02_reconstruction/R02.png) · [PDF](../../figures/paper_v2/02_reconstruction/R02.pdf) · [SVG](../../figures/paper_v2/02_reconstruction/R02.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/R02.json) |

## R03

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | R3/R4 原图未同时展示各自候选和最终分区，输入相同不能证明输出相同。 |
| V2 modifications | R3/R4 各自读取真实观测、prepared、inference 与最终 state，构成独立完整链；R3 明确为冻结基线复用，R4 为已有删除干预结果；验证输入哈希、目标选择数、最终新增墙 ID 及目标物理墙不变。 |
| Data checks | 所有面、候选、选中状态、评价指标从冻结文件读取；只进行渲染和记录一致性检查。 |
| Visual improvements | 高分辨率查看两条路径：金色目标层与上下支持层可辨，R3/R4 候选、最终分区及空间数分别展示。修复了窗口底标高误当楼层造成的过密爆炸。 |
| Remaining issues | R3 明确复用冻结 V4；R4 是既有干预结果。原始 A 特征精确来源未知，不补造。 |
| Output paths | [PNG](../../figures/paper_v2/02_reconstruction/R03.png) · [PDF](../../figures/paper_v2/02_reconstruction/R03.pdf) · [SVG](../../figures/paper_v2/02_reconstruction/R03.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/R03.json) |

## R04

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 候选、评分、拒绝和最终空间之间联系弱；来源数量柱图信息密度低。 |
| V2 modifications | 分开观测、候选、概率/接受和实际最终空间；移除来源数量柱图；小概率采用科学计数法；接受状态来自原始推断日志，无事后因果解释。 |
| Data checks | 所有面、候选、选中状态、评价指标从冻结文件读取；只进行渲染和记录一致性检查。 |
| Visual improvements | 历史和新建筑各自呈现观测、候选和最终结果；极低概率采用科学计数，拒绝状态可读。 |
| Remaining issues | 新建筑候选存在而真正缺墙恢复为零；小概率和拒绝状态不被美化。 |
| Output paths | [PNG](../../figures/paper_v2/02_reconstruction/R04.png) · [PDF](../../figures/paper_v2/02_reconstruction/R04.pdf) · [SVG](../../figures/paper_v2/02_reconstruction/R04.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/R04.json) |

## R05

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 拓扑需要明确孤立节点、参考匹配以及缺失/错误边。 |
| V2 modifications | 绘制所有实际空间节点（含孤立和未匹配节点），平面分区分色；匹配、缺失、错误边区分，保留完整匹配 ID 与实际邻接 F1。 |
| Data checks | 所有面、候选、选中状态、评价指标从冻结文件读取；只进行渲染和记录一致性检查。 |
| Visual improvements | 空间填色、全部节点及匹配身份同时保留；孤立节点没有省略，正确、缺失及错误邻接线型不同。 |
| Remaining issues | 匹配基于保存的 IoU 评价；楼层视图不包含跨层板邻接。 |
| Output paths | [PNG](../../figures/paper_v2/02_reconstruction/R05.png) · [PDF](../../figures/paper_v2/02_reconstruction/R05.pdf) · [SVG](../../figures/paper_v2/02_reconstruction/R05.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/R05.json) |

## Q01

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 完全等价方法重复显示；Clean recall 空板无有效分母。 |
| V2 modifications | 逐建筑散点与均值；图中合并结构完全等价的 Full-V4/Integrated（原表保留两角色）；Clean 的恢复召回分母不存在，在图注直接标 NA。 |
| Data checks | 原始建筑级值、计划/有效样本量、冻结概率和已有 CI；无新显著性检验。 |
| Visual improvements | 建筑原始点叠加均值，Clean 与 Missing 分面；等价方法合并显示并保留原角色数据，无分母 recall 不再占空板。 |
| Remaining issues | 历史数据不再是新盲测；重复 H 条件不当独立建筑。 |
| Output paths | [PNG](../../figures/paper_v2/03_recoverability_analysis/Q01.png) · [PDF](../../figures/paper_v2/03_recoverability_analysis/Q01.pdf) · [SVG](../../figures/paper_v2/03_recoverability_analysis/Q01.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/Q01.json) |

## Q02

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 按建筑 ID 连线暗示连续趋势；十张重复形式子图难比较。 |
| V2 modifications | 三张森林图合并原十张编号连线；H0/H3 保留建筑内真实差值与零/负值；95% CI 只附在原统计定义的建筑内 H 平均行，未将其冒充单 H 条件 CI。 |
| Data checks | 原始建筑级值、计划/有效样本量、冻结概率和已有 CI；无新显著性检验。 |
| Visual improvements | 离散建筑改为配对差值及已有区间；零参考线清楚，零差及负差保留。 |
| Remaining issues | CI 只用于已有建筑内 H 平均统计；图中 C/M 表示 Clean/Missing，GE 表示 GeometryEvidence。 |
| Output paths | [PNG](../../figures/paper_v2/03_recoverability_analysis/Q02.png) · [PDF](../../figures/paper_v2/03_recoverability_analysis/Q02.pdf) · [SVG](../../figures/paper_v2/03_recoverability_analysis/Q02.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/Q02.json) |

## Q03

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 历史 H0/H3 与新 Paper 协议混排；缺少同建筑退化差值。 |
| V2 modifications | 历史 H0/H3 限定同一建筑配对差值；三个重建指标和候选覆盖单独定义；新 Paper 结果移入 Q05，避免跨协议合并。 |
| Data checks | 原始建筑级值、计划/有效样本量、冻结概率和已有 CI；无新显著性检验。 |
| Visual improvements | 历史 H0/H3 配对变化单独表达；新建筑结果已移出，退化和保持能直接比较。 |
| Remaining issues | 原实验配置有差别，不能推成纯知识约束因果效果。 |
| Output paths | [PNG](../../figures/paper_v2/03_recoverability_analysis/Q03.png) · [PDF](../../figures/paper_v2/03_recoverability_analysis/Q03.pdf) · [SVG](../../figures/paper_v2/03_recoverability_analysis/Q03.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/Q03.json) |

## Q04

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 离散条件被连线；重叠记录与有效分母不够清楚。 |
| V2 modifications | R1–R4 分布/均值点图加四组配对森林图；覆盖/召回有效 n=9，空间/邻接 n=11；保留原 bootstrap CI，不连接离散对比。 |
| Data checks | 原始建筑级值、计划/有效样本量、冻结概率和已有 CI；无新显著性检验。 |
| Visual improvements | 四条件使用离散点及计数处理重合；召回与空间指标各自分母明确，没有跨建筑趋势折线。 |
| Remaining issues | 覆盖/召回有效建筑9，空间/邻接11；无新 bootstrap。 |
| Output paths | [PNG](../../figures/paper_v2/03_recoverability_analysis/Q04.png) · [PDF](../../figures/paper_v2/03_recoverability_analysis/Q04.pdf) · [SVG](../../figures/paper_v2/03_recoverability_analysis/Q04.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/Q04.json) |

## Q05

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 历史与新建筑不可混合解释；重叠点掩盖完整覆盖但零恢复。 |
| V2 modifications | 历史与新队列分开；重合坐标按计数缩放并作仅显示微偏移，精确原值保留；吸收原 L03 的 R3/R4 对照，明确新 R3 覆盖 100% 但真实恢复 0。 |
| Data checks | 原始建筑级值、计划/有效样本量、冻结概率和已有 CI；无新显著性检验。 |
| Visual improvements | 历史与新分布分面；候选覆盖为1但恢复为0的重合记录有数量标识，没有用点遮盖零恢复。 |
| Remaining issues | 不同协议与分布分面，不合并回归；完整覆盖不等于可接受恢复。 |
| Output paths | [PNG](../../figures/paper_v2/03_recoverability_analysis/Q05.png) · [PDF](../../figures/paper_v2/03_recoverability_analysis/Q05.pdf) · [SVG](../../figures/paper_v2/03_recoverability_analysis/Q05.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/Q05.json) |

## Q07

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 概率精度和通过集合表达不足；并行守卫不能画成串行因果漏斗。 |
| V2 modifications | 每个真实候选保存并显示原始概率，均值改为最大值标记；守卫按并行条件及交集呈现，不构造漏斗；真值只用于事后评价标签，未调用推断/训练。 |
| Data checks | 原始建筑级值、计划/有效样本量、冻结概率和已有 CI；无新显著性检验。 |
| Visual improvements | 概率分布与守卫集合分开；通过概率但未满足其他条件的候选保留，避免误画串行因果漏斗。 |
| Remaining issues | 判别器数值分解不是因果归因；没有改阈值或重拟合。 |
| Output paths | [PNG](../../figures/paper_v2/03_recoverability_analysis/Q07.png) · [PDF](../../figures/paper_v2/03_recoverability_analysis/Q07.pdf) · [SVG](../../figures/paper_v2/03_recoverability_analysis/Q07.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/Q07.json) |

## K01

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 逐行三元组重复对象；节点数量不能代替真实工程网络。 |
| V2 modifications | 节点/边数量移表；用 RDF 中真实存在的各类型节点及最短实际路径构成连通网络；单节点单次显示，完整 URI 可追踪。 |
| Data checks | 每条边核验 authoritative Turtle，节点仅一次显示；几何版本及 URI 记录到 plot_data。 |
| Visual improvements | 单一 RDF 身份合并为类型化节点，真实连通局部具有方向；网络规模与有效性不混同。 |
| Remaining issues | 连通性、类型数或边数不是知识质量指标；网络是固定实际局部。 |
| Output paths | [PNG](../../figures/paper_v2/04_engineering_knowledge/K01.png) · [PDF](../../figures/paper_v2/04_engineering_knowledge/K01.pdf) · [SVG](../../figures/paper_v2/04_engineering_knowledge/K01.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/K01.json) |

## K02

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 构件与 RDF 身份对应不足；共面边界容易互相遮挡。 |
| V2 modifications | 全层定位、真实局部构件与连通 RDF 共用节点编号；共面边界合并标签 1/2，另附四构件各自原形，不偏移原始坐标；吸收真实建筑空间/热区面积映射，不虚构一对多拆分。 |
| Data checks | 每条边核验 authoritative Turtle，节点仅一次显示；几何版本及 URI 记录到 plot_data。 |
| Visual improvements | 高分辨率检查实际 RDF 与四构件独立视图；共享共面对象用共同标签并另列几何，修复遮挡且未移动真实坐标。 |
| Remaining issues | 共面对象的空间视图共享标签；独立小图不改变坐标。矩阵保留实际一一对应。 |
| Output paths | [PNG](../../figures/paper_v2/04_engineering_knowledge/K02.png) · [PDF](../../figures/paper_v2/04_engineering_knowledge/K02.pdf) · [SVG](../../figures/paper_v2/04_engineering_knowledge/K02.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/K02.json) |

## K03

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | A/B/C 层割裂；事后验证可能被误读为冻结判别器原始证据。 |
| V2 modifications | 以真实墙断言为中心连接 A、B、C 层；保留三种边语义；冻结特征/概率和实际几何并置；原始观测来源 Unknown 明示。 |
| Data checks | 每条边核验 authoritative Turtle，节点仅一次显示；几何版本及 URI 记录到 plot_data。 |
| Visual improvements | 高分辨率检查连通 A/B/C 关系和实际候选37几何；Unknown 原始来源与事后几何验证明确区分。 |
| Remaining issues | 原始 A 来源 Unknown；B 是事后验证，C 是工程依赖，不是单墙热效应。 |
| Output paths | [PNG](../../figures/paper_v2/04_engineering_knowledge/K03.png) · [PDF](../../figures/paper_v2/04_engineering_knowledge/K03.pdf) · [SVG](../../figures/paper_v2/04_engineering_knowledge/K03.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/K03.json) |

## K04

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 查询数量不能替代实际返回路径与建筑对象。 |
| V2 modifications | 每个实际查询返回行对应真实连通路径、对象和几何；数量移入查询表，不能代表图谱质量；无 geometryRef 的返回对象明确限制定位精度。 |
| Data checks | 每条边核验 authoritative Turtle，节点仅一次显示；几何版本及 URI 记录到 plot_data。 |
| Visual improvements | 实际返回路径、对应构件和楼层上下文同组排列；图谱不是单独查询计数柱图。 |
| Remaining issues | 各查询展示一个真实返回行；查询计数保留在表，不能代替工程准确性。 |
| Output paths | [PNG](../../figures/paper_v2/04_engineering_knowledge/K04.png) · [PDF](../../figures/paper_v2/04_engineering_knowledge/K04.pdf) · [SVG](../../figures/paper_v2/04_engineering_knowledge/K04.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/K04.json) |

## K05

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 计数不能直观展示实际删边、拒绝与恢复。 |
| V2 modifications | 三种关系分别展示完好、实际删边拒绝、恢复及 IDF 相等证据；九次验证完整表保留；不把转换约束验证解释成结构预测提升。 |
| Data checks | 每条边核验 authoritative Turtle，节点仅一次显示；几何版本及 URI 记录到 plot_data。 |
| Visual improvements | 实际删除谓词独立红色表示，残留 dependsOn 和反向关系仍为灰色；拒绝与修复状态可对应，不将同端点所有边一并删除。 |
| Remaining issues | 验证转换依赖，不证明更优结构恢复；只读既有九次试验。 |
| Output paths | [PNG](../../figures/paper_v2/04_engineering_knowledge/K05.png) · [PDF](../../figures/paper_v2/04_engineering_knowledge/K05.pdf) · [SVG](../../figures/paper_v2/04_engineering_knowledge/K05.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/K05.json) |

## K07

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 流程阶段采用相似几何；模拟热需求措辞与真实测量需要区分。 |
| V2 modifications | 历史/公开两条真实八阶段链；全楼观测、候选平面、物理剖切、空间分区、连通 RDF、热区、实际 IDF 和模拟负荷采用不同表达；标题改为 simulated thermal demand。 |
| Data checks | 每条边核验 authoritative Turtle，节点仅一次显示；几何版本及 URI 记录到 plot_data。 |
| Visual improvements | 两个案例均覆盖八个真实转换阶段；高分辨率检查 RDF、月需求及两张 IDF。修复窗与宿主共面遮挡后窗面为连续浅蓝，3D 仍有轻微抗锯齿接缝。 |
| Remaining issues | 成功导出不证明隐藏结构正确或实楼运行准确；3D 为栅格层，图谱独立文件为矢量。 |
| Output paths | [PNG](../../figures/paper_v2/04_engineering_knowledge/K07.png) · [PDF](../../figures/paper_v2/04_engineering_knowledge/K07.pdf) · [SVG](../../figures/paper_v2/04_engineering_knowledge/K07.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/K07.json) |

## E01

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 年需求散点缺少近零误差细节；重复条件不应形成独立拟合证据。 |
| V2 modifications | 1:1 图使用相同物理轴范围及等比例坐标；标明独立建筑/重复记录；增加年误差分布，不用 R² 支持泛化。 |
| Data checks | 真实已完成的 8760 小时模拟与保存比较；映射不新建模拟房间；未运行 EnergyPlus。 |
| Visual improvements | 建筑级年需求与近零残差分开；1:1参考清楚，未对重复条件拟合新的独立证据。 |
| Remaining issues | 三栋建筑、重复条件；Ideal Loads 热需求不是 HVAC 电耗或实测能耗。 |
| Output paths | [PNG](../../figures/paper_v2/05_energy_performance/E01.png) · [PDF](../../figures/paper_v2/05_energy_performance/E01.pdf) · [SVG](../../figures/paper_v2/05_energy_performance/E01.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/E01.json) |

## E02

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 月总量不足以表现动态误差；需要同一真实峰值周与逐时残差。 |
| V2 modifications | 移除重复年度柱图与密集全年日曲线；保留真实月负荷、参考峰值周逐小时曲线并加入同小时残差；E05 动态/峰值指标移表。 |
| Data checks | 真实已完成的 8760 小时模拟与保存比较；映射不新建模拟房间；未运行 EnergyPlus。 |
| Visual improvements | 同一参考峰值周的实际小时流与残差可对照；小时、月序列使用有序时间轴。 |
| Remaining issues | 8760 小时既有流；小时平均功率不等于瞬时设计负荷。 |
| Output paths | [PNG](../../figures/paper_v2/05_energy_performance/E02.png) · [PDF](../../figures/paper_v2/05_energy_performance/E02.pdf) · [SVG](../../figures/paper_v2/05_energy_performance/E02.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/E02.json) |

## E03

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 分组柱图掩盖建筑级差异；两种尺度的误差口径需要分开。 |
| V2 modifications | Observed/CCR/Integrated 同时显示建筑平均点；统一误差范围，加 5%/10% 研究容差参考线；年度相对误差和区域 NMAE 不混为同一指标。 |
| Data checks | 真实已完成的 8760 小时模拟与保存比较；映射不新建模拟房间；未运行 EnergyPlus。 |
| Visual improvements | 不同尺度与通道分开呈现原始点、均值和研究阈值，真实零误差保留。 |
| Remaining issues | 仅三独立建筑；5%/10%为研究阈值，无工程规范效力。 |
| Output paths | [PNG](../../figures/paper_v2/05_energy_performance/E03.png) · [PDF](../../figures/paper_v2/05_energy_performance/E03.pdf) · [SVG](../../figures/paper_v2/05_energy_performance/E03.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/E03.json) |

## E04

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 原生热区和参考区域映射混用；缺 Observed，色标和零覆盖含义不清。 |
| V2 modifications | 加入 Observed；原生分区、守恒映射参考区域、共同参考误差三层分开；展示层内共享负荷/有符号误差色标，区域编号一致；无完整覆盖区域网纹标识，并保存守恒检查。 |
| Data checks | 真实已完成的 8760 小时模拟与保存比较；映射不新建模拟房间；未运行 EnergyPlus。 |
| Visual improvements | 高分辨率查看 CCR 原生、映射和误差三层；四方法完整，参考区域 ID 一致，负荷/误差同组共用范围，欠覆盖有纹理。 |
| Remaining issues | 参考区域是评价单位，不是新增求解热区；局部显示与整楼守恒审计分开。 |
| Output paths | [PNG](../../figures/paper_v2/05_energy_performance/E04.png) · [PDF](../../figures/paper_v2/05_energy_performance/E04.pdf) · [SVG](../../figures/paper_v2/05_energy_performance/E04.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/E04.json) |

## E06

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 局部几何、知识和性能对应不足；2193 零映射易误读为零负荷。 |
| V2 modifications | 三栋固定案例完整定位—缺失—候选—最终空间—依赖—参考区域—实际负荷链；0.1 m 等候选只称片段；2193 CCR 无重叠/零映射明确标注；1196 非单调收益原样保留。 |
| Data checks | 真实已完成的 8760 小时模拟与保存比较；映射不新建模拟房间；未运行 EnergyPlus。 |
| Visual improvements | 三案例按七阶段同列对齐；高分辨率查看真实0.1m候选、混合误差变化及2193零覆盖。短候选只画自身，不将邻近整墙标成单个候选贡献。 |
| Remaining issues | 0.1 m 候选和同模型多构件变化不能识别单墙因果效应。 |
| Output paths | [PNG](../../figures/paper_v2/05_energy_performance/E06.png) · [PDF](../../figures/paper_v2/05_energy_performance/E06.pdf) · [SVG](../../figures/paper_v2/05_energy_performance/E06.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/E06.json) |

## S01

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 四象限含义和重复条件身份不足；研究阈值不能当作验收标准。 |
| V2 modifications | 四象限完整命名；颜色为方法、形状为建筑，同位置重复 H 记录保留；5%/10% 仅研究假设，不当成验收标准。 |
| Data checks | 从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。 |
| Visual improvements | 方法颜色、建筑形状及充分性四象限同时表达；阈值交点和重合记录未误作独立建筑。 |
| Remaining issues | H0/H3 重合点保留在数据；独立建筑数为3。 |
| Output paths | [PNG](../../figures/paper_v2/06_task_sufficiency/S01.png) · [PDF](../../figures/paper_v2/06_task_sufficiency/S01.pdf) · [SVG](../../figures/paper_v2/06_task_sufficiency/S01.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/S01.json) |

## S02

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 不同基线的分母及不足→充分归因不清。 |
| V2 modifications | 同时报告 CCR 32/48 和 Observed 4/48 不足→充分，四类转移均保留；明确三独立建筑和 48 重复任务分母；Observed 改善来自分区制冷。 |
| Data checks | 从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。 |
| Visual improvements | 两基线四种迁移方向完整显示；32/48与4/48的不足转充分及保持充分状态有实际计数。 |
| Remaining issues | 48 为重复任务记录，不能当48独立建筑；所有四种迁移方向保留。 |
| Output paths | [PNG](../../figures/paper_v2/06_task_sufficiency/S02.png) · [PDF](../../figures/paper_v2/06_task_sufficiency/S02.pdf) · [SVG](../../figures/paper_v2/06_task_sufficiency/S02.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/S02.json) |

## S03

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 混合不同模型的工况变化；简单增加误差的表述忽略改善与持平。 |
| V2 modifications | 同建筑、模型、H 条件配对，纵轴直接呈现差异工况−均匀工况；保留改善、相等和恶化，身份存入数据，去除误导性笼统增误差论述。 |
| Data checks | 从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。 |
| Visual improvements | 同模型的 Differential minus Uniform 配对差值显示上升、下降与持平；修正方法颜色后与其余统计图一致。 |
| Remaining issues | 同模型配对显示，不把不同模型/尺度混成相关性结论。 |
| Output paths | [PNG](../../figures/paper_v2/06_task_sufficiency/S03.png) · [PDF](../../figures/paper_v2/06_task_sufficiency/S03.pdf) · [SVG](../../figures/paper_v2/06_task_sufficiency/S03.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/S03.json) |

## S04

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 少数阈值间插值不能代表实际经验通过率。 |
| V2 modifications | 用全部实际误差构建经验阶梯分布，替代四个容差点的插值连线；无重新选择有利阈值。 |
| Data checks | 从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。 |
| Visual improvements | 实际误差绘制经验阶梯，主阈值可定位；无离散阈值间的任意直线插值。 |
| Remaining issues | 已有误差的经验分布，不调容差以追求更高成功率。 |
| Output paths | [PNG](../../figures/paper_v2/06_task_sufficiency/S04.png) · [PDF](../../figures/paper_v2/06_task_sufficiency/S04.pdf) · [SVG](../../figures/paper_v2/06_task_sufficiency/S04.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/S04.json) |

## L01

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 同一输入与规定物理情景的关系不够直观；热区和拓扑混合。 |
| V2 modifications | 主板围绕同一观测分支展示两种规定物理情景；几何、拓扑、热区分开；另一固定案例完整附板；再次核验三角色输入 SHA 一致。 |
| Data checks | 从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。 |
| Visual improvements | 一个共同观测对应两个规定物理配置，空间拓扑与热区分别绘制；另一案例另保留附板。 |
| Remaining issues | 规定的两种隐藏结构并非穷尽假设；没有发现真实隐藏墙的主张。 |
| Output paths | [PNG](../../figures/paper_v2/07_identifiability/L01.png) · [PDF](../../figures/paper_v2/07_identifiability/L01.pdf) · [SVG](../../figures/paper_v2/07_identifiability/L01.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/L01.json) |

## L02

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 参考方向和建筑级差异不突出；空间色标难横向比较。 |
| V2 modifications | 固定 Partitioned 参考方向；两建筑逐点值和共同误差色标；保留实际月制冷差异及空间对应，不将误差当成统计不确定性。 |
| Data checks | 从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。 |
| Visual improvements | 固定 Partitioned 参考方向，四类实际误差、月需求和共同区域热图彼此对应；两个案例色标口径注明。 |
| Remaining issues | 情景差异不是置信区间；Partitioned 参考方向固定。 |
| Output paths | [PNG](../../figures/paper_v2/07_identifiability/L02.png) · [PDF](../../figures/paper_v2/07_identifiability/L02.pdf) · [SVG](../../figures/paper_v2/07_identifiability/L02.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/L02.json) |

## A01

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 几何标高数误作物理楼层；透明全楼缺少可读截面与局部。 |
| V2 modifications | 四公开模型全楼/真实标高截面/局部展示；物理楼层数标 NA，几何标高数移表且不等价楼层；两管线状态与面数明确。 |
| Data checks | 从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。 |
| Visual improvements | 四个实际公开模型均有整体、真实截面及局部；局部选到实际墙而不是空庭院，未给未经验证的楼层数。 |
| Remaining issues | 实际局部仅作几何定位，不能解释为未经定位证实的失败构件。 |
| Output paths | [PNG](../../figures/paper_v2/08_public_applications/A01.png) · [PDF](../../figures/paper_v2/08_public_applications/A01.pdf) · [SVG](../../figures/paper_v2/08_public_applications/A01.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/A01.json) |

## A02

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 建筑空间、热区与 BEM 的不同对象不够明确；成功不等于结构真值正确。 |
| V2 modifications | 四条件/管线保留各自建筑空间、热区、连通 RDF、实际 IDF；30/22/15 空间数量注明为输出而非真值；八次实际成功负荷点图水平分组标签。 |
| Data checks | 从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。 |
| Visual improvements | 四行分别为条件与管线，五阶段同列对齐；30/22/15空间的组织变化可辨。八任务年度热需求独占全宽底行，标签没有挤入单个小格。 |
| Remaining issues | 30/22/15 是输出数量而非真值；公开成功不能外推隐藏结构精度。 |
| Output paths | [PNG](../../figures/paper_v2/08_public_applications/A02.png) · [PDF](../../figures/paper_v2/08_public_applications/A02.pdf) · [SVG](../../figures/paper_v2/08_public_applications/A02.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/A02.json) |

## A03

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 窗口修复顶点差异太小；52 调用与26最终修复不能混称。 |
| V2 modifications | 窗口保留/删除顶点分别标记，增加 0.24 m 局部放大；直接验证修复前后覆盖不变；1691 个最终窗、26 个最终修复与52调用分别记录；Integrated 失败不掩盖。 |
| Data checks | 从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。 |
| Visual improvements | 实际 Paper-compatible 模型、窗口宿主 RDF、IDF 和顶点放大对应；删除共线顶点用叉号，与保留端点区分，覆盖不变没有夸大成结构改进。 |
| Remaining issues | 窗口修复仅针对已有共线冗余；Integrated 的 MultiPolygon 失败仍在表。 |
| Output paths | [PNG](../../figures/paper_v2/08_public_applications/A03.png) · [PDF](../../figures/paper_v2/08_public_applications/A03.pdf) · [SVG](../../figures/paper_v2/08_public_applications/A03.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/A03.json) |

## A04

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 成功率需要全量分母；上游失败、时间限制及未运行任务要分开。 |
| V2 modifications | 以全部16模型/32任务阶段矩阵为主体；标记转换 Fail、预算 Limit 和下游未到达，不将未运行当成求解器失败；失败原因完整移表。 |
| Data checks | 从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。 |
| Visual improvements | 全量16模型和32任务按阶段显示；转换失败、时间超限及未进入求解状态分色，长 EnergyPlus 标签换行后完整。 |
| Remaining issues | 6/16模型、12/32任务成功；20未到达任务不冒充求解失败。 |
| Output paths | [PNG](../../figures/paper_v2/08_public_applications/A04.png) · [PDF](../../figures/paper_v2/08_public_applications/A04.pdf) · [SVG](../../figures/paper_v2/08_public_applications/A04.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/A04.json) |

## X01

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 召回和误加墙缺少联合权衡；离散表达不能当连续变量。 |
| V2 modifications | 176 记录的召回—误加墙面积权衡分表达展示；空间/邻接同建筑守卫差值保留损失；真实接缝平面替代近似三维。 |
| Data checks | 从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。 |
| Visual improvements | 恢复与误加墙权衡、已有区间和真实分片局部对应；重合配置用嵌套符号，负改善保留。 |
| Remaining issues | Classifier–Cell适配机制实验，不是Full-V4通用鲁棒性结论。 |
| Output paths | [PNG](../../figures/paper_v2/09_extensions/X01.png) · [PDF](../../figures/paper_v2/09_extensions/X01.pdf) · [SVG](../../figures/paper_v2/09_extensions/X01.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/X01.json) |

## X02

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 知识失效、几何变化、布尔一致性和时间混合；缺少真实失效子图。 |
| V2 modifications | 吸收 K06/X05 三事件及匹配运行时间；几何/知识失效/IDF 相等分别表达；计数与布尔量不共用色标；保守整楼重算、共享服务器时长和内存 NA 明示。 |
| Data checks | 从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。 |
| Visual improvements | 真实失效依赖子图与三个事件对应；布尔核验移表，重算数量和同事件运行时间分别表达，保留1:1线。 |
| Remaining issues | 保守整楼重算；共享服务器时间不可作可控伸缩定律，内存未测。 |
| Output paths | [PNG](../../figures/paper_v2/09_extensions/X02.png) · [PDF](../../figures/paper_v2/09_extensions/X02.pdf) · [SVG](../../figures/paper_v2/09_extensions/X02.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/X02.json) |

## X03

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 相同预算上限不等于相同实际开销；在线查询次数不能臆造。 |
| V2 modifications | 以建筑/工况/区域/预算配对的实际成本差和误差差为主体；明确改善且实际成本不增的计数，保留24/32/8及零在线查询；无获取效率主张。 |
| Data checks | 从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。 |
| Visual improvements | 按同预算配对实际长度和任务误差，重合记录明确计数；24改善、32持平、8退化与零在线查询保持一致。 |
| Remaining issues | 两栋建筑、零在线证据查询；24改善/32持平/8退化均保留。 |
| Output paths | [PNG](../../figures/paper_v2/09_extensions/X03.png) · [PDF](../../figures/paper_v2/09_extensions/X03.pdf) · [SVG](../../figures/paper_v2/09_extensions/X03.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/X03.json) |

## X04

| 项目 | 实际记录 |
| --- | --- |
| V1 problems | 仅 K0 已充分案例不能说明 K3 首次充分；非单调路径应保留。 |
| V2 modifications | 同时提供1196的K0已充分路径与5914的K3首次充分路径；真实K0–K3分区和阈值误差；保留重复中间态及四条非单调路径，不宣称全局最小知识集。 |
| Data checks | 从冻结案例、阶段状态、配对成本、空间和模拟记录读取；无新实验或参数调整。 |
| Visual improvements | 四类任务曲线对应真实K0–K3有序路径；1196与5914各有四阶段几何，分别表现初始充分与K3首次充分，删除无信息的独立说明面板。 |
| Remaining issues | 24固定路径，4非单调；首次充分仅针对该路径，不是全局最小知识集。 |
| Output paths | [PNG](../../figures/paper_v2/09_extensions/X04.png) · [PDF](../../figures/paper_v2/09_extensions/X04.pdf) · [SVG](../../figures/paper_v2/09_extensions/X04.svg) · [绘图数据](../../results/paper_figures_v2/plot_data/X04.json) |

## 取消独立图件后的证据去向

| V1 图号 | V2 去向 | 实际处理 |
| --- | --- | --- |
| D02 | T01_dataset | Corrected dataset inventory; geometric elevations are not verified physical storeys. |
| R06 | K02 | Actual architectural/thermal overlap and original identities. |
| Q06 | T10 | All four predefined families and stored methods; key transfer failure remains in Q05/Q07. |
| K06 | X02 | Three controlled events, actual invalidations and recomputation consistency. |
| E05 | T06_hourly; E02 | All hourly/peak errors plus reference-peak-week residuals. |
| E07 | T13_envelope; T13_controls | Common BEM, physical envelope deviations and exact-IDF controls. |
| S05 | S01; S03 | Matched task observations retained; heterogeneous correlation cloud retired, original joined source archived. |
| L03 | Q05 | Historical/new R3/R4 comparison remains explicitly separated. |
| L04 | Q05; Q07; S01; A04; X01 | Candidate, inference, spatial-task, conversion and false-addition failures stay in their respective protocols. |
| A05 | T14_public_failures | All failed public model conditions and actual errors; no invented failure polygon. |
| X05 | X02; T15_runtime | Same-event recomputation times, count descriptors and missing memory measurement. |
| X06 | V1 archive only | Internal provenance/evolution archive; no independent V2 figure or invented cross-version performance curve. |

原 52 组 V1 完整保留；811 个 V1 交付文件哈希一致。所有历史冻结清单核验通过。

## 视觉检查及余留限制

40组实际打开检查；R01、R03、K02、K03、K07、E04、E06另打开高分辨率独立图。逐次问题、修复和余留限制见 [视觉 QA](../../results/paper_figures_v2/visual_qa.json)。知识网络和多案例审阅板较大；三维网格近看仍可见细微抗锯齿接缝；最终论文尺寸的面板组合仍需人工编辑选择，不影响本轮40组交付。未验证的公开物理楼层、未测内存、单墙因果效应和新分布零恢复等限制保留。
