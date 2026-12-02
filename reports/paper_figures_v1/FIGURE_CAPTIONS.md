# English figure captions

## A01 — The complete public-application subset

All four predeclared public IDs, including unsuccessful conversions. Actual observed 3D geometry and a middle-storey plan are accompanied by pipeline-specific status. IDs are retained because building names are not independently verified.

- Panel 1: public_02 / original visible geometry.
- Panel 2: public_02 / middle observed storey.
- Panel 3: public_02 / application status.
- Panel 4: public_04 / original visible geometry.
- Panel 5: public_04 / middle observed storey.
- Panel 6: public_04 / application status.
- Panel 7: public_07 / original visible geometry.
- Panel 8: public_07 / middle observed storey.
- Panel 9: public_07 / application status.
- Panel 10: public_10 / original visible geometry.
- Panel 11: public_10 / middle observed storey.
- Panel 12: public_10 / application status.

## A02 — Public 02 through both engineering pipelines

Original and controlled-missing observations retain separate actual Paper-compatible and Integrated outputs, RDF paths and exported geometry. Space counts and all eight annual task outputs are reported without a structural-accuracy claim.

- Panel 1: original / Paper-compatible observed.
- Panel 2: original / Paper-compatible architecture / 30 spaces.
- Panel 3: original / Paper-compatible actual RDF path.
- Panel 4: original / Paper-compatible actual exported BEM.
- Panel 5: original / Integrated-EGKR observed.
- Panel 6: original / Integrated-EGKR architecture / 30 spaces.
- Panel 7: original / Integrated-EGKR actual RDF path.
- Panel 8: original / Integrated-EGKR actual exported BEM.
- Panel 9: controlled missing / Paper-compatible observed.
- Panel 10: controlled missing / Paper-compatible architecture / 22 spaces.
- Panel 11: controlled missing / Paper-compatible actual RDF path.
- Panel 12: controlled missing / Paper-compatible actual exported BEM.
- Panel 13: controlled missing / Integrated-EGKR observed.
- Panel 14: controlled missing / Integrated-EGKR architecture / 15 spaces.
- Panel 15: controlled missing / Integrated-EGKR actual RDF path.
- Panel 16: controlled missing / Integrated-EGKR actual exported BEM.
- Panel 17: Actual annual demands / all eight tasks.

## A03 — Complex public geometry and a scoped window fix

The successful Paper-compatible model and actual IDF retain 1,691 canonical windows. The 52 recorded setter repairs comprise 26 temporary-template and 26 final canonical windows; only the latter count represents unique repaired final windows. The first canonical repair is shown directly before export and from the actual IDF. Integrated-EGKR failed on MultiPolygon handling.

- Panel 1: public_10 / actual Paper model.
- Panel 2: Canonical architecture and thermal zones.
- Panel 3: Actual window-host relation.
- Panel 4: Successful exported IDF.
- Panel 5: Before / 6 stored vertices.
- Panel 6: Actual IDF / 4 vertices.

## A04 — Full public-application success and failure accounting

All 16 model conditions and 32 planned energy tasks. “Limit” is the documented end-to-end runtime cap; “—” means no completed downstream stage. An unsuccessful model is not a failed EnergyPlus execution. Stage status is conservatively based on completed saved artifacts.

- Panel 1: Paper-compatible / all planned model conditions.
- Panel 2: Integrated-EGKR / all planned model conditions.
- Panel 3: Model-generation outcomes.
- Panel 4: Planned EnergyPlus tasks.

## A05 — Preserved public conversion failure evidence

Five distinct recorded failure classes, with pipeline, actual error and available project traceback location. Runtime failure is separated from geometry/topology rejection. No geometry is marked as the failure location without an artifact-level correspondence.

- Panel 1: public_04 / Runtime budget exceeded.
- Panel 2: public_04 / GEOS hole / shell topology.
- Panel 3: public_07 / Canonical topology rejection.
- Panel 4: public_07 / Duplicate native space IDs.
- Panel 5: public_10 / Unsupported MultiPolygon.

## D01 — Datasets and research roles

Representative actual geometries from the dataset inventory. Roofs are omitted for visibility; surfaces and holes are preserved. Counts refer to unique buildings, not repeated experiment memberships. Controlled references are used for evaluation only; public IDs have no independent structural truth.

- Panel 1: 1072_18_27_468_184 Historical parametric. Controlled reference; Previously inspected
- Panel 2: paper_test_00 repeated grid. Controlled reference; Generated after Paper method freeze
- Panel 3: paper_test_10 weak grid. Controlled reference; Generated after Paper method freeze
- Panel 4: paper_test_04 repeated corridor. Controlled reference; Generated after Paper method freeze
- Panel 5: paper_test_08 locally varying corridor. Controlled reference; Generated after Paper method freeze
- Panel 6: identifiability_00 Open / partitioned. Two stipulated physical alternatives; Previously inspected
- Panel 7: identifiability_01 Open / partitioned. Two stipulated physical alternatives; Previously inspected
- Panel 8: public_02 public 02. No independent structural reference; Predeclared public subset; compatibility diagnosed later
- Panel 9: public_04 public 04. No independent structural reference; Predeclared public subset; compatibility diagnosed later
- Panel 10: public_07 public 07. No independent structural reference; Predeclared public subset; compatibility diagnosed later
- Panel 11: public_10 public 10. No independent structural reference; Predeclared public subset; compatibility diagnosed later

## D02 — Dataset characteristics

Dots show individual buildings; bars show means within each cohort. Missing measurements remain NA. Surface counts describe stored representations and are not counts of independent physical evidence.

- Panel 1: Storeys.
- Panel 2: Reference spaces (NA for public).
- Panel 3: Stored physical surfaces.
- Panel 4: Reference floor area (m²).
- Panel 5: Reference volume (m³).
- Panel 6: Historical clean RDF nodes.

## D03 — Actual geometry interventions

The same building is shown at each intervention, in an orthographic view and the fixed middle-storey plan. Orange dashed lines are missing reference walls (evaluation only); blue is recovered overlap when present. Remote-storey removal changes actual observed geometry.

- Panel 1: Complete reference 1196_26_63_131_358.
- Panel 2: Missing interior / H0 1196_26_63_131_358.
- Panel 3: Missing interior / H3 1196_26_63_131_358.
- Panel 4: H3 / remote walls removed 1196_26_63_131_358.
- Panel 5: Complete reference 1196_26_63_131_358.
- Panel 6: Missing interior / H0 1196_26_63_131_358.
- Panel 7: Missing interior / H3 1196_26_63_131_358.
- Panel 8: H3 / remote walls removed 1196_26_63_131_358.

## D04 — Equal coverage, different horizontal evidence

Actual Room, Merged and Arbitrary horizontal representations from one stored X1 input. Green shows horizontal polygons in projection; orange dashed reference walls are evaluation-only locators. Identical physical coverage does not imply identical seams or evidence.

- Panel 1: Room horizontal representation.
- Panel 2: Merged horizontal representation.
- Panel 3: Arbitrary horizontal representation.
- Panel 4: Room horizontal representation.
- Panel 5: Merged horizontal representation.
- Panel 6: Arbitrary horizontal representation.

## D05 — Observed information conditions

Exploded views of the stored R1–R4 observations for one historical and one new building. Explosion adds vertical display offsets only. Actual, access and fixed-pool protocols are distinguished in the final panel.

- Panel 1: Historical X2 R1.
- Panel 2: Historical X2 R2.
- Panel 3: Historical X2 R3.
- Panel 4: Historical X2 R4.
- Panel 5: New Paper actual R1.
- Panel 6: New Paper actual R2.
- Panel 7: New Paper actual R3.
- Panel 8: New Paper actual R4.
- Panel 9: Protocols must remain separate.

## E01 — Annual thermal-demand correspondence

Measured annual Ideal Loads heating/cooling demand against the complete controlled reference. The 1:1 line is descriptive; no R² is used to imply generalization from three buildings. Full-V4/Integrated duplicate IDFs are counted once.

- Panel 1: Uniform / heating.
- Panel 2: Uniform / cooling.
- Panel 3: Differential / heating.
- Panel 4: Differential / cooling.

## E02 — Thermal demand from annual to hourly scales

Actual 8760-hour source streams are summed by calendar month and day; a seven-day window is centered on the complete-reference peak day for each channel (clipped at year ends). The same hours are shown for all models. No favorable week selection or smoothing is used.

- Panel 1: Heating / annual.
- Panel 2: Heating / Monthly demand.
- Panel 3: Heating / Daily demand.
- Panel 4: Heating / Reference-peak week.
- Panel 5: Cooling / annual.
- Panel 6: Cooling / Monthly demand.
- Panel 7: Cooling / Daily demand.
- Panel 8: Cooling / Reference-peak week.

## E03 — Whole-building and spatial energy error

Annual relative building error and annual zone NMAE on the common conservative reference-region mapping. Dots are building averages across H0/H3 within each regime/channel, not independent condition samples.

- Panel 1: Uniform / heating.
- Panel 2: Uniform / cooling.
- Panel 3: Differential / heating.
- Panel 4: Differential / cooling.

## E04 — Spatial distribution of actual thermal demand

Actual thermal polygons on the fixed middle storey. Top: native annual cooling demand with a shared color scale. Bottom: absolute annual errors allocated to complete-reference regions by conserved volume overlap, and native load at the reference building cooling-peak hour.

- Panel 1: Reference / native annual cooling.
- Panel 2: CCR-Full / native annual cooling.
- Panel 3: Integrated-EGKR / native annual cooling.
- Panel 4: CCR-Full / mapped absolute error.
- Panel 5: Integrated-EGKR / mapped absolute error.
- Panel 6: Integrated / reference peak hour 5145.

## E05 — Hourly and peak-demand deviations

Temporal error metrics reuse the saved hourly comparisons. Bar points are building averages over H0/H3 and operating regimes; the final scatter includes repeated reference-region peak records.

- Panel 1: Building hourly MAE (kWh).
- Panel 2: Building hourly RMSE (kWh).
- Panel 3: Crosswalk zone hourly RMSE (kWh).
- Panel 4: Building peak relative error.
- Panel 5: Crosswalk zone peak MAE (kW).
- Panel 6: Crosswalk zone peak loads.

## E06 — Local reconstruction and neighboring task outputs

The recorded first selected middle-storey candidate in each C3 building is located before and after reconstruction. Saved A features/probability, later B validation and engineering dependents are linked in the plot-data sources. Bars use the actual adjacent reference-region cooling comparisons under differential operation.

- Panel 1: 1196 / Observed.
- Panel 2: 1196 / Reconstructed.
- Panel 3: 1196 / adjacent-region cooling.
- Panel 4: 2193 / Observed.
- Panel 5: 2193 / Reconstructed.
- Panel 6: 2193 / adjacent-region cooling.
- Panel 7: 5914 / Observed.
- Panel 8: 5914 / Reconstructed.
- Panel 9: 5914 / adjacent-region cooling.

## E07 — Common BEM basis and envelope controls

Actual geometry inventories and already completed control comparisons. The common exporter does not make every baseline envelope identical: deviations remain visible. All eight required fixed-envelope control IDFs equal their Integrated counterpart.

- Panel 1: Floor area (m²).
- Panel 2: Volume (m³).
- Panel 3: Outdoor boundary area (m²).
- Panel 4: Window area (m²).
- Panel 5: Actual fixed-envelope control.
- Panel 6: Exact common-basis checks.

## K01 — A real executable engineering knowledge graph

Type and relation inventories come from one actual RDF graph. Bounded views contain only existing objects and triples, verified against authoritative Turtle; short display labels map to full IDs in plot data.

- Panel 1: Actual RDF entity types.
- Panel 2: Bounded task-dependency subgraph.
- Panel 3: Actual engineering relations.
- Panel 4: Building / storey / space view.

## K02 — Geometry and RDF identity correspondence

Actual window, host boundary, zone and paired-boundary objects involved in the C2 checks. The geometry registry versions and full RDF IDs are retained in the scene specification; the local surface view does not invent missing faces.

- Panel 1: Actual hosted and shared boundaries.
- Panel 2: Geometry-linked RDF objects.
- Panel 3: Architectural geometry locator.
- Panel 4: Identity and geometry version.

## K03 — Three distinct evidence and dependency roles

The saved local trace separates A (actual frozen features/probability), B (post-hoc observed-geometry validation), and C (engineering/task dependencies). The displayed object is the first accepted middle-storey candidate under the saved selection rule.

- Panel 1: A / saved frozen decision features.
- Panel 2: A / used by reconstruction decision.
- Panel 3: B / later geometric validation.
- Panel 4: C / engineering dependencies.
- Panel 5: Actual recovered-wall locator.
- Panel 6: Decision status is not ground truth.

## K04 — Executable queries over real model objects

Recorded executions of the four C2 SPARQL queries and bounded neighborhoods of their first returned rows. Exact query text, returned IDs and result counts are linked in plot data.

- Panel 1: Executed query result counts.
- Panel 2: Q1 / actual returned path.
- Panel 3: Q2 / actual returned path.
- Panel 4: Q3 / actual returned path.
- Panel 5: Q4 / actual returned path.
- Panel 6: Queried engineering model.

## K05 — Engineering relations are operational constraints

Every recorded hostedBy, bounds and pairedWith deletion across three buildings caused a real conversion rejection; restoration reproduced the original IDF. Red dashed edges identify the actual deleted relation, with its physical objects where geometric representations exist.

- Panel 1: All nine recorded interventions.
- Panel 2: Deleted hostedBy / conversion rejected.
- Panel 3: hostedBy / actual physical objects.
- Panel 4: Deleted bounds / conversion rejected.
- Panel 5: bounds / actual physical objects.
- Panel 6: Deleted pairedWith / conversion rejected.
- Panel 7: pairedWith / actual physical objects.

## K06 — Controlled revisions and restored consistency

Three saved event types on the fixed historical model. AddDirectWall is a hypothetical controlled observation at a previously selected location; WithdrawEvidenceSupport changes B applicability without inventing a geometry change; cross-storey correspondence edits actual observation geometry.

- Panel 1: AddDirectWall / actual edited observation.
- Panel 2: AddDirectWall / recorded state.
- Panel 3: ChangeCrossStoreyCorrespondence / actual edited observation.
- Panel 4: ChangeCrossStoreyCorrespondence / recorded state.
- Panel 5: WithdrawEvidenceSupport / actual edited observation.
- Panel 6: WithdrawEvidenceSupport / recorded state.

## K07 — Observed geometry to measured thermal output

Two actual eight-stage chains, for a historical incomplete model and public_02. Geometry, candidate objects, reconstructed architecture, authoritative RDF, canonical zones, exported IDF polygons and measured monthly thermal demand are taken from saved artifacts.

- Panel 1: Historical / 1 observed DM.
- Panel 2: Historical / 2 geometric candidates.
- Panel 3: Historical / 3 recovered structure.
- Panel 4: Historical / 4 architectural spaces.
- Panel 5: Historical / 5 actual RDF dependency.
- Panel 6: Historical / 6 thermal-zone boundaries.
- Panel 7: Historical / 7 actual IDF geometry.
- Panel 8: Historical / 8 actual thermal output.
- Panel 9: Public 02 / 1 observed DM.
- Panel 10: Public 02 / 2 geometric candidates.
- Panel 11: Public 02 / 3 recovered structure.
- Panel 12: Public 02 / 4 architectural spaces.
- Panel 13: Public 02 / 5 actual RDF dependency.
- Panel 14: Public 02 / 6 thermal-zone boundaries.
- Panel 15: Public 02 / 7 actual IDF geometry.
- Panel 16: Public 02 / 8 actual thermal output.

## L01 — Different hidden structures under the same observation

Both declared ambiguity cases use one byte-identical observed input for Reconstructed, Reference-Open and Reference-Partitioned. The panels show actual geometry and adjacency, not two allegedly correct algorithm predictions. The observation hash is independently rechecked from the task-model provenance.

- Panel 1: identifiability_00 / common observation.
- Panel 2: identifiability_00 / Open.
- Panel 3: identifiability_00 / Open topology.
- Panel 4: identifiability_00 / Partitioned.
- Panel 5: identifiability_00 / Partitioned topology.
- Panel 6: identifiability_00 / same-input verification.
- Panel 7: identifiability_01 / common observation.
- Panel 8: identifiability_01 / Open.
- Panel 9: identifiability_01 / Open topology.
- Panel 10: identifiability_01 / Partitioned.
- Panel 11: identifiability_01 / Partitioned topology.
- Panel 12: identifiability_01 / same-input verification.

## L02 — Task consequences of structural ambiguity

Errors are exclusively relative to Reference-Partitioned: mean uniform cooling error is about 0.10% building / 1.02% zone, versus 16.11% / 62.20% under differential operation. Actual monthly demand and reference-region error maps supplement those two-building means.

- Panel 1: Cooling / Building annual error (%).
- Panel 2: Cooling / Zone annual NMAE (%).
- Panel 3: identifiability_00 / differential cooling.
- Panel 4: identifiability_01 / differential cooling.
- Panel 5: identifiability_00 / mapped cooling discrepancy.
- Panel 6: identifiability_01 / mapped cooling discrepancy.

## L03 — Historical mechanism evidence and transfer failure

The conditional historical cross-storey result is placed beside the independent Paper protocol, retaining its zero true recovery despite candidate availability. Building points remain separated by source protocol.

- Panel 1: Historical / Candidate coverage.
- Panel 2: Historical / Missing-wall recall.
- Panel 3: Historical / Space F1.
- Panel 4: New Paper / Candidate coverage.
- Panel 5: New Paper / Missing-wall recall.
- Panel 6: New Paper / Space F1.

## L04 — Observed failure modes and scope limits

Separate actual failure mechanisms: absent candidate coverage, unavailable recovery despite candidates, false additions under horizontal representation changes, and scale-dependent task insufficiency. Public conversion failures are retained in A04–A05.

- Panel 1: Candidate availability can fail.
- Panel 2: Available candidates can remain unrecovered.
- Panel 3: Representation-induced false additions.
- Panel 4: Building sufficient, zone insufficient.

## Q01 — Recoverability under missing information

Building-level values and means for all C1 roles, separated by clean/missing and H0/H3. Full-V4 and Integrated-EGKR share exactly the same frozen architectural result; their equality is intentional. Clean missing-wall recall is undefined.

- Panel 1: Clean / Space F1.
- Panel 2: Clean / Adjacency F1.
- Panel 3: Clean / missing-wall recall.
- Panel 4: Missing / Space F1.
- Panel 5: Missing / Adjacency F1.
- Panel 6: Missing / Missing-wall recall.

## Q02 — Building-paired structural differences

Each point is the within-building Integrated-EGKR minus baseline difference for a fixed H condition. Zero and negative changes are retained. Existing building-bootstrap estimates (seed 20261202, 10,000 draws) accompany the figure as plot data and T03.

- Panel 1: Missing / Space F1 / vs CCR-Full.
- Panel 2: Missing / Adjacency F1 / vs CCR-Full.
- Panel 3: Missing / Missing-wall recall / vs CCR-Full.
- Panel 4: Missing / Space F1 / vs GeometryEvidence.
- Panel 5: Missing / Adjacency F1 / vs GeometryEvidence.
- Panel 6: Missing / Missing-wall recall / vs GeometryEvidence.
- Panel 7: Clean / Space F1 / vs CCR-Full.
- Panel 8: Clean / Adjacency F1 / vs CCR-Full.
- Panel 9: Clean / Space F1 / vs GeometryEvidence.
- Panel 10: Clean / Adjacency F1 / vs GeometryEvidence.

## Q03 — Horizontal representation and recovery

Historical H0/H3 outcomes are separated from the new Paper actual R1–R4 candidate-coverage panel. GeometryEvidence and Full-V4 use different frozen scoring/inference configurations.

- Panel 1: Historical / Space F1.
- Panel 2: Historical / Adjacency F1.
- Panel 3: Historical / Missing-wall recall.
- Panel 4: Historical / candidate coverage.
- Panel 5: New / candidate coverage.

## Q04 — Cross-storey information substitution

All 11 historical buildings under actual R1–R4 interventions. Two buildings have no target missing-wall area, so coverage/recovery use nine valid buildings; space/adjacency use eleven. Contrast intervals reuse the existing whole-building bootstrap.

- Panel 1: Candidate coverage.
- Panel 2: Missing-wall recall.
- Panel 3: Space F1.
- Panel 4: Adjacency F1.
- Panel 5: Paired contrasts / Adjacency F1.
- Panel 6: Paired contrasts / Candidate coverage.
- Panel 7: Paired contrasts / missing_wall_recall.
- Panel 8: Paired contrasts / Space F1.

## Q05 — Candidate availability and actual recovery

Historical and new protocols occupy separate panels. Every dot is a building-condition observation; overlapping observations are retained in plot data. New actual R3 has complete candidate coverage yet zero true missing-wall recovery.

- Panel 1: Historical X2 / Missing-wall recall.
- Panel 2: Historical X2 / Space F1.
- Panel 3: Historical X2 / Adjacency F1.
- Panel 4: New Paper / Missing-wall recall.
- Panel 5: New Paper / Space F1.
- Panel 6: New Paper / Separation recovery.

## Q06 — Results by predeclared building family

Building-family definitions come from the saved generator/protocol labels. All four existing methods and their building-level values are retained; CCR candidate coverage is NA.

- Panel 1: Candidate coverage.
- Panel 2: Missing-wall recall.
- Panel 3: Space F1.
- Panel 4: Adjacency F1.
- Panel 5: False-added wall area (m²).
- Panel 6: Separation recovery.

## Q07 — Why available candidates are not recovered

Saved post-outcome diagnostics of true candidate pieces in new actual R3. The plot separates classifier threshold, applicability/conflict guards and final selection. Mean frozen linear-model contributions explain numerical scoring, not causal influence.

- Panel 1: Frozen true-candidate scores.
- Panel 2: Decision and guard diagnostics.
- Panel 3: Frozen logit contribution (evaluation-labeled).
- Panel 4: Scope of the decomposition.

## R01 — Reconstruction across four historical buildings

Four buildings with a fixed mix of H0 and H3 observations, shown as matched-camera 3D views and middle-storey plans. Gray: observed geometry; blue: recovered reference overlap; orange dashed: unrecovered reference wall; magenta: predicted wall outside reference coverage. Evaluation overlays use 0.03 m plan tolerance at the shown storey. Integrated-EGKR retains the frozen Full-V4 architecture exactly.

- Panel 1: 2156 / H0 / Reference.
- Panel 2: 2156 / H0 / Observed.
- Panel 3: 2156 / H0 / CCR-Full.
- Panel 4: 2156 / H0 / GeometryEvidence.
- Panel 5: 2156 / H0 / Integrated-EGKR.
- Panel 6: 2156 / H0 / Reference.
- Panel 7: 2156 / H0 / Observed.
- Panel 8: 2156 / H0 / CCR-Full.
- Panel 9: 2156 / H0 / GeometryEvidence.
- Panel 10: 2156 / H0 / Integrated-EGKR.
- Panel 11: 1196 / H3 / Reference.
- Panel 12: 1196 / H3 / Observed.
- Panel 13: 1196 / H3 / CCR-Full.
- Panel 14: 1196 / H3 / GeometryEvidence.
- Panel 15: 1196 / H3 / Integrated-EGKR.
- Panel 16: 1196 / H3 / Reference.
- Panel 17: 1196 / H3 / Observed.
- Panel 18: 1196 / H3 / CCR-Full.
- Panel 19: 1196 / H3 / GeometryEvidence.
- Panel 20: 1196 / H3 / Integrated-EGKR.
- Panel 21: 2193 / H3 / Reference.
- Panel 22: 2193 / H3 / Observed.
- Panel 23: 2193 / H3 / CCR-Full.
- Panel 24: 2193 / H3 / GeometryEvidence.
- Panel 25: 2193 / H3 / Integrated-EGKR.
- Panel 26: 2193 / H3 / Reference.
- Panel 27: 2193 / H3 / Observed.
- Panel 28: 2193 / H3 / CCR-Full.
- Panel 29: 2193 / H3 / GeometryEvidence.
- Panel 30: 2193 / H3 / Integrated-EGKR.
- Panel 31: 5914 / H0 / Reference.
- Panel 32: 5914 / H0 / Observed.
- Panel 33: 5914 / H0 / CCR-Full.
- Panel 34: 5914 / H0 / GeometryEvidence.
- Panel 35: 5914 / H0 / Integrated-EGKR.
- Panel 36: 5914 / H0 / Reference.
- Panel 37: 5914 / H0 / Observed.
- Panel 38: 5914 / H0 / CCR-Full.
- Panel 39: 5914 / H0 / GeometryEvidence.
- Panel 40: 5914 / H0 / Integrated-EGKR.

## R02 — Local recovery and failure details

Gray: observed geometry; blue: recovered reference overlap; orange dashed: unrecovered reference wall; magenta: predicted wall outside reference coverage. Evaluation overlays use 0.03 m plan tolerance at the shown storey. Each C1 example is the first sorted stored candidate satisfying the diagnostic category; orange solid locators mark inspected candidates. The final pair separately shows an actual selected false wall in X1 Arbitrary, reconstructed for display from saved candidate coordinates and selected IDs only.

- Panel 1: Recovered reference wall 1072 / Observed.
- Panel 2: Recovered reference wall 1072 / Integrated.
- Panel 3: False-added candidate 5273 / Observed.
- Panel 4: False-added candidate 5273 / Integrated.
- Panel 5: Arbitrary expression / observed detail.
- Panel 6: Actual false-added selected wall / X1.

## R03 — Cross-storey observations and target recovery

Actual R3 and R4 observed geometry, target candidate pool, and selected historical reconstruction. Blue candidate lines were selected; dashed orange candidates were rejected. B-layer observation correspondences are later validation records, not persisted original feature-source associations.

- Panel 1: R3 / exploded observed storeys.
- Panel 2: R4 / exploded observed storeys.
- Panel 3: Target-storey candidate pool.
- Panel 4: Selected structure and actual spaces.

## R04 — From candidate generation to accepted geometry

Saved candidate families, probabilities and selections for one historical case and the first new building. The new case retains true available candidates without recovering them. Family counts overlap when a candidate has multiple sources.

- Panel 1: Historical / candidates and scores.
- Panel 2: Historical / accepted reconstruction.
- Panel 3: Historical / source families.
- Panel 4: New R3 / candidates and scores.
- Panel 5: New R3 / accepted reconstruction.
- Panel 6: New R3 / source families.

## R05 — Spatial adjacency correspondence

Edges connect actual space centroids on the fixed target storey. Teal is matched adjacency, orange dashed is missing reference adjacency, and magenta is unmatched/false predicted adjacency under saved IoU matching. Reference matches are evaluation-only.

- Panel 1: Reference adjacency at actual centroids.
- Panel 2: CCR-Full.
- Panel 3: GeometryEvidence.
- Panel 4: Integrated-EGKR.

## R06 — Architectural and thermal space mapping

Actual architectural and canonical thermal polygons with their area-overlap matrix on the middle storey. The example may preserve one-to-one correspondence; no artificial splitting is introduced for illustration.

- Panel 1: Architectural spaces.
- Panel 2: Canonical thermal zones.
- Panel 3: Actual overlap / architectural area.
- Panel 4: Mapping interpretation.

## S01 — Task sufficiency depends on evaluation scale

Annual building error and conservative reference-region zone NMAE for three buildings, H0/H3, and two operating regimes. Dashed thresholds (5% building, 10% zone) define the four sufficiency quadrants; they are study assumptions, not acceptance standards. Duplicate Full-V4 geometry is omitted from statistical points.

- Panel 1: Uniform / heating.
- Panel 2: Uniform / cooling.
- Panel 3: Differential / heating.
- Panel 4: Differential / cooling.

## S02 — Sufficiency transitions from both baselines

All 48 scale/channel/regime/condition records per baseline, from three buildings. The matrix retains sufficient-to-sufficient and any adverse transitions; detailed strata each contain six records (three buildings × H0/H3).

- Panel 1: Observed-Partial → Integrated.
- Panel 2: Observed-Partial / all strata.
- Panel 3: CCR-Full → Integrated.
- Panel 4: CCR-Full / all strata.

## S03 — Operating-regime sensitivity

Each paired point uses the same reconstructed physical model, channel and evaluation scale under uniform and differential operation. The dashed diagonal denotes equal error. All changes, including improvements, are retained.

- Panel 1: Building annual error / heating.
- Panel 2: Building annual error / cooling.
- Panel 3: Zone annual NMAE / heating.
- Panel 4: Zone annual NMAE / cooling.

## S04 — Sensitivity to the existing task thresholds

Passing counts at the already configured tolerance values; no new favorable threshold was selected. Each method/channel/scale has twelve repeated records from three buildings. Lines connect the discrete evaluated tolerances only.

- Panel 1: Building / heating.
- Panel 2: Building / cooling.
- Panel 3: Zone / heating.
- Panel 4: Zone / cooling.

## S05 — Structural and task metrics are not interchangeable

C1 structural metrics joined to corresponding C3 method/building/H-condition task results. Only roles with stored C1 structural metrics are plotted; both channels and regimes remain repeated observations.

- Panel 1: Space F1 vs Building error.
- Panel 2: Space F1 vs Zone NMAE.
- Panel 3: Adjacency F1 vs Building error.
- Panel 4: Adjacency F1 vs Zone NMAE.
- Panel 5: Missing-wall recall vs Building error.
- Panel 6: Missing-wall recall vs Zone NMAE.

## X01 — Evidence guards and representation sensitivity

All eleven historical buildings under four stored expressions and four frozen guards. Physical wall metrics use the documented common-height union correction; predictions and selections are unchanged. The actual representation examples are from a fixed building.

- Panel 1: Missing-wall recall.
- Panel 2: False-added wall area (m²).
- Panel 3: Space F1.
- Panel 4: Adjacency F1.
- Panel 5: Actual Arbitrary representation.
- Panel 6: Actual Fragmented representation.

## X02 — Revision consistency without an incremental advantage

Actual full and dependency-aware revision records on identical event inputs. All events retain geometry/IDF equivalence and zero stale dependency edges. Runtime is the recorded shared-server observation, not a machine-independent benchmark.

- Panel 1: All nine revision events.
- Panel 2: Matched recorded recomputation time.
- Panel 3: Actual recomputation scope.
- Panel 4: No incremental speedup claim.

## X03 — Fixed-budget candidate commitment

Actual length costs, regional thermal errors, structural results and all improved/equal/worse comparisons. Equal budget caps do not guarantee equal realized cost. Region membership is the frozen candidate-midpoint rule.

- Panel 1: Heating / actual submitted length.
- Panel 2: Cooling / actual submitted length.
- Panel 3: Same budget cap / actual expenditure.
- Panel 4: All task-priority error comparisons.
- Panel 5: Actual recovered structure.
- Panel 6: Budget accounting.

## X04 — Task sufficiency along the frozen recovery path

All 24 building/regime/channel/scale paths and the actual four geometry states for a fixed building. Duplicate intermediate states and increases in error are retained. Dashed thresholds are existing study tolerances.

- Panel 1: Building error / heating.
- Panel 2: Building error / cooling.
- Panel 3: Zone NMAE / heating.
- Panel 4: Zone NMAE / cooling.
- Panel 5: Actual K0 architecture.
- Panel 6: Actual K1 architecture.
- Panel 7: Actual K2 architecture.
- Panel 8: Actual K3 architecture.
- Panel 9: First sufficient state.
- Panel 10: Path semantics.

## X05 — Measured runtime scope and missing cost evidence

Only matched X3 recomputation records are shown. Candidate count is an observed input-size descriptor, not a fitted scaling law. No unmeasured memory curve is supplied.

- Panel 1: FullRecomputation / matched event records.
- Panel 2: Dependency-aware / matched event records.
- Panel 3: Available and unavailable cost evidence.

## X06 — Protocol evolution and evidence boundaries

A provenance matrix of the successive research protocols, grounded in their archived reports. Each cell states the scientific emphasis and evaluation boundary; numeric performance is intentionally not connected across incomparable cohorts.

- Panel 1: V1.
- Panel 2: V2.
- Panel 3: V3.
- Panel 4: V4.
- Panel 5: V5 R3.
- Panel 6: V5.1 R1.
- Panel 7: V6.
- Panel 8: Paper-RAEK.
- Panel 9: Integrated-EGKR.
