# ADR-0004: Do not hide missing evidence in denominators
Status: implemented in controlled study; owner review pending.
Context: capture size and message size interact. Equal response rates may yield unequal visible samples.
Decision: report per-cohort query visibility, observed pairs, unknown and false-unmatched counts where ground truth exists. Never convert no denominator to 0% or call unmatched a confirmed outage. Compare full, question and header evidence separately.
Alternatives: aggregate full-decode ratio only; header-only ratio; stratified evidence coverage. Select stratified coverage, with provisional header matching only.
Consequences: more honest reporting but real networks lack the synthetic truth denominator. Corroborate from authorised client/resolver logs and capture metadata. Do not promise universal capture-size thresholds.
Validation: 144 rows; byte-length oracle comparison and focal assertions.
