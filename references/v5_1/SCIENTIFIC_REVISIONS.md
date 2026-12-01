# V5.1 scientific revisions

## Phase A0 → A1, before any new independent evaluation

A0 passed the complete-wall/no-candidate Cell test and the common thermal
boundary checks, including 300 annual comparisons. Downstream same-pool model
controls then exposed an omitted invariant: unselected/duplicate candidates
must not change an otherwise correct observed-wall partition.

Three-decimal CCR boundary candidates differed from observed walls by fractions
of a millimetre. They were labelled reference-supported and received high
probabilities, but created thin artificial spaces. Thus A0's excellent candidate
calibration did not establish adequate reconstruction performance. A0 is not the
final foundation and its evidence scores are not the V5.1 final model scores.

The A1 revision uses a common 1 mm inference arrangement input precision,
excludes candidate lines already covered by observed walls at that precision,
and retains all nonzero adjacency segments instead of reusing the candidate
acquisition helper's 2.5 cm length filter. The model and pool controls are rerun.
Development/validation building identities and seeds remain unchanged; the known
12 BSP buildings are not used for training or parameter fitting.

The A0 source snapshot, preparation, calibration, controls, model, freeze and
report are preserved on the server with `_a0`/`_A0` suffixes. V1–V5 remain
immutable. The canonical thermal boundary algorithm and its completed 300-case
experiment are unchanged; those measurements are retained with their hashes.
