# Research design

## Objective
Build a small reproducible SOC-style log analysis laboratory, investigating whether ingestion artefacts can cause incorrect alerts and misleading investigation timelines. The project extends P01's distinction between observed evidence and underlying activity.

## Scope
Offline, synthetic authentication and application audit records only. No real credentials, external traffic, production systems, offensive execution or automated response actions. Free Python standard-library tools and JSON Lines. This is a laboratory, not a deployed SIEM.

## Proposed data flow
Deterministic fixture generator -> JSONL event records -> schema validation -> reference detector / evidence-aware detector -> alert evaluation -> incident timeline and triage report.

## Event contract
event_id (stable per source), source, event_time (UTC), ingest_time (UTC), subject (fictional account), event_type, outcome, and fixture_case. Ground-truth incident labels are kept in a separate manifest; detectors must not read labels or fixture identifiers as decision inputs.

## Experiments
- Clean input baseline: labelled benign and simulated suspicious cases.
- Duplicate delivery: compare event counts and alert deduplication.
- Reordered and late delivery: compare ingestion order with event-time investigation timelines.
- Missing records: separate insufficient evidence from a negative conclusion.
- Invalid timestamps and conflicting duplicate records: quarantine or mark uncertain rather than silently accepting.

The simple detector is a deliberately limited comparison, not a representation of commercial SIEM performance. Evidence-aware handling must not claim to recover missing events.

## Outputs and metrics
Case-level precision, recall, false positive and false negative counts, duplicate alerts, detection latency measured against fixture timestamps, and explicit unknown/invalid evidence counts. Report denominators and alert matching rules. Separate observed events from inferred incidents.

## References
- NIST SP 800-61 Rev. 3, April 2025: https://csrc.nist.gov/pubs/sp/800/61/r3/final — incident response context and integration into risk management.
- NIST incident response project: https://csrc.nist.gov/Projects/incident-response — preparation, detection, response and recovery context.

Design and hypotheses only; no measured results or novel findings yet.
