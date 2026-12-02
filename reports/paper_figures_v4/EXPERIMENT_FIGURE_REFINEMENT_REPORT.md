# Paper Figures V4：实验图件定向重构报告

日期：2026-12-02（Asia/Shanghai）。本轮在服务器读取已保存实验，重构 Fig. 7–30；Fig. 1–6 直接引用 V3。没有训练、调参、结构推断或 EnergyPlus 重跑。定量样本不变，展示选例及对象变化单独记录。

[完整图册](../../figures/paper_v4/index.html)。

## Fig_07 — Representative building models and experimental datasets

1. **论文科学任务：** Representative building models and experimental datasets
2. **V3 原图问题：** Single whole-model thumbnails conceal the generated families’ cross-floor variation.
3. **实际研究结果：** Representative geometry from the experimental cohorts. The historical core comprises 12 buildings within the previously inspected author-model collection. The post-freeze generated cohort contains four repeated-grid, two weak-grid, four repeated-corridor and two locally varying corridor buildings. Two controlled ambiguity buildings and all four predeclared public models complete the 30-building cohort inventory shown here. Historical development and validation groups contain 44 and 13 buildings, respectively. Public physical storey counts remain unavailable; geometric elevation counts are not substituted for them. These are representative views, not 30 distinct rendered panels. Adjacent physical storeys are displayed for each generated family, exposing actual repetition or variation. The two ambiguity cases and all four public models remain visible. Development partitions are 44 training and 13 validation buildings; the historical core contains 12 buildings.
4. **原案例适用性：** Retain the original family representatives; add both physical storeys and the second ambiguity case.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Historical author models / 12 buildings；Repeated grid: 4；Weak grid: 2；Repeated corridor: 4；Varying corridor: 2；Controlled ambiguity / 2 cases；public_02 / original visible geometry
237 observed surfaces；public_04 / original visible geometry
1569 observed surfaces；public_07 / original visible geometry
1130 observed surfaces；public_10 / original visible geometry
4018 observed surfaces
7. **科学表达改进：** Different cohorts serve different scientific questions; geometric repetition is observable.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_07.json)；统计分母：planned=30，effective=30。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_08 — Controlled structural incompleteness and geometric information interventions

1. **论文科学任务：** Controlled structural incompleteness and geometric information interventions
2. **V3 原图问题：** R1–R4 are arranged as a row and their actual remote-wall change is hard to see.
3. **实际研究结果：** Controlled structural incompleteness and geometric information interventions for the fixed historical building. Complete and wall-deleted observations distinguish H0 and H3 horizontal representations. The four historical X2 inputs cross H0/H3 with retained/removed remote walls, while preserving the actual target observation. The shown H0/H3 floor unions have zero symmetric-difference area in the read-only audit. This design figure does not report recovery performance. Historical R1–R4 and the separate Paper intervention protocol retain their own definitions. R1–R4 form the actual 2 × 2 intervention: H0/H3 by retained/removed remote walls. Dashed magenta segments are the difference between saved retained and removed observations. Target geometry is shown at 13.5 m and remote support at 9 m. Fourteen H0 horizontal polygons and one H3 polygon have identical union area (4137.407424 m²; symmetric difference zero).
4. **原案例适用性：** Retain 1196 and its target floor; expose the real 2 × 2 intervention.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Structural deletion and horizontal representation；R1 / H0, remote retained；R2 / H0, remote removed；R3 / H3, remote retained；R4 / H3, remote removed
7. **科学表达改进：** Structural missingness and horizontal seam removal are separate interventions.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_08.json)；统计分母：planned=1，effective=1。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_09 — Availability and complementarity of multi-source engineering information

1. **论文科学任务：** Availability and complementarity of multi-source engineering information
2. **V3 原图问题：** Coverage summaries need common overlap scales and direct numerical anchors.
3. **实际研究结果：** Availability and complementarity of engineering information in 11 historical buildings with severe internal-wall removal, separately under H0 and H3. Large markers show building macro means and faint markers show individual buildings. Coverage and exclusive coverage use each building's eligible missing-wall area as denominator; pairwise heatmaps use the same normalization before averaging. Candidate sources overlap and their coverage cannot be added. Under H3, horizontal coverage is zero, while cross-storey coverage is 0.88948, exclusive cross-storey coverage is 0.61104, and the union reaches 0.91541. False candidate area describes the candidate stage, not accepted false walls. Horizontal coverage falls from 100% to zero; cross-storey coverage remains 88.95%, with H3 exclusive coverage 61.10% and all-source coverage 91.54%. Overlapping coverage is not additive; both overlap panels share the [0, 1] scale.
4. **原案例适用性：** Retain the complete fixed severe cohort; no qualitative replacement.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Coverage / n = 11 buildings；Exclusive coverage / n = 11；H0 / shared source coverage；H3 / shared source coverage；False candidate area
7. **科学表达改进：** Availability and redundancy differ; overlap cannot be summed.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_09.json)；统计分母：planned=11，effective=11。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_10 — Cross-storey evidence and its realized structural recovery

1. **论文科学任务：** Cross-storey evidence and its realized structural recovery
2. **V3 原图问题：** Whole-model context consumes space and source-to-target support is visually weak.
3. **实际研究结果：** Realized cross-storey structural recovery in the prespecified historical building 1196 at z = 13.5 m. R3 retains remote observed walls and R4 removes them, while target-layer observed walls are identical. Views connect multi-storey context, adjacent observations, actual target candidates and saved recovered partitions. Target-layer Space F1/Adjacency F1 are 1.000/1.000 for R3 and 0.857/0.667 for R4. R3 reuses the exact frozen V4 measurement; R4 uses its own saved preparation and inference. Geometric support shown for interpretation is not a fabricated original A-layer object association. Orange remote segments are geometric overlaps with saved selected target candidates, resolved after inference for display. Their identity is not asserted as the original A evidence association. Dashed candidates are unselected; all target panels share physical coordinates.
4. **原案例适用性：** Retain 1196; use identical target crops and display-only observed-segment overlaps.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** R3 / observed remote support；R3 / target candidates；R3 / recovered partition；R4 / observed remote support；R4 / target candidates；R4 / recovered partition
7. **科学表达改进：** Removing remote information changes candidate recovery under H3.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_10.json)；统计分母：planned=1，effective=1。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_11 — Quantitative assessment of cross-source information substitution

1. **论文科学任务：** Quantitative assessment of cross-source information substitution
2. **V3 原图问题：** Tall separated blocks make conditions and planned contrasts difficult to compare.
3. **实际研究结果：** Historical X2 assessment of cross-source information substitution. The upper panels report R1–R4 building values and means; lower panels show prespecified within-building contrasts with previously computed 95% bootstrap intervals. Eleven buildings were planned; coverage and missing-wall recall have nine eligible buildings, while space and adjacency metrics have eleven. For R3−R4, mean increases are 0.53703 in candidate coverage, 0.53104 in missing-wall recall, 0.14156 in Space F1 and 0.38788 in Adjacency F1. These target-layer measurements are separate from the whole-building source audit and the later Paper protocol.
4. **原案例适用性：** Retain all eleven planned buildings; nine coverage/recall-eligible buildings remain explicit.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Candidate coverage；Missing-wall recall；Candidate coverage / planned contrasts；Missing-wall recall / planned contrasts；Space F1；Adjacency F1；Space F1 / planned contrasts；Adjacency F1 / planned contrasts
7. **科学表达改进：** Information substitution is conditional and denominator-specific.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_11.json)；统计分母：planned=11，effective={'coverage_and_recall': 9, 'space_and_adjacency': 11}。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_12 — Qualitative comparison of structural and spatial reconstruction

1. **论文科学任务：** Qualitative comparison of structural and spatial reconstruction
2. **V3 原图问题：** Space colors alone hide structural misses and false additions; context is absent.
3. **实际研究结果：** Prespecified qualitative structural and spatial comparisons for buildings 1196/H3, 2193/H3 and 5914/H0. Columns show the reference, observed condition, CCR-Full, GeometryEvidence and EGKR at identical floor coordinates. Reference-space identities define colors through geometric correspondence; merged, split and unmatched outputs remain explicitly marked. Wall overlays distinguish recovered, missing and false-added geometry. The complete fourth case and local accepted, false-positive and rejected candidates remain in supplementary case boards. The selected examples do not replace the complete 46-input quantitative assessment. A building locator precedes every comparison. Actual observed and recovered walls are overlaid with missing and false-added segments. These three cases are retained after reviewing all 46 eligible inputs: two H3 failure/recovery patterns and a successful H0 case. Complete originals remain in the auxiliary archive.
4. **原案例适用性：** Retain 1196/H3, 2193/H3 and 5914/H0 after reviewing inventory and available role states; restore locators and wall overlays.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** 1196 / H3；1196 / H3 / Reference；1196 / H3 / Observed；1196 / H3 / CCR-Full
Space F1 0.818; Adj. 0.603；Geometry
evidence；1196 / H3 / Integrated-EGKR
Space F1 0.960; Adj. 0.930；2193 / H3；2193 / H3 / Reference；2193 / H3 / Observed；2193 / H3 / CCR-Full
Space F1 0.774; Adj. 0.556；Geometry
evidence；2193 / H3 / Integrated-EGKR
Space F1 1.000; Adj. 1.000；5914 / H0；5914 / H0 / Reference；5914 / H0 / Observed；5914 / H0 / CCR-Full
Space F1 0.881; Adj. 0.762；Geometry
evidence；5914 / H0 / Integrated-EGKR
Space F1 1.000; Adj. 1.000
7. **科学表达改进：** H3 recovery, baseline merging and negative additions coexist; H0 is a distinct context.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_12.json)；统计分母：planned=3，effective=3。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_13 — Spatial partition and topological correspondence

1. **论文科学任务：** Spatial partition and topological correspondence
2. **V3 原图问题：** Local topology can be confused with whole-building adjacency statistics.
3. **实际研究结果：** Spatial partition and topological correspondence for the fixed middle floor of building 1196. Nodes are located at actual space centroids, including isolated spaces, and use the same reference-based identity convention as the geometry panels. Correct, missing and false adjacency edges are distinguished using the saved matching. The recorded whole-building adjacency F1 values are 0.603 for CCR-Full, 0.615 for GeometryEvidence and 0.930 for EGKR; these are not the target-layer historical X2 values. A merged space is not silently assigned a false one-to-one identity. Plan connectivity is local to the displayed storey; reported method adjacency F1 values are whole-building measurements. Missing reference edges, false edges, merges and isolated components retain separate styles.
4. **原案例适用性：** Retain 1196/H3; state the metric scope and preserve false/missing edge styles.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Reference adjacency at actual centroids；CCR-Full / F1 0.603；GeometryEvidence / F1 0.615；Integrated-EGKR / F1 0.930
7. **科学表达改进：** Topological improvement is a measurable relationship, not a visually neater plan.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_13.json)；统计分母：planned=1，effective=1。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_14 — Quantitative evaluation of structural and spatial reconstruction

1. **论文科学任务：** Quantitative evaluation of structural and spatial reconstruction
2. **V3 原图问题：** Five separate summaries obscure the recovery/false-addition tradeoff.
3. **实际研究结果：** Structural and spatial reconstruction across all 46 C1 inputs: 12 clean and 11 severe-missing buildings, each under H0 and H3. Individual building values and macro means distinguish missing-wall recall, wall surface F1, false-added wall area, Space F1 and Adjacency F1. Recall is undefined for clean inputs and is not plotted as zero. Under severe H3, EGKR reaches Space F1 0.97218, Adjacency F1 0.93842 and missing-wall recall 0.91794. False additions and clean-input preservation remain visible. Full-V4 and EGKR share verified measured structural results and are not counted as independent improvements. The H3 tradeoff retains all eleven missing-wall cases. Mean recall is 0.000, 0.283 and 0.918 for CCR, GeometryEvidence and EGKR; corresponding false-added areas are 0.00, 48.91 and 51.12 m². Similar aggregate false area does not establish paired equivalence. Complete wall F1 values are also retained in plot data; the enlarged detail is explicitly bounded.
4. **原案例适用性：** Retain every measured record and add a direct tradeoff panel.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Missing-wall recall；H3 recovery–false-addition tradeoff；False-added walls；Space F1；Adjacency F1；Wall surface F1 / enlarged range
7. **科学表达改进：** High recovery carries false additions; similar mean false area does not imply paired equality.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_14.json)；统计分母：planned=12，effective={'clean_buildings': 12, 'missing_buildings': 11, 'inputs': 46}。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_15 — Effects of representation-aware engineering evidence interpretation

1. **论文科学任务：** Effects of representation-aware engineering evidence interpretation
2. **V3 原图问题：** Adaptation and joint inference can be interpreted as the same effect.
3. **实际研究结果：** Effects of representation-aware evidence interpretation in a strict common-candidate, common-cell comparison. Frozen Classifier-Cell and adapted Classifier-Cell differ in the evidence model; adapted joint recovery is shown as context. Each H0/H3 comparison contains the same 11 severe-missing historical buildings. Under H3, Space F1 changes from 0.79160 to 0.96972 after classifier adaptation and to 0.97218 with joint evaluation. Paired plots compare actual values for the same buildings; multiplicities identify coincident observations. Full EGKR exterior handling is outside this strict mechanism contrast. The severe H3 Space F1 macro means are 0.79160 (FrozenClassifier-Cell), 0.96972 (V4-Classifier-Cell) and 0.97218 (GEKR-Adapted); classifier adaptation and joint coupling answer separate questions.
4. **原案例适用性：** Retain the fixed severe cohort, exact means and coincident-point counts.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Missing-wall recall；Space F1；Adjacency F1；Missing-wall recall / paired；Space F1 / paired；Adjacency F1 / paired
7. **科学表达改进：** Most severe H3 Space F1 improvement is associated with classifier adaptation; joint coupling is separately assessed.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_15.json)；统计分母：planned=11，effective=11。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_16 — Effects of structural–spatial coupling and joint hypothesis evaluation

1. **论文科学任务：** Effects of structural–spatial coupling and joint hypothesis evaluation
2. **V3 原图问题：** The actual changed shared edge and low candidate score are not visible; clean can be misread.
3. **实际研究结果：** Structural–spatial coupling with identical saved candidate probabilities, candidate pools and atomic cells. The geometric example is the first historical test input, in fixed lexicographic ID order, with nonzero Space F1 change, followed by its first floor with changed candidate selection. The selected degraded input is 1072_18_27_468_184 / clean / H5 at z = 13.5 m. Direct and joint partitions are actual stored outputs. Existing building-bootstrap intervals summarize the complete 328 paired conditions and the H0, H3 and I4 strata; repeated conditions are not independent buildings. Across all conditions, Space F1 improves by 0.003636 (95% CI 0.002109–0.005133) and Adjacency F1 by 0.008978 (0.004604–0.014013). The modest gains are distinct from classifier adaptation. Candidate c50 (3.386 m) is an actual shared edge between atomic cells 2 and 7. Its unchanged probability is 0.0101205; direct selection rejects it and joint selection accepts it. The clean variant label does not mean complete observed geometry under H5. Whole-building recall changes from 0.96203 to 0.97161, while false-added area is unchanged.
4. **原案例适用性：** Retain 1072/clean/H5, c50; crop to the changed partition and explicitly identify H5 degradation.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Shared cells / c50 between cells 2 and 7；Saved common-score mechanism；Direct partition / c50 unselected；Joint partition / c50 selected；Space F1 / existing 95% CI；Adjacency F1 / existing 95% CI
7. **科学表达改进：** A low-probability candidate can be selected through structural–spatial joint evaluation.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_16.json)；统计分母：planned=12，effective={'all_inputs': 328, 'H0_inputs': 52, 'H3_inputs': 46, 'I4_inputs': 23}。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_17 — Geometry-linked engineering knowledge entities and spatial relationships

1. **论文科学任务：** Geometry-linked engineering knowledge entities and spatial relationships
2. **V3 原图问题：** Separate component scales conceal the physical relationship of the window, paired boundaries and recovered face.
3. **实际研究结果：** Physical and semantic correspondence in building 1196/H3 at z = 13.5–18 m. A1/A2 are architectural spaces and T1/T2 their canonical thermal zones. The reciprocal B1/B2 boundaries derive from interface I1, and W1 is hosted by B1. F1 is the saved recovered face of candidate c44 (2.924 m). The elevation uses common physical coordinates; only plan arrows for coincident boundaries use a labelled ±0.35 m display displacement. Every displayed graph edge is an existing RDF triple. The compact mapping records this example’s one-to-one architecture–thermal correspondence without generalizing it to all conversions.
4. **原案例适用性：** Replace the tiny c42 display face with saved c44 on the same interface; keep the original object board by reference.
5. **是否重新选例：** 仅展示对象更换；完整定量队列不变。
6. **新版实际设计：** Common plan / architecture and boundaries；Common elevation / interface, face, window；Same physical objects / actual RDF predicates；Architecture → thermal representation
7. **科学表达改进：** Physical coincidence, reciprocal boundaries and semantic identities can be inspected together.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_17.json)；统计分母：planned=1，effective=1。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** A is saved decision evidence, B is post-hoc verification, and C is engineering dependency. Graph size is not a quality metric.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_18 — Evidence roles and engineering dependencies of reconstructed structural assertions

1. **论文科学任务：** Evidence roles and engineering dependencies of reconstructed structural assertions
2. **V3 原图问题：** A 0.1 m candidate and dense combined graph obscure A/B/C meanings.
3. **实际研究结果：** Decision evidence, subsequent verification and engineering dependency for saved candidate c44 in building 1196/H3. A records the adjacent-storey source family, fourteen frozen feature values and selection probability 0.99926546. The main table highlights relevant raw features; the complete vector is supplied in the auxiliary board and data. B resolves actual observed surfaces and their typed EvidenceOrigin, with local similarity 0.853974 outside a 0.1 m excluded target and minimum context length 0.5 m, compared with threshold 0.5. This record is applicable and was not used in original inference. C contains the actual wall, recovered face, architectural spaces, thermal zones and cooling-task dependencies. Exact original A source-object associations remain unknown where they were not persisted. The original c37 case is retained.
4. **原案例适用性：** Select visible 2.924 m c44 from the audited recovered-assertion inventory; retain c37 and full fourteen-feature/B-record supplements.
5. **是否重新选例：** 仅展示对象更换；完整定量队列不变。
6. **新版实际设计：** Selected c44 / 2.924 m；A / actual frozen decision；B / actual observed support geometry；B / post-hoc applicability and reliability；C / actual engineering dependencies
7. **科学表达改进：** Decision, post-hoc verification and engineering dependency have different evidential roles.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_18.json)；统计分母：planned=1，effective=1。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** A is saved decision evidence, B is post-hoc verification, and C is engineering dependency. Graph size is not a quality metric.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_19 — Executable engineering knowledge queries and relation-based consistency verification

1. **论文科学任务：** Executable engineering knowledge queries and relation-based consistency verification
2. **V3 原图问题：** Q4’s task can be obscured by returned geometry, while relation deletion is reduced to counts.
3. **实际研究结果：** Executable engineering knowledge queries and consistency verification. Q1–Q4 use actual stored query returns to connect accepted-wall decisions, architectural boundaries, shared interfaces and engineering goals; geometry is resolved through the corresponding registry rather than asserted to be contained in every SPARQL result. All 46 C1 inputs pass the saved architecture, physical-face, adjacency, geometry, semantic and RDF-readback equivalence checks. Across three buildings and three necessary relation types, all nine deletions are rejected and all nine restorations reproduce the original IDF. Twelve common historical IDFs also match Full-V4. Complete original/deleted/restored relation views and exact returned geometries accompany the figure. Query-resolved geometry occupies a separate panel and never covers task nodes. The main intervention follows the exact recorded Window_00bd4d705d7b5c6907ae and Boundary_e01a6fe768ee5c6f7dbc hostedBy relation: original, deletion, recorded conversion rejection, restoration and identical IDF. The companion boards expose all three necessary-relation operations.
4. **原案例适用性：** Retain the original queries and exact intervention objects; separate geometry and expose hostedBy sequence plus all relation supplements.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Q1 / Accepted wall → actual decision evidence；Q2 / Architectural space → physical boundary；Q3 / Thermal boundary → shared interface；Q4 / Engineering goal → dependency path；Geometry resolved from query results；Exact hostedBy intervention objects；Actual hostedBy deletion and restoration；Saved checks across the fixed cohorts
7. **科学表达改进：** Necessary engineering relations have executable consequences.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_19.json)；统计分母：planned=46，effective={'equivalence_inputs': 46, 'interventions': 9, 'IDF_equal': 12}。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** A is saved decision evidence, B is post-hoc verification, and C is engineering dependency. Graph size is not a quality metric.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_20 — End-to-end engineering model transformation from incomplete design observations

1. **论文科学任务：** End-to-end engineering model transformation from incomplete design observations
2. **V3 原图问题：** Panel order and arrows disagree; C appears before its engineering objects exist.
3. **实际研究结果：** A saved end-to-end transformation, read in panel order (a–h). Observed geometry supplies candidates and recovered physical walls with architectural partitions. A records the original decision and B verifies observed support after inference. Canonical thermal zones and shared interfaces are assembled before C engineering entities and dependencies are instantiated. RDF readback supplies actual EnergyPlus boundary and fenestration objects, followed by the previously completed ideal-load simulation. Architectural spaces, thermal zones and performance evaluation regions have distinct roles. This board summarizes one existing execution and introduces no new reconstruction or simulation.
4. **原案例适用性：** Retain the execution case; reorder panels a–h according to actual implementation.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** 1. Observed DM；2. Geometric candidates；3. Recovered walls + architecture；4. A decision / B verification；5. Canonical zones + interfaces；6. C / engineering dependencies；7. Exported IDF / actual boundary and window；8. Simulated thermal demand
7. **科学表达改进：** The instantiated engineering graph follows canonical assembly and drives export.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_20.json)；统计分母：planned=1，effective=1。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** A is saved decision evidence, B is post-hoc verification, and C is engineering dependency. Graph size is not a quality metric.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_21 — Annual thermal-demand correspondence with reference building models

1. **论文科学任务：** Annual thermal-demand correspondence with reference building models
2. **V3 原图问题：** Large-range agreement can conceal near-identity residuals.
3. **实际研究结果：** Annual ideal-load heating and cooling demand against the reference building model, under uniform and differential operating regimes. Colors identify methods and shapes identify the three historical buildings; each method/panel contains six H0/H3 records. The axes share physical units and a 1:1 line. Insets show actual residuals in MWh, and numbers indicate coincident records. These are completed EnergyPlus simulations, including explicitly documented exact-source reuse, rather than new runs or field measurements. No fitted R² is used to imply generalization from three buildings.
4. **原案例适用性：** Retain full-range plots and residual insets; no selection or new regression.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Uniform / heating；Uniform / cooling；Differential / heating；Differential / cooling
7. **科学表达改进：** Agreement is descriptive across three buildings, without fitted R².
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_21.json)；统计分母：planned=3，effective={'buildings': 3, 'records_per_method_per_panel': 6}。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_22 — Monthly and hourly thermal-demand fidelity

1. **论文科学任务：** Monthly and hourly thermal-demand fidelity
2. **V3 原图问题：** Fractional month ticks and insufficient temporal context hinder reading.
3. **实际研究结果：** Monthly and reference-peak-week fidelity for the fixed 1196/H3 differential case. Heating and cooling rows compare completed simulated demands and same-hour residuals. Monthly values are in MWh; hourly kWh over one hour are numerically average kW. Each peak week is selected once from the corresponding reference series and applied unchanged to every method. Distinct line styles preserve visibility where observed and reconstructed outputs coincide. The display is based on saved 8,760-hour outputs and does not select a favorable window independently for each method.
4. **原案例适用性：** Retain 1196/H3 differential and all method series; use integer months.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Heating / Monthly demand；Heating / Reference-peak week；Heating / Reference-peak week / residual；Cooling / Monthly demand；Cooling / Reference-peak week；Cooling / Reference-peak week / residual
7. **科学表达改进：** Temporal fidelity must compare identical calendar windows.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_22.json)；统计分母：planned=1，effective=1。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_23 — Building-level and zone-level thermal-demand errors

1. **论文科学任务：** Building-level and zone-level thermal-demand errors
2. **V3 原图问题：** An identical global y-range suppresses building-scale differences; observed x markers are nearly invisible.
3. **实际研究结果：** Building-level annual relative error and common-reference-region annual NMAE for three buildings. H0/H3 measurements are averaged within each building before displaying building points and method macro means. Uniform/differential and heating/cooling panels retain common scale-specific limits. The 5% line applies only to building error, and the 10% line only to zone NMAE; both are study tolerances, not regulatory criteria. Differential-cooling means for Observed-Partial, CCR-Full and EGKR are respectively 1.12565%, 11.25136% and 0.32626% at building scale and 10.85360%, 19.59262% and 1.54540% at zone scale.
4. **原案例适用性：** Retain all three buildings, separate row limits and correct unfilled markers.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Uniform / heating / 3 building means；Uniform / cooling / 3 building means；Differential / heating / 3 building means；Differential / cooling / 3 building means；Uniform / heating / 3 building means；Uniform / cooling / 3 building means；Differential / heating / 3 building means；Differential / cooling / 3 building means
7. **科学表达改进：** Building error and zone error differ and require separate scales.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_23.json)；统计分母：planned=3，effective=3。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_24 — Spatial thermal-demand distributions and common reference-region errors

1. **论文科学任务：** Spatial thermal-demand distributions and common reference-region errors
2. **V3 原图问题：** Rows are not explicit and missing MWh labels obscure native versus allocated loads.
3. **实际研究结果：** Spatial annual cooling demand for building 1196/H3 under differential operation at z = 13.5 m. Rows separate native thermal-zone demand, volume-overlap allocation to common reference regions, and signed mapped-minus-reference error. Load and error color limits are shared across methods on the displayed floor; reference error is identically zero and its panel is used for the scale key. Hatching identifies incomplete spatial coverage. Saved crosswalk weights verify native total = allocated total + unallocated demand. A zero allocated load under zero overlap is not a zero native-zone load. The three explicitly named rows show native-zone demand, volume-overlap allocation to reference regions and signed allocation error. Values are MWh. Shared load and symmetric error scales apply across methods. Hatched regions have zero spatial overlap, so zero allocated demand is not evidence of zero native demand. Complete native = mapped + unmapped conservation is checked separately.
4. **原案例适用性：** Retain 1196 as the main spatial case; add 2193 complete allocation board as the zero-overlap supplement.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Reference；Observed-Partial；CCR-Full；EGKR；Reference；Observed-Partial；CCR-Full；EGKR；Reference；Observed-Partial；CCR-Full；EGKR
7. **科学表达改进：** Reference allocation is conservative and zero overlap must be visible.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_24.json)；统计分母：planned=1，effective=1。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_25 — Local correspondence between reconstructed engineering knowledge and thermal performance

1. **论文科学任务：** Local correspondence between reconstructed engineering knowledge and thermal performance
2. **V3 原图问题：** Three repeated tiny-fragment chains do not convey a single inspectable structure–knowledge–performance link.
3. **实际研究结果：** A spatially traceable knowledge–performance example from building 2193/H3 under differential operation. The saved 5.3 m candidate c79 is linked to its selected wall assertion, recovered face and the same two architectural spaces as the original c77 example. Actual RDF dependencies connect these spaces to canonical thermal zones; reference regions R14/R13 are linked separately by conservative geometric overlap for evaluation. Their cooling demands are 30.2702/4.0574 MWh for the reference, 32.3048/11.0759 for observed-only, 0/0 for CCR and 30.1355/4.0523 for EGKR. CCR has no spatial overlap with these regions: the zeros are allocated demand, not native zero loads. This is a whole-model correspondence and does not identify the causal energy effect of one wall. The original three local cases, including the mixed 1196 result, remain available in complete auxiliary boards.
4. **原案例适用性：** Select 2193 c79 (5.3 m) on the same original c77-dependent space pair; preserve all three original cases, including mixed 1196.
5. **是否重新选例：** 仅展示对象更换；完整定量队列不变。
6. **新版实际设计：** 2193 / c79, observed context；Actual recovered partition / c79；C / actual engineering dependencies；Engineering objects → evaluation correspondence；Reference evaluation regions / R14, R13；Cooling / saved regional allocations (MWh)
7. **科学表达改进：** Engineering dependency and evaluation correspondence are distinct; model-level local improvement has counterexamples.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_25.json)；统计分母：planned=3，effective={'main_illustrative_building': 1, 'preserved_complete_cases': 3}。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity.
10. **后续建议：** 按论文栏宽选择正文及独立子图；完整案例保留。Fig. 25 的局部链支持可追溯性，不能归因单墙的能耗贡献。

## Fig_26 — Engineering task sufficiency across building and zone scales

1. **论文科学任务：** Engineering task sufficiency across building and zone scales
2. **V3 原图问题：** Low-error points crowd the sufficient quadrant while large errors determine all axes.
3. **实际研究结果：** Engineering-task sufficiency across building and zone scales for the C3 cohort. All panels use common axis ranges, method colors and building shapes. The 5% building-error and 10% zone-NMAE thresholds define four task states; they are study assumptions. Each method/panel has six repeated H0/H3 records from three independent buildings, with coincident multiplicities retained. Uniform/differential and heating/cooling outcomes are compared without mixing the separate Paper E5 cohort or interpreting repeated conditions as additional buildings. Insets enlarge the low-error quadrant at exact saved coordinates, with no point displacement or new pairing. Full-range panels preserve all large-error cases.
4. **原案例适用性：** Retain full-range common axes and add unshifted lower-left detail; keep Paper E5A separate.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Uniform / heating
Color: method; ○1196 □2193 △5914；Uniform / cooling
Color: method; ○1196 □2193 △5914；Differential / heating
Color: method; ○1196 □2193 △5914；Differential / cooling
Color: method; ○1196 □2193 △5914
7. **科学表达改进：** Joint building/zone sufficiency is a two-scale criterion.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_26.json)；统计分母：planned=3，effective={'buildings': 3, 'records_per_method_per_panel': 6}。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_27 — Changes in engineering task sufficiency after structural knowledge reconstruction

1. **论文科学任务：** Changes in engineering task sufficiency after structural knowledge reconstruction
2. **V3 原图问题：** Large 16-row matrices obscure the source of sufficiency improvements.
3. **实际研究结果：** Recorded changes in task sufficiency from each baseline to EGKR. Each baseline has 48 repeated task records: three buildings × two information conditions × two regimes × two channels × two evaluation scales. CCR-Full has 32 insufficient-to-sufficient and 16 sufficient-to-sufficient transitions; Observed-Partial has four and 44, respectively. The other two transition types are zero for both baselines. Common count axes and complete H0/H3-stratified counts retain the denominator. Matrix labels use U/D for uniform/differential, H/C for heating/cooling and B/Z for building/zone; each row contains three building records. The four observed-baseline improvements concern zone-level cooling; 48 is not the number of independent buildings. Stratified views separate evaluation scale, load channel and operating regime; each stratum has 24 repeated records. All four observed-only improvements occur in zone cooling. Zero I→I and S→I outcomes remain recorded, and the full 16-stratum matrices are supplied in an auxiliary board.
4. **原案例适用性：** Retain aggregate counts, show scale/channel/regime strata and preserve full matrices in the auxiliary board.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** CCR-Full → Integrated
48 = 3 buildings × 2 H × 2 regimes × 2 channels × 2 scales；Observed-Partial → Integrated
48 = 3 buildings × 2 H × 2 regimes × 2 channels × 2 scales；CCR-Full / metric；Observed-Partial / metric；CCR-Full / channel；Observed-Partial / channel；CCR-Full / regime；Observed-Partial / regime
7. **科学表达改进：** Observed-only improvements occur only in zone cooling; CCR has a different transition profile.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_27.json)；统计分母：planned=48，effective={'repeated_task_records_per_baseline': 48, 'independent_buildings': 3}。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_28 — Structural information requirements under different building operating regimes

1. **论文科学任务：** Structural information requirements under different building operating regimes
2. **V3 原图问题：** Alternative structures appear sequential and operating regimes lack concrete physical meaning.
3. **实际研究结果：** Structural-information requirements under alternative operating regimes. Two predefined ambiguity buildings share identical observed-input hashes across the stipulated Open, Partitioned and Reconstructed roles; the branches are controlled physical alternatives, not competing outputs generated by EGKR. Comparisons use the fixed Partitioned reference direction. For reconstructed cooling, the two-building means are approximately 0.102% building error and 1.023% zone NMAE under uniform operation, versus 16.114% and 62.203% under differential operation. Individual building values and common-scale spatial discrepancies remain visible. Monthly traces and both complete geometric cases are retained in auxiliary material. The regime panel gives the implemented schedules, densities and setpoints; differential programmes are defined from observed-coordinate quadrants. Merged spaces use area/density weighting and shared control, without reference-based splitting. These C4 tasks reuse the original Paper protocol.
4. **原案例适用性：** Retain the fixed Partitioned reference direction; show branched alternatives and implemented regime settings.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Shared observation → stipulated physical alternatives；Actual controlled operating assumptions；Cooling / Building annual error (%)；Cooling / Zone annual NMAE (%)；identifiability_00 / mapped cooling discrepancy；identifiability_01 / mapped cooling discrepancy
7. **科学表达改进：** Structural information requirements depend on operating heterogeneity.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_28.json)；统计分母：planned=2，effective=2。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_29 — Engineering knowledge reconstruction and BEM generation for a public building model

1. **论文科学任务：** Engineering knowledge reconstruction and BEM generation for a public building model
2. **V3 原图问题：** Repeated architecture/thermal panels obscure the four model conditions and window identity.
3. **实际研究结果：** Public 02 engineering conversion under both Paper-compatible and EGKR pipelines. The two actual inputs are original and controlled-missing observations. Original inputs produce 30 architectural spaces in both pipelines; missing inputs produce 22 and 15, respectively. Architecture, canonical thermal zones, actual RDF relations and exported geometry are distinguished. Both RDF views follow the same geometric window through hostedBy and bounds, confirmed by exact rounded vertex matching; geometric display correspondence does not create structural ground truth. All eight successful uniform/differential heating and cooling task results are shown as simulated annual demands. Successful conversion does not establish the hidden-room accuracy or calibrated operating energy of this public building. All four input–pipeline models are shown once. The matching window and host are resolved from each model’s actual RDF objects and displayed beside the identity views. Architecture and thermal counts coincide in these models; the full separate representations and actual exported BEM remain preserved in the original auxiliary evidence. Each of the eight completed annual tasks contributes once to the heating and cooling comparisons.
4. **原案例适用性：** Retain original/missing × Paper-compatible/EGKR; simplify duplicate representations and display matching objects.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Public 02 / actual observed wall removal；Actual architectural partitions / all four models；Matched window / actual RDF identity；Matched window and host / resolved geometry；Heating / all annual tasks；Cooling / all annual tasks
7. **科学表达改进：** Successful application is inspectable conversion, not hidden-structure validation.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_29.json)；统计分母：planned=8，effective={'models': 4, 'annual_tasks': 8}。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** No independent hidden-structure ground truth; successful model conversion is not validation of actual internal rooms or calibrated energy.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。

## Fig_30 — Engineering transformation outcomes and interoperability assessment

1. **论文科学任务：** Engineering transformation outcomes and interoperability assessment
2. **V3 原图问题：** Abbreviated stages and informal pipeline names blur upstream failure interpretation.
3. **实际研究结果：** Full public-application accounting across four buildings, two input conditions and two pipelines. The stage matrices distinguish completed stages, conversion failures, runtime limits and downstream stages not reached. Paper-compatible completes four of eight model conditions and eight of sixteen energy tasks; EGKR completes two of eight and four of sixteen. Overall, six of sixteen models and twelve of thirty-two tasks complete. The remaining twenty planned energy tasks are upstream non-executions, not twenty EnergyPlus solver failures. Public 10's successful window repair belongs to the Paper-compatible branch only. The documented runtime limit was introduced after diagnosis and is not represented as an untouched blind-test criterion. The twenty nonexecuted EnergyPlus tasks stopped upstream; they are not twenty solver failures. A companion table preserves all sixteen model rows and thirty-two planned task states for manuscript placement.
4. **原案例适用性：** Retain all model rows; refine categorical names and provide a table-ready alternative.
5. **是否重新选例：** 保留原实验队列；仅作展示范围、子图或相邻楼层选择。
6. **新版实际设计：** Paper-compatible / 4 of 8 models; 8 of 16 tasks；Integrated / models 2 of 8; EnergyPlus 4 of 16
7. **科学表达改进：** Conversion-stage nonexecution differs from an EnergyPlus solver failure.
8. **数据与对象一致性：** [图件数据与源文件哈希](../../results/paper_figures_v4/plot_data/Fig_30.json)；统计分母：planned=16，effective={'models_completed': 6, 'tasks_completed': 12, 'tasks_planned': 32}。RDF 边、对象与能耗映射另见 SCIENTIFIC_VALIDATION。
9. **尚存限制：** No independent hidden-structure ground truth; successful model conversion is not validation of actual internal rooms or calibrated energy.
10. **后续建议：** 保留本图问题与实验口径，按最终期刊版心进行编辑性取舍；无新增科学实验要求。
