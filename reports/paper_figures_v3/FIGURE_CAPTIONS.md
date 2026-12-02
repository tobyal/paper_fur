# V3 English figure captions

## Fig_01. Engineering information gaps and complementary structural evidence in incomplete building design observations

Incomplete design observations can omit internal walls while retaining indirect geometric information. Building 1196 illustrates missing walls, horizontal fragments, wall continuity/openings and the resulting H0 partition. The adjacent-storey H3 view explicitly illustrates a complementary information condition, not an H3 horizontal-seam observation. Geometric evidence is distinguished from reference-only evaluation overlays. Reconstructed partitions are outputs of the frozen EGKR pipeline; the illustration does not imply that every missing wall is identifiable from these carriers.

(a) Missing interior / H0 1196_26_63_131_358; (b) Room horizontal representation / seam detail; (c) Recovered walls and spaces / H0; (d) Missing interior / H0 1196_26_63_131_358; (e) R3 / adjacent observed support.

## Fig_02. Overall framework of evidence-grounded engineering knowledge reconstruction

Computational dependencies of evidence-grounded engineering knowledge reconstruction (EGKR). Observed geometry is normalized and converted into a common candidate representation before frozen evidence scoring and structural–spatial hypothesis evaluation. Actual decision records (A) and post-reconstruction geometric verification (B) remain distinct. Canonical thermal spaces and shared interfaces instantiate engineering entities and dependencies (C), which support RDF readback and BEM assembly. Offline adaptation is separate from inference. The final EnergyPlus assessment does not feed back into the frozen structural decision.

(a) Actual computational dependencies; (b) Offline representation adaptation.

## Fig_03. Multi-source engineering information discovery and representation-aware evidence interpretation

Multi-source information discovery and representation-aware evidence interpretation. Six actual candidate families are clipped and noded into shared geometric fragments, retaining overlapping source membership. Fourteen saved geometric features enter the frozen standardized logistic model. The selected Horizontal-Robust model was fitted with H0–H3 development records and selected using validation data (C = 3, threshold = 0.5). Reference labels are confined to training and evaluation; they are excluded from reconstruction inputs. The diagram depicts computational roles rather than measured feature importance.

(a) Six observed information carriers; (b) From geometric support to candidate evidence; (c) Offline adaptation and frozen use.

## Fig_04. Structural hypothesis evaluation and atomic-cell-based spatial reconstruction

Structural hypothesis evaluation over a common atomic spatial arrangement. Candidate selection blocks shared cell edges; connected unblocked cells form architectural spaces. The frozen search evaluates evidence, partition, engineering, preservation and modification terms, followed by geometric feedback over a bounded visited hypothesis pool. Auxiliary cell-construction edges do not represent recovered physical walls. The two additional V4 penalties received zero selected weights and cannot explain observed gains. This mechanism diagram is distinct from the actual saved common-score comparison in Fig. 16.

(a) Actual structural–spatial mechanism; (b) Frozen terms and limits.

## Fig_05. Role-aware engineering knowledge representation

Role-aware engineering knowledge representation. A wall-existence assertion links actual decision evidence (A), post-hoc geometric verification and applicability (B), and downstream engineering dependencies (C). These roles have different computational meanings: B records do not retroactively become decision inputs, and engineering dependence does not prove physical correctness. The conceptual schema is constrained by the implemented relation directions; actual RDF instances and their geometry identities are shown in Figs. 17–19.

(a) Roles and direction of evidence.

## Fig_06. Canonical shared-interface construction and knowledge-consistent BEM assembly

Canonical shared-interface construction and knowledge-consistent BEM assembly. Adjacent canonical thermal spaces share one geometric interface and carry oppositely oriented boundary representations with reciprocal pairing. Ownership, window hosting and pairing are checked during engineering readback before IDF generation. Architectural spaces and thermal zones are separate objects. The 0.02 m canonicalization setting bounds cluster diameter; it is not a universal displacement guarantee. Geometry and semantic validation supplement, rather than replace, structural evaluation.

(a) Shared interface and explicit ownership; (b) Knowledge-consistent BEM assembly.

## Fig_07. Representative building models and experimental datasets

Representative geometry from the experimental cohorts. The historical core comprises 12 buildings within the previously inspected author-model collection. The post-freeze generated cohort contains four repeated-grid, two weak-grid, four repeated-corridor and two locally varying corridor buildings. Two controlled ambiguity buildings and all four predeclared public models complete the 30-building cohort inventory shown here. Historical development and validation groups contain 44 and 13 buildings, respectively. Public physical storey counts remain unavailable; geometric elevation counts are not substituted for them. These are representative views, not 30 distinct rendered panels.

(a) Historical author models / cohort N=12; (b) repeated grid / cohort N=12; (c) weak grid / cohort N=12; (d) repeated corridor / cohort N=12; (e) locally varying corridor / cohort N=12; (f) Controlled ambiguity / cohort N=2; (g) public_02 / original visible geometry 237 observed surfaces; (h) public_04 / original visible geometry 1569 observed surfaces; (i) public_07 / original visible geometry 1130 observed surfaces; (j) public_10 / original visible geometry 4018 observed surfaces.

## Fig_08. Controlled structural incompleteness and geometric information interventions

Controlled structural incompleteness and geometric information interventions for the fixed historical building. Complete and wall-deleted observations distinguish H0 and H3 horizontal representations. The four historical X2 inputs cross H0/H3 with retained/removed remote walls, while preserving the actual target observation. The shown H0/H3 floor unions have zero symmetric-difference area in the read-only audit. This design figure does not report recovery performance. Historical R1–R4 and the separate Paper intervention protocol retain their own definitions.

(a) Complete reference 1196_26_63_131_358; (b) Missing interior / H0 1196_26_63_131_358; (c) Missing interior / H3 1196_26_63_131_358; (d) Historical X2 R1 H0; remote walls retained / three levels; (e) Historical X2 R2 H0; remote walls removed / three levels; (f) Historical X2 R3 H3; remote walls retained / three levels; (g) Historical X2 R4 H3; remote walls removed / three levels.

## Fig_09. Availability and complementarity of multi-source engineering information

Availability and complementarity of engineering information in 11 historical buildings with severe internal-wall removal, separately under H0 and H3. Large markers show building macro means and faint markers show individual buildings. Coverage and exclusive coverage use each building's eligible missing-wall area as denominator; pairwise heatmaps use the same normalization before averaging. Candidate sources overlap and their coverage cannot be added. Under H3, horizontal coverage is zero, while cross-storey coverage is 0.88948, exclusive cross-storey coverage is 0.61104, and the union reaches 0.91541. False candidate area describes the candidate stage, not accepted false walls.

(a) Covered missing-wall area; (b) Exclusive source coverage; (c) H0 / shared source coverage; (d) H3 / shared source coverage; (e) False candidate area.

## Fig_10. Cross-storey evidence and its realized structural recovery

Realized cross-storey structural recovery in the prespecified historical building 1196 at z = 13.5 m. R3 retains remote observed walls and R4 removes them, while target-layer observed walls are identical. Views connect multi-storey context, adjacent observations, actual target candidates and saved recovered partitions. Target-layer Space F1/Adjacency F1 are 1.000/1.000 for R3 and 0.857/0.667 for R4. R3 reuses the exact frozen V4 measurement; R4 uses its own saved preparation and inference. Geometric support shown for interpretation is not a fabricated original A-layer object association.

(a) R3 / target at z=13.5 m (gold); (b) R3 / adjacent observed support; (c) R3 / actual target candidates; (d) R3 / actual recovered partition Space 1.000; Adj. 1.000; (e) R4 / target at z=13.5 m (gold); (f) R4 / adjacent observed support; (g) R4 / actual target candidates; (h) R4 / actual recovered partition Space 0.857; Adj. 0.667.

## Fig_11. Quantitative assessment of cross-source information substitution

Historical X2 assessment of cross-source information substitution. The upper panels report R1–R4 building values and means; lower panels show prespecified within-building contrasts with previously computed 95% bootstrap intervals. Eleven buildings were planned; coverage and missing-wall recall have nine eligible buildings, while space and adjacency metrics have eleven. For R3−R4, mean increases are 0.53703 in candidate coverage, 0.53104 in missing-wall recall, 0.14156 in Space F1 and 0.38788 in Adjacency F1. These target-layer measurements are separate from the whole-building source audit and the later Paper protocol.

(a) Candidate coverage; (b) Missing-wall recall; (c) Space F1; (d) Adjacency F1; (e) Candidate coverage / planned contrasts; (f) Missing-wall recall / planned contrasts; (g) Space F1 / planned contrasts; (h) Adjacency F1 / planned contrasts.

## Fig_12. Qualitative comparison of structural and spatial reconstruction

Prespecified qualitative structural and spatial comparisons for buildings 1196/H3, 2193/H3 and 5914/H0. Columns show the reference, observed condition, CCR-Full, GeometryEvidence and EGKR at identical floor coordinates. Reference-space identities define colors through geometric correspondence; merged, split and unmatched outputs remain explicitly marked. Wall overlays distinguish recovered, missing and false-added geometry. The complete fourth case and local accepted, false-positive and rejected candidates remain in supplementary case boards. The selected examples do not replace the complete 46-input quantitative assessment.

(a) 1196 / H3 / Reference; (b) 1196 / H3 / Observed; (c) 1196 / H3 / CCR-Full Space F1 0.818; Adj. 0.603; (d) 1196 / H3 / GeometryEvidence Space F1 0.844; Adj. 0.615; (e) 1196 / H3 / Integrated-EGKR Space F1 0.960; Adj. 0.930; (f) 2193 / H3 / Reference; (g) 2193 / H3 / Observed; (h) 2193 / H3 / CCR-Full Space F1 0.774; Adj. 0.556; (i) 2193 / H3 / GeometryEvidence Space F1 0.812; Adj. 0.600; (j) 2193 / H3 / Integrated-EGKR Space F1 1.000; Adj. 1.000; (k) 5914 / H0 / Reference; (l) 5914 / H0 / Observed; (m) 5914 / H0 / CCR-Full Space F1 0.881; Adj. 0.762; (n) 5914 / H0 / GeometryEvidence Space F1 1.000; Adj. 1.000; (o) 5914 / H0 / Integrated-EGKR Space F1 1.000; Adj. 1.000.

## Fig_13. Spatial partition and topological correspondence

Spatial partition and topological correspondence for the fixed middle floor of building 1196. Nodes are located at actual space centroids, including isolated spaces, and use the same reference-based identity convention as the geometry panels. Correct, missing and false adjacency edges are distinguished using the saved matching. The recorded whole-building adjacency F1 values are 0.603 for CCR-Full, 0.615 for GeometryEvidence and 0.930 for EGKR; these are not the target-layer historical X2 values. A merged space is not silently assigned a false one-to-one identity.

(a) Reference adjacency at actual centroids; (b) CCR-Full / F1 0.603; (c) GeometryEvidence / F1 0.615; (d) Integrated-EGKR / F1 0.930.

## Fig_14. Quantitative evaluation of structural and spatial reconstruction

Structural and spatial reconstruction across all 46 C1 inputs: 12 clean and 11 severe-missing buildings, each under H0 and H3. Individual building values and macro means distinguish missing-wall recall, wall surface F1, false-added wall area, Space F1 and Adjacency F1. Recall is undefined for clean inputs and is not plotted as zero. Under severe H3, EGKR reaches Space F1 0.97218, Adjacency F1 0.93842 and missing-wall recall 0.91794. False additions and clean-input preservation remain visible. Full-V4 and EGKR share verified measured structural results and are not counted as independent improvements.

(a) Missing-wall recall; (b) Wall surface F1; (c) False-added walls; (d) Space F1; (e) Adjacency F1.

## Fig_15. Effects of representation-aware engineering evidence interpretation

Effects of representation-aware evidence interpretation in a strict common-candidate, common-cell comparison. Frozen Classifier-Cell and adapted Classifier-Cell differ in the evidence model; adapted joint recovery is shown as context. Each H0/H3 comparison contains the same 11 severe-missing historical buildings. Under H3, Space F1 changes from 0.79160 to 0.96972 after classifier adaptation and to 0.97218 with joint evaluation. Paired plots compare actual values for the same buildings; multiplicities identify coincident observations. Full EGKR exterior handling is outside this strict mechanism contrast.

(a) Missing-wall recall; (b) Space F1; (c) Adjacency F1; (d) Missing-wall recall / paired; (e) Space F1 / paired; (f) Adjacency F1 / paired.

## Fig_16. Effects of structural–spatial coupling and joint hypothesis evaluation

Structural–spatial coupling with identical saved candidate probabilities, candidate pools and atomic cells. The geometric example is the first historical test input, in fixed lexicographic ID order, with nonzero Space F1 change, followed by its first floor with changed candidate selection. The selected input is 1072_18_27_468_184 / clean / H5 at z = 13.5 m. Direct and joint partitions are actual stored outputs. Existing building-bootstrap intervals summarize the complete 328 paired conditions and the H0, H3 and I4 strata; repeated conditions are not independent buildings. Across all conditions, Space F1 improves by 0.003636 (95% CI 0.002109–0.005133) and Adjacency F1 by 0.008978 (0.004604–0.014013). The modest gains are distinct from classifier adaptation.

(a) Shared atomic cells; (b) Direct partition; (c) Joint evaluation; (d) Space F1 / existing 95% CI; (e) Adjacency F1 / existing 95% CI.

## Fig_17. Geometry-linked engineering knowledge entities and spatial relationships

Geometry-linked engineering entities and explicit spatial correspondence. Actual component geometry and the connected RDF view share display indices that resolve to full URIs and geometry-registry references. Architectural-space and canonical-thermal-zone identities remain separate. The overlap matrix is reordered only by actual geometric correspondence, preserving its original numeric values and object IDs; the example does not manufacture one-to-many mappings. All nine shown entities belong to z = 13.5–18 m in building 1196/H3. B1/B2 are actual reciprocal boundaries of I1; W1 is hosted by B1; F1 is an actual recovered physical fragment. A1/A2 and T1/T2 identify the same objects in the plans and graph. Separate component views use independent scales; original vertices, full URIs and versioned geometry references are retained without translation. The other spaces retain reference-derived display IDs. The graph is a connected subset of actual predicates, with redundant edges omitted. The views illustrate explicit engineering identity, not graph-size-based knowledge quality.

(a) Building context / z = 13.5–18 m; (b) Actual components / separate scales; (c) Same-storey geometry-linked entities; (d) Architectural spaces / A1, A2; (e) Canonical thermal zones / T1, T2; (f) Actual overlap / architectural area.

## Fig_18. Evidence roles and engineering dependencies of reconstructed structural assertions

Actual evidence roles and engineering dependencies for the prespecified 0.1 m candidate 37 in building 1196/H3. The saved probability is 0.9777899153 and the candidate was selected. The feature list contains the fourteen raw recorded values, not feature importance. The connected RDF view distinguishes usedByDecision, validatedBy and engineering dependency paths. Exact original source-object associations remain Unknown where the frozen feature generator did not persist them; later B-layer verification does not fill that provenance gap. Acceptance is not independent evidence of physical truth.

(a) Assertion locator / candidate 37 Stored fragment 0.1 m; (b) Assertion locator / candidate 37 Stored fragment 0.1 m; (c) A / actual frozen features; (d) A decision / B validation / C dependency.

## Fig_19. Executable engineering knowledge queries and relation-based consistency verification

Executable engineering knowledge queries and consistency verification. Q1–Q4 use actual stored query returns to connect accepted-wall decisions, architectural boundaries, shared interfaces and engineering goals; geometry is resolved through the corresponding registry rather than asserted to be contained in every SPARQL result. All 46 C1 inputs pass the saved architecture, physical-face, adjacency, geometry, semantic and RDF-readback equivalence checks. Across three buildings and three necessary relation types, all nine deletions are rejected and all nine restorations reproduce the original IDF. Twelve common historical IDFs also match Full-V4. Complete original/deleted/restored relation views and exact returned geometries accompany the figure.

(a) Q1 / Accepted wall → actual decision evidence; (b) Q2 / Architectural space → physical boundary; (c) Q3 / Thermal boundary → shared interface; (d) Q4 / Engineering goal → dependency path; (e) Whole-model equivalence audit; (f) Saved relation-operation checks.

## Fig_20. End-to-end engineering model transformation from incomplete design observations

End-to-end transformation of the fixed historical 1196/H3 observation under differential operating conditions. Eight actual saved stages connect observed geometry, candidates, recovered structure, architectural spaces, RDF dependencies, canonical thermal zones, exported IDF geometry and simulated thermal demand. Whole-building context and floor sections retain their indicated spatial scopes. Architectural rooms, thermal zones and geometric boundaries are distinct object layers. The thermal curves are simulated ideal-load demand, not measured electricity use; the public-model pipeline is assessed separately in Fig. 29.

(a) Historical → 1 observed DM; (b) Historical → 2 geometric candidates; (c) Historical → 4 architectural spaces; (d) Historical → 3 recovered structure; (e) Historical → 5 actual RDF dependency; (f) Historical → 6 thermal-zone boundaries; (g) Historical → 8 simulated thermal demand; (h) Historical → 7 actual IDF geometry.

## Fig_21. Annual thermal-demand correspondence with reference building models

Annual ideal-load heating and cooling demand against the reference building model, under uniform and differential operating regimes. Colors identify methods and shapes identify the three historical buildings; each method/panel contains six H0/H3 records. The axes share physical units and a 1:1 line. Insets show actual residuals in MWh, and numbers indicate coincident records. These are completed EnergyPlus simulations, including explicitly documented exact-source reuse, rather than new runs or field measurements. No fitted R² is used to imply generalization from three buildings.

(a) Uniform / heating; (b) Uniform / cooling; (c) Differential / heating; (d) Differential / cooling.

## Fig_22. Monthly and hourly thermal-demand fidelity

Monthly and reference-peak-week fidelity for the fixed 1196/H3 differential case. Heating and cooling rows compare completed simulated demands and same-hour residuals. Monthly values are in MWh; hourly kWh over one hour are numerically average kW. Each peak week is selected once from the corresponding reference series and applied unchanged to every method. Distinct line styles preserve visibility where observed and reconstructed outputs coincide. The display is based on saved 8,760-hour outputs and does not select a favorable window independently for each method.

(a) Heating / Monthly demand; (b) Heating / Reference-peak week; (c) Heating / Reference-peak week / residual; (d) Cooling / Monthly demand; (e) Cooling / Reference-peak week; (f) Cooling / Reference-peak week / residual.

## Fig_23. Building-level and zone-level thermal-demand errors

Building-level annual relative error and common-reference-region annual NMAE for three buildings. H0/H3 measurements are averaged within each building before displaying building points and method macro means. Uniform/differential and heating/cooling panels retain common scale-specific limits. The 5% line applies only to building error, and the 10% line only to zone NMAE; both are study tolerances, not regulatory criteria. Differential-cooling means for Observed-Partial, CCR-Full and EGKR are respectively 1.12565%, 11.25136% and 0.32626% at building scale and 10.85360%, 19.59262% and 1.54540% at zone scale.

(a) Uniform / heating / 3 building means; (b) Uniform / cooling / 3 building means; (c) Differential / heating / 3 building means; (d) Differential / cooling / 3 building means; (e) Uniform / heating / 3 building means; (f) Uniform / cooling / 3 building means; (g) Differential / heating / 3 building means; (h) Differential / cooling / 3 building means.

## Fig_24. Spatial thermal-demand distributions and common reference-region errors

Spatial annual cooling demand for building 1196/H3 under differential operation at z = 13.5 m. Rows separate native thermal-zone demand, volume-overlap allocation to common reference regions, and signed mapped-minus-reference error. Load and error color limits are shared across methods on the displayed floor; reference error is identically zero and its panel is used for the scale key. Hatching identifies incomplete spatial coverage. Saved crosswalk weights verify native total = allocated total + unallocated demand. A zero allocated load under zero overlap is not a zero native-zone load.

(a) Reference / native zone demand; (b) Observed-Partial / native zone demand; (c) CCR-Full / native zone demand; (d) Integrated-EGKR / native zone demand; (e) Reference / conserved reference allocation; (f) Observed-Partial / conserved reference allocation; (g) CCR-Full / conserved reference allocation; (h) Integrated-EGKR / conserved reference allocation; (i) Evaluation layers; (j) Observed-Partial / signed reference-region error; (k) CCR-Full / signed reference-region error; (l) Integrated-EGKR / signed reference-region error.

## Fig_25. Local correspondence between reconstructed engineering knowledge and thermal performance

Local correspondence between recovered knowledge and simulated thermal performance in the three prespecified historical buildings. Actual selected fragments, resulting partitions, RDF dependencies and adjacent reference-region cooling values are linked through stored identities. The candidate fragments are 0.1 m, and local views must not imply recovery of a full wall. Region IDs S refer to the same reference identities in partitions and cooling bars; W1 and F1 denote assertion and physical face. D abbreviates dependsOn and BP boundedByPhysical in the compact graph. Building 1196 retains mixed changes in regional error; the CCR result for 2193 has zero mapped load in two regions because spatial overlap is absent. These are whole-model comparisons, not isolated causal estimates for one wall. Complete seven-stage case boards accompany the main figure.

(a) 1196 / c37: p=0.9778; selected; (b) 1196 / recovered partition; (c) 1196 / actual assertion dependencies; (d) 1196 / adjacent cooling Whole-model comparison; not wall causality; (e) 2193 / c77: p=0.9776; selected; (f) 2193 / recovered partition; (g) 2193 / actual assertion dependencies; (h) 2193 / adjacent cooling CCR: no spatial overlap / zero mapped demand; (i) 5914 / c82: p=0.9905; selected; (j) 5914 / recovered partition; (k) 5914 / actual assertion dependencies; (l) 5914 / adjacent cooling Whole-model comparison; not wall causality.

## Fig_26. Engineering task sufficiency across building and zone scales

Engineering-task sufficiency across building and zone scales for the C3 cohort. All panels use common axis ranges, method colors and building shapes. The 5% building-error and 10% zone-NMAE thresholds define four task states; they are study assumptions. Each method/panel has six repeated H0/H3 records from three independent buildings, with coincident multiplicities retained. Uniform/differential and heating/cooling outcomes are compared without mixing the separate Paper E5 cohort or interpreting repeated conditions as additional buildings.

(a) Uniform / heating Color: method; ○1196 □2193 △5914; (b) Uniform / cooling Color: method; ○1196 □2193 △5914; (c) Differential / heating Color: method; ○1196 □2193 △5914; (d) Differential / cooling Color: method; ○1196 □2193 △5914.

## Fig_27. Changes in engineering task sufficiency after structural knowledge reconstruction

Recorded changes in task sufficiency from each baseline to EGKR. Each baseline has 48 repeated task records: three buildings × two information conditions × two regimes × two channels × two evaluation scales. CCR-Full has 32 insufficient-to-sufficient and 16 sufficient-to-sufficient transitions; Observed-Partial has four and 44, respectively. The other two transition types are zero for both baselines. Common count axes and complete H0/H3-stratified counts retain the denominator. Matrix labels use U/D for uniform/differential, H/C for heating/cooling and B/Z for building/zone; each row contains three building records. The four observed-baseline improvements concern zone-level cooling; 48 is not the number of independent buildings.

(a) CCR-Full → Integrated 48 = 3 buildings × 2 H × 2 regimes × 2 channels × 2 scales; (b) Observed-Partial → Integrated 48 = 3 buildings × 2 H × 2 regimes × 2 channels × 2 scales; (c) CCR-Full / all strata; (d) Observed-Partial / all strata.

## Fig_28. Structural information requirements under different building operating regimes

Structural-information requirements under alternative operating regimes. Two predefined ambiguity buildings share identical observed-input hashes across the stipulated Open, Partitioned and Reconstructed roles; the branches are controlled physical alternatives, not competing outputs generated by EGKR. Comparisons use the fixed Partitioned reference direction. For reconstructed cooling, the two-building means are approximately 0.102% building error and 1.023% zone NMAE under uniform operation, versus 16.114% and 62.203% under differential operation. Individual building values and common-scale spatial discrepancies remain visible. Monthly traces and both complete geometric cases are retained in auxiliary material.

(a) identifiability_00 / one shared observation; (b) Reference-Open / all spaces and topology; (c) Reference-Partitioned / all spaces and topology; (d) Cooling / Building annual error (%); (e) Cooling / Zone annual NMAE (%); (f) identifiability_00 / mapped cooling discrepancy; (g) identifiability_01 / mapped cooling discrepancy.

## Fig_29. Engineering knowledge reconstruction and BEM generation for a public building model

Public 02 engineering conversion under both Paper-compatible and EGKR pipelines. The two actual inputs are original and controlled-missing observations. Original inputs produce 30 architectural spaces in both pipelines; missing inputs produce 22 and 15, respectively. Architecture, canonical thermal zones, actual RDF relations and exported geometry are distinguished. Both RDF views follow the same geometric window through hostedBy and bounds, confirmed by exact rounded vertex matching; geometric display correspondence does not create structural ground truth. All eight successful uniform/differential heating and cooling task results are shown as simulated annual demands. Successful conversion does not establish the hidden-room accuracy or calibrated operating energy of this public building.

(a) original / Paper-compatible observed; (b) controlled missing / Paper-compatible observed; (c) original / Paper 30 arch. / 30 thermal; (d) original / EGKR 30 arch. / 30 thermal; (e) missing / Paper 22 arch. / 22 thermal; (f) missing / EGKR 15 arch. / 15 thermal; (g) Same window–host–zone relations; (h) Same window–host–zone relations; (i) original / Paper-compatible actual exported BEM; (j) original / Integrated-EGKR actual exported BEM; (k) Heating / all annual tasks; (l) Cooling / all annual tasks.

## Fig_30. Engineering transformation outcomes and interoperability assessment

Full public-application accounting across four buildings, two input conditions and two pipelines. The stage matrices distinguish completed stages, conversion failures, runtime limits and downstream stages not reached. Paper-compatible completes four of eight model conditions and eight of sixteen energy tasks; EGKR completes two of eight and four of sixteen. Overall, six of sixteen models and twelve of thirty-two tasks complete. The remaining twenty planned energy tasks are upstream non-executions, not twenty EnergyPlus solver failures. Public 10's successful window repair belongs to the Paper-compatible branch only. The documented runtime limit was introduced after diagnosis and is not represented as an untouched blind-test criterion.

(a) Paper / models 4 of 8; EnergyPlus 8 of 16; (b) Integrated / models 2 of 8; EnergyPlus 4 of 16.
