# V3 figure reconstruction report

This release restructures saved evidence around the current manuscript questions. It does not train, tune, infer, simulate, reselect experimental cohorts or rewrite earlier reports. Source branch: `research/paper-figures-v3`; immutable parent: `a631fc370c9dff47a4307d0d9da69a53213728d8`.

New checks include actual common-score identity in 22 severe H0/H3 inputs, normalized source overlap in 11 buildings per condition, the full 46-input equivalence audit, zero H0/H3 horizontal-union symmetric difference, conservative demand crosswalk accounting and exact repaired-window identity. The common-pool audit is a scientific provenance check rather than another experimental comparison.

## Fig_01 — Engineering information gaps and complementary structural evidence in incomplete building design observations

Incomplete design observations can omit internal walls while retaining indirect geometric information. Building 1196 illustrates missing walls, horizontal fragments, wall continuity/openings and the resulting H0 partition. The adjacent-storey H3 view explicitly illustrates a complementary information condition, not an H3 horizontal-seam observation. Geometric evidence is distinguished from reference-only evaluation overlays. Reconstructed partitions are outputs of the frozen EGKR pipeline; the illustration does not imply that every missing wall is identifiable from these carriers.

Evidence: Motivation; V2 sources: D03, D04, R03. Layout: 5 panels, 180 × 140 mm. [Source records and panel definitions](../../results/paper_figures_v3/plot_data/Fig_01.json). Methods are logically checked first drafts; journal-specific illustration refinement remains an editorial step. Actual visual inspection is recorded by output hash in VISUAL_QA.md.

## Fig_02 — Overall framework of evidence-grounded engineering knowledge reconstruction

Computational dependencies of evidence-grounded engineering knowledge reconstruction (EGKR). Observed geometry is normalized and converted into a common candidate representation before frozen evidence scoring and structural–spatial hypothesis evaluation. Actual decision records (A) and post-reconstruction geometric verification (B) remain distinct. Canonical thermal spaces and shared interfaces instantiate engineering entities and dependencies (C), which support RDF readback and BEM assembly. Offline adaptation is separate from inference. The final EnergyPlus assessment does not feed back into the frozen structural decision.

Evidence: Method; V2 sources: K07. Layout: 2 panels, 180 × 155 mm. [Source records and panel definitions](../../results/paper_figures_v3/plot_data/Fig_02.json). Methods are logically checked first drafts; journal-specific illustration refinement remains an editorial step. Actual visual inspection is recorded by output hash in VISUAL_QA.md.

## Fig_03 — Multi-source engineering information discovery and representation-aware evidence interpretation

Multi-source information discovery and representation-aware evidence interpretation. Six actual candidate families are clipped and noded into shared geometric fragments, retaining overlapping source membership. Fourteen saved geometric features enter the frozen standardized logistic model. The selected Horizontal-Robust model was fitted with H0–H3 development records and selected using validation data (C = 3, threshold = 0.5). Reference labels are confined to training and evaluation; they are excluded from reconstruction inputs. The diagram depicts computational roles rather than measured feature importance.

Evidence: Method; V2 sources: D04, Q07. Layout: 3 panels, 180 × 180 mm. [Source records and panel definitions](../../results/paper_figures_v3/plot_data/Fig_03.json). Methods are logically checked first drafts; journal-specific illustration refinement remains an editorial step. Actual visual inspection is recorded by output hash in VISUAL_QA.md.

## Fig_04 — Structural hypothesis evaluation and atomic-cell-based spatial reconstruction

Structural hypothesis evaluation over a common atomic spatial arrangement. Candidate selection blocks shared cell edges; connected unblocked cells form architectural spaces. The frozen search evaluates evidence, partition, engineering, preservation and modification terms, followed by geometric feedback over a bounded visited hypothesis pool. Auxiliary cell-construction edges do not represent recovered physical walls. The two additional V4 penalties received zero selected weights and cannot explain observed gains. This mechanism diagram is distinct from the actual saved common-score comparison in Fig. 16.

Evidence: Method; V2 sources: R01. Layout: 2 panels, 180 × 155 mm. [Source records and panel definitions](../../results/paper_figures_v3/plot_data/Fig_04.json). Methods are logically checked first drafts; journal-specific illustration refinement remains an editorial step. Actual visual inspection is recorded by output hash in VISUAL_QA.md.

## Fig_05 — Role-aware engineering knowledge representation

Role-aware engineering knowledge representation. A wall-existence assertion links actual decision evidence (A), post-hoc geometric verification and applicability (B), and downstream engineering dependencies (C). These roles have different computational meanings: B records do not retroactively become decision inputs, and engineering dependence does not prove physical correctness. The conceptual schema is constrained by the implemented relation directions; actual RDF instances and their geometry identities are shown in Figs. 17–19.

Evidence: Method; V2 sources: K03. Layout: 1 panels, 180 × 130 mm. [Source records and panel definitions](../../results/paper_figures_v3/plot_data/Fig_05.json). Methods are logically checked first drafts; journal-specific illustration refinement remains an editorial step. Actual visual inspection is recorded by output hash in VISUAL_QA.md.

## Fig_06 — Canonical shared-interface construction and knowledge-consistent BEM assembly

Canonical shared-interface construction and knowledge-consistent BEM assembly. Adjacent canonical thermal spaces share one geometric interface and carry oppositely oriented boundary representations with reciprocal pairing. Ownership, window hosting and pairing are checked during engineering readback before IDF generation. Architectural spaces and thermal zones are separate objects. The 0.02 m canonicalization setting bounds cluster diameter; it is not a universal displacement guarantee. Geometry and semantic validation supplement, rather than replace, structural evaluation.

Evidence: Method; V2 sources: K02, K05. Layout: 2 panels, 180 × 200 mm. [Source records and panel definitions](../../results/paper_figures_v3/plot_data/Fig_06.json). Methods are logically checked first drafts; journal-specific illustration refinement remains an editorial step. Actual visual inspection is recorded by output hash in VISUAL_QA.md.

## Fig_07 — Representative building models and experimental datasets

Representative geometry from the experimental cohorts. The historical core comprises 12 buildings within the previously inspected author-model collection. The post-freeze generated cohort contains four repeated-grid, two weak-grid, four repeated-corridor and two locally varying corridor buildings. Two controlled ambiguity buildings and all four predeclared public models complete the 30-building cohort inventory shown here. Historical development and validation groups contain 44 and 13 buildings, respectively. Public physical storey counts remain unavailable; geometric elevation counts are not substituted for them. These are representative views, not 30 distinct rendered panels.

Evidence: Dataset design; V2 sources: D01, A01. Layout: 10 panels, 180 × 110 mm. [Source records and panel definitions](../../results/paper_figures_v3/plot_data/Fig_07.json). Methods are logically checked first drafts; journal-specific illustration refinement remains an editorial step. Actual visual inspection is recorded by output hash in VISUAL_QA.md.

## Fig_08 — Controlled structural incompleteness and geometric information interventions

Controlled structural incompleteness and geometric information interventions for the fixed historical building. Complete and wall-deleted observations distinguish H0 and H3 horizontal representations. The four historical X2 inputs cross H0/H3 with retained/removed remote walls, while preserving the actual target observation. The shown H0/H3 floor unions have zero symmetric-difference area in the read-only audit. This design figure does not report recovery performance. Historical R1–R4 and the separate Paper intervention protocol retain their own definitions.

Evidence: Controlled interventions; V2 sources: D03, D05. Layout: 7 panels, 180 × 135 mm. [Source records and panel definitions](../../results/paper_figures_v3/plot_data/Fig_08.json). Methods are logically checked first drafts; journal-specific illustration refinement remains an editorial step. Actual visual inspection is recorded by output hash in VISUAL_QA.md.

## Fig_09 — Availability and complementarity of multi-source engineering information

**V2 issue.** V2 lacked source-wise missing-area denominators, exclusive coverage and pairwise complementarity in one figure.

**Scientific task.** Availability and complementarity of engineering information in 11 historical buildings with severe internal-wall removal, separately under H0 and H3. Large markers show building macro means and faint markers show individual buildings. Coverage and exclusive coverage use each building's eligible missing-wall area as denominator; pairwise heatmaps use the same normalization before averaging. Candidate sources overlap and their coverage cannot be added. Under H3, horizontal coverage is zero, while cross-storey coverage is 0.88948, exclusive cross-storey coverage is 0.61104, and the union reaches 0.91541. False candidate area describes the candidate stage, not accepted false walls.

**Layout.** 5 panels, 180 × 210 mm; independent panel exports supplied.

**Evidence and changes.** Fresh readonly V4 source/overlap extraction. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_09.json](../../results/paper_figures_v3/plot_data/Fig_09.json). Source V2 groups: New extraction of existing V4 records.

**Denominators and selection.** Planned N: `11`; effective N: `11`. All 11 historical test buildings with severe internal-wall removal, paired under H0/H3; no metric-based exclusion.

**Scientific checks.** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_10 — Cross-storey evidence and its realized structural recovery

**V2 issue.** The observed cross-storey intervention and target recovery required a common spatial identity and shorter stage labels.

**Scientific task.** Realized cross-storey structural recovery in the prespecified historical building 1196 at z = 13.5 m. R3 retains remote observed walls and R4 removes them, while target-layer observed walls are identical. Views connect multi-storey context, adjacent observations, actual target candidates and saved recovered partitions. Target-layer Space F1/Adjacency F1 are 1.000/1.000 for R3 and 0.857/0.667 for R4. R3 reuses the exact frozen V4 measurement; R4 uses its own saved preparation and inference. Geometric support shown for interpretation is not a fabricated original A-layer object association.

**Layout.** 8 panels, 180 × 125 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_10.json](../../results/paper_figures_v3/plot_data/Fig_10.json). Source V2 groups: R03.

**Denominators and selection.** Planned N: `1`; effective N: `1`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_11 — Quantitative assessment of cross-source information substitution

**V2 issue.** Metric contrasts were out of order and the nine/eleven effective denominators were easy to conflate.

**Scientific task.** Historical X2 assessment of cross-source information substitution. The upper panels report R1–R4 building values and means; lower panels show prespecified within-building contrasts with previously computed 95% bootstrap intervals. Eleven buildings were planned; coverage and missing-wall recall have nine eligible buildings, while space and adjacency metrics have eleven. For R3−R4, mean increases are 0.53703 in candidate coverage, 0.53104 in missing-wall recall, 0.14156 in Space F1 and 0.38788 in Adjacency F1. These target-layer measurements are separate from the whole-building source audit and the later Paper protocol.

**Layout.** 8 panels, 180 × 255 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_11.json](../../results/paper_figures_v3/plot_data/Fig_11.json). Source V2 groups: Q04.

**Denominators and selection.** Planned N: `11`; effective N: `{"coverage_and_recall": 9, "space_and_adjacency": 11}`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_12 — Qualitative comparison of structural and spatial reconstruction

**V2 issue.** Large case boards repeated whole-building contexts and assigned colors by prediction order.

**Scientific task.** Prespecified qualitative structural and spatial comparisons for buildings 1196/H3, 2193/H3 and 5914/H0. Columns show the reference, observed condition, CCR-Full, GeometryEvidence and EGKR at identical floor coordinates. Reference-space identities define colors through geometric correspondence; merged, split and unmatched outputs remain explicitly marked. Wall overlays distinguish recovered, missing and false-added geometry. The complete fourth case and local accepted, false-positive and rejected candidates remain in supplementary case boards. The selected examples do not replace the complete 46-input quantitative assessment.

**Layout.** 15 panels, 180 × 155 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_12.json](../../results/paper_figures_v3/plot_data/Fig_12.json). Source V2 groups: R01, R02.

**Denominators and selection.** Planned N: `3`; effective N: `3`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_13 — Spatial partition and topological correspondence

**V2 issue.** Space identity and split/merge status were not unified with the geometric comparisons.

**Scientific task.** Spatial partition and topological correspondence for the fixed middle floor of building 1196. Nodes are located at actual space centroids, including isolated spaces, and use the same reference-based identity convention as the geometry panels. Correct, missing and false adjacency edges are distinguished using the saved matching. The recorded whole-building adjacency F1 values are 0.603 for CCR-Full, 0.615 for GeometryEvidence and 0.930 for EGKR; these are not the target-layer historical X2 values. A merged space is not silently assigned a false one-to-one identity.

**Layout.** 4 panels, 180 × 150 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_13.json](../../results/paper_figures_v3/plot_data/Fig_13.json). Source V2 groups: R05.

**Denominators and selection.** Planned N: `1`; effective N: `1`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_14 — Quantitative evaluation of structural and spatial reconstruction

**V2 issue.** V2 separated partial metrics and under-emphasized false walls and clean-input preservation.

**Scientific task.** Structural and spatial reconstruction across all 46 C1 inputs: 12 clean and 11 severe-missing buildings, each under H0 and H3. Individual building values and macro means distinguish missing-wall recall, wall surface F1, false-added wall area, Space F1 and Adjacency F1. Recall is undefined for clean inputs and is not plotted as zero. Under severe H3, EGKR reaches Space F1 0.97218, Adjacency F1 0.93842 and missing-wall recall 0.91794. False additions and clean-input preservation remain visible. Full-V4 and EGKR share verified measured structural results and are not counted as independent improvements.

**Layout.** 5 panels, 180 × 210 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_14.json](../../results/paper_figures_v3/plot_data/Fig_14.json). Source V2 groups: Q01, Q02.

**Denominators and selection.** Planned N: `12`; effective N: `{"clean_buildings": 12, "missing_buildings": 11, "inputs": 46}`. All 46 frozen C1 inputs; clean recall remains NA. Twelve clean and eleven missing buildings under both conditions.

**Scientific checks.** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_15 — Effects of representation-aware engineering evidence interpretation

**V2 issue.** V2 representation comparisons did not isolate the strict classifier-adaptation contrast on saved common candidates/cells.

**Scientific task.** Effects of representation-aware evidence interpretation in a strict common-candidate, common-cell comparison. Frozen Classifier-Cell and adapted Classifier-Cell differ in the evidence model; adapted joint recovery is shown as context. Each H0/H3 comparison contains the same 11 severe-missing historical buildings. Under H3, Space F1 changes from 0.79160 to 0.96972 after classifier adaptation and to 0.97218 with joint evaluation. Paired plots compare actual values for the same buildings; multiplicities identify coincident observations. Full EGKR exterior handling is outside this strict mechanism contrast.

**Layout.** 6 panels, 180 × 150 mm; independent panel exports supplied.

**Evidence and changes.** Fresh readonly common-pool, model and score audit. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_15.json](../../results/paper_figures_v3/plot_data/Fig_15.json). Source V2 groups: Q03.

**Denominators and selection.** Planned N: `11`; effective N: `11`. All 11 historical test buildings with severe internal-wall removal, paired under H0/H3; no metric-based exclusion.

**Scientific checks.** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_16 — Effects of structural–spatial coupling and joint hypothesis evaluation

**V2 issue.** V2 lacked a saved common-score direct-versus-joint spatial example and the relevant historical confidence intervals.

**Scientific task.** Structural–spatial coupling with identical saved candidate probabilities, candidate pools and atomic cells. The geometric example is the first historical test input, in fixed lexicographic ID order, with nonzero Space F1 change, followed by its first floor with changed candidate selection. The selected input is 1072_18_27_468_184 / clean / H5 at z = 13.5 m. Direct and joint partitions are actual stored outputs. Existing building-bootstrap intervals summarize the complete 328 paired conditions and the H0, H3 and I4 strata; repeated conditions are not independent buildings. Across all conditions, Space F1 improves by 0.003636 (95% CI 0.002109–0.005133) and Adjacency F1 by 0.008978 (0.004604–0.014013). The modest gains are distinct from classifier adaptation.

**Layout.** 5 panels, 180 × 155 mm; independent panel exports supplied.

**Evidence and changes.** Fresh readonly common-pool, model and score audit. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_16.json](../../results/paper_figures_v3/plot_data/Fig_16.json). Source V2 groups: New extraction of existing V4 records.

**Denominators and selection.** Planned N: `12`; effective N: `{"all_inputs": 328, "H0_inputs": 52, "H3_inputs": 46, "I4_inputs": 23}`. First historical test input with nonzero Space F1 change in lexicographic ID order; first floor with changed selected candidates.

**Scientific checks.** Historical author buildings were previously inspected; structural measurements are frozen reuse, not a fresh blind test. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_17 — Geometry-linked engineering knowledge entities and spatial relationships

**V2 issue.** Graph and geometry identities and the architecture/thermal matrix required coordinated alignment.

**Scientific task.** Geometry-linked engineering entities and explicit spatial correspondence. Actual component geometry and the connected RDF view share display indices that resolve to full URIs and geometry-registry references. Architectural-space and canonical-thermal-zone identities remain separate. The overlap matrix is reordered only by actual geometric correspondence, preserving its original numeric values and object IDs; the example does not manufacture one-to-many mappings. All nine shown entities belong to z = 13.5–18 m in building 1196/H3. B1/B2 are actual reciprocal boundaries of I1; W1 is hosted by B1; F1 is an actual recovered physical fragment. A1/A2 and T1/T2 identify the same objects in the plans and graph. Separate component views use independent scales; original vertices, full URIs and versioned geometry references are retained without translation. The other spaces retain reference-derived display IDs. The graph is a connected subset of actual predicates, with redundant edges omitted. The views illustrate explicit engineering identity, not graph-size-based knowledge quality.

**Layout.** 6 panels, 180 × 265 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_17.json](../../results/paper_figures_v3/plot_data/Fig_17.json). Source V2 groups: K01, K02.

**Denominators and selection.** Planned N: `1`; effective N: `1`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** A is saved decision evidence, B is post-hoc verification, and C is engineering dependency. Graph size is not a quality metric. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_18 — Evidence roles and engineering dependencies of reconstructed structural assertions

**V2 issue.** The raw-feature heatmap could suggest importance; the 0.1 m assertion needed a genuine geometric close-up.

**Scientific task.** Actual evidence roles and engineering dependencies for the prespecified 0.1 m candidate 37 in building 1196/H3. The saved probability is 0.9777899153 and the candidate was selected. The feature list contains the fourteen raw recorded values, not feature importance. The connected RDF view distinguishes usedByDecision, validatedBy and engineering dependency paths. Exact original source-object associations remain Unknown where the frozen feature generator did not persist them; later B-layer verification does not fill that provenance gap. Acceptance is not independent evidence of physical truth.

**Layout.** 4 panels, 180 × 230 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_18.json](../../results/paper_figures_v3/plot_data/Fig_18.json). Source V2 groups: K03.

**Denominators and selection.** Planned N: `1`; effective N: `1`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** A is saved decision evidence, B is post-hoc verification, and C is engineering dependency. Graph size is not a quality metric. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_19 — Executable engineering knowledge queries and relation-based consistency verification

**V2 issue.** Queries, relation deletions and whole-model equivalence were fragmented; 46-case checks were absent from the main figure.

**Scientific task.** Executable engineering knowledge queries and consistency verification. Q1–Q4 use actual stored query returns to connect accepted-wall decisions, architectural boundaries, shared interfaces and engineering goals; geometry is resolved through the corresponding registry rather than asserted to be contained in every SPARQL result. All 46 C1 inputs pass the saved architecture, physical-face, adjacency, geometry, semantic and RDF-readback equivalence checks. Across three buildings and three necessary relation types, all nine deletions are rejected and all nine restorations reproduce the original IDF. Twelve common historical IDFs also match Full-V4. Complete original/deleted/restored relation views and exact returned geometries accompany the figure.

**Layout.** 6 panels, 180 × 245 mm; independent panel exports supplied.

**Evidence and changes.** Fresh 46-case checks and existing query/intervention/IDF records. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_19.json](../../results/paper_figures_v3/plot_data/Fig_19.json). Source V2 groups: K04, K05.

**Denominators and selection.** Planned N: `46`; effective N: `{"equivalence_inputs": 46, "interventions": 9, "IDF_equal": 12}`. All 46 equivalence cases; all nine recorded relation interventions and twelve IDF comparisons; fixed 1196 query illustrations.

**Scientific checks.** A is saved decision evidence, B is post-hoc verification, and C is engineering dependency. Graph size is not a quality metric. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_20 — End-to-end engineering model transformation from incomplete design observations

**V2 issue.** The historical and public chains were mixed in a large atlas board rather than a single scientific pipeline.

**Scientific task.** End-to-end transformation of the fixed historical 1196/H3 observation under differential operating conditions. Eight actual saved stages connect observed geometry, candidates, recovered structure, architectural spaces, RDF dependencies, canonical thermal zones, exported IDF geometry and simulated thermal demand. Whole-building context and floor sections retain their indicated spatial scopes. Architectural rooms, thermal zones and geometric boundaries are distinct object layers. The thermal curves are simulated ideal-load demand, not measured electricity use; the public-model pipeline is assessed separately in Fig. 29.

**Layout.** 8 panels, 180 × 260 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_20.json](../../results/paper_figures_v3/plot_data/Fig_20.json). Source V2 groups: K07.

**Denominators and selection.** Planned N: `1`; effective N: `1`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** A is saved decision evidence, B is post-hoc verification, and C is engineering dependency. Graph size is not a quality metric. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_21 — Annual thermal-demand correspondence with reference building models

**V2 issue.** Near-diagonal overlap hid repeated records and residuals; building identity was absent.

**Scientific task.** Annual ideal-load heating and cooling demand against the reference building model, under uniform and differential operating regimes. Colors identify methods and shapes identify the three historical buildings; each method/panel contains six H0/H3 records. The axes share physical units and a 1:1 line. Insets show actual residuals in MWh, and numbers indicate coincident records. These are completed EnergyPlus simulations, including explicitly documented exact-source reuse, rather than new runs or field measurements. No fitted R² is used to imply generalization from three buildings.

**Layout.** 4 panels, 180 × 165 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_21.json](../../results/paper_figures_v3/plot_data/Fig_21.json). Source V2 groups: E01.

**Denominators and selection.** Planned N: `3`; effective N: `{"buildings": 3, "records_per_method_per_panel": 6}`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_22 — Monthly and hourly thermal-demand fidelity

**V2 issue.** Similar demand lines needed distinct styles and a single, fixed reference-peak-week rule.

**Scientific task.** Monthly and reference-peak-week fidelity for the fixed 1196/H3 differential case. Heating and cooling rows compare completed simulated demands and same-hour residuals. Monthly values are in MWh; hourly kWh over one hour are numerically average kW. Each peak week is selected once from the corresponding reference series and applied unchanged to every method. Distinct line styles preserve visibility where observed and reconstructed outputs coincide. The display is based on saved 8,760-hour outputs and does not select a favorable window independently for each method.

**Layout.** 6 panels, 180 × 145 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_22.json](../../results/paper_figures_v3/plot_data/Fig_22.json). Source V2 groups: E02.

**Denominators and selection.** Planned N: `1`; effective N: `1`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_23 — Building-level and zone-level thermal-demand errors

**V2 issue.** Both tolerance lines appeared in both scales, creating an ambiguous threshold interpretation.

**Scientific task.** Building-level annual relative error and common-reference-region annual NMAE for three buildings. H0/H3 measurements are averaged within each building before displaying building points and method macro means. Uniform/differential and heating/cooling panels retain common scale-specific limits. The 5% line applies only to building error, and the 10% line only to zone NMAE; both are study tolerances, not regulatory criteria. Differential-cooling means for Observed-Partial, CCR-Full and EGKR are respectively 1.12565%, 11.25136% and 0.32626% at building scale and 10.85360%, 19.59262% and 1.54540% at zone scale.

**Layout.** 8 panels, 180 × 145 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_23.json](../../results/paper_figures_v3/plot_data/Fig_23.json). Source V2 groups: E03.

**Denominators and selection.** Planned N: `3`; effective N: `3`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_24 — Spatial thermal-demand distributions and common reference-region errors

**V2 issue.** Native zones and common evaluation regions required explicit identity and full conservation metadata.

**Scientific task.** Spatial annual cooling demand for building 1196/H3 under differential operation at z = 13.5 m. Rows separate native thermal-zone demand, volume-overlap allocation to common reference regions, and signed mapped-minus-reference error. Load and error color limits are shared across methods on the displayed floor; reference error is identically zero and its panel is used for the scale key. Hatching identifies incomplete spatial coverage. Saved crosswalk weights verify native total = allocated total + unallocated demand. A zero allocated load under zero overlap is not a zero native-zone load.

**Layout.** 12 panels, 180 × 165 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_24.json](../../results/paper_figures_v3/plot_data/Fig_24.json). Source V2 groups: E04.

**Denominators and selection.** Planned N: `1`; effective N: `1`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_25 — Local correspondence between reconstructed engineering knowledge and thermal performance

**V2 issue.** A 21-panel atlas board obscured the three local knowledge/performance questions and candidate scale.

**Scientific task.** Local correspondence between recovered knowledge and simulated thermal performance in the three prespecified historical buildings. Actual selected fragments, resulting partitions, RDF dependencies and adjacent reference-region cooling values are linked through stored identities. The candidate fragments are 0.1 m, and local views must not imply recovery of a full wall. Region IDs S refer to the same reference identities in partitions and cooling bars; W1 and F1 denote assertion and physical face. D abbreviates dependsOn and BP boundedByPhysical in the compact graph. Building 1196 retains mixed changes in regional error; the CCR result for 2193 has zero mapped load in two regions because spatial overlap is absent. These are whole-model comparisons, not isolated causal estimates for one wall. Complete seven-stage case boards accompany the main figure.

**Layout.** 12 panels, 180 × 210 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_25.json](../../results/paper_figures_v3/plot_data/Fig_25.json). Source V2 groups: E06.

**Denominators and selection.** Planned N: `3`; effective N: `3`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_26 — Engineering task sufficiency across building and zone scales

**V2 issue.** Per-panel limits made sufficiency states difficult to compare; repeated points could conceal denominator.

**Scientific task.** Engineering-task sufficiency across building and zone scales for the C3 cohort. All panels use common axis ranges, method colors and building shapes. The 5% building-error and 10% zone-NMAE thresholds define four task states; they are study assumptions. Each method/panel has six repeated H0/H3 records from three independent buildings, with coincident multiplicities retained. Uniform/differential and heating/cooling outcomes are compared without mixing the separate Paper E5 cohort or interpreting repeated conditions as additional buildings.

**Layout.** 4 panels, 180 × 165 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_26.json](../../results/paper_figures_v3/plot_data/Fig_26.json). Source V2 groups: S01.

**Denominators and selection.** Planned N: `3`; effective N: `{"buildings": 3, "records_per_method_per_panel": 6}`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_27 — Changes in engineering task sufficiency after structural knowledge reconstruction

**V2 issue.** Baseline count axes differed, visually overstating the smaller transition count.

**Scientific task.** Recorded changes in task sufficiency from each baseline to EGKR. Each baseline has 48 repeated task records: three buildings × two information conditions × two regimes × two channels × two evaluation scales. CCR-Full has 32 insufficient-to-sufficient and 16 sufficient-to-sufficient transitions; Observed-Partial has four and 44, respectively. The other two transition types are zero for both baselines. Common count axes and complete H0/H3-stratified counts retain the denominator. Matrix labels use U/D for uniform/differential, H/C for heating/cooling and B/Z for building/zone; each row contains three building records. The four observed-baseline improvements concern zone-level cooling; 48 is not the number of independent buildings.

**Layout.** 4 panels, 180 × 245 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_27.json](../../results/paper_figures_v3/plot_data/Fig_27.json). Source V2 groups: S02.

**Denominators and selection.** Planned N: `48`; effective N: `{"repeated_task_records_per_baseline": 48, "independent_buildings": 3}`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_28 — Structural information requirements under different building operating regimes

**V2 issue.** Stipulated structural ambiguity needed an explicit common input and fixed reference direction.

**Scientific task.** Structural-information requirements under alternative operating regimes. Two predefined ambiguity buildings share identical observed-input hashes across the stipulated Open, Partitioned and Reconstructed roles; the branches are controlled physical alternatives, not competing outputs generated by EGKR. Comparisons use the fixed Partitioned reference direction. For reconstructed cooling, the two-building means are approximately 0.102% building error and 1.023% zone NMAE under uniform operation, versus 16.114% and 62.203% under differential operation. Individual building values and common-scale spatial discrepancies remain visible. Monthly traces and both complete geometric cases are retained in auxiliary material.

**Layout.** 7 panels, 180 × 225 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_28.json](../../results/paper_figures_v3/plot_data/Fig_28.json). Source V2 groups: L01, L02.

**Denominators and selection.** Planned N: `2`; effective N: `2`. Both predeclared ambiguity buildings; Partitioned is the fixed reference direction; identical observed-file hashes checked in V2.

**Scientific checks.** Three independent C3 buildings; repeated H/regime/channel/scale records do not increase independent sample size. Simulated ideal-load thermal demand, not field electricity. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_29 — Engineering knowledge reconstruction and BEM generation for a public building model

**V2 issue.** Repeated inputs and a wide-range heatmap obscured the two-pipeline comparison and annual results.

**Scientific task.** Public 02 engineering conversion under both Paper-compatible and EGKR pipelines. The two actual inputs are original and controlled-missing observations. Original inputs produce 30 architectural spaces in both pipelines; missing inputs produce 22 and 15, respectively. Architecture, canonical thermal zones, actual RDF relations and exported geometry are distinguished. Both RDF views follow the same geometric window through hostedBy and bounds, confirmed by exact rounded vertex matching; geometric display correspondence does not create structural ground truth. All eight successful uniform/differential heating and cooling task results are shown as simulated annual demands. Successful conversion does not establish the hidden-room accuracy or calibrated operating energy of this public building.

**Layout.** 12 panels, 180 × 265 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_29.json](../../results/paper_figures_v3/plot_data/Fig_29.json). Source V2 groups: A02, K07.

**Denominators and selection.** Planned N: `8`; effective N: `{"models": 4, "annual_tasks": 8}`. Prespecified cases from the V3 user brief; all saved planned records in quantitative panels.

**Scientific checks.** No independent hidden-structure ground truth; successful model conversion is not validation of actual internal rooms or calibrated energy. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.

## Fig_30 — Engineering transformation outcomes and interoperability assessment

**V2 issue.** Downstream stages not reached could be read as EnergyPlus failures without explicit stage accounting.

**Scientific task.** Full public-application accounting across four buildings, two input conditions and two pipelines. The stage matrices distinguish completed stages, conversion failures, runtime limits and downstream stages not reached. Paper-compatible completes four of eight model conditions and eight of sixteen energy tasks; EGKR completes two of eight and four of sixteen. Overall, six of sixteen models and twelve of thirty-two tasks complete. The remaining twenty planned energy tasks are upstream non-executions, not twenty EnergyPlus solver failures. Public 10's successful window repair belongs to the Paper-compatible branch only. The documented runtime limit was introduced after diagnosis and is not represented as an untouched blind-test criterion.

**Layout.** 2 panels, 180 × 195 mm; independent panel exports supplied.

**Evidence and changes.** Saved V2 panel values and immutable source records; correspondence recomputed for display where needed. All panel definitions, files, SHA256 hashes and display mappings are in [Fig_30.json](../../results/paper_figures_v3/plot_data/Fig_30.json). Source V2 groups: A04.

**Denominators and selection.** Planned N: `16`; effective N: `{"models_completed": 6, "tasks_completed": 12, "tasks_planned": 32}`. All four predeclared public buildings, both inputs and both pipelines, including every recorded failure and upstream non-execution.

**Scientific checks.** No independent hidden-structure ground truth; successful model conversion is not validation of actual internal rooms or calibrated energy. Ground truth is confined to display/evaluation. Actual visual inspection is recorded separately by file hash in VISUAL_QA.md.

**Remaining limits and next refinement.** This figure supports the scoped claim in its caption. Editorial panel selection and journal-specific typography may be refined after manuscript placement; the current release retains the complete candidate and its source data.
