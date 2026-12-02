# V2 English figure captions

## D01 — Datasets and research roles

Actual study geometries from four distinct cohorts: 12 historical buildings, 12 post-freeze generated buildings, two stipulated ambiguity cases and four public applications. Four generated families are separately illustrated. The low visibility section exposes real wall bases without changing geometry. Counts are unique buildings within this study, not additive experiment memberships or the size of the full upstream collection. Public cases lack independent structural ground truth.

- Panel 1: Historical author models / cohort N=12. Visibility cut at 47% of shown storey height; no geometry changes.
- Panel 2: 1072_18_27_468_184 / controlled reference.
- Panel 3: Controlled ambiguity / cohort N=2. Visibility cut at 47% of shown storey height; no geometry changes.
- Panel 4: identifiability_00 / controlled reference.
- Panel 5: Public application / cohort N=4. Visibility cut at 47% of shown storey height; no geometry changes.
- Panel 6: public_02 / no structural truth.
- Panel 7: repeated grid / cohort N=12. Visibility cut at 47% of shown storey height; no geometry changes.
- Panel 8: paper_test_00 / controlled reference.
- Panel 9: weak grid / cohort N=12. Visibility cut at 47% of shown storey height; no geometry changes.
- Panel 10: paper_test_10 / controlled reference.
- Panel 11: repeated corridor / cohort N=12. Visibility cut at 47% of shown storey height; no geometry changes.
- Panel 12: paper_test_04 / controlled reference.
- Panel 13: locally varying corridor / cohort N=12. Visibility cut at 47% of shown storey height; no geometry changes.
- Panel 14: paper_test_08 / controlled reference.

## D03 — Actual geometry interventions

The same historical building under complete reference, missing-interior H0, degraded-horizontal H3 and H3 with remote internal walls removed. Section views, fixed-target plans and adjacent-storey plans expose different interventions. Reference walls are evaluation-only overlays. Target observed physical walls are unchanged under remote removal; surrounding context is deliberately changed.

- Panel 1: Complete reference 1196_26_63_131_358.
- Panel 2: Missing interior / H0 1196_26_63_131_358.
- Panel 3: Missing interior / H3 1196_26_63_131_358.
- Panel 4: H3 / remote walls removed 1196_26_63_131_358.
- Panel 5: Complete reference 1196_26_63_131_358.
- Panel 6: Missing interior / H0 1196_26_63_131_358.
- Panel 7: Missing interior / H3 1196_26_63_131_358.
- Panel 8: H3 / remote walls removed 1196_26_63_131_358.
- Panel 9: Missing interior / H3 / adjacent storey.
- Panel 10: H3 / remote walls removed / adjacent storey.

## D04 — Equal coverage, different horizontal evidence

Actual Room, Merged and Arbitrary horizontal polygons, equal-range plans and a common local detail. Dark lines denote observed physical walls, teal internal seams align with reference physical walls within 0.03 m while violet dotted internal seams do not (evaluation-only classification); pale green outlines mark horizontal polygons, and orange dashed lines denote missing reference walls. Seams are not automatically physical partitions. Horizontal union coverage is independently recorded at the displayed elevation; constrained triangulation preserves holes and concavities.

- Panel 1: Room horizontal representation Coverage 4137.407 m².
- Panel 2: Merged horizontal representation Coverage 4137.407 m².
- Panel 3: Arbitrary horizontal representation Coverage 4137.407 m².
- Panel 4: Room horizontal representation.
- Panel 5: Merged horizontal representation.
- Panel 6: Arbitrary horizontal representation.
- Panel 7: Room horizontal representation / seam detail.
- Panel 8: Merged horizontal representation / seam detail.
- Panel 9: Arbitrary horizontal representation / seam detail.

## D05 — Observed information conditions

Two independent 2×2 condition matrices use the actual saved observations. Historical X2 combines H0/H3 horizontal representation with retained/removed remote internal walls. Paper actual combines room/merged horizontal expression with retained/removed cross-storey support. The target and up to two adjacent real storeys are shown with display-only explosion offsets. Actual geometry interventions are distinct from access controls and FixedPool protocols; labels do not imply interchangeable experiments.

- Panel 1: Historical X2 R1 H0; remote walls retained / three levels.
- Panel 2: Historical X2 R2 H0; remote walls removed / three levels.
- Panel 3: Historical X2 R3 H3; remote walls retained / three levels.
- Panel 4: Historical X2 R4 H3; remote walls removed / three levels.
- Panel 5: Paper actual R1 Room horizontal; cross-storey retained / three levels.
- Panel 6: Paper actual R2 Room horizontal; cross-storey removed / three levels.
- Panel 7: Paper actual R3 Merged horizontal; cross-storey retained / three levels.
- Panel 8: Paper actual R4 Merged horizontal; cross-storey removed / three levels.

## R01 — Reconstruction across distinct historical buildings

Three fixed historical buildings form the main review board: complete context followed by reference, observed, CCR, GeometryEvidence and Integrated partitions on an identical storey. Four complete case boards, including the original fourth building and local details, remain available. Reported Space/Adjacency F1 values are original whole-case metrics; plan views are storey-specific. Blue, orange dashed and magenta evaluation layers indicate recovered, missing and false wall coverage. No favorable-case reselection or new inference is performed.

- Panel 1: 1196 / complete context.
- Panel 2: 1196 / H3 / Reference.
- Panel 3: 1196 / H3 / Observed.
- Panel 4: 1196 / H3 / CCR-Full Space F1 0.818; Adj. 0.603.
- Panel 5: 1196 / H3 / GeometryEvidence Space F1 0.844; Adj. 0.615.
- Panel 6: 1196 / H3 / Integrated-EGKR Space F1 0.960; Adj. 0.930.
- Panel 7: 2193 / complete context.
- Panel 8: 2193 / H3 / Reference.
- Panel 9: 2193 / H3 / Observed.
- Panel 10: 2193 / H3 / CCR-Full Space F1 0.774; Adj. 0.556.
- Panel 11: 2193 / H3 / GeometryEvidence Space F1 0.812; Adj. 0.600.
- Panel 12: 2193 / H3 / Integrated-EGKR Space F1 1.000; Adj. 1.000.
- Panel 13: 5914 / complete context.
- Panel 14: 5914 / H0 / Reference.
- Panel 15: 5914 / H0 / Observed.
- Panel 16: 5914 / H0 / CCR-Full Space F1 0.881; Adj. 0.762.
- Panel 17: 5914 / H0 / GeometryEvidence Space F1 1.000; Adj. 1.000.
- Panel 18: 5914 / H0 / Integrated-EGKR Space F1 1.000; Adj. 1.000.

## R02 — Local recovery and failure details

Each diagnostic is traced through a floor locator, actual reference, actual observation and saved final structure. Hollow locators identify candidate positions without adding walls to observations. Candidate 85 in building 5273 is selected and appears as a 5.4 m false wall in the final structure; it is not a rejected candidate. A separate actual rejected false candidate is shown. Fragment length, saved probability and final overlap are retained in the audit. Outcome-conditioned examples are not random samples.

- Panel 1: 1072 / c3, 0.1 m / floor locator.
- Panel 2: 1072 / c3, 0.1 m / Reference.
- Panel 3: 1072 / c3, 0.1 m / Observed.
- Panel 4: 1072 / c3, 0.1 m / p=0.971; selected.
- Panel 5: 1072 / c3, 0.1 m / recovered fragment.
- Panel 6: 5273 / c85, 5.4 m / floor locator.
- Panel 7: 5273 / c85, 5.4 m / Reference.
- Panel 8: 5273 / c85, 5.4 m / Observed.
- Panel 9: 5273 / c85, 5.4 m / p=0.961; selected.
- Panel 10: 5273 / c85, 5.4 m / actual false wall.
- Panel 11: 1196 / c0, 9 m / floor locator.
- Panel 12: 1196 / c0, 9 m / Reference.
- Panel 13: 1196 / c0, 9 m / Observed.
- Panel 14: 1196 / c0, 9 m / p=1.26e-10; rejected.
- Panel 15: 1196 / c0, 9 m / not in final.

## R03 — Cross-storey observations and target recovery

Gold highlights the observed target storey between its actual adjacent levels; four-metre display-only gaps separate the levels. R3 and R4 each have independent observed context, adjacent physical support, stored target candidates and actual final partition. R3 reuses the exactly matched frozen Full-V4 artifact; R4 uses its own saved intervention inference. Candidate IDs, selected counts, physical-face membership, input correspondence and displayed target Space/Adjacency F1 are checked separately. The unchanged target wall observation does not imply unchanged remote context. Exact original A feature-source association remains unknown; later B validation is not retroactively credited with the A decision.

- Panel 1: R3 / target at z=13.5 m (gold).
- Panel 2: R3 / adjacent observed support.
- Panel 3: R3 / actual target candidates.
- Panel 4: R3 / actual recovered partition Space 1.000; Adj. 1.000.
- Panel 5: R4 / target at z=13.5 m (gold).
- Panel 6: R4 / adjacent observed support.
- Panel 7: R4 / actual target candidates.
- Panel 8: R4 / actual recovered partition Space 0.857; Adj. 0.667.

## R04 — From candidate generation to accepted geometry

Observed geometry, available candidates, actual acceptance and final partition are separated for one historical case and paper_test_00 actual R3. Saved small probabilities use scientific notation. Historical acceptance and new-distribution rejection coexist. Candidate existence, probability and engineering applicability are distinct; source-family counts have been removed. True/reference labels are evaluation-only.

- Panel 1: Historical / observed.
- Panel 2: Historical / candidates and scores.
- Panel 3: Historical / accepted reconstruction.
- Panel 4: Historical / frozen score and acceptance.
- Panel 5: New actual R3 / observed.
- Panel 6: New R3 / candidates and scores.
- Panel 7: New R3 / accepted reconstruction.
- Panel 8: New actual R3 / frozen score and acceptance.

## R05 — Spatial adjacency correspondence

All spatial nodes, including isolated and unmatched spaces, are shown at actual polygon centroids. Saved IoU matching supplies reference identity correspondence. Matched adjacency is teal, missing reference adjacency is orange dashed, and false or unmatched predicted adjacency is magenta. Values are original whole-case adjacency F1; this view omits cross-storey slab relations.

- Panel 1: Reference adjacency at actual centroids.
- Panel 2: CCR-Full / F1 0.603.
- Panel 3: GeometryEvidence / F1 0.615.
- Panel 4: Integrated-EGKR / F1 0.930.

## Q01 — Recoverability under missing information

Building-level observations and means separate clean/missing cases and H0/H3. Full-V4 and Integrated share one plotted structural series because their frozen architecture is exactly equivalent; both roles remain in the tables. Missing-wall recall for clean inputs is NA because no missing-wall denominator exists. Twelve clean and eleven missing buildings are not fresh independent tests.

- Panel 1: Clean / Space F1.
- Panel 2: Clean / Adjacency F1.
- Panel 3: Missing / Space F1.
- Panel 4: Missing / Adjacency F1.
- Panel 5: Missing / Missing-wall recall.

## Q02 — Building-paired structural differences

Integrated-minus-baseline within-building differences retain zero and negative outcomes for H0 and H3. Diamonds denote means; individual points retain building identity in plot data. Existing 95% bootstrap intervals apply only to the explicitly H-averaged rows, where eligible conditions were averaged inside each building before resampling. No new bootstrap, multiplicity adjustment or population-generalization claim is added.

- Panel 1: Space F1 / paired difference.
- Panel 2: Adjacency F1 / paired difference.
- Panel 3: Missing-wall recall / paired difference.

## Q03 — Horizontal representation and recovery

Historical H3-minus-H0 within-building differences are shown separately for GeometryEvidence and frozen Full-V4, with a separate candidate-coverage contrast. New Paper protocol results are kept in Q05. Different scoring configurations are not interpreted as a pure knowledge-constraint effect.

- Panel 1: Missing-wall recall / same-building H3 − H0.
- Panel 2: Space F1 / same-building H3 − H0.
- Panel 3: Adjacency F1 / same-building H3 − H0.
- Panel 4: Candidate coverage / H3 − H0.

## Q04 — Cross-storey information substitution

All eleven planned historical X2 buildings are retained. Candidate coverage and missing-wall recall use nine valid nonzero-missing-area denominators; Space and Adjacency F1 use eleven. R1–R4 distributions and four pre-existing paired contrasts are displayed without lines joining arbitrary conditions. Confidence intervals are the existing whole-building bootstrap.

- Panel 1: Candidate coverage.
- Panel 2: Missing-wall recall.
- Panel 3: Space F1.
- Panel 4: Adjacency F1.
- Panel 5: Adjacency F1 / planned contrasts.
- Panel 6: Candidate coverage / planned contrasts.
- Panel 7: Missing-wall recall / planned contrasts.
- Panel 8: Space F1 / planned contrasts.

## Q05 — Candidate availability and actual recovery

Historical X2 and new Paper actual results remain in separate panels. Coincident records are encoded by count and a small display-only offset; exact coordinates remain in plot data. R3/R4 details from retired L03 are retained. Complete new-R3 true-candidate coverage coexists with zero true missing-wall recovery. Different protocols are not pooled or regressed together.

- Panel 1: Historical X2 / Missing-wall recall Numbers = coincident records.
- Panel 2: Historical X2 / Space F1 Numbers = coincident records.
- Panel 3: Historical X2 / Adjacency F1 Numbers = coincident records.
- Panel 4: New Paper / Missing-wall recall Numbers = coincident records.
- Panel 5: New Paper / Space F1 Numbers = coincident records.
- Panel 6: New Paper / Separation recovery Numbers = coincident records.
- Panel 7: R3/R4 detail / Historical / Candidate coverage.
- Panel 8: R3/R4 detail / Historical / Missing-wall recall.
- Panel 9: R3/R4 detail / Historical / Space F1.
- Panel 10: R3/R4 detail / New Paper / Candidate coverage.
- Panel 11: R3/R4 detail / New Paper / Missing-wall recall.
- Panel 12: R3/R4 detail / New Paper / Space F1.

## Q07 — Why available candidates are not recovered

Every evaluation-labeled true-candidate probability is retained; diamonds show the maximum per building and the frozen threshold is 0.60. Support, conflict and score tests are parallel predicates with an explicit intersection, not a sequential funnel. Frozen additive logit contributions describe numerical model components, not causal effects. No threshold tuning or refitting is performed.

- Panel 1: Every true-candidate score; diamond = maximum.
- Panel 2: Parallel guard tests and intersection.
- Panel 3: Frozen logit contribution (evaluation-labeled).

## K01 — A real executable engineering knowledge graph

A connected directed neighborhood is extracted from the authoritative RDF graph. Each object identity occurs once, with actual typed nodes and real directed predicates verified against Turtle. Short indices resolve to full URIs and geometry versions in plot data. Type/relation counts move to an inventory table and are not evidence of knowledge quality.

- Panel 1: Actual connected engineering network Indices resolve to full RDF URIs.
- Panel 2: Corresponding architectural model.

## K02 — Geometry and RDF identity correspondence

Whole-floor and local context connect actual component geometry to unique RDF identities. Coplanar boundaries share a joint identity label in the spatial view; four additional object views show the original geometry separately without displacement. The original architectural-to-thermal overlap matrix is included without fabricating a one-to-many split. Full object IDs, geometry references and display indices are retained.

- Panel 1: Whole-floor component locator.
- Panel 2: Actual component geometry / shared indices.
- Panel 3: One identity per RDF node.
- Panel 4: Local geometry context.
- Panel 5: Architectural spaces.
- Panel 6: Canonical thermal zones.
- Panel 7: Actual overlap / architectural area.
- Panel 8: Individual objects / original geometry.

## K03 — Three distinct evidence and dependency roles

One actual wall assertion connects A frozen decision features/probability, B later geometric validation and C engineering dependencies. usedByDecision, validatedBy and dependsOn retain distinct meanings. The original exact A source-object association is Unknown; B did not generate the frozen score. Acceptance is an algorithmic status, not ground truth, and the displayed short fragment does not prove a whole-wall thermal effect.

- Panel 1: A decision / B validation / C dependency.
- Panel 2: Assertion locator / candidate 37 Stored fragment 0.1 m.
- Panel 3: A / actual frozen feature values.
- Panel 4: Decision provenance boundary.

## K04 — Executable queries over real model objects

One actual saved return row from each Q1–Q4 query is resolved to a connected RDF path and available physical geometry. When no direct geometry reference exists, only a model locator is shown. Query texts, returned identities and row counts remain in the tables. Dependency tracing is not measured wall-level causal sensitivity.

- Panel 1: Q1 / Accepted wall → actual decision evidence.
- Panel 2: Q1 / returned physical objects.
- Panel 3: Q1 / exact object locator.
- Panel 4: Q2 / Architectural space → physical boundary.
- Panel 5: Q2 / returned physical objects.
- Panel 6: Q2 / exact object locator.
- Panel 7: Q3 / Thermal boundary → shared interface.
- Panel 8: Q3 / returned physical objects.
- Panel 9: Q3 / exact object locator.
- Panel 10: Q4 / Engineering goal → dependency path.
- Panel 11: Q4 / returned physical objects.
- Panel 12: Q4 / exact object locator.

## K05 — Engineering relations are operational constraints

Actual hostedBy, bounds and pairedWith interventions show the intact relation, the removed relation and the preserved conversion error followed by exact IDF restoration. All nine three-building interventions remain in a compact table. These tests demonstrate operational conversion dependence, not superior structural prediction. No new conversion was executed for the figures.

- Panel 1: hostedBy / intact.
- Panel 2: hostedBy / removed → actual rejection.
- Panel 3: hostedBy / restored validation.
- Panel 4: bounds / intact.
- Panel 5: bounds / removed → actual rejection.
- Panel 6: bounds / restored validation.
- Panel 7: pairedWith / intact.
- Panel 8: pairedWith / removed → actual rejection.
- Panel 9: pairedWith / restored validation.

## K07 — From observed design geometry to simulated thermal demand

Two actual eight-stage chains connect observed design geometry, geometric candidates, recovered physical structure, architectural spaces, authoritative RDF, thermal zones, actual IDF geometry and simulated monthly thermal demand. A historical incomplete model and public_02 remain distinct. Successful public conversion does not validate hidden structural accuracy or real building operation. No field-measured energy is claimed.

- Panel 1: Historical → 1 observed DM.
- Panel 2: Historical → 2 geometric candidates.
- Panel 3: Historical → 3 recovered structure.
- Panel 4: Historical → 4 architectural spaces.
- Panel 5: Historical → 5 actual RDF dependency.
- Panel 6: Historical → 6 thermal-zone boundaries.
- Panel 7: Historical → 7 actual IDF geometry.
- Panel 8: Historical → 8 simulated thermal demand.
- Panel 9: Public 02 → 1 observed DM.
- Panel 10: Public 02 → 2 geometric candidates.
- Panel 11: Public 02 → 3 recovered structure.
- Panel 12: Public 02 → 4 architectural spaces.
- Panel 13: Public 02 → 5 actual RDF dependency.
- Panel 14: Public 02 → 6 thermal-zone boundaries.
- Panel 15: Public 02 → 7 actual IDF geometry.
- Panel 16: Public 02 → 8 simulated thermal demand.

## E01 — Annual thermal-demand correspondence

Simulated annual Ideal Loads heating/cooling demand is compared with the complete controlled reference on equal 1:1 axes. Three buildings yield six repeated H-condition records per method and regime/channel. Relative-error details accompany the demand scatter. No R² or independent evidence is manufactured from duplicate Full-V4/Integrated IDFs. Demand is not HVAC electricity.

- Panel 1: Uniform / heating 3 buildings; 6 records / method.
- Panel 2: Uniform / cooling 3 buildings; 6 records / method.
- Panel 3: Differential / heating 3 buildings; 6 records / method.
- Panel 4: Differential / cooling 3 buildings; 6 records / method.
- Panel 5: uniform / annual relative error.
- Panel 6: differential / annual relative error.

## E02 — Thermal demand from annual to hourly scales

Actual monthly demand, a seven-day window centered on the reference peak day, and same-hour prediction-minus-reference residuals are shown for heating and cooling. The reference window is shared by all methods and is not selected for favorable agreement. Underlying streams contain 8760 hours. Hourly kWh over one hour is shown as hourly-average kW, not instantaneous design load. Full hourly/peak metrics remain in the transferred table.

- Panel 1: Heating / Monthly demand.
- Panel 2: Heating / Reference-peak week.
- Panel 3: Heating / Reference-peak week / residual.
- Panel 4: Cooling / Monthly demand.
- Panel 5: Cooling / Reference-peak week.
- Panel 6: Cooling / Reference-peak week / residual.

## E03 — Whole-building and spatial energy error

Observed, CCR and Integrated show within-building H-averaged errors for all four regime/channel combinations. Annual building relative error and conservative reference-region annual NMAE are distinct metrics, with common display ranges and study reference lines at 5% and 10%. Three buildings, not repeated conditions, are the independent units.

- Panel 1: Uniform / heating / 3 building means.
- Panel 2: Uniform / cooling / 3 building means.
- Panel 3: Differential / heating / 3 building means.
- Panel 4: Differential / cooling / 3 building means.

## E04 — Spatial distribution of actual thermal demand

Three separate layers distinguish native thermal-zone annual demand, volume-overlap-conserved allocation onto common reference regions, and signed error on those same regions. Reference, Observed, CCR and Integrated are retained. Load and error limits are shared across methods on the shown floor, and full-building accounting remains in plot data. Hatching denotes incomplete/no spatial overlap, not zero native load. Reference regions are evaluation units, not newly simulated rooms.

- Panel 1: Reference / native zone demand.
- Panel 2: Observed-Partial / native zone demand.
- Panel 3: CCR-Full / native zone demand.
- Panel 4: Integrated-EGKR / native zone demand.
- Panel 5: Reference / conserved reference allocation.
- Panel 6: Observed-Partial / conserved reference allocation.
- Panel 7: CCR-Full / conserved reference allocation.
- Panel 8: Integrated-EGKR / conserved reference allocation.
- Panel 9: Reference / signed reference-region error.
- Panel 10: Observed-Partial / signed reference-region error.
- Panel 11: CCR-Full / signed reference-region error.
- Panel 12: Integrated-EGKR / signed reference-region error.

## E06 — Local reconstruction and neighboring task outputs

Three fixed stored traces link floor location, missing fragment, saved candidate, recovered partition, engineering dependencies, adjacent reference regions and actual cooling-demand correspondence. Candidate fragments may be only 0.1 m and are not relabeled as full walls. For 2193 CCR, no spatial overlap yields zero mapped demand; it does not mean a real room has zero load. Mixed 1196 changes are retained. Many structures change together, so no single-wall causal effect is claimed.

- Panel 1: 1196 / floor locator.
- Panel 2: 1196 / missing fragment 0.1 m.
- Panel 3: 1196 / c37: p=0.9778; selected.
- Panel 4: 1196 / recovered partition.
- Panel 5: 1196 / actual assertion dependencies.
- Panel 6: 1196 / adjacent reference regions.
- Panel 7: 1196 / adjacent cooling Whole-model comparison; not wall causality.
- Panel 8: 2193 / floor locator.
- Panel 9: 2193 / missing fragment 0.1 m.
- Panel 10: 2193 / c77: p=0.9776; selected.
- Panel 11: 2193 / recovered partition.
- Panel 12: 2193 / actual assertion dependencies.
- Panel 13: 2193 / adjacent reference regions.
- Panel 14: 2193 / adjacent cooling CCR: no spatial overlap / zero mapped demand.
- Panel 15: 5914 / floor locator.
- Panel 16: 5914 / missing fragment 0.1 m.
- Panel 17: 5914 / c82: p=0.9905; selected.
- Panel 18: 5914 / recovered partition.
- Panel 19: 5914 / actual assertion dependencies.
- Panel 20: 5914 / adjacent reference regions.
- Panel 21: 5914 / adjacent cooling Whole-model comparison; not wall causality.

## S01 — Task sufficiency depends on evaluation scale

Four sufficiency quadrants distinguish both scales, building only, zone only and neither. Method colors and building shapes identify repeated H0/H3 observations. The 5% building and 10% zone tolerances are study assumptions, not regulatory acceptance criteria. Three independent buildings underlie the repeated tasks.

- Panel 1: Uniform / heating Color: method; ○1196 □2193 △5914.
- Panel 2: Uniform / cooling Color: method; ○1196 □2193 △5914.
- Panel 3: Differential / heating Color: method; ○1196 □2193 △5914.
- Panel 4: Differential / cooling Color: method; ○1196 □2193 △5914.

## S02 — Sufficiency transitions from both baselines

All four sufficiency transitions are retained for both baselines. CCR has 32/48 insufficient-to-sufficient records; Observed has 4/48, arising from zone cooling. Each baseline denominator is 3 buildings × 2 H conditions × 2 regimes × 2 channels × 2 scales. Forty-eight records are not forty-eight independent buildings.

- Panel 1: CCR-Full → Integrated 48 = 3 buildings × 2 H × 2 regimes × 2 channels × 2 scales.
- Panel 2: Observed-Partial → Integrated 48 = 3 buildings × 2 H × 2 regimes × 2 channels × 2 scales.
- Panel 3: CCR-Full / all strata.
- Panel 4: Observed-Partial / all strata.

## S03 — Operating-regime sensitivity

Each difference compares uniform and differential operation for the same building, physical model, H condition, channel and scale. Negative values denote improved error under differential operation; positive values denote worsening. Equal and adverse outcomes are retained. No universal increase in error is asserted.

- Panel 1: Building error / heating Negative = differential error improves; ○1196 □2193 △5914.
- Panel 2: Building error / cooling Negative = differential error improves; ○1196 □2193 △5914.
- Panel 3: Zone NMAE / heating Negative = differential error improves; ○1196 □2193 △5914.
- Panel 4: Zone NMAE / cooling Negative = differential error improves; ○1196 □2193 △5914.

## S04 — Sensitivity to the existing task thresholds

Empirical step distributions use the actual raw errors, with twelve repeated task records per method/channel/scale from three buildings. Existing 5% building and 10% zone assumptions are marked. The plot does not interpolate sparse tested thresholds or select a favorable new threshold.

- Panel 1: Building / heating 12 task records / method; 3 buildings.
- Panel 2: Building / cooling 12 task records / method; 3 buildings.
- Panel 3: Zone / heating 12 task records / method; 3 buildings.
- Panel 4: Zone / cooling 12 task records / method; 3 buildings.

## L01 — Different hidden structures under the same observation

One byte-identical observed input branches to stipulated Open and Partitioned physical alternatives, with actual geometry, spatial topology and thermal partitions. All three task roles have matching input and provenance hashes. The second declared ambiguity case remains in a complete additional board. Common materials, envelope and operating assumptions do not identify the true hidden partition; the finite alternatives are not an exhaustive hypothesis set.

- Panel 1: identifiability_00 / one shared observation.
- Panel 2: Reference-Open / stipulated physical alternative.
- Panel 3: Reference-Open / all spaces and topology.
- Panel 4: Reference-Open / actual thermal partition.
- Panel 5: Reference-Partitioned / stipulated physical alternative.
- Panel 6: Reference-Partitioned / all spaces and topology.
- Panel 7: Reference-Partitioned / actual thermal partition.

## L02 — Task consequences of structural ambiguity

All headline errors use Partitioned as the fixed reference direction. Mean cooling errors are approximately 0.102% building/1.023% zone under uniform operation and 16.114%/62.203% under differential operation. Two-building values, actual monthly demands and reference-region discrepancy maps remain linked, with a shared spatial error scale. These are alternative-scenario effects, not statistical confidence intervals.

- Panel 1: Cooling / Building annual error (%).
- Panel 2: Cooling / Zone annual NMAE (%).
- Panel 3: identifiability_00 / differential cooling.
- Panel 4: identifiability_01 / differential cooling.
- Panel 5: identifiability_00 / mapped cooling discrepancy.
- Panel 6: identifiability_01 / mapped cooling discrepancy.

## A01 — The complete public-application subset

All four fixed public IDs have actual whole geometry, geometric-elevation sections and local details, with both pipeline outcomes. Surface counts describe stored faces. Physical storey counts remain NA where unverified; 77/124 geometric base-elevation levels are not physical floors. No independent structural ground truth or calibrated real-energy claim is available.

- Panel 1: public_02 / original visible geometry 237 observed surfaces.
- Panel 2: public_02 / geometric section z=0.9 m Physical storey count: NA.
- Panel 3: public_02 / local geometry Paper: complete model; Integrated: complete model.
- Panel 4: public_04 / original visible geometry 1569 observed surfaces.
- Panel 5: public_04 / geometric section z=13.758 m Physical storey count: NA.
- Panel 6: public_04 / local geometry Paper: Runtime budget exceeded; Integrated: GEOS hole / shell topology.
- Panel 7: public_07 / original visible geometry 1130 observed surfaces.
- Panel 8: public_07 / geometric section z=22.4 m Physical storey count: NA.
- Panel 9: public_07 / local geometry Paper: Canonical topology rejection; Integrated: Duplicate native space IDs.
- Panel 10: public_10 / original visible geometry 4018 observed surfaces.
- Panel 11: public_10 / geometric section z=16.484 m Physical storey count: NA.
- Panel 12: public_10 / local geometry Paper: complete model; Integrated: Unsupported MultiPolygon.

## A02 — Public 02 through both engineering pipelines

public_02 original and controlled-missing inputs retain separate Paper-compatible and Integrated chains: observed geometry, architectural partition, thermal zones, connected RDF and actual IDF. Saved architecture counts of 30, 22 and 15 are output counts, not truth. All eight successful regime tasks have simulated annual heating/cooling demands; pipeline compatibility does not establish hidden-structure accuracy.

- Panel 1: original / Paper-compatible observed.
- Panel 2: original / Paper-compatible architecture / 30 spaces.
- Panel 3: original / Paper-compatible / thermal zones.
- Panel 4: original / Paper-compatible actual RDF path.
- Panel 5: original / Paper-compatible actual exported BEM.
- Panel 6: original / Integrated-EGKR observed.
- Panel 7: original / Integrated-EGKR architecture / 30 spaces.
- Panel 8: original / Integrated-EGKR / thermal zones.
- Panel 9: original / Integrated-EGKR actual RDF path.
- Panel 10: original / Integrated-EGKR actual exported BEM.
- Panel 11: controlled missing / Paper-compatible observed.
- Panel 12: controlled missing / Paper-compatible architecture / 22 spaces.
- Panel 13: controlled missing / Paper-compatible / thermal zones.
- Panel 14: controlled missing / Paper-compatible actual RDF path.
- Panel 15: controlled missing / Paper-compatible actual exported BEM.
- Panel 16: controlled missing / Integrated-EGKR observed.
- Panel 17: controlled missing / Integrated-EGKR architecture / 15 spaces.
- Panel 18: controlled missing / Integrated-EGKR / thermal zones.
- Panel 19: controlled missing / Integrated-EGKR actual RDF path.
- Panel 20: controlled missing / Integrated-EGKR actual exported BEM.
- Panel 21: All eight simulated annual demands (MWh).

## A03 — Complex public geometry and a scoped window fix

The successful public_10 Paper-compatible export retains 1691 canonical windows. Fifty-two setter repair calls consist of 26 temporary-template calls and 26 final canonical window repairs. Actual six-to-four vertex coordinates distinguish retained and removed collinear points; an enlarged detail and zero polygon coverage difference verify the scoped repair. Integrated failed separately on MultiPolygon handling.

- Panel 1: public_10 / actual Paper model.
- Panel 2: Canonical architecture and thermal zones.
- Panel 3: Actual window-host relation.
- Panel 4: Successful exported IDF.
- Panel 5: Same window coverage / 6 → 4 vertices.
- Panel 6: Redundant collinear vertex / enlarged.

## A04 — Full public-application success and failure accounting

The complete stage matrix retains all sixteen model conditions and thirty-two planned EnergyPlus tasks. Paper completes 4/8 models and 8/16 tasks; Integrated completes 2/8 and 4/16. Fail denotes an observed upstream conversion failure, Limit the documented runtime cap, and a dash an uncompleted downstream stage. An unrun task is not a solver failure or zero demand; actual failure causes remain in the table.

- Panel 1: Paper / models 4 of 8; EnergyPlus 8 of 16.
- Panel 2: Integrated / models 2 of 8; EnergyPlus 4 of 16.

## X01 — Evidence guards and representation sensitivity

All 176 historical building/expression/guard records support separate recovery-versus-false-addition tradeoffs and paired guard effects on Space/Adjacency F1. Actual horizontal seam projections remain visible. Reduced false additions can accompany lost true recovery. This is the Classifier–Cell mechanism adapter, not a universal Full-V4 robustness claim.

- Panel 1: Arbitrary / recovery–false-addition tradeoff.
- Panel 2: Fragmented / recovery–false-addition tradeoff.
- Panel 3: Merged / recovery–false-addition tradeoff.
- Panel 4: Room / recovery–false-addition tradeoff.
- Panel 5: Space F1 / guard tradeoff.
- Panel 6: Adjacency F1 / guard tradeoff.
- Panel 7: Actual Arbitrary representation / actual seams.
- Panel 8: Actual Fragmented representation / actual seams.

## X02 — Revision consistency without an incremental advantage

Three controlled events retain actual edited geometry, invalidated dependency evidence and output consistency; all nine events remain in separate Boolean/count/runtime tables. Full and dependency-aware times are matched on identical event inputs with equal axes and a 1:1 guide. Conservative whole-building recomputation does not demonstrate incremental speedup. Memory was not measured and shared-server load was uncontrolled.

- Panel 1: Matched recorded recomputation time.
- Panel 2: AddDirectWall / actual invalidated dependencies.
- Panel 3: AddDirectWall / actual edited geometry.
- Panel 4: AddDirectWall / dependency and output audit.
- Panel 5: ChangeCrossStoreyCorrespondence / actual invalidated dependencies.
- Panel 6: ChangeCrossStoreyCorrespondence / actual edited geometry.
- Panel 7: ChangeCrossStoreyCorrespondence / dependency and output audit.
- Panel 8: WithdrawEvidenceSupport / actual invalidated dependencies.
- Panel 9: WithdrawEvidenceSupport / actual edited geometry.
- Panel 10: WithdrawEvidenceSupport / dependency and output audit.

## X03 — Fixed-budget candidate commitment

Same-building, same-regime, same-region and same-budget-cap pairs show actual committed-length differences against regional error differences. All 64 comparisons remain: 24 improve, 32 are equal and 8 worsen. The subset improving error without increasing actual expenditure is counted explicitly. There are two buildings, cached candidates and zero actual online evidence queries; equal caps do not imply equal spending.

- Panel 1: heating / same-building and same-budget pairs.
- Panel 2: cooling / same-building and same-budget pairs.
- Panel 3: Actual recovered structure.
- Panel 4: Measured allocation outcome.

## X04 — Task sufficiency along the frozen recovery path

The fixed K0–K3 path is shown for an already-sufficient 1196 case and a 5914 case first reaching zone-cooling sufficiency at K3. All 24 original error paths remain: 22 first sufficient at K0, 2 at K3, none at K1/K2, and 4 nonmonotonic errors. Intermediate duplicate geometry is retained. First sufficiency is path-specific, not a global minimum or proof of individually closed wall groups.

- Panel 1: Building error / heating.
- Panel 2: Building error / cooling.
- Panel 3: Zone NMAE / heating.
- Panel 4: Zone NMAE / cooling.
- Panel 5: 1196 / K0 / already sufficient.
- Panel 6: 1196 / K1.
- Panel 7: 1196 / K2.
- Panel 8: 1196 / K3.
- Panel 9: 5914 / K0.
- Panel 10: 5914 / K1.
- Panel 11: 5914 / K2.
- Panel 12: 5914 / K3 / first sufficient zone cooling.