# ADR 0001 — Controlled offline log replay

Status: proposed for phase 2 implementation.

Use deterministic synthetic JSONL records and a separate ground-truth manifest rather than a live SIEM or real attack exercise. This enables known labels, reproducibility and isolation without paid services. The trade-off is reduced realism; results must not be extrapolated to production systems. Use event-time and ingestion-time separately and explicitly report missing or conflicting evidence.

Alternatives: public labelled datasets (possible later after provenance review); commercial SIEM trial (not needed for the initial research question).
