# 适用域与数据边界

本轮验证部分工程信息仍具有冗余的单表面、楼层化 B-rep 设计模型，主要处理局部内部隔墙缺失。A/B/C 是推断前观测信息分组，不是重建成功等级。Domain B 是主要研究问题；属于 B 不保证当前候选生成器或分类器能够恢复结构。

## 冻结的可观测定义

楼层空间域来自观测水平面和标高。面积小于 1 m²、无效空间域或不可识别楼层为 Excluded。其余楼层按以下顺序判定：

1. A：内部水平接缝长度 / 楼面面积 ≥ 0.015 m⁻¹，且接缝被已有观测墙线覆盖的比例 ≥ 0.25。
2. B：未满足 A，且至少 20% 的当前候选获得跨层、连接或开口任一适用支持 ≥ 0.5。
3. C：其余可识别空间域。C 表示当前支持不足，不证明不存在缺失墙。

规则只读观测几何、候选及适用证据；不读取参考覆盖、缺陷标签或最终 F1。代码：[src/fur_paper/applicability_domain.py](../../src/fur_paper/applicability_domain.py)。这些阈值是事前固定的研究规则，没有外部行业效度证明。水平证据访问被关闭时，观测接缝仍可能存在；因此 access 条件的物理信息域与允许使用的信息集合分别记录，不能混为一谈。

## 新受控建筑

冻结时间（UTC）：`2026-12-01T12:28:17.301586+00:00`；冻结文件数 30。冻结后生成 12 栋三层建筑，种子 9201001 + 103 × 建筑序号，内部缺失比例 30%，目标层为第二层。00–03 为重复网格，04–07 为重复走廊，08–09 为局部变化走廊，10–11 为弱重复网格。每栋 9 种信息干预和 1 个完整保护输入，共 120 个输入。生成前后哈希链见 [configs/paper_validation/method_freeze.json](../../configs/paper_validation/method_freeze.json)、[results/paper_validation/new_building_inventory.json](../../results/paper_validation/new_building_inventory.json)。

新几何与 133 个历史唯一源几何进行精确内容去重，12 栋均未重复。此检查排除精确重复，不证明与历史生成机制统计独立。原作者开发模型典型尺度较大（开发样本平面宽度中位数 95.4 m、楼层数中位数 7）；本轮控制模型宽 25–42 m、深 19–28 m、三层。它们是新随机实例及机制迁移测试，不能直接当作大型真实建筑泛化证据。

下表按 Paper-RAEK 的目标楼层统计，所有预定输入保留：

| 干预 | 条件 | 计划 | A | B | C | 排除 |
| --- | --- | --- | --- | --- | --- | --- |
| access | R1 | 12 | 10 | 0 | 2 | 0 |
| access | R2 | 12 | 10 | 0 | 2 | 0 |
| access | R3 | 12 | 10 | 0 | 2 | 0 |
| access | R4 | 12 | 10 | 2 | 0 | 0 |
| actual | Arbitrary | 12 | 1 | 2 | 9 | 0 |
| actual | R1 | 12 | 10 | 0 | 2 | 0 |
| actual | R2 | 12 | 10 | 0 | 2 | 0 |
| actual | R3 | 12 | 0 | 10 | 2 | 0 |
| actual | R4 | 12 | 0 | 12 | 0 | 0 |
| protection | clean | 12 | 12 | 0 | 0 | 0 |


逐输入域、几何分母、失败和建筑类型见 [results/paper_validation/compact/e1_independent_cases.csv](../../results/paper_validation/compact/e1_independent_cases.csv)。分组结果见 [results/paper_validation/compact/e1_independent_subgroups.csv](../../results/paper_validation/compact/e1_independent_subgroups.csv)。未按失败结果将任何输入改划为 C。

## 已接触数据与参考审计

44 栋原开发建筑及 13 栋验证建筑用于模型比较；历史测试、BSP、V6 走廊和可辨识性案例均为已接触材料。开发 E1/E2/E3 使用两个原作者建筑和两个既有走廊；E4 限于这四个案例。两项重叠空间参考 `2455_35_63_443_420`、`3024_17_33_78_228` 不能用于空间/拓扑准确率，墙体评价与参考空间有效性分别记录，见 [results/paper_validation/compact/reference_audit.json](../../results/paper_validation/compact/reference_audit.json)。验证效用只对可用指标取均值，不能将缺失参考当成成功。

公开 15 个编号案例全部先审计，事前按合格案例面数的复杂度分位选择 `public_02, public_07, public_04, public_10`。未选择的合格案例和不入域原因均保留；作者提供的转换输出不是独立真值，公开应用不计算重建准确率。详见 [真实建筑应用报告](REAL_BUILDING_VALIDATION.md)。

适用域目前不是可靠性证书，仍依赖候选生成及观测支持覆盖；完全没有间接证据、自由曲面、厚墙双表面、无法确定外围护与空间域的模型不属于本轮核心范围。
