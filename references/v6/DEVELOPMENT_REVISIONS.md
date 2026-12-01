# V6 development revisions (before any new test generation)

## A0: paired diagnosis and first semantic model

The original-domain and BSP-domain classifiers were fitted on the same V5.1 processed pools. Their probability transfer failures were reproduced on the development/validation split. Paired candidate, initial-space, enclosure and CCR/Cell substitutions were executed on validation buildings; the learned model accounted for much more of the measured historical loss than these individual substitutions.

The first constrained evidence model used a single weight per evidence family. Development geometry showed that false long connection extensions in the original-domain buildings and supported BSP connections had different geometric scales. A single shared weight suppressed useful BSP connections. Validation BSP recall at threshold 0.6 was zero. This is a measured failure, not a successful KG result.

## A1: observable scale conditioning

Before final method selection, introduce a fixed smooth geometric basis `small = sigmoid(2*(7-log(footprint area)))`, `large = 1-small`. Each effective evidence family is multiplied by these two nonnegative basis values, and its two learned coefficients retain the same sign constraint. This is a conditional reliability model using observed footprint scale, not a source-domain label or filename. Within a fixed context, adding valid positive support remains monotonic. The basis is fixed rather than searched over validation data.

Nearly constant background features with training standard deviation below 1e-4 receive coefficient zero. This prevents tiny axis-alignment roundoff from becoming an amplified contextual feature. No geometric coordinates, Cell kernel, canonical interface or thermal setting are changed.

All A0 source, configuration and results are retained on the server in `experiments/v6/revisions/a0`; compact model diagnoses are also kept in `results/v6/revisions/a0`. Both A0 and A1 are development revisions. No new V6 independent building has been generated or inspected. Final thresholds, acceptance rules and the independent-evaluation specification still require freeze.

The generic Phase A downstream winner happened to be BSP-domain; this does not make it a mixed-domain model. The mixed strong baseline is selected separately, with the same declared ranking, from the Mixed-domain/Balanced-Mixed families. Passing the clean-structure preservation filter alone is not a cross-domain stability guarantee.
