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

## Phase B0 → R1: deterministic implementation corrections

The first Phase B freeze was completed on 2026-12-01 at 04:57:20 UTC and
evaluated on 12 then-new BSP buildings (seed base 5301001). All code, compact
results and reports are preserved in commit
`ea9c45cd026a75526ccd9ff6851110c98aee2841`; raw versioned inference and solver
outputs remain unchanged on the server. A complete delivery snapshot is also
stored at `experiments/v5_1/revisions/b0/source_and_results.tar.gz`.

The final audit exposed three implementation defects:

1. A storey replacement used representative-point membership to exclude some
   existing storey spaces. Combining those preserved spaces with a newly
   rebuilt domain could create large overlaps.
2. A rejected storey transaction compared a partial before-set against the
   complete after-set, causing false rollback integrity assertions even though
   the actual formal spaces were unchanged.
3. Broad Always/Availability controls dispatched canonical checking as if its
   scope dictionary were a candidate list. Captured TypeErrors confounded the
   efficiency/need comparison, even when the overall run returned successfully.

R1 includes every existing storey space in storey replacement, validates local
proposals together with preserved same-storey spaces, and executes actual
canonical checks for that control operation. These are structural correctness
corrections. The evidence model, its threshold, all selected method parameters,
the Phase A precision kernel and the numerical boundary builder stay fixed.

B0 test buildings are now explicitly inspected diagnostic data. R1 repeats the
known failures and control operations and checks the unchanged configuration on
the same four validation buildings. Only after a new freeze will R1 generate a
different independent set (`v51_test_r1_*`, seed base 5401001). B0 and R1 scores
must remain distinct. No claim of untouched B0 test evaluation is made for R1.
