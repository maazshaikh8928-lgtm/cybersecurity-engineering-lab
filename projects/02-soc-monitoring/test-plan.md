# Predefined evaluation plan

| Case | Intended check |
| --- | --- |
| Clean replay | Establish expected alerts against separate ground truth |
| Duplicate record | Repeated delivery must not inflate distinct-event counts |
| Conflicting record ID | Detect conflict, preserve evidence and mark uncertainty |
| Shuffled input | Event-time timeline invariant when all events arrive |
| Late record | Explicitly report late data and reassessment policy |
| Missing event | No invented observations; expose evidence limitations |
| Invalid timestamp | Quarantine invalid record, retain reason |
| Benign lookalike | Measure false alerts; no assertion that an alert proves compromise |

## Acceptance criteria
1. Deterministic fixtures and separate truth labels; record fixture hashes and exact execution commands.
2. Baseline and alternative evaluated on identical cases. Define alert-to-case matching and unknown handling before scoring.
3. Report counts and denominators; distinguish replay latency from real-world operational latency.
4. Separate test implementation from evaluator where practical; deliberately corrupt evidence and confirm failure.
5. Document all limitations, triage recommendations and a sample incident report. No claims of production performance or independent external review.

Phase 1 complete when design, scope and tests are recorded. All tests are currently planned, not executed.
