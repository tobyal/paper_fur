# V5.1 execution protocol

Parent: `48d8534472efe9575c263c3a1d1f8fa8d80513f8` on `research/v5`.
Work branch: `research/v5.1`. Original V1–V5 modules and freezes remain immutable.

1. A1 diagnoses D1–D7 on 12 known BSP buildings and 3 historical energy buildings. Initial and final pool oracle selection are separate; the >=0.9 support selector is a diagnostic proxy, not a mathematical optimum.
2. A2 holds old spaces/walls fixed and introduces canonical shared thermal interfaces. Original spaces remain the authoritative architectural geometry; any numerical thermal geometry change must be traced, bounded and audited for area, volume and closure. Actual EnergyPlus acceptance remains a separate result.
3. A3 records paired candidate computation changes. A4 fits only separate development buildings and chooses on separate validation buildings. The known 12 BSP cases are diagnostic/historical data, never newly fitted training examples.
4. Freeze the selected foundation and evidence model before Phase B evaluation. Freeze Phase B before materializing new independent evaluation buildings. All corruptions and duplicate cases stay within a building split.
5. E2–E8 use a finite mechanism-focused matrix, common foundation, model and budgets. Save operations, rejected updates, alternatives, unresolved goals and failures. Compare energy errors only on successful pairs, alongside unconditional completion rates.

Raw data, RDF, candidates, IDFs, SQL and hourly output remain in server `experiments/v5_1` / `data/v5_1`. Source, configurations, compact metrics, necessary actual-case illustrations and the three requested reports are delivered to Git/local. No concept figure or premature quantitative research figure is generated.

The implementation does not load reference geometry, condition labels, filenames encoding defects, or energy error labels during inference. Diagnostic/learning/evaluation drivers are separate modules.
